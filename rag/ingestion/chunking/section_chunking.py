"""The routine every chunker shares: split each chosen section on its own and wrap the pieces as chunks."""

from __future__ import annotations

from collections.abc import Callable, Iterable

from rag.corpus.chunks import Chunk
from rag.corpus.documents import Section, SourceDocument
from rag.ingestion.chunking.chunk_sizing import ChunkSizing
from rag.ingestion.chunking.text_splitting import split_text

HeaderBuilder = Callable[[SourceDocument, str], str]   # (document, section name) -> header


def chunk_sections(
    document: SourceDocument,
    sections: Iterable[Section],
    header_for: HeaderBuilder,
    sizing: ChunkSizing,
) -> tuple[Chunk, ...]:
    
    """Split each given section on its own and wrap the pieces as chunks, numbered from 0 per section."""
    chunks: list[Chunk] = []
    for section in sections:
        header = header_for(document, section.name)
        for position, piece in enumerate(split_text(section.text, sizing)):
            chunks.append(Chunk(document=document, section=section.name, position=position, header=header, text=piece))
    return tuple(chunks)