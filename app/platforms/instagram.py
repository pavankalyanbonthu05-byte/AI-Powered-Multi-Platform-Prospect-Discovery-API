from app.platforms.base import BasePlatform


class InstagramPlatform(BasePlatform):
    platform_name = "Instagram"
    site_filter = "site:instagram.com"

    def is_matching_url(self, url: str) -> bool:
        lower = url.lower()
        return super().is_matching_url(url) and "instagram.com/" in lower and "/p/" not in lower and "/reel/" not in lower
