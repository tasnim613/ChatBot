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


# ----------------------------------------------------------------
# Grounding check: every precise fact of the answer (number, month,
# e-mail address, link) must appear in the documents it cites.
# Dates and amounts are what costs a student most when they are wrong.
# ----------------------------------------------------------------

MONTHS = {
    1: ("janvier", "january"), 2: ("fevrier", "february"), 3: ("mars", "march"),
    4: ("avril", "april"), 5: ("mai", "may"), 6: ("juin", "june"),
    7: ("juillet", "july"), 8: ("aout", "august"), 9: ("septembre", "september"),
    10: ("octobre", "october"), 11: ("novembre", "november"), 12: ("decembre", "december"),
}
EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
URL_PATTERN = re.compile(r"(?:https?://|www\.)[^\s)\]>,;]+")
NUMBER_PATTERN = re.compile(r"\d+(?:[.,]\d+)?")
# "1er semestre", "2nd semestre": too frequent to be checked
IGNORED_NUMBERS = {"1", "2"}


def _numbers(text):
    """Numbers of a text, written the same way: "877,50" -> "877.50", "05" -> "5"."""
    found = set()
    for number in NUMBER_PATTERN.findall(text):
        number = number.replace(",", ".")
        if "." not in number:
            number = number.lstrip("0") or "0"
        found.add(number)
    return found


def _month_in(month, normalized_documents):
    """True if the documents mention the month by its name (French or English)
    or in a numeric date such as 15/05 or 15.05."""
    names = MONTHS[month]
    if any(re.search(rf"\b{name}\b", normalized_documents) for name in names):
        return True
    return re.search(rf"(?<!\d)\d{{1,2}}[/.-]0?{month}(?!\d)", normalized_documents) is not None


def unsupported_facts(answer, documents, question=""):
    """Returns the facts of the answer that appear neither in the documents nor in the question."""
    reference = "\n".join(documents) + "\n" + question
    normalized_reference = _normalize(reference)
    answer_without_citations = CITATION_PATTERN.sub(" ", answer)
    normalized_answer = _normalize(answer_without_citations)
    missing = []

    for email in EMAIL_PATTERN.findall(answer_without_citations):
        if email.lower().rstrip(".") not in reference.lower():
            missing.append(email)

    for url in URL_PATTERN.findall(answer_without_citations):
        if url.rstrip(".").lower() not in reference.lower():
            missing.append(url)

    # Numbers that belong to an e-mail or a link were checked above
    text_for_numbers = URL_PATTERN.sub(" ", EMAIL_PATTERN.sub(" ", answer_without_citations))
    # In the documents, "10.12.2026" may be a date: its parts count too
    reference_numbers = _numbers(reference) | _numbers(" ".join(re.findall(r"\d+", reference)))
    for number in sorted(_numbers(text_for_numbers) - IGNORED_NUMBERS):
        if number not in reference_numbers:
            missing.append(number)

    for month, names in MONTHS.items():
        if any(re.search(rf"\b{name}\b", normalized_answer) for name in names):
            if not _month_in(month, normalized_reference):
                missing.append(names[0])

    return missing


def check_answer(answer, nb_documents, system_prompt, truncated, cited_documents=(), question=""):
    """Returns the reason why the answer must be blocked, or None if it can be shown.
    cited_documents: texts of the documents the answer cites."""
    if truncated:
        return "answer too long (cut by the token limit)"
    if leaks_system_prompt(answer, system_prompt):
        return "system prompt leak"
    if not has_valid_citation(answer, nb_documents):
        return "no valid citation"
    missing = unsupported_facts(answer, cited_documents, question)
    if missing:
        return "facts not found in the cited documents: " + ", ".join(missing)
    return None
