"""The processing version stored on each document: everything that decides how its chunks are made."""

from __future__ import annotations

from rag.ingestion.chunking.chunker_interface import Chunker

# Version of the chunking code under every chunker: text splitting, section chunking, header helpers.
CHUNKING_VERSION = "chunking-1"


def build_processing_version(chunker: Chunker) -> str:
    """Chunker version, chunking code version and sizing, e.g. "techport-1|chunking-1|sizing-200-500-50"."""
    sizing = chunker.sizing
    sizing_part = f"sizing-{sizing.min_tokens}-{sizing.max_tokens}-{sizing.overlap_tokens}"
    return f"{chunker.version}|{CHUNKING_VERSION}|{sizing_part}"