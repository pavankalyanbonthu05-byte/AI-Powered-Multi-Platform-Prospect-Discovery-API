from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class ProspectDiscoveryRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=300, description="Natural-language prospect search query")

    @field_validator("query")
    @classmethod
    def strip_query(cls, v: str) -> str:
        cleaned = v.strip()
        if len(cleaned) < 3:
            raise ValueError("Query must contain at least 3 non-whitespace characters.")
        return cleaned


class LocationInfo(BaseModel):
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None


class QueryIntent(BaseModel):
    interest: str
    audience: str
    location: LocationInfo = Field(default_factory=LocationInfo)
    target_type: str = "individual"
    keywords: List[str] = Field(default_factory=list)


class SocialLink(BaseModel):
    platform: str
    link: str


class Prospect(BaseModel):
    name: str
    location: Optional[str] = None
    social_link: List[SocialLink] = Field(default_factory=list)


class ProspectDiscoveryResponse(BaseModel):
    success: bool = True
    query: str
    total_prospects: int
    prospects: List[Prospect] = Field(default_factory=list)


class RawProfile(BaseModel):
    """Internal representation of a discovered profile before consolidation."""

    name: str
    platform: str
    link: str
    location: Optional[str] = None
    bio_snippet: str = ""
    source_url: str = ""
    emails: List[str] = Field(default_factory=list)
    phones: List[str] = Field(default_factory=list)
    whatsapp_links: List[str] = Field(default_factory=list)
    relevance_score: float = 0.0
