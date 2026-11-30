import re
from typing import List
from urllib.parse import urlparse

EMAIL_REGEX = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_REGEX = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?){2,4}\d{3,4}")
WHATSAPP_REGEX = re.compile(r"https?://(?:wa\.me/[0-9a-zA-Z_-]{3,}|api\.whatsapp\.com/send\?phone=[0-9]+)", re.IGNORECASE)

BLOCKED_DOMAINS = {
    "google.com",
    "www.google.com",
    "bing.com",
    "www.bing.com",
    "duckduckgo.com",
    "www.duckduckgo.com",
    "yahoo.com",
    "search.yahoo.com",
}


def is_valid_url(url: str) -> bool:
    if not url or not isinstance(url, str):
        return False
    try:
        parsed = urlparse(url.strip())
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            return False
        domain = parsed.netloc.lower()
        if domain in BLOCKED_DOMAINS:
            return False
        return True
    except Exception:
        return False


def extract_emails(text: str) -> List[str]:
    if not text:
        return []
    matches = EMAIL_REGEX.findall(text)
    seen = set()
    valid = []
    for email in matches:
        lower = email.lower()
        if lower not in seen and not lower.endswith((".png", ".jpg", ".jpeg", ".gif", ".svg")):
            seen.add(lower)
            valid.append(lower)
    return valid


def extract_phones(text: str) -> List[str]:
    if not text:
        return []
    matches = PHONE_REGEX.findall(text)
    seen = set()
    valid = []
    for raw in matches:
        digits = re.sub(r"\D", "", raw)
        if 8 <= len(digits) <= 15 and digits not in seen:
            seen.add(digits)
            valid.append(raw.strip())
    return valid


def extract_whatsapp_links(text: str) -> List[str]:
    if not text:
        return []
    matches = WHATSAPP_REGEX.findall(text)
    seen = set()
    valid = []
    for link in matches:
        if link not in seen and is_valid_url(link):
            seen.add(link)
            valid.append(link)
    return valid
