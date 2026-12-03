"""Starts ingestion jobs: write access to Qdrant, collections set up, sources synced to Postgres."""

from __future__ import annotations

from dataclasses import dataclass

import psycopg
from qdrant_client import QdrantClient

from config.settings import QdrantRole, Settings, load_settings
from infra.clients import build_openai_client, build_postgres_connection, build_qdrant_client
from rag.ingestion.sources.source_catalog import SOURCE_CATALOG
from rag.ingestion.state import DocumentStateInterface, SourceStateInterface

from rag.store.postgres.state_factory import build_ingestion_state
from rag.store.qdrant.collection_factory import CorpusCollections, build_corpus_collections
from rag.store.qdrant.setup_collections import setup_collections

from rag.embedding.dense_embedder_interface import DenseEmbedder
from rag.embedding.embedder_factory import build_dense_embedder

@dataclass(frozen=True)
class IngestionDependencies:
    """What an ingestion run is given at startup."""

    settings: Settings
    dense_embedder: DenseEmbedder              # chunks to dense vectors
    qdrant: QdrantClient                       # write key
    collections: CorpusCollections
    postgres: psycopg.Connection               # one connection, shared by both state objects
    source_state: SourceStateInterface         # sources, pauses, cursors
    document_state: DocumentStateInterface     # document records

    def close(self) -> None:
        """Close the Postgres connection; call when the run ends, even after an error."""
        self.postgres.close()


def build_ingestion_dependencies(settings: Settings | None = None, first_version: str = "v1") -> tuple[IngestionDependencies, list[str]]:
    """
    Dependencies for ingestion jobs and admin commands: write access to the corpus and its state.

    Creates and makes live any collection with no live version, checks the rest,
    and copies every declared source into corpus.sources. Returns the dependencies
    and a note for each version created.
    """
    settings = settings or load_settings()
    qdrant = build_qdrant_client(settings.qdrant, QdrantRole.WRITE, settings.env)
    collections = build_corpus_collections(settings.qdrant, settings.openai)
    notes = setup_collections(qdrant, collections.all, first_version=first_version)
    postgres = build_postgres_connection(settings.postgres)
    source_state, document_state = build_ingestion_state(postgres)
    source_state.sync_sources([entry.definition for entry in SOURCE_CATALOG])
    return IngestionDependencies(
        settings=settings,
        dense_embedder=build_dense_embedder(build_openai_client(settings.openai), settings.openai),
        qdrant=qdrant,
        collections=collections,
        postgres=postgres,
        source_state=source_state,
        document_state=document_state,
    ), notes