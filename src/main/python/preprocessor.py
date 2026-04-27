"""
Text preprocessing utilities for the AEO classifier.
"""

import re
import html
from typing import List, Optional


def clean_ai_response(text: str, max_chars: int = 3000) -> str:
    """Strip HTML entities, normalize whitespace, and truncate."""
    if not text:
        return ""
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_chars:
        text = text[:max_chars]
    return text


def build_composite_text(
    query: str,
    ai_response: str,
    url_context: Optional[str] = None,
    max_response_chars: int = 2000,
) -> str:
    """Construct the composite text used for embedding.

    Format: "Query: {query} | Response: {ai_response_snippet} [| URL Context: {context}]"
    """
    response_snippet = clean_ai_response(ai_response, max_chars=max_response_chars)

    parts = [f"Query: {query}", f"Response: {response_snippet}"]
    if url_context:
        parts.append(f"URL Context: {url_context[:500]}")

    return " | ".join(parts)


def detect_price_sensitivity(query: str, ai_response: str = "") -> str:
    """Classify price sensitivity from query and AI response text.

    Returns: "budget", "mid-range", or "premium"
    """
    text = f"{query} {ai_response}".lower()

    budget_keywords = [
        "affordable", "cheap", "budget", "under 50", "under 100",
        "under £50", "under £100", "low cost", "value", "economical",
        "inexpensive", "bargain", "save money",
    ]
    premium_keywords = [
        "premium", "luxury", "high-end", "top-tier", "elite",
        "professional", "pro ", "collector", "limited edition",
        "exclusive", "designer", "kangaroo leather", "handcrafted",
    ]

    budget_count = sum(1 for kw in budget_keywords if kw in text)
    premium_count = sum(1 for kw in premium_keywords if kw in text)

    if budget_count > premium_count and budget_count > 0:
        return "budget"
    elif premium_count > budget_count and premium_count > 0:
        return "premium"
    return "mid-range"


def extract_brands(brand_str: str) -> List[str]:
    """Parse comma-separated brand string into a clean list."""
    if not brand_str or str(brand_str) == "nan":
        return []
    return [b.strip() for b in str(brand_str).split(",") if b.strip()]


def estimate_recommendation_strength(ai_response: str) -> str:
    """Estimate how strongly the AI recommends products.

    Returns: "strong", "moderate", or "weak"
    """
    text = ai_response.lower()

    strong_signals = [
        "my top pick", "top pick", "i recommend", "best choice",
        "highly recommend", "strongly recommend", "go for",
        "best option", "number one", "#1", "our top",
    ]
    weak_signals = [
        "another option", "you might also", "alternatively",
        "consider", "if you prefer", "some people like",
        "other options", "budget option",
    ]

    strong_count = sum(1 for s in strong_signals if s in text)
    weak_count = sum(1 for s in weak_signals if s in text)

    if strong_count >= 2:
        return "strong"
    elif weak_count > strong_count:
        return "weak"
    return "moderate"
