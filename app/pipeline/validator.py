from dataclasses import dataclass
from typing import List
import re

MIN_LENGTH = 10
MAX_LENGTH = 120

BANNED_WORDS = [
    "scam",
    "miracle",
    "guaranteed",
    "cure",
    "free",
    "secret",
    "instant",
]

TOPIC_STOPWORDS = {
    "the",
    "a",
    "an",
    "of",
    "for",
    "and",
    "to",
    "in",
    "on",
    "with",
}


@dataclass
class ValidationResult:
    passed: bool
    reasons: List[str]


def extract_topic_keywords(topic: str) -> List[str]:
    """
    Extract simple keywords from the topic:
    - lowercase
    - alphanumeric tokens
    - filter out common stopwords
    """
    tokens = re.findall(r"[a-zA-Z0-9]+", topic.lower())
    return [t for t in tokens if t not in TOPIC_STOPWORDS]


def validate_variant(text: str, topic: str) -> ValidationResult:
    """
    Apply all validation rules to a single variant.
    Returns whether it passed and human-readable rejection reasons.
    """
    reasons: List[str] = []

    candidate = text.strip()
    length = len(candidate)

    if length < MIN_LENGTH:
        reasons.append(f"Too short (< {MIN_LENGTH} characters)")
    elif length > MAX_LENGTH:
        reasons.append(f"Too long (> {MAX_LENGTH} characters)")

    lower = candidate.lower()
    banned_found: List[str] = []
    for word in BANNED_WORDS:
        if re.search(rf"\b{re.escape(word)}\b", lower):
            banned_found.append(word)

    if banned_found:
        unique_sorted = sorted(set(banned_found))
        reasons.append("Contains banned words: " + ", ".join(unique_sorted))

    keywords = extract_topic_keywords(topic)
    if keywords:
        if not any(
            re.search(rf"\b{re.escape(kw)}\b", lower) for kw in keywords
        ):
            reasons.append("Does not contain any keyword from topic")

    passed = len(reasons) == 0
    return ValidationResult(passed=passed, reasons=reasons)
