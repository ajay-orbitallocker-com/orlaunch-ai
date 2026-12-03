"""Turns chunks and their vectors into Qdrant points."""

from __future__ import annotations

import uuid
from collections.abc import Sequence

from qdrant_client import models

from rag.corpus.chunks import Chunk
from rag.store.qdrant.bm25_inference import bm25_document
from rag.store.qdrant.schema import DENSE_VECTOR, SPARSE_VECTOR

# Fixed namespace for point IDs; changing it gives every chunk a new ID, so never change it.
CHUNK_ID_NAMESPACE = uuid.uuid5(uuid.NAMESPACE_URL, "orlaunch:corpus:chunk")


def point_id(chunk_id: str) -> str:
    """Stable Qdrant point ID for a chunk: the same chunk_id always gives the same UUID."""
    return str(uuid.uuid5(CHUNK_ID_NAMESPACE, chunk_id))


def point_metadata(chunk: Chunk , processing_version: str) -> dict:
    """Fields stored on a chunk's point; indexed ones must match schema.METADATA_INDEXES."""
    document = chunk.document
    return {
        "document_id": document.document_id,
        "chunk_id": chunk.chunk_id,
        "chunk_hash": chunk.chunk_hash,
        "processing_version": processing_version,   # which chunker/sizing made this point
        "category": document.category.value,
        "document_type": document.document_type.value,
        "section": chunk.section,
        "source_name": document.source_name,
        "entities": list(document.entities),
        "parent_id": chunk.parent_id,
        "published_at": document.published_at.isoformat() if document.published_at else None,
        "title": document.title,
        "url": document.url,
        "text": chunk.text,
        "extra": dict(document.extra),   # type-specific fields, nested so they never clash with the ones above
    }


def build_point(chunk: Chunk, dense: list[float], processing_version: str) -> models.PointStruct:
    """One Qdrant point: stable ID, the dense vector, text for Qdrant's BM25, and the chunk's metadata."""
    return models.PointStruct(
        id=point_id(chunk.chunk_id),
        vector={
            DENSE_VECTOR: dense,
            SPARSE_VECTOR: bm25_document(chunk.embedding_text),   # Qdrant turns this into the BM25 sparse vector
        },
        payload=point_metadata(chunk, processing_version),
    )

def build_points(
    chunks: Sequence[Chunk],
    dense_vectors: Sequence[list[float]],
    processing_version: str,
) -> list[models.PointStruct]:
    """Pairs each chunk with its vector; raises if the counts differ, so no vector lands on the wrong chunk."""
    return [build_point(chunk, dense, processing_version) for chunk, dense in zip(chunks, dense_vectors, strict=True)]