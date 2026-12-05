"""How big chunks should be, and how their size is measured."""

from __future__ import annotations

import math
from dataclasses import dataclass

CHARACTERS_PER_TOKEN = 4   # common rule of thumb for English text with OpenAI tokenizers


def estimate_tokens(text: str) -> int:
    """Approximate token count; close enough to size chunks, not for billing or hard limits."""
    return math.ceil(len(text) / CHARACTERS_PER_TOKEN)


@dataclass(frozen=True)
class ChunkSizing:
    """The size band chunks should fall in, in estimated tokens."""

    min_tokens: int = 200      # pieces smaller than this are merged with a neighbour from the same section
    max_tokens: int = 500      # pieces larger than this are split
    overlap_tokens: int = 50   # repeated from the end of one piece at the start of the next, only when splitting


DEFAULT_SIZING = ChunkSizing()