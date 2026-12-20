"""Smoke tests: citation, fallback, and paraphrase handling.

Run:  python -m unittest discover tests
Embedding/hybrid tests need faiss-cpu + fastembed and download the
embedding model on first run; they are skipped if unavailable.
"""

import unittest
from pathlib import Path

from src.assistant import KnowledgeAssistant

DOCS = Path(__file__).resolve().parent.parent / "data" / "documents"


class TestTfidfAssistant(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.assistant = KnowledgeAssistant(DOCS, retriever_type="tfidf")

    def test_cited_answer(self):
        ans = self.assistant.ask(
            "Who approves a purchase requisition worth $30,000?",
            use_llm=False)
        self.assertEqual(ans.mode, "extractive")
        self.assertTrue(any("Procurement Policy" in c
                            for c in ans.citations))

    def test_out_of_scope_declined(self):
        ans = self.assistant.ask(
            "What is the weather forecast for Dallas this weekend?",
            use_llm=False)
        self.assertEqual(ans.mode, "fallback")


class TestHybridAssistant(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.assistant = KnowledgeAssistant(DOCS, retriever_type="hybrid")
        except ImportError:
            raise unittest.SkipTest("faiss-cpu/fastembed not installed")

    def test_paraphrase_answered(self):
        ans = self.assistant.ask(
            "How much vacation do staff get in their first few years?",
            use_llm=False)
        self.assertEqual(ans.mode, "extractive")
        self.assertTrue(any("HR Onboarding" in c for c in ans.citations))

    def test_out_of_scope_declined(self):
        ans = self.assistant.ask(
            "How do I bake a chocolate cake?", use_llm=False)
        self.assertEqual(ans.mode, "fallback")


if __name__ == "__main__":
    unittest.main()
