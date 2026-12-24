# Operations Knowledge Assistant — RAG Business Document Q&A (Embeddings + FAISS + Hybrid Retrieval)

**Live demo:** https://operations-knowledge-assistant.streamlit.app/

![Cited answer](docs/screenshots/01-cited-answer.png)
![Home](docs/screenshots/02-home.png)
![Fallback](docs/screenshots/03-fallback.png)

A retrieval-augmented generation (RAG) assistant that answers employee
questions about business operations policies and procedures — demand
planning SOPs, procurement policy, UAT process guides, KPI handbooks,
onboarding FAQs — grounded in source documents with citations, and
declines to answer when the documents don't cover the topic instead of
hallucinating.

A portfolio prototype demonstrating the full Business Analyst delivery
chain: business problem → requirements → working prototype → measured
evaluation. Project brief: [`docs/project-brief.md`](docs/project-brief.md);
requirements: [`docs/requirements.md`](docs/requirements.md).

> **Note on data:** the corpus is a clearly labeled sample/synthetic set of
> 14 operations documents authored for this project. No real company data
> is used.

## Why this project

Operations teams lose time searching policy documents and get inconsistent
answers from colleagues. This assistant answers in seconds, cites the exact
document and section for every statement, and says "not found" instead of
guessing — the behavior required before any business can trust an AI
assistant with policy questions.

## Architecture

```mermaid
flowchart LR
    A[Documents<br/>data/documents/*.md] --> B[Loader<br/>title + sections]
    B --> C[Chunking<br/>180 words, 40 overlap<br/>within sections]
    C --> D1[TF-IDF index<br/>keyword retrieval]
    C --> D2[BGE embeddings<br/>FAISS vector index]
    Q[User question] --> E{Retriever<br/>embedding default<br/>tfidf / hybrid options}
    D1 --> E
    D2 --> E
    E --> F{Confidence check<br/>per-retriever threshold}
    F -- low --> G[Fallback response<br/>topics covered]
    F -- ok --> H[Answer composition<br/>extractive + citations<br/>optional LLM synthesis]
    H --> I[Streamlit chat UI / CLI]
    G --> I
```

**Design choices (and why):**

- **Three retrievers, benchmarked** — TF-IDF keyword search, semantic
  search (BGE-small embeddings via fastembed/ONNX, indexed in FAISS), and
  a hybrid that fuses both rankings with reciprocal-rank fusion. All sit
  behind the same `fit`/`search` interface, so the assistant and UI don't
  care which is active. The evaluation below decided the default:
  embeddings won, because paraphrased questions ("how much vacation do
  staff get?") break keyword matching but not semantic matching.
- **Section-aware chunking** — chunks never cross section boundaries, so
  every retrieved passage carries one precise citation (document +
  section). 180-word windows with 40-word overlap keep facts intact.
- **Extractive answers by default** — the answer quotes the most relevant
  source sentences with citations, so it cannot state anything the
  documents don't say. Optional LLM synthesis (OpenAI or Gemini, via
  environment variables) adds fluency when an API key is configured,
  constrained to the retrieved passages, with automatic fallback to
  extractive mode if the call fails.
