from app.platforms.base import BasePlatform


class LinkedInPlatform(BasePlatform):
    platform_name = "LinkedIn"
    site_filter = "site:linkedin.com/in"

    def is_matching_url(self, url: str) -> bool:
        return super().is_matching_url(url) and "linkedin.com/in/" in url.lower()
