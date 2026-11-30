from abc import ABC, abstractmethod
from typing import List, Optional

from app.schemas import QueryIntent, RawProfile
from app.services.search_service import SearchService
from app.utils.normalizers import clean_profile_title
from app.utils.validators import (
    extract_emails,
    extract_phones,
    extract_whatsapp_links,
    is_valid_url,
)


class BasePlatform(ABC):
    """Base class for all platform discovery modules."""

    platform_name: str = ""
    site_filter: str = ""

    def __init__(self, search_service: SearchService) -> None:
        self.search_service = search_service

    def build_location_str(self, intent: QueryIntent) -> str:
        parts = [p for p in [intent.location.city, intent.location.state, intent.location.country] if p]
        return " ".join(parts)

    def format_location(self, intent: QueryIntent) -> Optional[str]:
        parts = [p for p in [intent.location.city, intent.location.country] if p]
        return ", ".join(parts) if parts else None

    def build_query(self, intent: QueryIntent) -> str:
        loc = self.build_location_str(intent)
        base = f"{intent.interest} {loc}".strip()
        if self.site_filter:
            return f"{self.site_filter} {base}"
        return base

    def is_matching_url(self, url: str) -> bool:
        return is_valid_url(url)

    async def discover(self, intent: QueryIntent, max_results: int = 5) -> List[RawProfile]:
        query = self.build_query(intent)
        results = await self.search_service.search(query, max_results=max_results)
        profiles: List[RawProfile] = []
        default_loc = self.format_location(intent)

        for item in results:
            url = item.get("href") or item.get("link") or ""
            title = item.get("title") or ""
            body = item.get("body") or item.get("snippet") or ""

            if not self.is_matching_url(url):
                continue

            name = clean_profile_title(title, self.platform_name)
            if not name or len(name) < 2:
                continue

            combined_text = f"{title} {body}"
            profiles.append(
                RawProfile(
                    name=name,
                    platform=self.platform_name,
                    link=url,
                    location=default_loc,
                    bio_snippet=body,
                    source_url=url,
                    emails=extract_emails(combined_text),
                    phones=extract_phones(combined_text),
                    whatsapp_links=extract_whatsapp_links(combined_text),
                )
            )
        return profiles
