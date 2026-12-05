"""Recursive splitting: break text at the coarsest natural boundary, going finer only where a segment is too big."""

from __future__ import annotations

import re

from rag.ingestion.chunking.chunk_sizing import estimate_tokens

# Boundaries to try, coarsest first: paragraphs, lines, sentences, words.
# Each is a zero-width split, so the separator stays on the segment before it and nothing is lost.
BOUNDARIES = (
    re.compile(r"(?<=\n\n)"),
    re.compile(r"(?<=\n)"),
    re.compile(r"(?<=[.!?;:] )"),
    re.compile(r"(?<= )"),
)


def split_into_segments(text: str, max_tokens: int, boundaries: tuple[re.Pattern[str], ...] = BOUNDARIES) -> list[str]:
    
    """Segments in reading order, each within max_tokens where any boundary allows it; joined, they equal text."""
    if estimate_tokens(text) <= max_tokens or not boundaries:
        return [text]
    
    current_boundary, finer_boundaries = boundaries[0], boundaries[1:]
    parts = [part for part in current_boundary.split(text) if part]
    if len(parts) == 1:
        return split_into_segments(text, max_tokens, finer_boundaries)
    
    split_segments: list[str] = []
    
    for part in parts:
        split_segments.extend(split_into_segments(part, max_tokens, finer_boundaries))
    return split_segments