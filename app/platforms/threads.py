from app.platforms.base import BasePlatform


class ThreadsPlatform(BasePlatform):
    platform_name = "Threads"
    site_filter = "site:threads.net"

    def is_matching_url(self, url: str) -> bool:
        lower = url.lower()
        return super().is_matching_url(url) and "threads.net/" in lower and "/post/" not in lower
