"""
Base async HTTP client for inter-service communication.

Uses Facade pattern: each derived client exposes typed methods
so callers don't need to know the HTTP details.
"""
from types import TracebackType
from typing import Any

import httpx


class BaseServiceClient:
    """
    Async HTTP client base class for calling other FinAgents services.

    Usage (as async context manager):
        async with TransactionsServiceClient(base_url, token) as client:
            data = await client.get_account(account_id)

    Usage (shared instance via app.state):
        client = TransactionsServiceClient(base_url)
        # ... later:
        data = await client.get_account(account_id)
        await client.aclose()
    """

    def __init__(self, base_url: str, token: str | None = None, timeout: float = 10.0):
        headers: dict[str, str] = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        self._client = httpx.AsyncClient(
            base_url=base_url,
            headers=headers,
            timeout=timeout,
        )

    async def _get(self, path: str, params: dict | None = None) -> Any:
        resp = await self._client.get(path, params=params)
        resp.raise_for_status()
        return resp.json()

    async def _post(self, path: str, payload: dict) -> Any:
        resp = await self._client.post(path, json=payload)
        resp.raise_for_status()
        return resp.json()

    async def _patch(self, path: str, payload: dict | None = None) -> Any:
        resp = await self._client.patch(path, json=payload or {})
        resp.raise_for_status()
        return resp.json()

    async def _delete(self, path: str) -> None:
        resp = await self._client.delete(path)
        resp.raise_for_status()

    async def aclose(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> "BaseServiceClient":
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        await self.aclose()
