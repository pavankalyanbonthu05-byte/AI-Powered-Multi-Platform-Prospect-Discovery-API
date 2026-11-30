from typing import Dict, List

from app.schemas import Prospect, RawProfile, SocialLink
from app.utils.normalizers import extract_handle_from_url, normalize_name, normalize_url


class DeduplicationService:
    """Consolidates multiple platform profiles belonging to the same prospect."""

    def consolidate(self, profiles: List[RawProfile]) -> List[Prospect]:
        groups: Dict[str, List[RawProfile]] = {}

        for profile in profiles:
            key = self._match_key(profile, groups)
            groups.setdefault(key, []).append(profile)

        prospects: List[Prospect] = []
        for group in groups.values():
            primary = group[0]
            seen_links = set()
            social_links: List[SocialLink] = []

            for item in group:
                norm_link = normalize_url(item.link)
                if norm_link not in seen_links:
                    seen_links.add(norm_link)
                    social_links.append(SocialLink(platform=item.platform, link=item.link))

                for email in item.emails:
                    mailto = f"mailto:{email}"
                    if mailto not in seen_links:
                        seen_links.add(mailto)
                        social_links.append(SocialLink(platform="Email", link=mailto))

                for phone in item.phones:
                    tel = f"tel:{phone}"
                    if tel not in seen_links:
                        seen_links.add(tel)
                        social_links.append(SocialLink(platform="Phone", link=tel))

                for wa in item.whatsapp_links:
                    if wa not in seen_links:
                        seen_links.add(wa)
                        social_links.append(SocialLink(platform="WhatsApp", link=wa))

            prospects.append(
                Prospect(
                    name=primary.name,
                    location=primary.location,
                    social_link=social_links,
                )
            )

        return prospects

    def _match_key(self, profile: RawProfile, existing_groups: Dict[str, List[RawProfile]]) -> str:
        norm_name = normalize_name(profile.name)
        handle = extract_handle_from_url(profile.link)

        for key, group in existing_groups.items():
            rep = group[0]
            # Exact normalized name match + compatible location
            if norm_name and norm_name == normalize_name(rep.name):
                return key
            # Shared email address is a strong identity signal
            if profile.emails and any(e in rep.emails for e in profile.emails):
                return key
            # Shared non-generic handle across platforms
            if handle and len(handle) >= 4 and any(extract_handle_from_url(r.link) == handle for r in group):
                return key

        return norm_name or normalize_url(profile.link)
