"""
ATS skill matching engine.

Key design decisions:
  - ATS checks ONLY the resume text — job description is NEVER used here.
  - Word-boundary regex prevents false positives (e.g. "react" ≠ "interaction").
  - Weighted scoring: each skill has an importance weight.
  - ATS score = sum(matched weights) / sum(all weights) * 100
  - Semantic similarity via sentence-transformers (optional, graceful fallback).
"""
import re
from typing import Tuple

from ml.skill_definitions import ROLE_SKILLS, SKILL_ALIASES

# ── Optional semantic matching ───────────────────────────────────────────────
try:
    from sentence_transformers import SentenceTransformer, util
    _sem_model = SentenceTransformer("all-MiniLM-L6-v2")
    SEMANTIC_AVAILABLE = True
except Exception:
    _sem_model = None
    SEMANTIC_AVAILABLE = False

# Semantic similarity threshold — phrases above this are considered a match
_SEM_THRESHOLD = 0.72


def _skill_in_text(skill: str, text_lower: str) -> bool:
    """
    Check if a skill (or any of its aliases) appears in text using
    word-boundary matching to prevent substring false positives.
    """
    aliases = SKILL_ALIASES.get(skill, [skill])
    for alias in aliases:
        pattern = r"\b" + re.escape(alias.lower()) + r"\b"
        if re.search(pattern, text_lower):
            return True
    return False


def _semantic_skill_in_text(skill: str, text_lower: str) -> bool:
    """
    Fallback semantic check: embed the skill name and compare against
    short text windows to catch paraphrased mentions.
    Only runs if sentence-transformers is available.
    """
    if not SEMANTIC_AVAILABLE or _sem_model is None:
        return False

    # Split text into sentences / chunks for comparison
    chunks = [s.strip() for s in re.split(r"[.\n]", text_lower) if len(s.strip()) > 10]
    if not chunks:
        return False

    skill_embedding = _sem_model.encode(skill, convert_to_tensor=True)
    chunk_embeddings = _sem_model.encode(chunks, convert_to_tensor=True)
    scores = util.cos_sim(skill_embedding, chunk_embeddings)[0]

    return float(scores.max()) >= _SEM_THRESHOLD


def calculate_ats(
    predicted_role: str,
    resume_text: str,
) -> Tuple[int, list[dict], list[dict]]:
    """
    Calculate weighted ATS score for a resume against a predicted role.

    Args:
        predicted_role: Role name (must match a key in ROLE_SKILLS).
        resume_text:    Raw resume text — job description is NOT included.

    Returns:
        (ats_score, matched_skills, missing_skills)
        Each skill entry: {"skill": str, "weight": int}
    """
    text_lower = resume_text.lower()
    role_skills: dict[str, int] = ROLE_SKILLS.get(predicted_role, {})

    if not role_skills:
        return 0, [], []

    matched: list[dict] = []
    missing: list[dict] = []
    total_weight = sum(role_skills.values())

    for skill, weight in role_skills.items():
        # 1. Exact / alias match
        found = _skill_in_text(skill, text_lower)

        # 2. Semantic fallback
        if not found:
            found = _semantic_skill_in_text(skill, text_lower)

        entry = {"skill": skill, "weight": weight}
        if found:
            matched.append(entry)
        else:
            missing.append(entry)

    matched_weight = sum(e["weight"] for e in matched)
    ats_score = int((matched_weight / total_weight) * 100) if total_weight > 0 else 0

    # Sort by weight descending for better UX
    matched.sort(key=lambda x: x["weight"], reverse=True)
    missing.sort(key=lambda x: x["weight"], reverse=True)

    return ats_score, matched, missing


def generate_ats_insights(
    ats_score: int,
    matched: list[dict],
    missing: list[dict],
    predicted_role: str,
) -> dict:
    """
    Generate strengths, weaknesses, suggestions, and keyword density analysis.

    Returns:
        dict with keys: strengths, weaknesses, suggestions, keyword_density
    """
    strengths: list[str] = []
    weaknesses: list[str] = []
    suggestions: list[str] = []

    # ── Score-based assessment ───────────────────────────────────────────────
    if ats_score >= 80:
        strengths.append(f"Excellent ATS match ({ats_score}%) for {predicted_role}")
    elif ats_score >= 60:
        strengths.append(f"Good ATS match ({ats_score}%) for {predicted_role}")
    else:
        weaknesses.append(f"Low ATS match ({ats_score}%) — resume needs significant improvement")

    # ── High-weight matched skills are strengths ─────────────────────────────
    top_matched = [e["skill"] for e in matched if e["weight"] >= 8]
    if top_matched:
        strengths.append(f"Strong core skills: {', '.join(top_matched[:5])}")

    # ── High-weight missing skills are critical weaknesses ───────────────────
    critical_missing = [e["skill"] for e in missing if e["weight"] >= 8]
    if critical_missing:
        weaknesses.append(f"Missing critical skills: {', '.join(critical_missing[:5])}")
        for skill in critical_missing[:5]:
            suggestions.append(
                f"Add '{skill}' — it's a core requirement for {predicted_role} roles"
            )

    # ── Medium-weight missing skills ─────────────────────────────────────────
    medium_missing = [e["skill"] for e in missing if 5 <= e["weight"] < 8]
    if medium_missing:
        weaknesses.append(f"Missing important skills: {', '.join(medium_missing[:4])}")
        for skill in medium_missing[:3]:
            suggestions.append(f"Consider adding '{skill}' to strengthen your profile")

    # ── General suggestions ──────────────────────────────────────────────────
    if len(matched) < 5:
        suggestions.append("Add more relevant technical skills to your resume")

    if ats_score < 50:
        suggestions.append(
            "Tailor your resume specifically for this role by highlighting relevant experience"
        )

    if not suggestions:
        suggestions.append("Your resume is well-optimized. Keep skills section updated.")

    # ── Keyword density ──────────────────────────────────────────────────────
    total = len(matched) + len(missing)
    keyword_density = {
        "matched_count": len(matched),
        "missing_count": len(missing),
        "total_skills": total,
        "coverage_percent": ats_score,
    }

    return {
        "strengths": strengths,
        "weaknesses": weaknesses,
        "suggestions": suggestions,
        "keyword_density": keyword_density,
    }
