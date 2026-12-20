"""Answer generation: cited extractive answers by default, optional LLM.

Two modes:
1. Extractive (default, no API key needed): the most relevant sentences
   from the top retrieved chunks are composed into an answer, each
   followed by a citation to its source document and section. Nothing
   is paraphrased, so the answer cannot state anything the documents
   do not say — the safest mode for policy Q&A.
2. LLM synthesis (optional): if OPENAI_API_KEY or GEMINI_API_KEY is
   set, retrieved passages are sent to that provider's
   OpenAI-compatible chat endpoint with instructions to answer only
   from the passages and cite sources. If the call fails for any
   reason, the assistant falls back to extractive mode.

Fallback: the assistant declines to answer ("not found in the
documents") rather than guessing when either (a) the best retrieval
score is below CONFIDENCE_THRESHOLD, or (b) fewer than
MIN_TERM_COVERAGE of the question's content terms appear in the top
retrieved chunk. Rule (b) exists because cosine similarity alone
cannot separate in-scope from out-of-scope questions on this corpus:
an out-of-scope question sharing one rare term (e.g. "stock" in
"stock price") can score higher than a genuine policy question.
Both thresholds were tuned on the evaluation set score/coverage
distributions (see evaluation_results.md) and should be re-validated
on a larger held-out question set before production use.
"""

from __future__ import annotations

import json
import os
import re
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

from .chunking import chunk_documents
from .loader import load_documents
from .retriever import RetrievedChunk, make_retriever

# Minimum cosine similarity for the top chunk to be trusted, and
# minimum fraction of question content terms that must appear in the
# top chunk. Tuned on the evaluation set; see evaluation_results.md.
CONFIDENCE_THRESHOLD = 0.10        # TF-IDF cosine
MIN_TERM_COVERAGE = 0.35           # TF-IDF term-coverage rule
EMBEDDING_THRESHOLD = 0.64         # embedding cosine (BGE-small)

_STOP = {
    "the", "a", "an", "is", "are", "what", "how", "when", "who", "does",
    "do", "for", "of", "to", "in", "on", "and", "or", "if", "it", "this",
    "that", "with", "by", "at", "from", "be", "must", "should", "can",
}


@dataclass
class Answer:
    question: str
    text: str
    citations: list[str] = field(default_factory=list)
    retrieved: list[RetrievedChunk] = field(default_factory=list)
    mode: str = "extractive"          # "extractive" | "llm" | "fallback"
    top_score: float = 0.0


def _sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text.replace("\n", " ")).strip()
    cleaned = re.sub(r"[*_`#>]", "", cleaned)
    parts = re.split(r"(?<=[.!?])\s+", cleaned)
    return [p.strip() for p in parts if len(p.strip()) > 25]


def _sentence_score(sentence: str, query_terms: set[str]) -> int:
    words = set(re.findall(r"[a-z0-9%]+", sentence.lower()))
    return len(words & query_terms)


