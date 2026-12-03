"""What fetchers need from HTTP: GET a URL and get JSON back, or a clear error."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Protocol


class HttpError(RuntimeError):
    """A request failed: no response, an error status, or a body that isn't JSON."""

    def __init__(self, message: str, status_code: int | None = None, timed_out: bool = False) -> None:
        super().__init__(message)
        self.status_code = status_code   # None when no response came back (timeout, DNS, connection reset)
        self.timed_out = timed_out       # the request ran out of time, as opposed to failing outright


class HttpClient(Protocol):
    def get_json(self, url: str, params: Mapping[str, str] | None = None) -> Any:
        """Parsed JSON body of a successful GET; raises HttpError otherwise."""
        ...