"""
Brand analysis utilities: visibility scoring, gap detection, competitor comparison.
"""

import re
from collections import Counter, defaultdict
from typing import List, Dict, Tuple, Optional

import pandas as pd


def compute_brand_visibility(brand: str, data_df: pd.DataFrame) -> Dict:
    """Compute visibility score and stats for a brand across the dataset.

    Returns:
        {
            "brand": str,
            "mention_count": int,
            "url_count": int (unique URLs mentioning this brand),
            "total_urls": int,
            "visibility_ratio": float (url_count / total_urls),
            "queries": list of unique queries where brand appears,
            "domains": list of unique domains where brand appears,
            "avg_position": float (avg position of brand in ai_response),
        }
    """
    brand_lower = brand.lower()
    total_urls = len(data_df)

    matching_rows = data_df[
        data_df["brand_list"].apply(
            lambda brands: any(b.lower() == brand_lower for b in brands)
        )
    ]

    url_count = len(matching_rows)
    queries = matching_rows["query"].unique().tolist()
    domains = matching_rows["domain"].unique().tolist()

    # Compute average position of brand mention in AI response
    positions = []
    for _, row in matching_rows.iterrows():
        resp = row["ai_response"].lower()
        pos = resp.find(brand_lower)
        if pos >= 0:
            # Normalize to 0-1 (0 = start, 1 = end)
            positions.append(pos / max(len(resp), 1))

    avg_position = sum(positions) / len(positions) if positions else 1.0

    return {
        "brand": brand,
        "mention_count": url_count,
        "url_count": url_count,
        "total_urls": total_urls,
        "visibility_ratio": round(url_count / total_urls, 4) if total_urls > 0 else 0,
        "queries": queries,
        "query_count": len(queries),
        "domains": domains,
        "domain_count": len(domains),
        "avg_position": round(avg_position, 4),
    }


def find_brand_gaps(
    brand: str,
    data_df: pd.DataFrame,
    classified_intents: Optional[List[List[Dict]]] = None,
) -> List[Dict]:
    """Find queries/URLs where a brand should appear but doesn't.

    A "gap" is a URL where:
    - The query is about a product category the brand sells
    - Other competing brands ARE mentioned
    - But this brand is NOT mentioned

    Returns list of gap opportunities.
    """
    brand_lower = brand.lower()

    # Find queries where brand IS mentioned
    brand_queries = set()
    for _, row in data_df.iterrows():
        if any(b.lower() == brand_lower for b in row["brand_list"]):
            brand_queries.add(row["query"])

    # Find gaps: same or similar queries where brand is NOT mentioned
    gaps = []
    for _, row in data_df.iterrows():
        is_mentioned = any(b.lower() == brand_lower for b in row["brand_list"])
        if is_mentioned:
            continue

        # Check if any of this row's query words overlap with brand's queries
        query_words = set(row["query"].lower().split())
        for bq in brand_queries:
            bq_words = set(bq.lower().split())
            overlap = query_words & bq_words
            # If >40% word overlap, it's a similar query
            if len(overlap) / max(len(query_words), 1) > 0.4:
                gaps.append({
                    "url": row["url"],
                    "domain": row["domain"],
                    "query": row["query"],
                    "similar_brand_query": bq,
                    "competing_brands": row["brand_list"],
                    "word_overlap": list(overlap),
                })
                break

    return gaps


def compare_brands(
    brand_a: str,
    brand_b: str,
    data_df: pd.DataFrame,
) -> Dict:
    """Side-by-side comparison of two brands."""
    vis_a = compute_brand_visibility(brand_a, data_df)
    vis_b = compute_brand_visibility(brand_b, data_df)

    # Find shared and unique queries
    queries_a = set(vis_a["queries"])
    queries_b = set(vis_b["queries"])

    return {
        "brand_a": vis_a,
        "brand_b": vis_b,
        "shared_queries": list(queries_a & queries_b),
        "unique_to_a": list(queries_a - queries_b),
        "unique_to_b": list(queries_b - queries_a),
        "co_occurrence_count": len(queries_a & queries_b),
    }


def get_top_brands(data_df: pd.DataFrame, top_n: int = 20) -> List[Dict]:
    """Get the most mentioned brands with their visibility stats."""
    brand_counter = Counter()
    for brands in data_df["brand_list"]:
        brand_counter.update(b.lower() for b in brands)

    # Deduplicate case variants (keep the most common casing)
    brand_casing = {}
    for brands in data_df["brand_list"]:
        for b in brands:
            lower = b.lower()
            if lower not in brand_casing:
                brand_casing[lower] = Counter()
            brand_casing[lower][b] += 1

    results = []
    for brand_lower, count in brand_counter.most_common(top_n):
        # Use the most common casing
        display_name = brand_casing[brand_lower].most_common(1)[0][0]
        vis = compute_brand_visibility(display_name, data_df)
        results.append(vis)

    return results


def get_brand_intent_distribution(
    brand: str,
    data_df: pd.DataFrame,
    classified_intents: List[List[Dict]],
) -> Dict[str, int]:
    """Get distribution of purchase intents for a specific brand's URLs.

    Args:
        brand: brand name
        data_df: main dataset
        classified_intents: list of intent results per row (same order as data_df)

    Returns:
        {intent_path: count}
    """
    brand_lower = brand.lower()
    intent_counter = Counter()

    for i, (_, row) in enumerate(data_df.iterrows()):
        if any(b.lower() == brand_lower for b in row["brand_list"]):
            if i < len(classified_intents):
                for intent in classified_intents[i]:
                    intent_counter[intent["full_path"]] += 1

    return dict(intent_counter.most_common())
