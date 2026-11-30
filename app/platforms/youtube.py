from app.platforms.base import BasePlatform


class YouTubePlatform(BasePlatform):
    platform_name = "YouTube"
    site_filter = "site:youtube.com/@"

    def is_matching_url(self, url: str) -> bool:
        lower = url.lower()
        return super().is_matching_url(url) and "youtube.com/" in lower and "/watch" not in lower
