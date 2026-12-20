"""Command-line interface for the Operations Knowledge Assistant.

Usage:
    python -m src.cli "What is the approval threshold for a $30,000 purchase?"
    python -m src.cli --retriever tfidf "How is OTIF defined?"
    python -m src.cli            # interactive mode (embedding retriever)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .assistant import KnowledgeAssistant

DOCS_DIR = Path(__file__).resolve().parent.parent / "data" / "documents"


def _print_answer(assistant: KnowledgeAssistant, question: str) -> None:
    answer = assistant.ask(question)
    print(f"\nQ: {question}")
    print(f"A ({answer.mode} mode, top retrieval score {answer.top_score:.3f}):")
    print(answer.text)
    if answer.citations:
        print("\nSources:")
        for citation in answer.citations:
            print(f"  - {citation}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--retriever", choices=["tfidf", "embedding", "hybrid"],
        default=None, help="retrieval method (default: embedding / $RETRIEVER)")
    parser.add_argument("question", nargs="*", help="question to ask")
    args = parser.parse_args()

    assistant = KnowledgeAssistant(DOCS_DIR, retriever_type=args.retriever)
    print(
        f"Loaded {len(assistant.documents)} documents, "
        f"{len(assistant.chunks)} chunks "
        f"({assistant.retriever_type} retrieval)."
    )
    if args.question:
        _print_answer(assistant, " ".join(args.question))
        return
    print("Ask a question about the operations documents (Ctrl+C or 'exit' to quit).")
    while True:
        try:
            question = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if question.lower() in {"exit", "quit"}:
            break
        if question:
            _print_answer(assistant, question)


if __name__ == "__main__":
    main()
