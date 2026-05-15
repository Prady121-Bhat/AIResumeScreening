"""
Advanced resume parser.

Extracts:
  - name, email, phone
  - skills (matched against known skill list)
  - education, certifications
  - experience sections
  - LinkedIn, GitHub URLs
  - projects
  - resume summary / objective

Uses regex with spaCy NER as a fallback for name extraction.
"""
import re
from typing import Optional

# spaCy is optional — graceful fallback if not installed / model not downloaded
try:
    import spacy
    _nlp = spacy.load("en_core_web_sm")
    SPACY_AVAILABLE = True
except Exception:
    _nlp = None
    SPACY_AVAILABLE = False

# All known skills (flat list for quick lookup)
from ml.skill_definitions import SKILL_ALIASES

_ALL_SKILL_SURFACE_FORMS: list[str] = []
for aliases in SKILL_ALIASES.values():
    _ALL_SKILL_SURFACE_FORMS.extend(aliases)

# Sort longest first so longer phrases match before substrings
_ALL_SKILL_SURFACE_FORMS = sorted(set(_ALL_SKILL_SURFACE_FORMS), key=len, reverse=True)


# ─────────────────────────────────────────────────────────────────────────────
# Individual extractors
# ─────────────────────────────────────────────────────────────────────────────

def _extract_email(text: str) -> str:
    match = re.search(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", text)
    return match.group(0) if match else "Not Found"


def _extract_phone(text: str) -> str:
    # Matches international and local formats
    match = re.search(
        r"(\+?\d{1,3}[\s\-]?)?(\(?\d{3}\)?[\s\-]?)?\d{3}[\s\-]?\d{4,7}",
        text
    )
    if match:
        phone = match.group(0).strip()
        if len(re.sub(r"\D", "", phone)) >= 7:
            return phone
    return "Not Found"


def _extract_linkedin(text: str) -> str:
    match = re.search(r"linkedin\.com/in/[\w\-]+", text, re.IGNORECASE)
    return "https://" + match.group(0) if match else ""


def _extract_github(text: str) -> str:
    match = re.search(r"github\.com/[\w\-]+", text, re.IGNORECASE)
    return "https://" + match.group(0) if match else ""


def _extract_name(text: str) -> str:
    """
    Strategy:
    1. spaCy PERSON entity from first 300 chars
    2. First non-empty line that looks like a name (2–4 capitalized words)
    """
    if SPACY_AVAILABLE and _nlp:
        doc = _nlp(text[:300])
        for ent in doc.ents:
            if ent.label_ == "PERSON" and len(ent.text.split()) >= 2:
                return ent.text.strip()

    # Regex fallback — first line with 2–4 capitalized words
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        # Skip lines that look like emails, phones, URLs
        if re.search(r"[@/\d]", line):
            continue
        words = line.split()
        if 2 <= len(words) <= 4 and all(w[0].isupper() for w in words if w.isalpha()):
            return line
    return "Not Found"


def _extract_skills(text: str) -> list[str]:
    """
    Match known skill surface forms against resume text using word-boundary regex.
    Returns canonical skill names (deduplicated).
    """
    text_lower = text.lower()
    found_canonical: set[str] = set()

    for canonical, aliases in SKILL_ALIASES.items():
        for alias in aliases:
            pattern = r"\b" + re.escape(alias.lower()) + r"\b"
            if re.search(pattern, text_lower):
                found_canonical.add(canonical)
                break  # no need to check other aliases for this skill

    return sorted(found_canonical)


def _extract_education(text: str) -> list[str]:
    """Extract education lines using keyword heuristics."""
    edu_keywords = re.compile(
        r"\b(b\.?tech|b\.?e|b\.?sc|m\.?tech|m\.?sc|m\.?s|mba|phd|bachelor|master|"
        r"university|college|institute|iit|nit|bits|vtu|anna university)\b",
        re.IGNORECASE,
    )
    results = []
    for line in text.split("\n"):
        if edu_keywords.search(line):
            clean = line.strip()
            if clean and len(clean) > 5:
                results.append(clean)
    return results[:5]  # cap at 5


def _extract_certifications(text: str) -> list[str]:
    """Extract certification lines."""
    cert_keywords = re.compile(
        r"\b(certified|certification|certificate|aws|gcp|azure|comptia|"
        r"cisco|pmp|scrum|istqb|ceh|oscp|cka|ckad)\b",
        re.IGNORECASE,
    )
    results = []
    for line in text.split("\n"):
        if cert_keywords.search(line):
            clean = line.strip()
            if clean and len(clean) > 5:
                results.append(clean)
    return results[:6]


def _extract_experience(text: str) -> list[str]:
    """Extract experience bullet points / lines."""
    exp_section = re.split(
        r"\n(?:experience|work experience|employment|professional experience)\s*\n",
        text,
        flags=re.IGNORECASE,
    )
    if len(exp_section) < 2:
        return []

    section = exp_section[1]
    # Stop at next major section
    section = re.split(
        r"\n(?:education|skills|projects|certifications|summary)\s*\n",
        section,
        flags=re.IGNORECASE,
    )[0]

    lines = [l.strip() for l in section.split("\n") if l.strip()]
    return lines[:10]


def _extract_projects(text: str) -> list[str]:
    """Extract project descriptions."""
    proj_section = re.split(
        r"\n(?:projects|personal projects|key projects)\s*\n",
        text,
        flags=re.IGNORECASE,
    )
    if len(proj_section) < 2:
        return []

    section = proj_section[1]
    section = re.split(
        r"\n(?:education|skills|experience|certifications|summary)\s*\n",
        section,
        flags=re.IGNORECASE,
    )[0]

    lines = [l.strip() for l in section.split("\n") if l.strip()]
    return lines[:8]


def _extract_summary(text: str) -> str:
    """Extract summary / objective section."""
    match = re.search(
        r"(?:summary|objective|profile|about me)[:\s]*\n(.+?)(?:\n\n|\n[A-Z])",
        text,
        re.IGNORECASE | re.DOTALL,
    )
    if match:
        return match.group(1).strip()[:500]

    # Fallback: first meaningful paragraph
    paragraphs = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 80]
    return paragraphs[0][:500] if paragraphs else ""


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

def parse_resume(text: str) -> dict:
    """
    Full resume parse.

    Args:
        text: Raw resume text (original case).

    Returns:
        Dictionary with all extracted fields.
    """
    return {
        "name": _extract_name(text),
        "email": _extract_email(text),
        "phone": _extract_phone(text),
        "linkedin": _extract_linkedin(text),
        "github": _extract_github(text),
        "skills": _extract_skills(text),
        "education": _extract_education(text),
        "certifications": _extract_certifications(text),
        "experience": _extract_experience(text),
        "projects": _extract_projects(text),
        "summary": _extract_summary(text),
    }