- **Per-retriever fallback rules** — the assistant declines rather than
  guesses. TF-IDF requires a minimum cosine score *and* term coverage
  (cosine alone can't separate "stock price" from "safety stock");
  embeddings use a cosine threshold calibrated on the evaluation sets
  (in-scope ≥ ~0.65, out-of-scope ≤ ~0.62); hybrid answers when either
  component is confident on its own rule.

## Tech stack

- Python, scikit-learn (TF-IDF), fastembed + BAAI/bge-small-en-v1.5
  embeddings (ONNX, local, no API key), FAISS vector index, NumPy
- Streamlit chat UI with retriever selector; CLI over the same pipeline
- Optional LLM synthesis: OpenAI-compatible endpoint (`OPENAI_API_KEY`)
  or Google Gemini (`GEMINI_API_KEY`) — keys only via environment
  variables / `.env`, never hardcoded, never required

## How to run

```bash
cd rag-business-assistant
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows PowerShell
# source .venv/bin/activate       # macOS/Linux
pip install -r requirements.txt

# Web UI (embedding retriever by default; switch in the sidebar)
streamlit run app.py

# Command line
python -m src.cli "Who approves a purchase requisition worth $30,000?"
python -m src.cli --retriever tfidf "How is OTIF defined?"
python -m src.cli                 # interactive mode

# Evaluation harness (regenerates evaluation_results.md)
python -m src.evaluate

# Tests
python -m unittest discover tests
```

First embedding/hybrid run downloads the BGE model (~130 MB) and caches
it. Optional LLM mode: copy `.env.example` to `.env` and set
`OPENAI_API_KEY` or `GEMINI_API_KEY`; without a key the assistant runs in
extractive mode.

## Evaluation results (actual run)

Three question sets: 25 standard in-scope questions (document vocabulary),
12 paraphrased questions (synonyms, deliberately avoiding document
vocabulary), and 5 out-of-scope questions that must be declined. Full
per-question detail in [`evaluation_results.md`](evaluation_results.md),
generated by `python -m src.evaluate`.

| Retriever | Standard hit@1 | Paraphrase hit@1 | Paraphrase answered | Fallback accuracy |
|---|---|---|---|---|
| TF-IDF | 100% (25/25) | 50.0% (6/12) | 16.7% | 100% (5/5) |
| **Embeddings (default)** | **100% (25/25)** | **91.7% (11/12)** | **91.7%** | **100% (5/5)** |
| Hybrid (RRF) | 100% (25/25) | 75.0% (9/12) | 91.7% | 100% (5/5) |

The interesting result: hybrid answered as many paraphrases as embeddings
but ranked the correct document first less often — keyword noise diluted
the semantic ranking on this corpus. So the data picked the default
(embeddings), and hybrid remains available for exact-term-heavy corpora.

**Honest caveat:** the standard questions were authored against the sample
corpus and the fallback thresholds were tuned on these same sets, so the
numbers are optimistic. They demonstrate the pipeline end-to-end and give
a regression baseline; production readiness would require a larger
held-out set of real user questions.

### Examples

**Q: Who approves a purchase requisition worth $30,000?**

> - Approval authority is based on total requisition value: … $25,001 to
>   $100,000: Vice President approval.
>   [Procurement Policy — Purchase Approval Thresholds]

**Q: How much vacation do staff get in their first few years?**
(paraphrase — no "PTO" keyword; TF-IDF declines this, embeddings answer)

> - Full-time employees accrue 15 days of paid time off (PTO) per year in
>   years one to three, 20 days in years four to nine, and 25 days from
>   year ten. [HR Onboarding FAQ — Time Off]

**Q: What is the weather forecast for Dallas this weekend?**

> I couldn't find this in the operations documents. The available
> documents cover demand and supply planning, procurement, inventory, …

## Sample questions to try

- Who approves a purchase requisition worth $30,000?
- What documents are needed to onboard a new supplier?
- How is OTIF defined and what is its target?
- How much buffer inventory do we keep for our most important items?
- How much vacation do staff get in their first few years?
- What happens in week two of the monthly S&OP cycle?
- What discount can a sales representative offer without approval?

## Project structure

```
rag-business-assistant/
├── app.py                        # Streamlit chat UI (retriever selector)
├── requirements.txt
├── .env.example                  # optional LLM keys / retriever choice
├── README.md
├── evaluation_results.md         # generated by src/evaluate.py
├── data/
│   ├── documents/                # 14 sample operations documents
│   ├── eval_questions.json       # 25 in-scope + 5 out-of-scope questions
│   └── eval_paraphrases.json     # 12 paraphrased questions
├── docs/
│   ├── screenshots/                # app screenshots (cited answer, home, fallback)
│   ├── project-brief.md          # problem, users, stories, success measures
│   └── requirements.md           # BA artifacts: FR/NFR, KPIs, acceptance
├── src/
│   ├── loader.py                 # markdown loading, title/section parsing
│   ├── chunking.py               # section-aware overlapping chunks
│   ├── retriever.py              # TF-IDF, embeddings+FAISS, hybrid RRF
│   ├── assistant.py              # fallback logic, extractive/LLM answers
│   ├── cli.py                    # command-line interface
│   └── evaluate.py               # retriever comparison harness
└── tests/
    └── test_assistant.py         # citation, fallback, paraphrase tests
```

## Limitations

- Extractive answers quote source sentences — accurate, but less fluent
  than synthesized answers; multi-hop questions (combining facts from
  several documents) are answered as separate cited statements.
- Small, self-authored evaluation sets (see caveat above); thresholds
  need re-validation on real questions.
- Corpus is synthetic; production use needs document-owner governance,
  versioning, and access control by data classification.
- The FAISS index is rebuilt in memory at startup — fine at this scale;
  a larger corpus would persist the index and embed incrementally.

## Future improvements

1. Persist the FAISS index; incremental re-embedding on document change.
2. Feedback buttons in the UI (helpful / not helpful) feeding a monthly
   answer-accuracy QA review, per the KPI definitions in
   `docs/requirements.md`.
3. Document ingestion from PDF/Word/Confluence with owner and review-date
   metadata; stale-document warnings in answers.
4. Usage analytics: fallback-rate trending to surface documentation gaps.
5. Re-run the retriever benchmark on a larger, held-out question set
   before any production threshold is trusted.
