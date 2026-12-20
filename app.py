"""Streamlit chat UI for the Operations Knowledge Assistant.

Run:  streamlit run app.py
"""

from pathlib import Path

import streamlit as st

from src.assistant import KnowledgeAssistant

DOCS_DIR = Path(__file__).resolve().parent / "data" / "documents"

SAMPLE_QUESTIONS = [
    "Who approves a purchase requisition worth $30,000?",
    "How much vacation do staff get in their first few years?",
    "What are the UAT exit criteria for sign-off?",
    "How is OTIF defined and what is its target?",
    "What happens in week two of the S&OP cycle?",
    "What is the weather forecast for Dallas this weekend?",
]

RETRIEVER_LABELS = {
    "embedding": "🧠 Embedding (semantic)",
    "hybrid": "🔀 Hybrid (keyword + semantic)",
    "tfidf": "🔤 TF-IDF (keyword)",
}

CSS = """
<style>
  .block-container { max-width: 1100px; padding-top: 2rem; }
  .hero {
    background: linear-gradient(120deg, #0f2a4a 0%, #14509e 55%, #1b7f8e 100%);
    border-radius: 18px;
    padding: 2rem 2.2rem 1.6rem 2.2rem;
    color: #ffffff;
    margin-bottom: 1.2rem;
    box-shadow: 0 10px 30px rgba(15, 42, 74, 0.35);
  }
  .hero h1 { color: #ffffff; font-size: 2.3rem; margin: 0 0 0.4rem 0; }
  .hero p { color: #d7e6f5; font-size: 1.02rem; margin: 0; line-height: 1.55; }
  .hero .badges { margin-top: 1rem; }
  .hero .badge {
    display: inline-block;
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.35);
    border-radius: 999px;
    padding: 0.22rem 0.75rem;
    margin-right: 0.45rem;
    font-size: 0.82rem;
    color: #ffffff;
  }
  div[data-testid="stMetric"] {
    background: rgba(20, 80, 158, 0.08);
    border: 1px solid rgba(20, 80, 158, 0.25);
    border-radius: 14px;
    padding: 0.8rem 1rem;
  }
  div[data-testid="stChatMessage"] {
    border-radius: 16px;
    border: 1px solid rgba(128, 128, 128, 0.18);
  }
  .stButton button {
    border-radius: 999px;
    text-align: left;
    white-space: normal;
    height: auto;
    padding-top: 0.45rem;
    padding-bottom: 0.45rem;
  }
</style>
"""


@st.cache_resource
def load_assistant(retriever_type: str) -> KnowledgeAssistant:
    return KnowledgeAssistant(DOCS_DIR, retriever_type=retriever_type)


def render_sidebar(assistant: KnowledgeAssistant) -> None:
    with st.sidebar:
        st.markdown("### 📚 Knowledge base")
        st.caption(
            f"{len(assistant.documents)} documents · "
            f"{len(assistant.chunks)} chunks · sample/synthetic corpus"
        )
        for doc in assistant.documents:
            st.markdown(f"- {doc.title}")
        st.divider()
        st.markdown("### ⚙️ How it works")
        st.caption(
            "1. Documents are split into section-aware chunks\n\n"
            "2. Your question is matched against the chunks "
            "(semantic embeddings + FAISS by default)\n\n"
            "3. The answer quotes source sentences with citations — "
            "or declines if the documents don't cover the topic"
        )
        st.divider()
        if st.button("🗑️ Clear chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()


def main() -> None:
    st.set_page_config(
        page_title="Operations Knowledge Assistant",
        page_icon="📚",
        layout="wide",
    )
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(
        """
        <div class="hero">
          <h1>📚 Operations Knowledge Assistant</h1>
          <p>Ask questions about operations policies and procedures.
          Answers are grounded in source documents with citations —
          and if the documents don't cover a topic, the assistant says
          so instead of guessing.</p>
          <div class="badges">
            <span class="badge">RAG</span>
            <span class="badge">BGE Embeddings</span>
            <span class="badge">FAISS</span>
            <span class="badge">Cited answers</span>
            <span class="badge">Anti-hallucination fallback</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.markdown("### 🔎 Retriever")
        retriever_type = st.selectbox(
            "Retrieval method",
            ["embedding", "hybrid", "tfidf"],
            format_func=lambda key: RETRIEVER_LABELS[key],
            help="Embedding = semantic search (BGE + FAISS). "
                 "Hybrid fuses keyword and semantic rankings. "
                 "TF-IDF = exact keyword matching. "
                 "Embedding/hybrid download a ~130 MB model on first use.",
            label_visibility="collapsed",
        )
    try:
        assistant = load_assistant(retriever_type)
    except ImportError as exc:
        st.warning(f"{exc} Falling back to TF-IDF.")
        assistant = load_assistant("tfidf")
        retriever_type = "tfidf"

    render_sidebar(assistant)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Documents", len(assistant.documents))
    col2.metric("Chunks indexed", len(assistant.chunks))
    col3.metric("Retriever", retriever_type)
    col4.metric("Paraphrase hit@1", "91.7%",
                help="Embedding retriever on the 12-question paraphrase "
                     "evaluation set (TF-IDF: 50%). See "
                     "evaluation_results.md.")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if not st.session_state.messages:
        st.markdown("#### 💬 Try asking")
        cols = st.columns(2)
        for i, sample in enumerate(SAMPLE_QUESTIONS):
            if cols[i % 2].button(sample, key=f"sample-{i}",
                                  use_container_width=True):
                st.session_state.pending_question = sample

    for message in st.session_state.messages:
        avatar = "🧑" if message["role"] == "user" else "🤖"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

    question = st.chat_input("Ask about a policy or procedure…")
    if not question and st.session_state.get("pending_question"):
        question = st.session_state.pop("pending_question")

    if question:
        st.session_state.messages.append(
            {"role": "user", "content": question})
        with st.chat_message("user", avatar="🧑"):
            st.markdown(question)

        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Searching the documents…"):
                answer = assistant.ask(question)
            if answer.mode == "fallback":
                st.warning(answer.text)
                reply = answer.text
            else:
                st.markdown(answer.text)
                reply = answer.text
                if answer.citations:
                    st.markdown(
                        "**Sources:** " + " · ".join(answer.citations))
                    reply += ("\n\n**Sources:** "
                              + "; ".join(answer.citations))
            footer = (f"Mode: {answer.mode} · retriever: {retriever_type} "
                      f"· top retrieval score: {answer.top_score:.3f}")
            st.caption(footer)
            reply += f"\n\n_{footer}_"
            with st.expander("🔍 Retrieved passages"):
                for item in answer.retrieved:
                    st.markdown(
                        f"**{item.chunk.citation}** — "
                        f"score {item.score:.3f}\n\n"
                        f"> {item.chunk.text[:400]}…"
                    )
        st.session_state.messages.append(
            {"role": "assistant", "content": reply})

    st.caption(
        "Sample/synthetic document set for demonstration. "
        "Evaluation: 25 standard + 12 paraphrased + 5 out-of-scope "
        "questions — see evaluation_results.md in the repository."
    )


if __name__ == "__main__":
    main()
