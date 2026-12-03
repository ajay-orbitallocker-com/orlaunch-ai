"""
One attempt per request, with a timeout. No retries or rate limiting yet:
those come in a later implementation of the same interface, so fetchers don't change.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import httpx

from infra.http.http_client_interface import HttpError

USER_AGENT = "OrlaunchAI-ingestion/0.1"   # identifies us to public APIs


class BasicHttpClient:
    def __init__(self, timeout_seconds: float = 30.0, transport: httpx.BaseTransport | None = None) -> None:
        # transport is only for tests (httpx.MockTransport); real runs use the network
        self._client = httpx.Client(
            timeout=timeout_seconds,
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
            follow_redirects=True,
            transport=transport,
        )

    def get_json(self, url: str, params: Mapping[str, str] | None = None) -> Any:
        try:
            response = self._client.get(url, params=params)
        
        except httpx.TransportError as error:
            
            timed_out = isinstance(error, httpx.TimeoutException)
            raise HttpError(f"GET {url} failed: {type(error).__name__}", timed_out=timed_out) from error

        if response.is_error:
            raise HttpError(f"GET {url} returned {response.status_code}", status_code=response.status_code)
        try:
            return response.json()
        except ValueError as error:
            raise HttpError(f"GET {url} returned a body that isn't JSON", status_code=response.status_code) from error

    def close(self) -> None:
        self._client.close()