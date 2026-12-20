"""Document loading for the Operations Knowledge Assistant.

Loads markdown/text documents from a directory and returns structured
Document objects with title and section information preserved, so that
retrieved passages can be cited precisely (document + section heading).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Section:
    heading: str
    text: str


@dataclass
class Document:
    doc_id: str          # filename stem, e.g. "demand-planning-sop"
    title: str           # first H1 heading, or filename if none
    path: str
    sections: list[Section] = field(default_factory=list)

    @property
    def full_text(self) -> str:
        return "\n\n".join(f"{s.heading}\n{s.text}" for s in self.sections)


def _parse_markdown(text: str) -> tuple[str, list[Section]]:
    """Split markdown into (title, sections) using H1/H2 headings."""
    title = ""
    sections: list[Section] = []
    current_heading = "Introduction"
    buffer: list[str] = []

    def flush() -> None:
        body = "\n".join(buffer).strip()
        if body:
            sections.append(Section(heading=current_heading, text=body))

    for line in text.splitlines():
        h1 = re.match(r"^#\s+(.*)", line)
        h2 = re.match(r"^##\s+(.*)", line)
        if h1 and not title:
            title = h1.group(1).strip()
            continue
        if h2:
            flush()
            buffer = []
            current_heading = h2.group(1).strip()
            continue
        buffer.append(line)
    flush()
    return title, sections


def load_documents(directory: str | Path) -> list[Document]:
    """Load all .md/.txt files in *directory* as Document objects."""
    directory = Path(directory)
    documents: list[Document] = []
    for path in sorted(directory.glob("*")):
        if path.suffix.lower() not in {".md", ".txt"}:
            continue
        raw = path.read_text(encoding="utf-8")
        title, sections = _parse_markdown(raw)
        documents.append(
            Document(
                doc_id=path.stem,
                title=title or path.stem.replace("-", " ").title(),
                path=str(path),
                sections=sections,
            )
        )
    if not documents:
        raise FileNotFoundError(f"No .md/.txt documents found in {directory}")
    return documents
