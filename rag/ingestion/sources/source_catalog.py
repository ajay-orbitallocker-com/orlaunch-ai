"""Every source the app uses, each paired with how to build its fetcher; checked at startup."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from config.settings import Settings
from rag.corpus.categories import CATEGORY_TRUST
from rag.corpus.document_types import category_of
from rag.ingestion.fetching.source_fetcher_interface import SourceFetcher
from rag.ingestion.sources.definitions import SourceDefinition, SourceType


class CatalogError(RuntimeError):
    """The catalog declares a source wrongly; fix the declaration, never work around it."""


@dataclass(frozen=True)
class CatalogEntry:
    """One source: its declaration, and how to build its fetcher from settings."""

    definition: SourceDefinition
    build_fetcher: Callable[[Settings], SourceFetcher]   # usually the adapter class itself


# Every source, in one place
SOURCE_CATALOG: tuple[CatalogEntry, ...] = ()



def get_catalog_entry(source_name: str, entries: tuple[CatalogEntry, ...] = SOURCE_CATALOG) -> CatalogEntry:
    """The entry for one source; the error lists the known names if it isn't found."""
    for entry in entries:
        if entry.definition.source_name == source_name:
            return entry
    known = ", ".join(sorted(entry.definition.source_name for entry in entries)) or "none"
    raise CatalogError(f"unknown source '{source_name}'; known sources: {known}")