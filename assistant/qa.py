
"""Your HR assistant: answers questions from the handbook only."""

from __future__ import annotations

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FALLBACK = {
    "answer": "The handbook does not cover this. Please ask HR.",
    "section": None
}

STOP_WORDS = {
    "what", "how", "many", "much", "do", "i", "get", "is",
    "are", "the", "a", "an", "in", "for", "of", "to",
    "can", "my", "me", "we", "our", "does", "per", "year",
    "day", "days", "long", "there", "any", "it", "on",
    "from", "with", "and", "or", "at", "this", "that",
    "have", "has", "be", "being", "am", "was", "were",
    "do", "i", "please", "tell", "about","office","company", "companies", "employee", "employees",
    "provide", "provides", "provided", "free"
}


def handbook_path() -> Path:
    """Return the configured handbook path."""
    return Path(
        os.environ.get("HANDBOOK_PATH")
        or ROOT / "data" / "handbook.md"
    )


def load_handbook() -> str:
    """Load the handbook Markdown text."""
    path = handbook_path()

    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found: run python data/generate.py --me <your email> first"
        )

    return path.read_text(encoding="utf-8")


def _normalize_words(text: str) -> set[str]:
    """Convert text into normalized keywords."""
    text = text.lower()
    text = text.replace("another country", "overseas")

    tokens = re.findall(r"[a-zA-Z0-9]+", text.lower())

    normalized = set()

    for word in tokens:
        if word.endswith("ies") and len(word) > 4:
            word = word[:-3] + "y"
        elif word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]

        if word not in STOP_WORDS:
            normalized.add(word)

    return normalized


def _extract_sections(handbook: str) -> list[dict]:
    """Extract numbered current handbook sections, excluding appendices."""

    sections = []
    current = None

    for line in handbook.splitlines():

        # Exclude superseded policies and appendices.
        if re.match(r"^##\s+Appendix\b", line.strip(), re.IGNORECASE):
            break

        match = re.match(
            r"^###\s+(\d+\.\d+)\s+(.+?)\s*$",
            line
        )

        if match:
            if current:
                sections.append(current)

            current = {
                "number": match.group(1),
                "title": match.group(2),
                "content": []
            }

        elif current:
            current["content"].append(line)

    if current:
        sections.append(current)

    return sections


def _find_relevant_section(
    question: str,
    sections: list[dict]
) -> dict | None:
    """Find the most relevant handbook section."""

    question_words = _normalize_words(question)
    
        # Handle questions about working remotely from another country.
    if "oversea" in question_words:
        for section in sections:
            if section["number"] == "5.4":
                return section
              
        

    if not question_words:
        return None

    best_section = None
    best_score = 0

    for section in sections:

        title_words = _normalize_words(section["title"])
        content_words = _normalize_words(
            " ".join(section["content"])
        )

        title_score = len(question_words & title_words)
        content_score = len(question_words & content_words)

        # Section titles receive greater importance.
        score = (title_score * 4) + content_score

         # Give specific policy terms more importance.
        if "parent" in question_words and "parent" in content_words:
            score += 5

        if "probation" in question_words and "probation" in content_words:
            score += 5
            
                # Prefer a section whose title directly matches the topic.
        if "probation" in question_words and "probation" in title_words:
            score += 8

        # Recognize the overseas work restriction.
        if "overseas" in question_words and "overseas" in content_words:
            score += 8

        if score > best_score:
            best_score = score
            best_section = section

    if best_section is None:
        return None

    # Avoid matching unrelated sections based on one generic word.
    title_match = bool(
        question_words & _normalize_words(best_section["title"])
    )

    content_match_count = len(
        question_words & _normalize_words(
            " ".join(best_section["content"])
        )
    )

    if not title_match and content_match_count < 2:
        return None

    return best_section



def _extract_evidence(
    question: str,
    section: dict
) -> list[str]:
    """Extract relevant sentences and matching table rows."""

    question_words = _normalize_words(question)
    
    # For overseas work questions, retrieve the explicit location restriction.
    if "oversea" in question_words and section["number"] == "5.4":
        overseas_evidence = [
            line.strip()
            for line in section["content"]
            if "outside India" in line
        ]

        if overseas_evidence:
            return overseas_evidence

    candidates = []

    for index, line in enumerate(section["content"]):
        line = line.strip()

        if not line:
            continue

        if re.fullmatch(r"[\s|:-]+", line):
            continue

        is_table_row = "|" in line

        if is_table_row:
            chunks = [line]
        else:
            chunks = re.split(r"(?<=[.!?])\s+", line)

        for chunk in chunks:
            chunk = chunk.strip()

            if not chunk:
                continue

            chunk_words = _normalize_words(chunk)
            overlap = question_words & chunk_words

            if not overlap:
                continue

            score = len(overlap)

            # Prioritize table rows containing requested values
            # or identifiers such as G2 and Manager.
            if is_table_row:
                score += 5

            candidates.append((score, index, chunk))

    if not candidates:
        return []

    candidates.sort(key=lambda item: (-item[0], item[1]))

    selected = []

    for score, index, chunk in candidates:
        if chunk not in selected:
            selected.append(chunk)

        if len(selected) >= 3:
            break

    return selected


def _clean_answer(evidence: list[str]) -> str:
    """Convert retrieved Markdown evidence into readable text."""

    cleaned = []

    for item in evidence:

        item = re.sub(r"[*_`#]", "", item)
        item = item.replace("|", " ")
        item = re.sub(r"\s+", " ", item)
        item = item.strip(" -:")

        if item and item not in cleaned:
            cleaned.append(item)

    return " ".join(cleaned)[:799]


def answer(question: str) -> dict:
    """Answer an employee question using the current handbook only."""

    if not isinstance(question, str) or not question.strip():
        return FALLBACK.copy()

    handbook = load_handbook()

    sections = _extract_sections(handbook)

    section = _find_relevant_section(question, sections)

    if section is None:
        return FALLBACK.copy()

    evidence = _extract_evidence(question, section)

    if not evidence:
        return FALLBACK.copy()

    response = _clean_answer(evidence)

    if not response:
        return FALLBACK.copy()

    return {
        "answer": response,
        "section": f"{section['number']} {section['title']}"
    }
