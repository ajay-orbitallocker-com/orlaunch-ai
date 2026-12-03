"""Writes points to a collection in batches and waits until Qdrant has stored them."""
from __future__ import annotations

from collections.abc import Sequence

from qdrant_client import QdrantClient, models

# Points per upsert request. A point is ~6 KB of dense vector plus payload, so 128
# stays far under Qdrant's 32 MB request limit and a failed request is cheap to retry.
POINTS_PER_REQUEST = 128


class WriteError(RuntimeError):
    """Qdrant did not confirm that a batch of points was stored."""


def write_points(client: QdrantClient, collection_name: str, points: Sequence[models.PointStruct]) -> None:
    """
    Upsert points in order, one batch at a time.

    wait=True means each call returns only once Qdrant has applied the write,
    so the caller can safely record the document as stored afterwards.
    Upsert is idempotent: point IDs come from chunk_id, so rewriting a chunk overwrites it.
    """
    for start in range(0, len(points), POINTS_PER_REQUEST):
        batch = points[start:start + POINTS_PER_REQUEST]
        result = client.upsert(collection_name=collection_name, points=list(batch), wait=True)
        if result.status != models.UpdateStatus.COMPLETED:
            raise WriteError(f"upsert to '{collection_name}' ended with status {result.status}")