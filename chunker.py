"""
Stage 2 of the pipeline: splitting documents into chunks.

`split_documents` packs complete paragraphs into chunks near the configured
size and carries whole paragraphs across boundaries for context. The original
fixed-size strategy remains available as `fallback_split` for comparison.

On short-post corpora such as `campus_life`, documents below the target size
remain one chunk. Keep the `split_documents` name and return shape: the rest of
the pipeline calls it, and the README names the function that produced chunks.

If you get stuck for 30 minutes, `fallback_split` is the original. Switch back
to it, write down what you saw, and move on. That's a real observation about
your pipeline, not giving up.
"""

import re
from dataclasses import dataclass

import config
from ingest import Document


@dataclass
class Chunk:
    """One piece of one document."""

    text: str
    source: str        # which file it came from
    index: int         # which chunk within that file, starting at 0
    produced_by: str   # the function that made it — cite this in your README

    @property
    def label(self) -> str:
        return f"{self.source}#{self.index}"


def fallback_split(
    documents: list[Document],
    chunk_size: int | None = None,
    overlap: int | None = None,
) -> list[Chunk]:
    """
    The starter's original chunker. Fixed-size character windows with overlap.

    Keep this function. Milestone 3's stop rule points back at it, and having
    something to compare your own strategy against is useful in unit 2.
    """
    chunk_size = chunk_size or config.CHUNK_SIZE
    overlap = overlap or config.CHUNK_OVERLAP

    if overlap >= chunk_size:
        raise ValueError("overlap has to be smaller than chunk_size")

    chunks: list[Chunk] = []
    for doc in documents:
        start = 0
        index = 0
        while start < len(doc.text):
            piece = doc.text[start : start + chunk_size].strip()
            if piece:
                chunks.append(
                    Chunk(
                        text=piece,
                        source=doc.source,
                        index=index,
                        produced_by="chunker.py::fallback_split",
                    )
                )
                index += 1
            start += chunk_size - overlap

    return chunks


def split_documents(documents: list[Document]) -> list[Chunk]:
    """
    Pack complete paragraphs into chunks without cutting words or sentences.

    Markdown headings stay with the paragraph that follows them. When a
    paragraph is longer than the target size, it remains intact rather than
    being cut mid-sentence. Overlap is approximate because it keeps whole
    paragraphs.
    """
    chunk_size = config.CHUNK_SIZE
    overlap = config.CHUNK_OVERLAP
    if overlap >= chunk_size:
        raise ValueError("overlap has to be smaller than chunk_size")

    chunks: list[Chunk] = []
    for doc in documents:
        raw_paragraphs = [
            paragraph.strip()
            for paragraph in re.split(r"\n\s*\n+", doc.text.strip())
            if paragraph.strip()
        ]

        paragraphs: list[str] = []
        pending_headings: list[str] = []
        for paragraph in raw_paragraphs:
            if re.match(r"^#{1,6}\s", paragraph):
                pending_headings.append(paragraph)
                continue
            if pending_headings:
                paragraph = "\n\n".join([*pending_headings, paragraph])
                pending_headings.clear()
            paragraphs.append(paragraph)
        paragraphs.extend(pending_headings)

        current: list[str] = []
        index = 0
        for paragraph in paragraphs:
            candidate = "\n\n".join([*current, paragraph])
            if current and len(candidate) > chunk_size:
                chunks.append(
                    Chunk(
                        text="\n\n".join(current),
                        source=doc.source,
                        index=index,
                        produced_by="chunker.py::split_documents",
                    )
                )
                index += 1

                current = _overlap_tail(current, overlap)
                while current and len("\n\n".join([*current, paragraph])) > chunk_size:
                    current.pop(0)
            current.append(paragraph)

        if current:
            chunks.append(
                Chunk(
                    text="\n\n".join(current),
                    source=doc.source,
                    index=index,
                    produced_by="chunker.py::split_documents",
                )
            )

    return chunks


def _overlap_tail(paragraphs: list[str], target: int) -> list[str]:
    """Keep whole trailing paragraphs as overlap, up to the target size."""
    if target <= 0:
        return []

    tail: list[str] = []
    for paragraph in reversed(paragraphs):
        candidate = [paragraph, *tail]
        if tail and len("\n\n".join(candidate)) > target:
            break
        tail = candidate
        if len("\n\n".join(tail)) >= target:
            break
    return tail


def describe(chunks: list[Chunk]) -> str:
    """A one-line summary, printed after indexing."""
    if not chunks:
        return "0 chunks"
    lengths = [len(c.text) for c in chunks]
    return (
        f"{len(chunks)} chunks, "
        f"{sum(lengths) // len(lengths)} characters on average "
        f"(shortest {min(lengths)}, longest {max(lengths)}), "
        f"produced by {chunks[0].produced_by}"
    )


if __name__ == "__main__":
    from ingest import load_documents

    chunks = split_documents(load_documents())
    print(describe(chunks))
