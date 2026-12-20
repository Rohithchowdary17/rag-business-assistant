"""Retrieval: TF-IDF keyword search, BGE embeddings + FAISS semantic
search, and a hybrid of both fused with reciprocal-rank fusion.

All retrievers share a small fit/search interface returning scored
chunks, so the assistant and UI are retriever-agnostic and the three
can be benchmarked against each other (see src/evaluate.py). Keyword
search is exact and explainable; embeddings match meaning and handle
paraphrases; hybrid combines both rankings.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .chunking import Chunk


@dataclass
class RetrievedChunk:
    chunk: Chunk
    score: float


class TfidfRetriever:
    def __init__(self) -> None:
        self._vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),   # unigrams + bigrams ("safety stock")
            sublinear_tf=True,    # log-scaled term frequency
            min_df=1,
        )
        self._chunks: list[Chunk] = []
        self._matrix = None

    def fit(self, chunks: list[Chunk]) -> "TfidfRetriever":
        self._chunks = chunks
        self._matrix = self._vectorizer.fit_transform(
            [c.index_text for c in chunks]
        )
        return self

    @property
    def vocabulary_size(self) -> int:
        return len(self._vectorizer.vocabulary_)

    def search(self, query: str, top_k: int = 5) -> list[RetrievedChunk]:
        if self._matrix is None:
            raise RuntimeError("Retriever not fitted; call fit() first.")
        query_vec = self._vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self._matrix).ravel()
        ranked = np.argsort(scores)[::-1][:top_k]
        return [
            RetrievedChunk(chunk=self._chunks[i], score=float(scores[i]))
            for i in ranked
        ]


class EmbeddingRetriever:
    """Semantic retrieval: BGE embeddings (fastembed/ONNX) + FAISS.

    Unlike TF-IDF, embeddings match meaning rather than exact words, so
    paraphrased questions ("how much vacation do staff get?") still find
    the PTO policy. The model (BAAI/bge-small-en-v1.5, 384-dim) runs
    locally via ONNX — no API key, no GPU; it downloads once (~130 MB)
    on first use and is cached afterwards.

    Scores are cosine similarities in [-1, 1]; on this corpus in-scope
    questions score >= ~0.65 and out-of-scope <= ~0.62 (measured, see
    evaluation_results.md), so the assistant uses a 0.64 threshold.
    """

    MODEL_NAME = "BAAI/bge-small-en-v1.5"

    def __init__(self, model_name: str = MODEL_NAME) -> None:
        try:
            import faiss  # noqa: F401
            from fastembed import TextEmbedding
        except ImportError as exc:
            raise ImportError(
                "Embedding retrieval needs faiss-cpu and fastembed. "
                "Install them with: pip install -r requirements.txt"
            ) from exc
        self._model = TextEmbedding(model_name=model_name)
        self._chunks: list[Chunk] = []
        self._index = None

    def fit(self, chunks: list[Chunk]) -> "EmbeddingRetriever":
        import faiss

        self._chunks = chunks
        vectors = np.array(
            list(self._model.embed([c.index_text for c in chunks])),
            dtype="float32",
        )
        faiss.normalize_L2(vectors)
        self._index = faiss.IndexFlatIP(vectors.shape[1])
        self._index.add(vectors)
        return self

    @property
    def vocabulary_size(self) -> int:
        return 0  # not applicable to dense embeddings

    def search(self, query: str, top_k: int = 5) -> list[RetrievedChunk]:
        import faiss

        if self._index is None:
            raise RuntimeError("Retriever not fitted; call fit() first.")
        query_vec = np.array(
            list(self._model.query_embed([query])), dtype="float32"
        )
        faiss.normalize_L2(query_vec)
        scores, indices = self._index.search(query_vec, top_k)
        return [
            RetrievedChunk(chunk=self._chunks[i], score=float(s))
            for s, i in zip(scores[0], indices[0])
            if i >= 0
        ]


class HybridRetriever:
    """TF-IDF + embedding retrieval fused with reciprocal-rank fusion.

    Each retriever ranks its top candidates; a chunk's fused score is
    sum(1 / (60 + rank)) across both lists, normalized so a chunk ranked
    first by both scores 1.0. Keyword precision (exact policy terms,
    numbers) and semantic recall (paraphrases) cover each other's blind
    spots. Component top scores from the last search are exposed so the
    assistant can apply each retriever's own confidence rule.
    """

    RRF_K = 60

    def __init__(self) -> None:
        self.tfidf = TfidfRetriever()
        self.embedding = EmbeddingRetriever()
        self.last_tfidf_top: RetrievedChunk | None = None
        self.last_embedding_top: RetrievedChunk | None = None

    def fit(self, chunks: list[Chunk]) -> "HybridRetriever":
        self.tfidf.fit(chunks)
        self.embedding.fit(chunks)
        return self

    @property
    def vocabulary_size(self) -> int:
        return self.tfidf.vocabulary_size

    def search(self, query: str, top_k: int = 5) -> list[RetrievedChunk]:
        pool = max(top_k * 4, 20)
        tfidf_hits = self.tfidf.search(query, top_k=pool)
        embedding_hits = self.embedding.search(query, top_k=pool)
        self.last_tfidf_top = tfidf_hits[0] if tfidf_hits else None
        self.last_embedding_top = embedding_hits[0] if embedding_hits else None

        fused: dict[int, float] = {}
        chunks_by_id: dict[int, Chunk] = {}
        for hits in (tfidf_hits, embedding_hits):
            for rank, hit in enumerate(hits, start=1):
                key = id(hit.chunk)
                chunks_by_id[key] = hit.chunk
                fused[key] = fused.get(key, 0.0) + 1.0 / (self.RRF_K + rank)
        max_possible = 2.0 / (self.RRF_K + 1)
        ranked = sorted(fused.items(), key=lambda kv: kv[1], reverse=True)
        return [
            RetrievedChunk(chunk=chunks_by_id[key], score=score / max_possible)
            for key, score in ranked[:top_k]
        ]


def make_retriever(retriever_type: str):
    """Factory: 'tfidf' | 'embedding' | 'hybrid'."""
    if retriever_type == "tfidf":
        return TfidfRetriever()
    if retriever_type == "embedding":
        return EmbeddingRetriever()
    if retriever_type == "hybrid":
        return HybridRetriever()
    raise ValueError(
        f"Unknown retriever type {retriever_type!r}; "
        "expected 'tfidf', 'embedding', or 'hybrid'."
    )
