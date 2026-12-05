"""Starts the backend app and CDD workers: read-only Qdrant, both collections checked."""

from __future__ import annotations

from dataclasses import dataclass

from openai import OpenAI
from qdrant_client import QdrantClient

from config.settings import QdrantRole, Settings, load_settings
from infra.clients import build_openai_client, build_qdrant_client
from rag.store.qdrant.collection_factory import CorpusCollections, build_corpus_collections
from rag.store.qdrant.setup_collections import check_collection


@dataclass(frozen=True)
class AppDependencies:
    """What the backend app and CDD workers are given at startup."""

    settings: Settings
    openai: OpenAI
    qdrant: QdrantClient              # read-only key
    collections: CorpusCollections


def build_app_dependencies(settings: Settings | None = None, check_schema: bool = True) -> AppDependencies:
    """
    Dependencies for the backend API and CDD workers: read-only access to the corpus.

    Raises SchemaMismatchError at startup if either collection doesn't match
    the schema. check_schema=False is only for tests with fake clients.
    """
    settings = settings or load_settings()
    qdrant = build_qdrant_client(settings.qdrant, QdrantRole.READ, settings.env)
    collections = build_corpus_collections(settings.qdrant, settings.openai)
    if check_schema:
        for spec in collections.all:
            check_collection(qdrant, spec)
    return AppDependencies(
        settings=settings,
        openai=build_openai_client(settings.openai),
        qdrant=qdrant,
        collections=collections,
    )