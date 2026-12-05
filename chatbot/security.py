"""Security checks of the chatbot. Step 8 will add more checks to this module."""

from urllib.parse import urlparse

# Temporary copy of the shared whitelist (ALIGNMENT.md, section 4).
# To be read from a shared file once A and B agree on it.
ALLOWED_DOMAINS = {
    "ube.fr",
    "u-bourgogne.fr",
    "bourgognefranchecomte.fr",
    "polytech-reseau.org",
    "campusfrance.org",
    "gouv.fr",
    "service-public.fr",
    "ameli.fr",
    "caf.fr",
    "crous-bfc.fr",
    "erasmus-plus.ec.europa.eu",
    "divia.fr",
}


def is_official_url(url):
    """True if the URL is empty or belongs to an allowed domain or one of its subdomains."""
    if url is None:
        return True
    host = (urlparse(url).hostname or "").lower()
    return any(host == domain or host.endswith("." + domain) for domain in ALLOWED_DOMAINS)


def keep_official_chunks(chunks):
    """Split chunks into (kept, rejected) according to their URL."""
    kept, rejected = [], []
    for chunk in chunks:
        if is_official_url(chunk.get("url")):
            kept.append(chunk)
        else:
            rejected.append(chunk)
    return kept, rejected