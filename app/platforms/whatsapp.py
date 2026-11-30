from app.platforms.base import BasePlatform


class WhatsAppPlatform(BasePlatform):
    platform_name = "WhatsApp"
    site_filter = "site:wa.me"

    def is_matching_url(self, url: str) -> bool:
        lower = url.lower()
        return super().is_matching_url(url) and ("wa.me/" in lower or "api.whatsapp.com/" in lower)
