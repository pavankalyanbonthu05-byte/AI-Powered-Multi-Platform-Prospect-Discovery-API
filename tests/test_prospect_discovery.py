from fastapi.testclient import TestClient

from app.main import app
from app.schemas import LocationInfo, QueryIntent, RawProfile
from app.services.deduplication_service import DeduplicationService
from app.services.relevance_service import RelevanceService
from app.utils.validators import (
    extract_emails,
    extract_phones,
    extract_whatsapp_links,
    is_valid_url,
)

client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_invalid_query_rejected():
    resp = client.post("/prospect-discovery", json={"query": "  "})
    assert resp.status_code == 422


def test_validators():
    assert is_valid_url("https://www.linkedin.com/in/johnsmith")
    assert not is_valid_url("https://www.google.com/search?q=test")
    assert extract_emails("Contact me at john.smith@example.com or logo.png") == ["john.smith@example.com"]
    assert extract_phones("Call +1 202-555-0143 for info") == ["+1 202-555-0143"]
    assert extract_whatsapp_links("Chat: https://wa.me/12025550143") == ["https://wa.me/12025550143"]


def test_deduplication_consolidates_same_person():
    service = DeduplicationService()
    profiles = [
        RawProfile(
            name="John Smith",
            platform="LinkedIn",
            link="https://www.linkedin.com/in/johnsmith",
            location="Washington DC, USA",
            emails=["john@example.com"],
        ),
        RawProfile(
            name="John Smith",
            platform="X",
            link="https://x.com/johnsmith",
            location="Washington DC, USA",
        ),
    ]
    prospects = service.consolidate(profiles)
    assert len(prospects) == 1
    platforms = {s.platform for s in prospects[0].social_link}
    assert platforms == {"LinkedIn", "X", "Email"}


def test_relevance_filtering():
    service = RelevanceService()
    intent = QueryIntent(
        interest="Football",
        audience="Football lovers",
        location=LocationInfo(city="Washington DC", country="USA"),
        keywords=["football", "soccer"],
    )
    profiles = [
        RawProfile(
            name="Alex Rivera",
            platform="X",
            link="https://x.com/alexrivera",
            bio_snippet="Huge football fan in Washington DC",
        ),
        RawProfile(
            name="Unrelated Chef",
            platform="Instagram",
            link="https://instagram.com/chef",
            bio_snippet="Baking cakes in Tokyo",
        ),
    ]
    filtered = service.filter_and_score(profiles, intent)
    assert len(filtered) == 1
    assert filtered[0].name == "Alex Rivera"
