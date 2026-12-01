"""The overlap carried from the end of one piece into the start of the next."""

from __future__ import annotations

from rag.ingestion.chunking.chunk_sizing import CHARACTERS_PER_TOKEN


def overlap_tail(text: str, overlap_tokens: int) -> str:

    """The last overlap_tokens of text, starting at a word so no word is cut in half."""
    window = text[-overlap_tokens * CHARACTERS_PER_TOKEN:]
    first_space = window.find(" ")
    
    return window[first_space + 1:] if first_space != -1 else window