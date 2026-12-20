"""Chunking: split documents into overlapping, retrievable passages.

Strategy (chosen for business policy documents):
- Chunk within sections, never across section boundaries, so every chunk
  has a single, citable section heading.
- Word-based sliding window (~180 words) with ~40 words of overlap, so a
  fact that straddles a chunk boundary still appears whole in one chunk.
- Each chunk is prefixed with its document title and section heading when
  indexed, which improves retrieval for questions that name the topic
  (e.g. "UAT sign-off criteria") rather than repeating body keywords.
"""

from __future__ import annotations

from dataclasses import dataclass

from .loader import Document

CHUNK_WORDS = 180
OVERLAP_WORDS = 40


@dataclass
class Chunk:
    chunk_id: str        # e.g. "uat-process-guide#3"
    doc_id: str
    doc_title: str
    section: str
    text: str

    @property
    def index_text(self) -> str:
        """Text actually embedded/indexed: title + section + body."""
        return f"{self.doc_title}. {self.section}. {self.text}"

    @property
    def citation(self) -> str:
        return f"{self.doc_title} — {self.section}"


def _split_words(text: str, size: int, overlap: int) -> list[str]:
    words = text.split()
    if len(words) <= size:
        return [text.strip()] if text.strip() else []
    step = size - overlap
    chunks = []
    for start in range(0, len(words), step):
        piece = " ".join(words[start : start + size])
        if piece.strip():
            chunks.append(piece)
        if start + size >= len(words):
            break
    return chunks


def chunk_documents(
    documents: list[Document],
    chunk_words: int = CHUNK_WORDS,
    overlap_words: int = OVERLAP_WORDS,
) -> list[Chunk]:
    chunks: list[Chunk] = []
    for doc in documents:
        counter = 0
        for section in doc.sections:
            for piece in _split_words(section.text, chunk_words, overlap_words):
                chunks.append(
                    Chunk(
                        chunk_id=f"{doc.doc_id}#{counter}",
                        doc_id=doc.doc_id,
                        doc_title=doc.title,
                        section=section.heading,
                        text=piece,
                    )
                )
                counter += 1
    return chunks
