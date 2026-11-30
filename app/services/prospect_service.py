import asyncio
import logging
from typing import List

from app.config import get_settings
from app.platforms.base import BasePlatform
from app.platforms.facebook import FacebookPlatform
from app.platforms.google import GooglePlatform
from app.platforms.instagram import InstagramPlatform
from app.platforms.linkedin import LinkedInPlatform
from app.platforms.threads import ThreadsPlatform
from app.platforms.whatsapp import WhatsAppPlatform
from app.platforms.x_platform import XPlatform
from app.platforms.youtube import YouTubePlatform
from app.schemas import ProspectDiscoveryResponse, RawProfile
from app.services.deduplication_service import DeduplicationService
from app.services.llm_service import LLMService
from app.services.profile_extractor import ProfileExtractor
from app.services.query_service import QueryService
from app.services.relevance_service import RelevanceService
from app.services.search_service import SearchService

logger = logging.getLogger(__name__)


class ProspectService:
    """Coordinates query understanding, multi-platform discovery, enrichment, filtering, and consolidation."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.llm_service = LLMService()
        self.query_service = QueryService(self.llm_service)
        self.search_service = SearchService()
        self.extractor = ProfileExtractor(timeout=5)
        self.relevance_service = RelevanceService()
        self.deduplication_service = DeduplicationService()

        self.platforms: List[BasePlatform] = [
            GooglePlatform(self.search_service),
            LinkedInPlatform(self.search_service),
            XPlatform(self.search_service),
            YouTubePlatform(self.search_service),
            InstagramPlatform(self.search_service),
            FacebookPlatform(self.search_service),
            ThreadsPlatform(self.search_service),
            WhatsAppPlatform(self.search_service),
        ]

    async def discover_prospects(self, query: str) -> ProspectDiscoveryResponse:
        intent = await self.query_service.parse_query(query)

        # Run all platform discoveries concurrently; isolate per-platform failures
        tasks = [
            platform.discover(intent, max_results=self.settings.max_results_per_platform)
            for platform in self.platforms
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        raw_profiles: List[RawProfile] = []
        for platform, res in zip(self.platforms, results):
            if isinstance(res, Exception):
                logger.warning("Platform %s failed: %s", platform.platform_name, res)
                continue
            raw_profiles.extend(res)

        enriched = await self.extractor.enrich_profiles(raw_profiles)
        relevant = self.relevance_service.filter_and_score(enriched, intent)
        prospects = self.deduplication_service.consolidate(relevant)

        return ProspectDiscoveryResponse(
            success=True,
            query=query,
            total_prospects=len(prospects),
            prospects=prospects,
        )
