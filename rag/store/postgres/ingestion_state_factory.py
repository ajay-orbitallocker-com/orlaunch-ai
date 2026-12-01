"""Builds ingestion state on one Postgres connection, returned as its interfaces."""

from __future__ import annotations

import psycopg

from rag.ingestion.state import DocumentStateInterface, SourceStateInterface
from rag.store.postgres.document_state import DocumentState
from rag.store.postgres.source_state import SourceState


def build_postgres_ingestion_state(connection: psycopg.Connection) -> tuple[SourceStateInterface, DocumentStateInterface]:
    """Source state and document state sharing one connection; the caller closes it."""
    return SourceState(connection), DocumentState(connection)