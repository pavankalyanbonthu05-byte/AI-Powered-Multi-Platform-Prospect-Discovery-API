from app.platforms.base import BasePlatform
from app.schemas import QueryIntent


class GooglePlatform(BasePlatform):
    platform_name = "Google"
    site_filter = ""

    def build_query(self, intent: QueryIntent) -> str:
        loc = self.build_location_str(intent)
        return f'"{intent.interest}" {loc} profile OR contact OR email'.strip()
