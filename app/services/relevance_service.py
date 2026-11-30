from typing import List

from app.schemas import QueryIntent, RawProfile


class RelevanceService:
    """Scores and filters discovered profiles against the parsed query intent."""

    def filter_and_score(self, profiles: List[RawProfile], intent: QueryIntent, min_score: float = 0.2) -> List[RawProfile]:
        terms = set()
        for word in (intent.interest + " " + intent.audience).lower().split():
            if len(word) > 2:
                terms.add(word)
        for kw in intent.keywords:
            for word in kw.lower().split():
                if len(word) > 2:
                    terms.add(word)

        loc_terms = set()
        for loc_part in [intent.location.city, intent.location.state, intent.location.country]:
            if loc_part:
                for word in loc_part.lower().split():
                    if len(word) > 2:
                        loc_terms.add(word)

        relevant: List[RawProfile] = []
        for profile in profiles:
            content_haystack = f"{profile.name} {profile.bio_snippet}".lower()
            loc_haystack = f"{content_haystack} {profile.location or ''}".lower()
            interest_hits = sum(1 for t in terms if t in content_haystack)
            loc_hits = sum(1 for t in loc_terms if t in loc_haystack)

            if interest_hits == 0:
                continue

            interest_score = (interest_hits / max(len(terms), 1)) * 0.65
            loc_score = (loc_hits / max(len(loc_terms), 1)) * 0.35 if loc_terms else 0.35
            score = round(min(1.0, interest_score + loc_score), 3)

            profile.relevance_score = score
            if score >= min_score:
                relevant.append(profile)

        relevant.sort(key=lambda p: p.relevance_score, reverse=True)
        return relevant
