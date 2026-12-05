"""
Dense embeddings from OpenAI, sent in batches that stay inside the API's limits.

Fails closed: any API error, missing vector or wrong-size vector raises.
There is no fallback vector, so a chunk is either embedded properly or not written.
"""
from __future__ import annotations

from collections.abc import Iterator, Sequence

from openai import OpenAI

# OpenAI allows 2,048 inputs and 300,000 tokens per request. We stay well under
# both: smaller requests mean a failed request costs less to retry, and the
# character budget leaves headroom because characters are only a rough proxy for tokens.
MAX_TEXTS_PER_REQUEST = 256
MAX_CHARACTERS_PER_REQUEST = 400_000   # about 100,000 tokens at ~4 characters per token


class EmbeddingError(RuntimeError):
    """The provider returned something we cannot store or search with."""


class OpenAIDenseEmbedder:
    def __init__(self, client: OpenAI, model: str, dimension: int) -> None:
        self._client = client
        self.model = model
        self.dimension = dimension

    def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for batch in _batches(texts):
            vectors.extend(self._embed_batch(batch))
        return vectors

    def embed_query(self, text: str) -> list[float]:
        return self._embed_batch([text])[0]

    def _embed_batch(self, batch: list[str]) -> list[list[float]]:
        response = self._client.embeddings.create(
            model=self.model,
            input=batch,
            dimensions=self.dimension,
        )
        if len(response.data) != len(batch):
            raise EmbeddingError(f"sent {len(batch)} texts, got {len(response.data)} vectors")

        ordered = sorted(response.data, key=lambda item: item.index)
        vectors = [item.embedding for item in ordered]
        for vector in vectors:
            if len(vector) != self.dimension:
                raise EmbeddingError(f"got a {len(vector)}-dimension vector, expected {self.dimension}")
        return vectors


def _batches(texts: Sequence[str]) -> Iterator[list[str]]:
    """
    Group texts in order, closing a batch when either limit would be crossed.

    A generator: each `yield` hands one finished batch to the caller and pauses
    here until the caller asks for the next one, so only one batch is held at a time.
    """
    batch: list[str] = []      # the batch being filled
    batch_characters = 0       # running size of that batch

    for text in texts:
        # Would adding this text break either limit?
        would_overflow = (
            len(batch) == MAX_TEXTS_PER_REQUEST
            or batch_characters + len(text) > MAX_CHARACTERS_PER_REQUEST
        )
        # Close the current batch first. The `batch and` guard means a single
        # oversized text is still sent on its own (and rejected by the API,
        # which fails closed) instead of producing an empty batch.
        if batch and would_overflow:
            yield batch
            batch, batch_characters = [], 0   # start a fresh batch

        batch.append(text)
        batch_characters += len(text)

    # The loop ends with a partly filled batch; send it too.
    if batch:
        yield batch