# Business Requirements Document — Operations Knowledge Assistant

**Role:** Business Analyst
**Version:** 1.0
**Status:** Implemented as portfolio prototype; sample/synthetic document corpus

## 1. Business Problem

Operations teams rely on policy and procedure documents (procurement policy,
demand planning SOP, UAT process guide, KPI definitions, and similar) to make
consistent decisions. In practice:

- Documents live in shared drives and wikis; finding the right section takes
  minutes of searching, and employees often ask colleagues instead — answers
  then depend on who is asked, not on the current policy.
- New joiners ramp slowly because institutional knowledge is locked in long
  documents.
- Inconsistent interpretation of thresholds and definitions (approval limits,
  KPI formulas, sign-off criteria) causes rework, audit findings, and
  escalations.

**Opportunity:** a question-answering assistant grounded in the official
documents, which answers in seconds, cites the exact source section, and
declines to answer when the documents do not cover the topic — so trust is
maintained and document owners remain the authority.

## 2. Stakeholders

| Stakeholder | Interest |
|---|---|
| Operations employees (primary users) | Fast, trustworthy answers to policy questions |
| Document owners (Procurement, Planning, QA, HR, IT) | Single source of truth; no unofficial interpretations |
| Business Analyst / product owner | Requirements, KPI tracking, continuous improvement |
| IT / Data Governance | Data classification, access control, AI-use compliance |
| Management | Reduced escalations, faster onboarding, audit readiness |

## 3. User Stories

1. As an operations employee, I want to ask a policy question in plain
   language so that I get the answer without searching multiple documents.
2. As an employee, I want every answer to cite its source document and
   section so that I can verify it before acting on it.
3. As a new joiner, I want to ask onboarding, IT, and process questions in
   one place so that I can ramp up without interrupting colleagues.
4. As a document owner, I want the assistant to decline questions outside
   the documents so that it never invents policy.
5. As a Business Analyst, I want retrieval quality measured on a fixed
   evaluation set so that changes (new documents, tuning) can be regression
   tested before release.
6. As a manager, I want usage and fallback reporting so that frequently
   unanswered topics can be turned into new or improved documentation.

## 4. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-1 | Load policy/procedure documents (markdown/text) from a managed folder, preserving document title and section headings for citation. | Must |
| FR-2 | Split documents into overlapping chunks within section boundaries so facts are retrievable with their section context. | Must |
| FR-3 | Retrieve the top-k most relevant chunks for a natural-language question using vector similarity. | Must |
| FR-4 | Compose answers from retrieved passages with a citation (document + section) for every statement. | Must |
| FR-5 | Decline to answer when retrieval confidence is low, and tell the user which topics are covered. | Must |
| FR-6 | Provide a chat interface (web UI) and a command-line interface over the same pipeline. | Must |
| FR-7 | Support optional LLM synthesis of retrieved passages via environment-configured API key; default mode must work with no key. | Should |
| FR-8 | Show retrieved passages and scores in a debug view so answers are explainable. | Should |
| FR-9 | Run an evaluation harness reporting retrieval hit rate, fallback accuracy, and latency. | Must |

## 5. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-1 | **Grounding:** answers must not state facts absent from the source documents (extractive default mode). |
| NFR-2 | **Reproducibility:** the prototype runs locally with pinned dependencies, no GPU, no paid API required. |
| NFR-3 | **Performance:** answer latency under 2 seconds per question on a laptop (measured: ~1 ms retrieval+composition in extractive mode on the sample corpus). |
| NFR-4 | **Security/compliance:** confidential documents must stay inside the company environment; any LLM use must follow the data governance policy (approved internal endpoints only, keys via environment variables, never in code). |
| NFR-5 | **Maintainability:** adding a document requires only dropping a file into the documents folder and restarting; no code change. |
| NFR-6 | **Explainability:** every answer exposes its sources and retrieval scores. |

## 6. Acceptance Criteria (UAT-style)

- Given the sample corpus, when a user asks "Who approves a purchase
  requisition worth $30,000?", then the answer cites the Procurement Policy
  approval-thresholds section and includes the $25,001–$100,000 Vice
  President approval band.
- Given an out-of-scope question (e.g., weather), when the user asks it,
  then the assistant declines and lists covered topics instead of answering.
- Given the evaluation set of 25 in-scope questions, when the harness runs,
  then retrieval hit rate @3 is at least 90% and false fallback rate is
  below 5% before release.
- Given no API key is configured, when the app starts, then it runs fully in
  extractive mode with no errors.
- Given a new document is added to the folder, when the app restarts, then
  questions about that document are answerable with citations.

## 7. KPI Definitions

| KPI | Definition | Target |
|---|---|---|
| Retrieval hit rate @k | Share of evaluation questions where the expected source document appears in the top-k retrieved chunks | ≥ 90% @3 |
| Mean reciprocal rank (MRR) | Average of 1/(rank of expected document); rewards ranking the right document first | ≥ 0.80 |
| Fallback accuracy | Share of out-of-scope questions correctly declined | ≥ 90% |
| False fallback rate | Share of in-scope questions incorrectly declined | < 5% |
| Answer accuracy (human-rated) | Share of sampled answers judged correct and fully supported by citations in monthly QA review | ≥ 95% |
| Response time | Median end-to-end answer latency | < 2 s |
| Fallback rate (production) | Share of live questions declined; a rising rate signals documentation gaps | Monitor; investigate > 15% |

Measured prototype results are in `evaluation_results.md` (generated by an
actual run, not estimated).

## 8. Risks and Limitations

- **Keyword retrieval limits:** TF-IDF matches terms, not meaning. Synonym
  questions ("sign-off" vs "approval") may miss. Mitigation path: swap the
  retriever for sentence embeddings behind the same interface.
- **Small evaluation set:** 25 in-scope + 5 out-of-scope questions, authored
  against the sample corpus using document vocabulary; headline metrics are
  therefore optimistic. Thresholds were tuned on this set and must be
  re-validated on a larger held-out set of real user questions.
- **Sample corpus:** documents are synthetic and clearly labeled; production
  use requires document-owner review, version control, and access control
  per data classification.
- **Extractive answers** quote source sentences; they are accurate but less
  fluent than LLM synthesis. LLM mode adds fluency but must be constrained
  to retrieved passages and monitored for unsupported statements.
- **Stale documents:** the assistant is only as current as the corpus;
  document lifecycle ownership (review dates, versioning) is a process
  requirement, not a software feature.
