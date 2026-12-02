"""Document-aware chunking for NASA TechPort projects: drop boilerplate sections, add a TechPort header."""

from __future__ import annotations

from rag.corpus.chunks import Chunk
from rag.corpus.documents import SourceDocument
from rag.ingestion.chunking.chunk_headers import build_header, section_label
from rag.ingestion.chunking.chunk_sizing import DEFAULT_SIZING, ChunkSizing
from rag.ingestion.chunking.section_chunking import chunk_sections

# Generic text repeated across many projects; it matched market questions without being evidence.
BOILERPLATE_SECTIONS = frozenset({"potential_applications"})


def techport_header(document: SourceDocument, section_name: str) -> str:
    """Project title, lead organisation, technology readiness level, section."""
    lead_organisation = document.entities[0] if document.entities else None
    trl = document.extra.get("trl")
    return build_header(document.title, lead_organisation, f"TRL {trl}" if trl is not None else None, section_label(section_name))


class TechPortChunker:
    """Implements Chunker for techport_project documents."""

    version = "techport-1"   # change whenever the boilerplate list or the header template changes

    def __init__(self, sizing: ChunkSizing = DEFAULT_SIZING) -> None:
        self.sizing = sizing   # the size band it splits to; read by the catalog for the processing version

    def chunk(self, document: SourceDocument) -> tuple[Chunk, ...]:
        """Chunks for every section except boilerplate, in reading order, positions counted per section."""
        kept_sections = [section for section in document.sections if section.name not in BOILERPLATE_SECTIONS]
        return chunk_sections(document, kept_sections, techport_header, self.sizing)