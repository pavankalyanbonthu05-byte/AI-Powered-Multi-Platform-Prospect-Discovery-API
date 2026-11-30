from app.platforms.base import BasePlatform


class XPlatform(BasePlatform):
    platform_name = "X"
    site_filter = "site:x.com"

    def is_matching_url(self, url: str) -> bool:
        lower = url.lower()
        return super().is_matching_url(url) and ("x.com/" in lower or "twitter.com/" in lower) and "/status/" not in lower
