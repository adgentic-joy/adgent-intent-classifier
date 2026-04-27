"""
Data loading and taxonomy parsing utilities.
"""

import html
import pandas as pd
from pathlib import Path
from typing import List, Dict, Optional

import os
from datetime import datetime

from config import DATA_DIR, CLASSIFIED_URLS_DIR, TAXONOMY_TSV_PATH


def _clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Clean a raw data CSV DataFrame (shared logic)."""
    df["ai_response"] = df["ai_response"].apply(
        lambda x: html.unescape(str(x)) if pd.notna(x) else ""
    )
    df["brand_list"] = df["brand_mentions"].apply(
        lambda x: [b.strip() for b in str(x).split(",") if b.strip()] if pd.notna(x) else []
    )
    return df


def list_domains() -> List[str]:
    """Discover available data domains by scanning DATA_DIR for folders with sample.csv."""
    if not DATA_DIR.exists():
        return []
    return sorted(
        d.name for d in DATA_DIR.iterdir()
        if d.is_dir() and (d / "sample.csv").exists()
    )


def load_domain_data(domain: Optional[str] = None) -> pd.DataFrame:
    """Load data for one domain or all domains (concatenated).

    Args:
        domain: Domain name (e.g. 'basketball', 'travel').
                None = load and concatenate all domains.

    Returns:
        DataFrame with a 'source_domain' column identifying the data domain.
    """
    if domain:
        csv_path = DATA_DIR / domain / "sample.csv"
        if not csv_path.exists():
            raise FileNotFoundError(f"No data found for domain '{domain}' at {csv_path}")
        df = pd.read_csv(csv_path)
        df["source_domain"] = domain
        return _clean_dataframe(df)

    # Load all domains
    domains = list_domains()
    if not domains:
        raise FileNotFoundError(f"No domain data found in {DATA_DIR}")

    frames = []
    for d in domains:
        csv_path = DATA_DIR / d / "sample.csv"
        df = pd.read_csv(csv_path)
        df["source_domain"] = d
        frames.append(df)

    combined = pd.concat(frames, ignore_index=True)
    return _clean_dataframe(combined)


def load_csv(path: Optional[Path] = None) -> pd.DataFrame:
    """Backward-compatible loader. Loads all domains by default."""
    if path and Path(path).is_file():
        df = pd.read_csv(path)
        return _clean_dataframe(df)
    return load_domain_data(domain=None)


def load_taxonomy(path: Optional[Path] = None) -> pd.DataFrame:
    """Load the IAB taxonomy TSV."""
    path = path or TAXONOMY_TSV_PATH
    df = pd.read_csv(path, sep="\t", header=0)

    # The first column is unnamed (empty header), rename it
    cols = df.columns.tolist()
    cols[0] = "row_num"
    df.columns = cols

    # Rename columns for clarity
    rename_map = {
        "Unique ID": "unique_id",
        "Parent ID": "parent_id",
        "Condensed Name (1st, 2nd, Last Tier)": "condensed_name",
        "Tier 1": "tier1",
        "Tier 2": "tier2",
        "Tier 3": "tier3",
        "Tier 4": "tier4",
        "Tier 5": "tier5",
        "Tier 6": "tier6",
        "*Extension Notes": "extension_notes",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})

    return df


def get_purchase_intent_categories(taxonomy_df: Optional[pd.DataFrame] = None) -> List[Dict]:
    """Extract all Purchase Intent categories with their full hierarchical paths."""
    if taxonomy_df is None:
        taxonomy_df = load_taxonomy()

    # Filter to Purchase Intent rows only
    pi_df = taxonomy_df[
        taxonomy_df["tier1"].astype(str).str.startswith("Purchase Intent")
    ].copy()

    categories = []
    for _, row in pi_df.iterrows():
        # Build full path from tier columns
        tiers = []
        for col in ["tier1", "tier2", "tier3", "tier4", "tier5", "tier6"]:
            if col in row and pd.notna(row[col]) and str(row[col]).strip():
                tiers.append(str(row[col]).strip())

        full_path = " > ".join(tiers)

        categories.append({
            "unique_id": row.get("unique_id", ""),
            "parent_id": row.get("parent_id", ""),
            "full_path": full_path,
            "tier1": tiers[0] if len(tiers) > 0 else "",
            "tier2": tiers[1] if len(tiers) > 1 else "",
            "tier3": tiers[2] if len(tiers) > 2 else "",
            "tier4": tiers[3] if len(tiers) > 3 else "",
            "tier5": tiers[4] if len(tiers) > 4 else "",
            "tier6": tiers[5] if len(tiers) > 5 else "",
            "depth": len(tiers),
        })

    return categories


def get_taxonomy_paths(taxonomy_df: Optional[pd.DataFrame] = None) -> List[str]:
    """Get just the full path strings for all Purchase Intent categories."""
    categories = get_purchase_intent_categories(taxonomy_df)
    return [cat["full_path"] for cat in categories]


def get_unique_queries(data_df: Optional[pd.DataFrame] = None) -> List[str]:
    """Get unique user queries from the dataset."""
    if data_df is None:
        data_df = load_csv()
    return data_df["query"].unique().tolist()


def get_unique_domains(data_df: Optional[pd.DataFrame] = None) -> List[str]:
    """Get unique website domains from the dataset."""
    if data_df is None:
        data_df = load_csv()
    return sorted(data_df["domain"].unique().tolist())


def get_all_brands(data_df: Optional[pd.DataFrame] = None) -> List[str]:
    """Get all unique brands mentioned across the dataset."""
    if data_df is None:
        data_df = load_csv()
    all_brands = set()
    for brands in data_df["brand_list"]:
        all_brands.update(brands)
    return sorted(all_brands)


# ---------------------------------------------------------------------------
# Classified results persistence (per-domain CSV)
# ---------------------------------------------------------------------------

def _classified_csv_path(domain: str) -> Path:
    """Path to a domain's classified results CSV."""
    return CLASSIFIED_URLS_DIR / domain / "classified.csv"


