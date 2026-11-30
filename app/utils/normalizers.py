import re
from urllib.parse import urlparse


def normalize_name(name: str) -> str:
    """Normalize a person or business name for comparison."""
    if not name:
        return ""
    cleaned = re.sub(r"[^\w\s]", " ", name.lower())
    return " ".join(cleaned.split())


def normalize_url(url: str) -> str:
    """Normalize a profile URL by stripping trailing slashes and query params."""
    if not url:
        return ""
    parsed = urlparse(url.strip())
    path = parsed.path.rstrip("/")
    return f"{parsed.scheme.lower()}://{parsed.netloc.lower()}{path}"


def extract_handle_from_url(url: str) -> str:
    """Extract a social handle from a profile URL when present."""
    try:
        parsed = urlparse(url)
        parts = [p for p in parsed.path.split("/") if p]
        if not parts:
            return ""
        last = parts[-1].lstrip("@").lower()
        if last in ("in", "company", "channel", "c", "user", "pages", "profile.php"):
            return ""
        return last
    except Exception:
        return ""


def clean_profile_title(title: str, platform: str) -> str:
    """Extract a clean prospect name from a search result title."""
    if not title:
        return ""
    # Common separators used in social media titles
    for sep in [" | ", " - ", " — ", " • ", " (@", " on X", " on Instagram", " on LinkedIn", " - YouTube"]:
        if sep in title:
            title = title.split(sep)[0]
    return title.strip(" -|•:")
