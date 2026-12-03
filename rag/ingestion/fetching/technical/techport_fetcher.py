"""
NASA TechPort projects, fetched incrementally.

Watermark: the cursor is a date. Each run lists projects updated since
(cursor - 1 day), fetches each one, and moves the cursor to the date the run
started, but only on the last page, so a crash replays the whole window.
"""
from __future__ import annotations

from collections.abc import Callable, Iterator
from datetime import date, datetime, timedelta, timezone

from infra.http.http_client_interface import HttpClient, HttpError
from rag.corpus.document_types import DocumentType
from rag.corpus.documents import Section, SourceDocument
from rag.ingestion.fetching.html_text import html_to_text
from rag.ingestion.fetching.source_fetcher_interface import FetchedPage, FetchFailure
from rag.ingestion.state.document_records import ErrorCode

SOURCE_NAME = "nasa_techport"          # must match the catalog entry and corpus.sources
BASE_URL = "https://techport.nasa.gov" # public API, no key needed
BACKFILL_START = date(2000, 1, 1)      # first run: everything updated since then
OVERLAP = timedelta(days=1)            # updatedSince is day-precise; re-ask one day to miss nothing
PROJECTS_PER_PAGE = 25                 # projects per FetchedPage; the run saves state after each page

# TechPort fields that become sections, in reading order; HTML in the API.
SECTION_FIELDS = ("description", "benefits")


class TechPortFetcher:
    """Implements SourceFetcher for NASA TechPort."""

    def __init__(
        self,
        http: HttpClient,
        base_url: str = BASE_URL,
        today: Callable[[], date] = lambda: datetime.now(timezone.utc).date(),   # injectable for tests
    ) -> None:
        self._http = http            # the interface, so retries and rate limits can be added without changes here
        self._base_url = base_url
        self._today = today

    def fetch(self, since_cursor: str | None) -> Iterator[FetchedPage]:
        # Take the run's start date before listing, so anything updated during the run is caught next time.
        run_started = self._today().isoformat()
        # No cursor means this source has never succeeded: backfill from the start date.
        since = date.fromisoformat(since_cursor) if since_cursor else BACKFILL_START
        # One call for every changed ID; if it fails, the whole run fails and the cursor stays put.
        changed = self._list_changed(updated_since=since - OVERLAP)

        # Nothing changed: still yield one empty page so the cursor moves to today.
        if not changed:
            yield FetchedPage(documents=(), cursor_after=run_started)
            return

        # Hand the run one page at a time, so memory stays flat and progress is saved per page.
        for start in range(0, len(changed), PROJECTS_PER_PAGE):
            page = changed[start:start + PROJECTS_PER_PAGE]
            is_last_page = start + PROJECTS_PER_PAGE >= len(changed)
            documents, failures = self._fetch_projects(page)
            yield FetchedPage(
                documents=tuple(documents),
                # Only the last page moves the cursor forward; earlier pages keep the old one.
                cursor_after=run_started if is_last_page else since.isoformat(),
                failures=tuple(failures),
            )

    def _list_changed(self, updated_since: date) -> list[tuple[int, str]]:
        """(project ID, lastUpdated) for every project changed since the date, oldest first."""
        body = self._http.get_json(f"{self._base_url}/api/projects", params={"updatedSince": updated_since.isoformat()})
        # Keep only what we need from each list item: its ID and when it last changed.
        items = [(item["projectId"], item["lastUpdated"]) for item in body["projects"]]
        # Oldest first, as the SourceFetcher contract promises.
        return sorted(items, key=lambda item: item[1])

    def _fetch_projects(self, page: list[tuple[int, str]]) -> tuple[list[SourceDocument], list[FetchFailure]]:
        """Fetch and map each project; a failed project becomes a FetchFailure and the rest carry on."""
        documents: list[SourceDocument] = []
        failures: list[FetchFailure] = []
        for project_id, last_updated in page:
            document_id = f"techport:{project_id}"   # the ID it will have, so a failure can still be recorded
            try:
                body = self._http.get_json(f"{self._base_url}/api/projects/{project_id}")
            except HttpError as error:
                # Timeouts and other failures get different codes, so retries can treat them differently.
                code = ErrorCode.FETCH_TIMEOUT if error.timed_out else ErrorCode.FETCH_FAILED
                failures.append(FetchFailure(document_id, code))
                continue
            try:
                # The project sits under "project"; the outer object only repeats its ID.
                documents.append(to_source_document(body["project"], last_updated))
            except (KeyError, TypeError, ValueError):   # missing fields, wrong types, or SourceDocument validation
                failures.append(FetchFailure(document_id, ErrorCode.PARSE_FAILED))
        return documents, failures


def to_source_document(project: dict, last_updated: str) -> SourceDocument:
    """Map one TechPort project to a SourceDocument. People's names and contacts are never kept."""
    project_id = project["projectId"]
    # One section per text field, HTML stripped; empty fields are skipped rather than stored blank.
    sections = tuple(
        Section(name=field, text=text)
        for field in SECTION_FIELDS
        if (text := html_to_text(project.get(field)))
    )
    return SourceDocument(
        document_id=f"techport:{project_id}",                              # stable: never changes for a project
        source_name=SOURCE_NAME,
        document_type=DocumentType.TECHPORT_PROJECT,                       # picks the TechPort chunker
        title=project["title"],
        url=f"https://techport.nasa.gov/view/{project_id}",                # the human page, used in citations
        published_at=datetime.fromisoformat(last_updated).replace(tzinfo=timezone.utc),   # list date is ISO; the detail date isn't
        sections=sections,
        entities=_organisations(project),
        extra=_extra_fields(project),
    )


def _organisations(project: dict) -> tuple[str, ...]:
    """Lead organisation first (the chunk header uses it), then others, then the program; no duplicates."""
    names: list[str] = []
    lead = (project.get("leadOrganization") or {}).get("organizationName")
    # otherOrganizations often repeats the lead; the duplicate check below removes it.
    others = [organisation.get("organizationName") for organisation in project.get("otherOrganizations") or []]
    program = (project.get("program") or {}).get("acronym")   # e.g. TACP; useful as a search term
    for name in (lead, *others, program):
        if name and name not in names:   # skip missing names and repeats, keep the order
            names.append(name)
    return tuple(names)


def _extra_fields(project: dict) -> dict[str, str | int | float | list[str]]:
    """TechPort-specific fields worth filtering or showing; missing ones are left out."""
    candidates = {
        "trl": project.get("trlCurrent"),                         # current technology readiness level, shown in the header
        "trl_begin": project.get("trlBegin"),                     # where the project started
        "trl_end": project.get("trlEnd"),                         # where it aims to finish
        "status": project.get("status"),                          # e.g. Active, Completed
        "primary_tx": (project.get("primaryTx") or {}).get("code"),   # NASA technology taxonomy code, e.g. TX08.1
        "start_date": project.get("startDate"),
        "end_date": project.get("endDate"),
    }
    # Leave out empty values, so payloads only hold fields that mean something.
    return {key: value for key, value in candidates.items() if value not in (None, "")}