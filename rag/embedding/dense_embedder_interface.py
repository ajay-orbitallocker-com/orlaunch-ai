"""
What every dense embedder must offer.

Ingestion calls embed_documents on chunk embedding_text; retrieval calls
embed_query on the founder's query. Both depend on this Protocol, never on
a provider SDK, so swapping the provider touches one file.
"""
from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol


class DenseEmbedder(Protocol):
    model: str      # changing the model means a new collection version, never a mixed collection
    dimension: int  # must equal the collection's dense vector size

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        """One vector per text, in the same order as the input."""
        ...

    def embed_query(self, text: str) -> list[float]:
        """One vector for a search query. The text is never logged or stored."""
        ...