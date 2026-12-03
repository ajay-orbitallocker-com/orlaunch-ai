"""What part of a chunk gets embedded: header + text, never the bare text."""
from __future__ import annotations

from collections.abc import Sequence

from rag.corpus.chunks import Chunk
from rag.embedding.dense_embedder_interface import DenseEmbedder


def embed_chunks(chunks: Sequence[Chunk], embedder: DenseEmbedder) -> list[list[float]]:
    
    """One dense vector per chunk, in the same order as the chunks."""
    return embedder.embed_documents([chunk.embedding_text for chunk in chunks])