import re
from typing import Dict

from app.schemas import LocationInfo, QueryIntent
from app.services.llm_service import LLMService

SYSTEM_PROMPT = """You are an expert search-intent parser for a multi-platform prospect discovery engine.
Given a natural-language query, extract structured search parameters as JSON with this exact schema:
{
  "interest": "<core topic, industry, or hobby>",
  "audience": "<target audience description>",
  "location": {
    "city": "<city or null>",
    "state": "<state/province or null>",
    "country": "<country or null>"
  },
  "target_type": "individual" or "business",
  "keywords": ["<3 to 5 relevant search keywords>"]
}
Only return valid JSON."""


class QueryService:
    """Parses natural-language queries into structured QueryIntent objects with caching."""

    def __init__(self, llm_service: LLMService) -> None:
        self.llm = llm_service
        self._cache: Dict[str, QueryIntent] = {}

    async def parse_query(self, query: str) -> QueryIntent:
        cache_key = query.strip().lower()
        if cache_key in self._cache:
            return self._cache[cache_key]

        result = await self.llm.complete_json(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=f"Query: {query}",
            fast=True,
        )

        if result and isinstance(result, dict):
            try:
                loc_raw = result.get("location") or {}
                intent = QueryIntent(
                    interest=result.get("interest") or query,
                    audience=result.get("audience") or query,
                    location=LocationInfo(
                        city=loc_raw.get("city"),
                        state=loc_raw.get("state"),
                        country=loc_raw.get("country"),
                    ),
                    target_type=result.get("target_type") or "individual",
                    keywords=result.get("keywords") or [],
                )
                self._cache[cache_key] = intent
                return intent
            except Exception:
                pass

        intent = self._fallback_parse(query)
        self._cache[cache_key] = intent
        return intent

    @staticmethod
    def _fallback_parse(query: str) -> QueryIntent:
        """Deterministic fallback if LLM is unavailable."""
        parts = re.split(r"\s+in\s+", query, maxsplit=1, flags=re.IGNORECASE)
        audience = parts[0].strip()
        location_str = parts[1].strip() if len(parts) > 1 else ""
        loc_tokens = [t.strip() for t in re.split(r"[,]+", location_str) if t.strip()]
        city = loc_tokens[0] if len(loc_tokens) >= 1 else None
        country = loc_tokens[-1] if len(loc_tokens) >= 2 else None
        target_type = "business" if any(w in audience.lower() for w in ("owner", "agency", "founder", "company", "restaurant")) else "individual"
        return QueryIntent(
            interest=audience,
            audience=audience,
            location=LocationInfo(city=city, country=country),
            target_type=target_type,
            keywords=[w for w in audience.split() if len(w) > 2],
        )
