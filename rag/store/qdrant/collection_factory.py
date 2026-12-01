"""Builds the two corpus collection specs from settings."""

from __future__ import annotations

from dataclasses import dataclass

from config.settings import OpenAISettings, QdrantSettings
from rag.store.qdrant.schema import CollectionSpec, build_collection_specs


@dataclass(frozen=True)
class CorpusCollections:
    """The two corpus collections, by fixed name."""

    primary_sources: CollectionSpec   # filings, rules, patents, TechPort
    news_sources: CollectionSpec      # news feeds, lower trust

    @property
    def all(self) -> list[CollectionSpec]:
        """Both collections, primary sources first."""
        return [self.primary_sources, self.news_sources]


def build_corpus_collections(qdrant_settings: QdrantSettings, openai_settings: OpenAISettings) -> CorpusCollections:
    """Collection specs named from settings, sized to the configured embedding model."""
    primary_sources, news_sources = build_collection_specs(
        primary_sources_collection=qdrant_settings.primary_sources_collection,
        news_sources_collection=qdrant_settings.news_sources_collection,
        dense_size=openai_settings.embedding_dimension,
    )
    return CorpusCollections(primary_sources=primary_sources, news_sources=news_sources)