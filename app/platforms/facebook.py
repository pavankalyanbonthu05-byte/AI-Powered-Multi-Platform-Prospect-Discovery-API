from app.platforms.base import BasePlatform


class FacebookPlatform(BasePlatform):
    platform_name = "Facebook"
    site_filter = "site:facebook.com"

    def is_matching_url(self, url: str) -> bool:
        lower = url.lower()
        return super().is_matching_url(url) and "facebook.com/" in lower and "/posts/" not in lower
