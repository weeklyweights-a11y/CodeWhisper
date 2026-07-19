"""HTTP client for the CodeWhisper click agent (runs on host)."""

import logging

import httpx

from config import settings

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 5.0


class ClickClient:
    """Async HTTP client for the click agent.

    Uses a persistent httpx.AsyncClient to reuse TCP connections across
    calls instead of opening a new connection per click/scroll/hotkey.
    """

    def __init__(self, base_url: str | None = None) -> None:
        self._base = (base_url or settings.click_agent_url).rstrip("/")
        self._timeout = DEFAULT_TIMEOUT
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Return the shared client, creating it on first use."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self._base,
                timeout=self._timeout,
            )
        return self._client

    async def close(self) -> None:
        """Close the underlying HTTP client. Safe to call multiple times."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    async def check_available(self) -> bool:
        """GET /health. Return True if status 200 and body has status ok."""
        try:
            client = await self._get_client()
            response = await client.get("/health")
            if response.status_code != 200:
                return False
            data = response.json()
            return data.get("status") == "ok"
        except Exception as e:
            logger.warning("Click agent check failed: %s", e)
            return False

    async def click(self, x: int, y: int, double: bool = False) -> bool:
        """POST /click or /double_click. Return True on success."""
        path = "/double_click" if double else "/click"
        try:
            client = await self._get_client()
            response = await client.post(path, json={"x": x, "y": y})
            return response.status_code == 200
        except Exception as e:
            logger.warning("Click agent %s failed: %s", path, e)
            return False

    async def scroll(self, x: int, y: int, amount: int) -> bool:
        """POST /scroll with x, y, clicks. Return True on success."""
        try:
            client = await self._get_client()
            response = await client.post(
                "/scroll",
                json={"x": x, "y": y, "clicks": amount},
            )
            return response.status_code == 200
        except Exception as e:
            logger.warning("Click agent scroll failed: %s", e)
            return False

    async def hotkey(self, keys: list[str]) -> bool:
        """POST /hotkey. Return True on success."""
        try:
            client = await self._get_client()
            response = await client.post("/hotkey", json={"keys": keys})
            return response.status_code == 200
        except Exception as e:
            logger.warning("Click agent hotkey failed: %s", e)
            return False

    async def type_text(self, text: str) -> bool:
        """POST /type_text. Return True on success."""
        try:
            client = await self._get_client()
            response = await client.post("/type_text", json={"text": text})
            return response.status_code == 200
        except Exception as e:
            logger.warning("Click agent type_text failed: %s", e)
            return False
