"""Greedy grouping: join segments back into pieces up to a size, with overlap and a small-tail merge."""

from __future__ import annotations

from rag.ingestion.chunking.chunk_sizing import ChunkSizing, estimate_tokens
from rag.ingestion.chunking.text_splitting.chunk_overlap import overlap_tail


def group_segments_into_pieces(split_segments: list[str], target_tokens_per_piece: int, sizing: ChunkSizing) -> list[str]:
    """Join segments in order up to target_tokens_per_piece, repeating a little of each piece at the start of the next."""
    pieces: list[str] = []
    overlap = ""            # end of the previous piece, repeated at the start of this one; not counted towards the size
    new_text = ""           # text in this piece that no earlier piece contains

    for segment in split_segments:
        if new_text and estimate_tokens(new_text + segment) > target_tokens_per_piece:
            pieces.append(overlap + new_text)
            overlap = overlap_tail(new_text, sizing.overlap_tokens)
            new_text = segment
        else:
            new_text += segment
    if pieces and estimate_tokens(new_text) < sizing.min_tokens and estimate_tokens(pieces[-1] + new_text) <= sizing.max_tokens:
        pieces[-1] += new_text                   # a small leftover joins the piece before it
    elif new_text.strip():
        pieces.append(overlap + new_text)
    return [piece.strip() for piece in pieces]