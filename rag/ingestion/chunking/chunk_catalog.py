"""Which chunker cuts each document type; every type is listed on purpose, simple ones use the generic chunker."""

from __future__ import annotations

from rag.corpus.document_types import DocumentType
from rag.ingestion.chunking.chunker_interface import Chunker
from rag.ingestion.chunking.chunkers.generic_chunker import GenericChunker
from rag.ingestion.chunking.chunkers.technical.techport_chunker import TechPortChunker

_GENERIC_CHUNKER = GenericChunker()   # chunkers hold no state, so one instance serves every type that uses it

CHUNKER_CATALOG: dict[DocumentType, Chunker] = {
    # Technical
    DocumentType.TECHPORT_PROJECT: TechPortChunker(),
    DocumentType.NTRS_REPORT: _GENERIC_CHUNKER,               # abstract only for now
    DocumentType.ARXIV_ABSTRACT: _GENERIC_CHUNKER,            # one short section; generic is the right fit
    # Patents: claim families need their own chunker before these sources are added
    DocumentType.PATENT_GRANT: _GENERIC_CHUNKER,
    DocumentType.PATENT_APPLICATION: _GENERIC_CHUNKER,
    # Financial: Item-based chunker planned with the filings source
    DocumentType.SEC_10K: _GENERIC_CHUNKER,
    DocumentType.SEC_10Q: _GENERIC_CHUNKER,
    DocumentType.SEC_8K: _GENERIC_CHUNKER,
    # Regulatory: section-aware chunkers planned with the regulatory sources
    DocumentType.CFR_SECTION: _GENERIC_CHUNKER,
    DocumentType.FEDERAL_REGISTER_NOTICE: _GENERIC_CHUNKER,
    DocumentType.FCC_PUBLIC_NOTICE: _GENERIC_CHUNKER,
    # Market
    DocumentType.NEWS_ITEM: _GENERIC_CHUNKER,                 # headline and summary; never split in practice
}


def chunker_for(document_type: DocumentType) -> Chunker:
    """The chunker for a document type."""
    return CHUNKER_CATALOG[document_type]