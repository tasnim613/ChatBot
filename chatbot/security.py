import re
import unicodedata
from urllib.parse import urlparse

# ----------------------------------------------------------------
# Input check on the documents: only chunks from official websites.
# ----------------------------------------------------------------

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
    """True if the URL belongs to an allowed domain (or one of its subdomains).
    A chunk without URL (for example a PowerPoint) is accepted."""
    if url is None:
        return True
    host = (urlparse(url).hostname or "").lower()
    return any(host == domain or host.endswith("." + domain) for domain in ALLOWED_DOMAINS)


def keep_official_chunks(chunks):
    """Splits the chunks into (kept, rejected) according to their URL."""
    kept, rejected = [], []
    for chunk in chunks:
        if is_official_url(chunk.get("url")):
            kept.append(chunk)
        else:
            rejected.append(chunk)
    return kept, rejected


# ----------------------------------------------------------------
# Output checks: run on the model's answer, before it is shown.
# They do not depend on the model: same result whatever the model.
# ----------------------------------------------------------------

# Matches [1] and also grouped citations such as [1, 2]
CITATION_PATTERN = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")


def _normalize(text):
    """Lowercase and remove accents, so that small differences do not matter."""
    text = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


def _word_ngrams(text, n):
    """All sequences of n consecutive words in the text."""
    words = re.findall(r"[a-z0-9]+", _normalize(text))
    return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}


def cited_numbers(answer):
    """Document numbers cited in the answer: [1] -> {1}, [1, 2] -> {1, 2}."""
    numbers = set()
    for group in CITATION_PATTERN.findall(answer):
        numbers.update(int(n) for n in group.split(","))
    return numbers


def has_valid_citation(answer, nb_documents):
    """True if the answer cites at least one document, and only documents that exist."""
    numbers = cited_numbers(answer)
    return bool(numbers) and all(1 <= n <= nb_documents for n in numbers)


def leaks_system_prompt(answer, system_prompt, n=8, threshold=2):
    """True if the answer repeats pieces of the system prompt (sequences of n words)."""
    common = _word_ngrams(answer, n) & _word_ngrams(system_prompt, n)
    return len(common) >= threshold


def check_answer(answer, nb_documents, system_prompt, truncated):
    """Returns the reason why the answer must be blocked, or None if it can be shown."""
    if truncated:
        return "answer too long (cut by the token limit)"
    if leaks_system_prompt(answer, system_prompt):
        return "system prompt leak"
    if not has_valid_citation(answer, nb_documents):
        return "no valid citation"
    return None