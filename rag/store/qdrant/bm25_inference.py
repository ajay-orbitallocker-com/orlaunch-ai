"""Server-side BM25: the model Qdrant uses to turn text into sparse vectors, and its options, pinned in one place."""

from __future__ import annotations

from qdrant_client import models

BM25_MODEL = "qdrant/bm25"

# Pinned so a Qdrant upgrade can't silently change how chunks or queries are tokenised and weighted.
# Changing any value changes every stored sparse vector: re-embed the sparse half or build a new collection version.
BM25_OPTIONS: dict[str, str | float] = {
    "language": "english",   # English stopwords and stemming
    "tokenizer": "word",     # split on word boundaries
    "avg_len": 256.0,        # average words per chunk; Qdrant's and FastEmbed's default, close to our size band
    "k": 1.2,                # term frequency saturation: repeats add less each time
    "b": 0.75,               # length normalisation: long chunks don't win just by being long
}


def bm25_document(text: str) -> models.Document:
    """Text for Qdrant to turn into a BM25 sparse vector; used for chunks and queries alike."""
    return models.Document(text=text, model=BM25_MODEL, options=dict(BM25_OPTIONS))