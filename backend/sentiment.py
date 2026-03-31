import re
from collections import Counter
from typing import Any, Dict, List, Tuple

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


_URL_RE = re.compile(r"(https?://\S+)|(www\.\S+)", re.IGNORECASE)
_NON_ALPHA_RE = re.compile(r"[^a-zA-Z']+")

# Lightweight keyword extraction. This avoids adding heavy NLP deps.
_STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "but",
    "by",
    "for",
    "if",
    "in",
    "into",
    "is",
    "it",
    "no",
    "not",
    "of",
    "on",
    "or",
    "such",
    "that",
    "the",
    "their",
    "then",
    "there",
    "these",
    "they",
    "this",
    "to",
    "was",
    "will",
    "with",
    "you",
    "your",
}


def _clean_text(text: str) -> str:
    text = text or ""
    text = _URL_RE.sub(" ", text)
    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _tokenize_for_keywords(text: str) -> List[str]:
    text = text.lower()
    tokens = _NON_ALPHA_RE.split(text)
    return [t for t in tokens if len(t) >= 3 and t not in _STOPWORDS]


def _sentiment_category(compound: float) -> str:
    if compound >= 0.05:
        return "positive"
    if compound <= -0.05:
        return "negative"
    return "neutral"


def analyze_sentiments(comments: List[str], *, top_keywords: int = 15) -> Dict[str, Any]:
    """
    Returns aggregated sentiment, a mood score in [-1, 1], and commonly mentioned keywords.
    """
    analyzer = SentimentIntensityAnalyzer()

    cleaned = [_clean_text(c) for c in comments]
    scored: List[Tuple[str, float, str]] = []

    for text in cleaned:
        scores = analyzer.polarity_scores(text)
        compound = float(scores["compound"])
        scored.append((text, compound, _sentiment_category(compound)))

    if not scored:
        raise ValueError("No comments to analyze.")

    counts = Counter(cat for _, _, cat in scored)
    total = sum(counts.values()) or 1

    def _pct(n: int) -> float:
        return round((n / total) * 100.0, 2)

    mood_score = round(sum(compound for _, compound, _ in scored) / total, 4)

    # Keywords across all comments
    kw_counter = Counter()
    for text, _, _ in scored:
        kw_counter.update(_tokenize_for_keywords(text))

    keywords = [
        {"word": w, "count": int(c)}
        for (w, c) in kw_counter.most_common(top_keywords)
    ]

    # Pick a few representative samples by strength.
    by_category: Dict[str, List[Tuple[str, float]]] = {"positive": [], "neutral": [], "negative": []}
    for text, compound, cat in scored:
        by_category[cat].append((text, compound))

    def _pick_samples(cat: str, k: int = 3) -> List[Dict[str, str]]:
        items = by_category[cat]
        # Sort by magnitude; then category ordering stability.
        items_sorted = sorted(items, key=lambda x: abs(x[1]), reverse=True)
        picked = items_sorted[:k]
        return [{"text": t, "sentiment": cat} for (t, _) in picked if t]

    sample_comments: List[Dict[str, str]] = []
    sample_comments.extend(_pick_samples("positive", 3))
    sample_comments.extend(_pick_samples("neutral", 2))
    sample_comments.extend(_pick_samples("negative", 3))

    # Ensure stable response size even if some categories are missing.
    if len(sample_comments) < 8:
        # Add more from remaining strongest comments.
        remaining = sorted(scored, key=lambda x: abs(x[1]), reverse=True)
        existing = {c["text"] for c in sample_comments}
        for text, _, cat in remaining:
            if text and text not in existing:
                sample_comments.append({"text": text, "sentiment": cat})
                if len(sample_comments) >= 10:
                    break

    response = {
        "sentiments": {
            "positive": {"count": counts.get("positive", 0), "percent": _pct(counts.get("positive", 0))},
            "neutral": {"count": counts.get("neutral", 0), "percent": _pct(counts.get("neutral", 0))},
            "negative": {"count": counts.get("negative", 0), "percent": _pct(counts.get("negative", 0))},
        },
        "moodScore": mood_score,
        "keywords": keywords,
        "sampleComments": sample_comments[:10],
        "commentCount": total,
    }

    return response

