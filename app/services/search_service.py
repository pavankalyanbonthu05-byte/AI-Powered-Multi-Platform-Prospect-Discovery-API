import asyncio
import logging
import time
from typing import Any, Dict, List, Tuple
from ddgs import DDGS

from app.config import get_settings

logger = logging.getLogger(__name__)


class SearchService:
    """Authorized public web search client with in-memory TTL caching."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self._cache: Dict[str, Tuple[float, List[Dict[str, Any]]]] = {}

    async def search(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        now = time.time()
        cache_key = f"{query}::{max_results}"
        if cache_key in self._cache:
            ts, cached = self._cache[cache_key]
            if now - ts < self.settings.cache_ttl_seconds:
                return cached

        def _run_ddgs() -> List[Dict[str, Any]]:
            with DDGS(timeout=self.settings.request_timeout) as ddgs:
                return list(ddgs.text(query, max_results=max_results))

        try:
            results = await asyncio.to_thread(_run_ddgs)
            self._cache[cache_key] = (now, results)
            return results
        except Exception as exc:
            logger.warning("Search failed for query '%s': %s", query, exc)
            return []
