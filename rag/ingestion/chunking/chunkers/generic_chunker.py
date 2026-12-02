"""The fallback chunker for any document type: every section, split to the size band, with the generic header.
Can handle chunking for doc types like News items and arXiv abstracts are short, single-section documents
Can compare evals for chunking between geenric chunker and a specific chunker type(technical) """

from __future__ import annotations

from rag.corpus.chunks import Chunk
from rag.corpus.documents import SourceDocument
from rag.ingestion.chunking.chunk_headers import generic_header
from rag.ingestion.chunking.chunk_sizing import DEFAULT_SIZING, ChunkSizing
from rag.ingestion.chunking.section_chunking import chunk_sections


class GenericChunker:
    """Implements Chunker: keeps every section and uses the generic header."""

    version = "generic-1"   # change whenever this chunker's own logic changes

    def __init__(self, sizing: ChunkSizing = DEFAULT_SIZING) -> None:
        self.sizing = sizing   # the size band it splits to; read by the catalog for the processing version

    def chunk(self, document: SourceDocument) -> tuple[Chunk, ...]:
        """Every chunk for this document, in reading order, with positions counted per section."""
        return chunk_sections(document, document.sections, generic_header, self.sizing)