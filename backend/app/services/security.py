import html
import ipaddress
import re
import socket
from urllib.parse import urlparse

SCRIPT_TAG_RE = re.compile(r"<\s*script[^>]*>.*?<\s*/\s*script\s*>", re.IGNORECASE | re.DOTALL)
HTML_TAG_RE = re.compile(r"<[^>]+>")


def sanitize_text(value: str, max_length: int = 2000) -> str:
    """Strip script/HTML tags and control characters to mitigate XSS (OWASP A03)."""
    if not value:
        return ""
    cleaned = SCRIPT_TAG_RE.sub("", value)
    cleaned = HTML_TAG_RE.sub("", cleaned)
    cleaned = html.unescape(cleaned)
    cleaned = "".join(ch for ch in cleaned if ch.isprintable() or ch in "\n\t")
    return cleaned.strip()[:max_length]


def validate_safe_external_url(url: str) -> str:
    """Validate URL scheme and block private/loopback/metadata IPs to mitigate SSRF (OWASP A10)."""
    clean = (url or "").strip()
    if not clean:
        raise ValueError("Product URL cannot be empty.")
    if "://" in clean and not clean.lower().startswith(("http://", "https://")):
        raise ValueError("Invalid URL scheme. Only http:// and https:// URLs are allowed.")
    if not clean.lower().startswith(("http://", "https://")):
        clean = "https://" + clean

    parsed = urlparse(clean)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Invalid URL scheme. Only http:// and https:// URLs are allowed.")

    hostname = (parsed.hostname or "").strip().lower()
    if not hostname or hostname in {"localhost", "ip6-localhost"} or hostname.endswith(".local"):
        raise ValueError("Access to internal or local network hosts is not permitted.")

    # Direct IP literal check
    try:
        ip_obj = ipaddress.ip_address(hostname)
        if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_reserved or ip_obj.is_multicast:
            raise ValueError("Access to private or reserved IP addresses is not permitted.")
    except ValueError as ve:
        if "not permitted" in str(ve):
            raise
        # Hostname: best-effort DNS check when resolver is available
        try:
            resolved = socket.gethostbyname(hostname)
            ip_obj = ipaddress.ip_address(resolved)
            if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_reserved:
                raise ValueError("Target host resolves to a restricted private IP range.")
        except socket.gaierror:
            pass

    return clean
