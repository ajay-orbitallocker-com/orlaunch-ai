"""Builds the dense embedder from settings; the only place that picks the provider."""
from __future__ import annotations

from openai import OpenAI

from config.settings import OpenAISettings
from rag.embedding.dense_embedder_interface import DenseEmbedder
from rag.embedding.openai_dense_embedder import OpenAIDenseEmbedder


def build_dense_embedder(client: OpenAI, settings: OpenAISettings) -> DenseEmbedder:
    """Same model and dimension the collections are sized from, so vectors always fit."""
    return OpenAIDenseEmbedder(client, model=settings.embedding_model, dimension=settings.embedding_dimension)