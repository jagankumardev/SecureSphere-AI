"""Explainable, offline URL risk checks. No submitted URL is fetched."""
from urllib.parse import urlsplit
import ipaddress

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "is.gd", "ow.ly", "buff.ly", "cutt.ly", "rb.gy", "shorturl.at"}
BAIT_WORDS = {"login", "verify", "verification", "account", "password", "update", "secure", "billing", "payment", "wallet", "bank", "signin", "confirm", "recover"}


def analyze_url(value: str) -> dict:
    """Return score, risk level, and human-readable indicators for a URL."""
    raw = str(value).strip()
    findings = []
    score = 0
    if not raw:
        return {"url": raw, "score": 0, "risk": "Invalid", "findings": ["URL is empty."], "valid": False}

    candidate = raw if "://" in raw else "https://" + raw
    try:
        parts = urlsplit(candidate)
        host = (parts.hostname or "").lower().rstrip(".")
        port = parts.port
        if not host or any(ch.isspace() for ch in raw):
            raise ValueError("Missing or invalid host")
    except ValueError:
        return {"url": raw, "score": 0, "risk": "Invalid", "findings": ["URL format or port is invalid."], "valid": False}

    def flag(points: int, message: str) -> None:
        nonlocal score
        score += points
        findings.append(message)

    if parts.scheme.lower() != "https":
        flag(15, "Uses HTTP instead of HTTPS.")
    try:
        ipaddress.ip_address(host)
        flag(25, "Uses an IP address instead of a domain name.")
    except ValueError:
        pass
    if "@" in parts.netloc:
        flag(20, "Contains an @ symbol in the authority section, which can obscure the destination.")
    if "xn--" in host:
        flag(20, "Contains punycode, which can be used in look-alike domain names.")
    if len(host.split(".")) >= 5:
        flag(10, "Contains many subdomains.")
    if host in SHORTENERS:
        flag(15, "Uses a URL-shortening service that hides the final destination.")
    lowered = (parts.path + "?" + parts.query).lower()
    matched = sorted(word for word in BAIT_WORDS if word in lowered)
    if matched:
        flag(min(20, 5 + 3 * len(matched)), "Contains credential or payment-related terms: " + ", ".join(matched) + ".")
    if port is not None and port not in (80, 443):
        flag(10, f"Uses a non-standard web port ({port}).")
    if len(raw) > 100:
        flag(10, "URL is unusually long (over 100 characters).")
    if not findings:
        findings.append("No configured warning indicators were found.")
    score = min(score, 100)
    risk = "High" if score >= 50 else "Medium" if score >= 25 else "Low"
    return {"url": raw, "score": score, "risk": risk, "findings": findings, "valid": True}


def analyze_many(urls):
    """Analyze an iterable of URL strings and return result dictionaries."""
    return [analyze_url(url) for url in urls]