class KnowledgeAssistant:
    def __init__(
        self,
        documents_dir: str | Path,
        top_k: int = 5,
        retriever_type: str | None = None,
    ) -> None:
        self.documents = load_documents(documents_dir)
        self.chunks = chunk_documents(self.documents)
        self.retriever_type = (
            retriever_type or os.environ.get("RETRIEVER", "embedding")
        ).lower()
        self.retriever = make_retriever(self.retriever_type).fit(self.chunks)
        self.top_k = top_k

    # -- extractive answer -------------------------------------------------
    def _extractive_answer(
        self, question: str, retrieved: list[RetrievedChunk]
    ) -> tuple[str, list[str]]:
        query_terms = {
            w for w in re.findall(r"[a-z0-9]+", question.lower())
            if w not in _STOP
        }
        picked: list[tuple[int, str, str]] = []  # (score, sentence, citation)
        seen: set[str] = set()
        # Only compose from chunks reasonably close to the best match;
        # otherwise a shared generic term ("criteria", "approval") pulls
        # in sentences from unrelated documents.
        top_score = retrieved[0].score if retrieved else 0.0
        cutoff = 0.6 * top_score
        top_doc = retrieved[0].chunk.doc_id if retrieved else None
        for item in retrieved:
            # Compose from the top-ranked document only: mixing documents
            # lets a shared generic term pull in unrelated sentences and
            # muddy the citations.
            if item.score < cutoff or item.chunk.doc_id != top_doc:
                continue
            for sentence in _sentences(item.chunk.text):
                if sentence in seen:
                    continue
                seen.add(sentence)
                score = _sentence_score(sentence, query_terms)
                if score > 0:
                    picked.append((score, sentence, item.chunk.citation))
        picked.sort(key=lambda x: x[0], reverse=True)
        picked = picked[:4]
        if not picked:
            return "", []
        lines = [f"- {sentence} [{citation}]" for _, sentence, citation in picked]
        citations = sorted({c for _, _, c in picked})
        return "\n".join(lines), citations

    # -- optional LLM answer ----------------------------------------------
    def _llm_answer(
        self, question: str, retrieved: list[RetrievedChunk]
    ) -> str | None:
        api_key = os.environ.get("OPENAI_API_KEY")
        if api_key:
            base_url = os.environ.get(
                "OPENAI_BASE_URL", "https://api.openai.com/v1"
            )
            model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        elif os.environ.get("GEMINI_API_KEY"):
            # Gemini exposes an OpenAI-compatible endpoint.
            api_key = os.environ["GEMINI_API_KEY"]
            base_url = os.environ.get(
                "GEMINI_BASE_URL",
                "https://generativelanguage.googleapis.com/v1beta/openai",
            )
            model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
        else:
            return None
        passages = "\n\n".join(
            f"[{i + 1}] ({item.chunk.citation})\n{item.chunk.text}"
            for i, item in enumerate(retrieved)
            if item.score >= CONFIDENCE_THRESHOLD
        )
        prompt = (
            "Answer the question using ONLY the passages below. Cite sources "
            "as [Document Title — Section]. If the passages do not contain "
            "the answer, say so plainly.\n\n"
            f"Passages:\n{passages}\n\nQuestion: {question}"
        )
        payload = json.dumps(
            {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.1,
            }
        ).encode()
        request = urllib.request.Request(
            f"{base_url}/chat/completions",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                data = json.loads(response.read())
            return data["choices"][0]["message"]["content"].strip()
        except Exception:
            return None  # fall back to extractive mode

    @staticmethod
    def _term_coverage(question: str, chunk_text: str) -> float:
        """Fraction of question content terms present in the chunk."""
        terms = [
            w for w in re.findall(r"[a-z0-9]+", question.lower())
            if w not in _STOP and len(w) > 1
        ]
        if not terms:
            return 0.0
        chunk_words = set(re.findall(r"[a-z0-9]+", chunk_text.lower()))
        matched = sum(1 for t in terms if t in chunk_words)
        return matched / len(terms)

    def _is_confident(
        self,
        question: str,
        retrieved: list[RetrievedChunk],
        top_score: float,
        coverage: float,
    ) -> bool:
        """Per-retriever fallback rule (thresholds tuned on the eval set).

        TF-IDF needs both a minimum cosine and term coverage. Embeddings
        use a cosine threshold only — a coverage rule would defeat the
        point of semantic matching on paraphrases. Hybrid answers when
        either component is confident on its own rule.
        """
        if not retrieved:
            return False
        if self.retriever_type == "embedding":
            return top_score >= EMBEDDING_THRESHOLD
        if self.retriever_type == "hybrid":
            emb_top = self.retriever.last_embedding_top
            tfidf_top = self.retriever.last_tfidf_top
            if emb_top is not None and emb_top.score >= EMBEDDING_THRESHOLD:
                return True
            if tfidf_top is not None and tfidf_top.score >= CONFIDENCE_THRESHOLD:
                tfidf_coverage = self._term_coverage(
                    question, tfidf_top.chunk.index_text
                )
                return tfidf_coverage >= MIN_TERM_COVERAGE
            return False
        return (
            top_score >= CONFIDENCE_THRESHOLD
            and coverage >= MIN_TERM_COVERAGE
        )

    # -- public API ---------------------------------------------------------
    def ask(self, question: str, use_llm: bool = True) -> Answer:
        retrieved = self.retriever.search(question, top_k=self.top_k)
        top_score = retrieved[0].score if retrieved else 0.0
        coverage = (
            self._term_coverage(question, retrieved[0].chunk.index_text)
            if retrieved
            else 0.0
        )

        if not self._is_confident(question, retrieved, top_score, coverage):
            return Answer(
                question=question,
                text=(
                    "I couldn't find this in the operations documents. "
                    "The available documents cover demand and supply planning, "
                    "procurement, inventory, order fulfillment, quality, UAT, "
                    "KPIs, sales operations, data governance, HR onboarding, "
                    "and IT support. Try rephrasing, or check with the "
                    "document owner for topics outside that scope."
                ),
                retrieved=retrieved,
                mode="fallback",
                top_score=top_score,
            )

        if use_llm:
            llm_text = self._llm_answer(question, retrieved)
            if llm_text:
                citations = sorted(
                    {
                        item.chunk.citation
                        for item in retrieved
                        if item.score >= CONFIDENCE_THRESHOLD
                    }
                )
                return Answer(
                    question=question,
                    text=llm_text,
                    citations=citations,
                    retrieved=retrieved,
                    mode="llm",
                    top_score=top_score,
                )

        text, citations = self._extractive_answer(question, retrieved)
        if not text:
            return Answer(
                question=question,
                text="I found related documents but no passage that directly answers this. Please rephrase the question.",
                retrieved=retrieved,
                mode="fallback",
                top_score=top_score,
            )
        return Answer(
            question=question,
            text=text,
            citations=citations,
            retrieved=retrieved,
            mode="extractive",
            top_score=top_score,
        )
