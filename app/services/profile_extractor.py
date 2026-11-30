import asyncio
import logging
from typing import List
import httpx
from bs4 import BeautifulSoup

from app.schemas import RawProfile
from app.utils.validators import extract_emails, extract_phones, extract_whatsapp_links

logger = logging.getLogger(__name__)

# Social networks that block unauthenticated scraping; skip direct HTTP fetch for these
SKIP_FETCH_DOMAINS = (
    "linkedin.com",
    "instagram.com",
    "facebook.com",
    "x.com",
    "twitter.com",
    "threads.net",
    "wa.me",
    "whatsapp.com",
)


class ProfileExtractor:
    """Enriches discovered profiles with publicly available contact info from accessible pages."""

    def __init__(self, timeout: int = 5) -> None:
        self.timeout = timeout

    async def enrich_profiles(self, profiles: List[RawProfile]) -> List[RawProfile]:
        tasks = [self._enrich_one(p) for p in profiles]
        return await asyncio.gather(*tasks)

    async def _enrich_one(self, profile: RawProfile) -> RawProfile:
        lower_url = profile.link.lower()
        if any(domain in lower_url for domain in SKIP_FETCH_DOMAINS):
            return profile

        try:
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                resp = await client.get(profile.link, headers={"User-Agent": "Mozilla/5.0"})
                if resp.status_code != 200 or "text/html" not in resp.headers.get("content-type", ""):
                    return profile

                soup = BeautifulSoup(resp.text[:100_000], "html.parser")
                text = soup.get_text(" ", strip=True)

                for email in extract_emails(text):
                    if email not in profile.emails:
                        profile.emails.append(email)
                for phone in extract_phones(text):
                    if phone not in profile.phones:
                        profile.phones.append(phone)
                for wa in extract_whatsapp_links(resp.text):
                    if wa not in profile.whatsapp_links:
                        profile.whatsapp_links.append(wa)
        except Exception as exc:
            logger.debug("Skipped enriching %s: %s", profile.link, exc)

        return profile
