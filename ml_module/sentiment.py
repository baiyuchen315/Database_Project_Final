from __future__ import annotations

import re
from dataclasses import dataclass


_WORD_RE = re.compile(r"[A-Za-z']+")


POSITIVE = {
    "good",
    "great",
    "excellent",
    "amazing",
    "love",
    "like",
    "happy",
    "awesome",
    "wonderful",
    "fantastic",
    "positive",
}

NEGATIVE = {
    "bad",
    "terrible",
    "awful",
    "hate",
    "dislike",
    "sad",
    "horrible",
    "worst",
    "negative",
    "angry",
}


@dataclass(frozen=True)
class SentimentResult:
    score: float
    label: str
    analyzer: str = "lexicon_v1"


def analyze(text: str) -> SentimentResult:
    """
    Lightweight, dependency-free sentiment baseline.

    score: (pos - neg) / max(1, pos + neg)  -> in [-1, 1]
    label: positive / neutral / negative (thresholds +/-0.2)
    """
    tokens = [t.lower() for t in _WORD_RE.findall(text or "")]
    pos = sum(1 for t in tokens if t in POSITIVE)
    neg = sum(1 for t in tokens if t in NEGATIVE)
    denom = max(1, pos + neg)
    score = (pos - neg) / denom

    if score >= 0.2:
        label = "positive"
    elif score <= -0.2:
        label = "negative"
    else:
        label = "neutral"

    return SentimentResult(score=float(score), label=label)


