"""The contract every source adapter follows: fetch what changed since a cursor, page by page."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Protocol

from rag.corpus.documents import SourceDocument
from rag.ingestion.state.document_records import ErrorCode


@dataclass(frozen=True)
class FetchFailure:
    """One record the adapter could not turn into a SourceDocument; the run carries on."""

    document_id: str          # the ID it would have had, so the failure can be counted
    error_code: ErrorCode     # which kind of failure; never the error text


@dataclass(frozen=True)
class FetchedPage:
    """One page of results from a source, in the order the source returned them."""

    documents: tuple[SourceDocument, ...]
    cursor_after: str                                        # where to resume after this page
    failures: tuple[FetchFailure, ...] = field(default=())


class SourceFetcher(Protocol):
    """One source's adapter: hides its auth, paging, rate limits and format."""

    def fetch(self, since_cursor: str | None) -> Iterator[FetchedPage]:
        """Pages of documents changed since the cursor, oldest first; None fetches everything."""