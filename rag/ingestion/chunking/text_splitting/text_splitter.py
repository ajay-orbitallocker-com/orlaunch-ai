"""Entry point: splits one section's text into evenly sized pieces within the size band."""

from __future__ import annotations

import math

from rag.ingestion.chunking.chunk_sizing import DEFAULT_SIZING, ChunkSizing, estimate_tokens
from rag.ingestion.chunking.text_splitting.boundary_splitting import split_into_segments
from rag.ingestion.chunking.text_splitting.piece_packing import group_segments_into_pieces


def split_text(text: str, sizing: ChunkSizing = DEFAULT_SIZING) -> list[str]:

    """One section's text as evenly sized pieces; short text comes back whole."""
    text = text.strip()
    total_tokens = estimate_tokens(text)
    
    if total_tokens <= sizing.max_tokens:
        return [text]
    new_text_budget = sizing.max_tokens - sizing.overlap_tokens        # what each piece can hold besides its overlap
    number_of_pieces = math.ceil(total_tokens / new_text_budget)
    target_tokens_per_piece = math.ceil(total_tokens / number_of_pieces)      # even sizes, so no tiny last piece
    split_segments = split_into_segments(text, target_tokens_per_piece)
    return group_segments_into_pieces(split_segments, target_tokens_per_piece, sizing)