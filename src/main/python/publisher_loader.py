"""
Publisher data loading, deduplication, and URL context cache management.

Handles two CSV sources:
  - top_ai_traffic_by_publisher_domain.csv       (18 premium publishers)
  - ai_traffic_by_country_publisher_and_platform.csv  (1991 rows, 396 unique domains)

URL contexts fetched via Gemini are cached in publisher_contexts.json.
"""

import json
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional

from config import (
    PUBLISHER_TOP_CSV,
    PUBLISHER_FULL_CSV,
    PUBLISHER_CONTEXTS_FILE,
)


# ---------------------------------------------------------------------------
# CSV Loading
# ---------------------------------------------------------------------------

def load_top_publishers() -> pd.DataFrame:
    """Load the 18-row premium publisher CSV (top AI traffic by domain)."""
    if not PUBLISHER_TOP_CSV.exists():
        return pd.DataFrame()
    df = pd.read_csv(PUBLISHER_TOP_CSV)
    # Normalise numeric columns that may have comma-formatted numbers
    for col in ["Total Requests", "AI-Traffic T6Ms"]:
        if col in df.columns:
            df[col] = (
                df[col]
                .astype(str)
                .str.replace(",", "", regex=False)
                .str.replace('"', "", regex=False)
                .apply(pd.to_numeric, errors="coerce")
            )
    if "eCPM" in df.columns:
        df["eCPM"] = pd.to_numeric(df["eCPM"], errors="coerce")
    return df


def load_full_publisher_data() -> pd.DataFrame:
    """Load the full 1991-row publisher CSV with IAB categories."""
    if not PUBLISHER_FULL_CSV.exists():
        return pd.DataFrame()
    df = pd.read_csv(PUBLISHER_FULL_CSV)
    for col in ["Total Requests"]:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col].astype(str).str.replace(",", "", regex=False),
                errors="coerce",
            )
    if "eCPM" in df.columns:
        df["eCPM"] = pd.to_numeric(df["eCPM"], errors="coerce")
    return df


# ---------------------------------------------------------------------------
# Deduplication
# ---------------------------------------------------------------------------

def get_unique_publisher_urls(include_full: bool = True) -> List[str]:
    """Get deduplicated sorted list of unique publisher pageURLs.

    Args:
        include_full: If True, include URLs from the full CSV (396 unique).
                      If False, only return top publishers (18 unique).
    """
    urls = set()
    top_df = load_top_publishers()
    if not top_df.empty:
        urls.update(top_df["pageURL"].dropna().unique())
    if include_full:
        full_df = load_full_publisher_data()
        if not full_df.empty:
            urls.update(full_df["pageURL"].dropna().unique())
    return sorted(urls)


def _top_publisher_set() -> set:
    """Return set of pageURLs from the premium (top) CSV."""
    top_df = load_top_publishers()
    if top_df.empty:
        return set()
    return set(top_df["pageURL"].dropna().unique())


# ---------------------------------------------------------------------------
# Metadata Aggregation
# ---------------------------------------------------------------------------

def get_publisher_metadata(page_url: str) -> Dict:
    """Aggregate metadata for a single publisher URL across all CSV rows.

    Returns dict with: countries, platforms, iab_categories,
    total_requests_max, ecpm_max, is_premium.
    """
    full_df = load_full_publisher_data()
    top_set = _top_publisher_set()

    meta: Dict = {
        "page_url": page_url,
        "countries": [],
        "platforms": [],
        "iab_categories": [],
        "total_requests_max": 0,
        "ecpm_max": 0.0,
        "is_premium": page_url in top_set,
    }

    if full_df.empty:
        return meta

    rows = full_df[full_df["pageURL"] == page_url]
    if rows.empty:
        # May only exist in the top CSV
        top_df = load_top_publishers()
        rows = top_df[top_df["pageURL"] == page_url] if not top_df.empty else pd.DataFrame()
        if rows.empty:
            return meta

    meta["countries"] = sorted(rows["Country"].dropna().unique().tolist()) if "Country" in rows.columns else []
    meta["platforms"] = sorted(rows["Platform"].dropna().unique().tolist()) if "Platform" in rows.columns else []
    if "IAB Publisher Domain Category" in rows.columns:
        meta["iab_categories"] = sorted(rows["IAB Publisher Domain Category"].dropna().unique().tolist())
    if "Total Requests" in rows.columns:
        meta["total_requests_max"] = int(rows["Total Requests"].max()) if not rows["Total Requests"].isna().all() else 0
    if "eCPM" in rows.columns:
        meta["ecpm_max"] = float(rows["eCPM"].max()) if not rows["eCPM"].isna().all() else 0.0

    return meta


def get_all_publisher_metadata() -> Dict[str, Dict]:
    """Get metadata for all unique publishers keyed by pageURL."""
    urls = get_unique_publisher_urls(include_full=True)
    return {url: get_publisher_metadata(url) for url in urls}


# ---------------------------------------------------------------------------
# URL Context Cache
# ---------------------------------------------------------------------------

def load_publisher_contexts() -> Dict[str, Optional[str]]:
    """Load the cached URL context JSON file.

    Returns dict mapping pageURL -> context string (or None if fetch failed).
    """
    if not PUBLISHER_CONTEXTS_FILE.exists():
        return {}
    with open(PUBLISHER_CONTEXTS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_publisher_contexts(contexts: Dict[str, Optional[str]]) -> Path:
    """Merge new contexts into existing cache and save.

    Existing non-None entries are NOT overwritten.
    Returns path to saved JSON.
    """
    existing = load_publisher_contexts()
    for url, ctx in contexts.items():
        # Only overwrite if entry is missing or was previously None
        if url not in existing or existing[url] is None:
            existing[url] = ctx
    PUBLISHER_CONTEXTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(PUBLISHER_CONTEXTS_FILE, "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2, ensure_ascii=False)
    return PUBLISHER_CONTEXTS_FILE


def get_unfetched_publishers(
    target_urls: Optional[List[str]] = None,
) -> List[str]:
    """Return publisher URLs that have not yet been successfully fetched.

    Args:
        target_urls: Specific URLs to check. None = all unique publishers.
    """
    if target_urls is None:
        target_urls = get_unique_publisher_urls(include_full=True)
    cached = load_publisher_contexts()
    return [url for url in target_urls if url not in cached or cached[url] is None]


# ---------------------------------------------------------------------------
# Composite Text for Embedding
# ---------------------------------------------------------------------------

def build_publisher_composite_text(page_url: str, url_context: str) -> str:
    """Build composite text for embedding a publisher.

    Format: "Publisher: {page_url} | Content: {url_context}"
    """
    ctx = (url_context or "").strip()
    if not ctx:
        ctx = page_url  # fallback: just the domain name
    return f"Publisher: {page_url} | Content: {ctx}"


# ---------------------------------------------------------------------------
# Filter Options (for UI)
# ---------------------------------------------------------------------------

def get_publisher_filter_options() -> Dict:
    """Get available filter option lists for the dashboard UI."""
    full_df = load_full_publisher_data()
    if full_df.empty:
        return {"countries": [], "platforms": [], "iab_categories": []}
    countries = sorted(full_df["Country"].dropna().unique().tolist()) if "Country" in full_df.columns else []
    platforms = sorted(full_df["Platform"].dropna().unique().tolist()) if "Platform" in full_df.columns else []
    iab_cats = (
        sorted(full_df["IAB Publisher Domain Category"].dropna().unique().tolist())
        if "IAB Publisher Domain Category" in full_df.columns
        else []
    )
    return {"countries": countries, "platforms": platforms, "iab_categories": iab_cats}
