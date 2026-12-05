"""Builds the short context line embedded with each chunk; shared helpers plus the generic template."""

from __future__ import annotations

from rag.corpus.documents import SourceDocument

HEADER_SEPARATOR = " · "
MAX_HEADER_CHARACTERS = 200   # about 50 tokens; context for the chunk, never longer than the point it makes


def section_label(section_name: str) -> str:
    """Readable form of a section name: "item_1a" becomes "item 1a"."""
    return section_name.replace("_", " ")


def build_header(*parts: str | None) -> str:
    """Join the non-empty parts in the order given, cut at a whole word if too long."""
    header = HEADER_SEPARATOR.join(part.strip() for part in parts if part and part.strip())
    if len(header) <= MAX_HEADER_CHARACTERS:
        return header
    cut = header[:MAX_HEADER_CHARACTERS]
    return cut[: cut.rfind(" ")] if " " in cut else cut


def generic_header(document: SourceDocument, section_name: str) -> str:
    """Default header for any document type: title, main entity, section."""
    main_entity = document.entities[0] if document.entities else None
    return build_header(document.title, main_entity, section_label(section_name))