def has_classified_results(domain: str) -> bool:
    """Check if classified results exist on disk for a domain."""
    return _classified_csv_path(domain).exists()


def classified_results_info(domain: str) -> Dict:
    """Get metadata about a domain's classified results file.

    Returns:
        {"exists": bool, "row_count": int, "modified": datetime|None}
    """
    path = _classified_csv_path(domain)
    if not path.exists():
        return {"exists": False, "row_count": 0, "modified": None}

    stat = path.stat()
    # Count rows (subtract 1 for header)
    with open(path, "r") as f:
        row_count = sum(1 for _ in f) - 1

    return {
        "exists": True,
        "row_count": max(row_count, 0),
        "modified": datetime.fromtimestamp(stat.st_mtime),
    }


def save_classified_results(domain: str, results_df: pd.DataFrame) -> Path:
    """Save classified results DataFrame to disk.

    Args:
        domain: Data domain name (e.g. 'basketball').
        results_df: DataFrame with columns matching the classified CSV format.

    Returns:
        Path to the saved CSV.
    """
    path = _classified_csv_path(domain)
    path.parent.mkdir(parents=True, exist_ok=True)
    results_df.to_csv(path, index=False)
    return path


def load_classified_results(domain: Optional[str] = None) -> Optional[pd.DataFrame]:
    """Load classified results from disk.

    Args:
        domain: Domain name, or None to load all domains (concatenated).

    Returns:
        DataFrame with classified results, or None if no results exist.
    """
    if domain:
        path = _classified_csv_path(domain)
        if not path.exists():
            return None
        df = pd.read_csv(path)
        if "source_domain" not in df.columns:
            df["source_domain"] = domain
        return df

    # Load all domains
    domains = list_domains()
    frames = []
    for d in domains:
        path = _classified_csv_path(d)
        if path.exists():
            df = pd.read_csv(path)
            if "source_domain" not in df.columns:
                df["source_domain"] = d
            frames.append(df)

    if not frames:
        return None

    return pd.concat(frames, ignore_index=True)
