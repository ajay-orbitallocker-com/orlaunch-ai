"""The contract every chunker follows."""

from __future__ import annotations

from typing import Protocol

from rag.corpus.chunks import Chunk
from rag.corpus.documents import SourceDocument


class Chunker(Protocol):
    """Cuts one kind of document into chunks, never across a section boundary."""

    version: str   # change whenever this chunker's output changes; feeds the document's processing_version

    def chunk(self, document: SourceDocument) -> tuple[Chunk, ...]:
        """Every chunk for this document, in reading order, with positions counted per section."""