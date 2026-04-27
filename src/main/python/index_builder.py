"""
Build FAISS indices for all 3 embedding tiers.

Two-phase incremental build:
  Phase 1 (Embed):   Compute per-domain embeddings → saved as .npz
  Phase 2 (Index):   Combine all .npz → build unified FAISS index

Taxonomy indices are domain-independent (864 IAB categories) and only rebuilt
when missing or explicitly forced.

Usage:
  python index_builder.py                              # Embed new/changed domains, rebuild FAISS
  python index_builder.py --domain travel              # Embed travel only, rebuild FAISS
  python index_builder.py --domain basketball --force  # Re-embed basketball, rebuild FAISS
  python index_builder.py --rebuild-index              # Rebuild FAISS from cached .npz (zero API cost)
  python index_builder.py --tiers genai --domain travel  # Tier + domain specific
  python index_builder.py --force-taxonomy             # Force rebuild taxonomy indices
  python index_builder.py --migrate                    # One-time: convert existing vectors.npy → .npz
"""

import json
import pickle
import sys
from pathlib import Path
from typing import List, Optional

import numpy as np

from config import (
    DATA_DIR,
    TFIDF_INDEX_DIR,
    SENTENCE_TRANSFORMER_INDEX_DIR,
    GENAI_INDEX_DIR,
    GEMINI_API_KEY,
    TIER_INDEX_DIRS,
)
from data_loader import load_domain_data, load_taxonomy, get_purchase_intent_categories, list_domains
from preprocessor import build_composite_text
from embedding_engine import TFIDFEmbedder, SentenceTransformerEmbedder, GoogleGenAIEmbedder
from faiss_index import FAISSIndex
from domain_embeddings import (
    save_domain_embeddings,
    load_domain_embeddings,
    combine_all_domain_embeddings,
    compute_data_hash,
    is_domain_stale,
    list_embedded_domains,
)


VALID_TIERS = ["tfidf", "sentence_transformer", "genai"]


# ---------------------------------------------------------------------------
# Taxonomy helpers (domain-independent)
# ---------------------------------------------------------------------------

def _taxonomy_exists(index_dir: Path) -> bool:
    """Check if taxonomy FAISS index exists."""
    taxonomy_dir = index_dir / "taxonomy"
    return taxonomy_dir.exists() and any(taxonomy_dir.iterdir())


def _build_taxonomy_metadata(categories):
    """Build metadata dicts for taxonomy categories."""
    return [
        {
            "unique_id": cat["unique_id"],
            "full_path": cat["full_path"],
            "tier1": cat["tier1"],
            "tier2": cat["tier2"],
            "tier3": cat["tier3"],
            "depth": cat["depth"],
        }
        for cat in categories
    ]


def _build_url_metadata(data_df):
    """Build metadata dicts for URL/response entries, including source_domain."""
    metadata = []
    for _, row in data_df.iterrows():
        metadata.append({
            "url": row["url"],
            "domain": row["domain"],
            "query": row["query"],
            "brand_mentions": row["brand_mentions"],
            "category": row["category"],
            "source_domain": row.get("source_domain", "unknown"),
        })
    return metadata


# ---------------------------------------------------------------------------
# Taxonomy builders (one-time, domain-independent)
# ---------------------------------------------------------------------------

def build_tfidf_taxonomy(taxonomy_paths, taxonomy_metadata):
    """Build TF-IDF taxonomy index and save fitted vectorizer."""
    print("\n=== Building TF-IDF Taxonomy Index ===")
    embedder = TFIDFEmbedder(max_features=1000)
    embedder.fit(taxonomy_paths)
    print(f"  TF-IDF vocabulary size: {embedder.dimension}")

    vectors = embedder.embed_batch(taxonomy_paths)
    index = FAISSIndex(dimension=vectors.shape[1])
    index.build_index(vectors, taxonomy_metadata)
    index.save(TFIDF_INDEX_DIR / "taxonomy")
    print(f"  Taxonomy index: {index.size} vectors, dim={vectors.shape[1]}")

    with open(TFIDF_INDEX_DIR / "vectorizer.pkl", "wb") as f:
        pickle.dump(embedder.vectorizer, f)

    return embedder


def build_sentence_transformer_taxonomy(taxonomy_paths, taxonomy_metadata):
    """Build Sentence Transformer taxonomy index."""
    print("\n=== Building Sentence Transformer Taxonomy Index ===")
    embedder = SentenceTransformerEmbedder()

    vectors = embedder.embed_batch(taxonomy_paths)
    index = FAISSIndex(dimension=embedder.dimension)
    index.build_index(vectors, taxonomy_metadata)
    index.save(SENTENCE_TRANSFORMER_INDEX_DIR / "taxonomy")
    print(f"  Taxonomy index: {index.size} vectors, dim={embedder.dimension}")

    return embedder


def build_genai_taxonomy(taxonomy_paths, taxonomy_metadata):
    """Build Google GenAI taxonomy index."""
    print("\n=== Building Google GenAI Taxonomy Index ===")
    if not GEMINI_API_KEY:
        print("  SKIPPED: GEMINI_API_KEY not set.")
        return None

    embedder = GoogleGenAIEmbedder()
    print(f"  Embedding {len(taxonomy_paths)} taxonomy paths...")
    vectors = embedder.embed_batch(taxonomy_paths)
    index = FAISSIndex(dimension=embedder.dimension)
    index.build_index(vectors, taxonomy_metadata)
    index.save(GENAI_INDEX_DIR / "taxonomy")
    print(f"  Taxonomy index: {index.size} vectors, dim={embedder.dimension}")

    return embedder


# ---------------------------------------------------------------------------
# Phase 1: Per-domain embedding
# ---------------------------------------------------------------------------

def _get_tfidf_embedder() -> Optional[TFIDFEmbedder]:
    """Load TF-IDF embedder from saved vectorizer."""
    vec_path = TFIDF_INDEX_DIR / "vectorizer.pkl"
    if not vec_path.exists():
        return None
    embedder = TFIDFEmbedder()
    with open(vec_path, "rb") as f:
        embedder.vectorizer = pickle.load(f)
    embedder.is_fitted = True
    embedder.dimension = len(embedder.vectorizer.vocabulary_)
    return embedder


def embed_domain_for_tier(
    domain: str,
    tier_name: str,
    force: bool = False,
) -> bool:
    """Compute and cache embeddings for a single domain+tier.

    Returns True if embeddings were (re)computed, False if cache was used.
    """
    tier_dir = TIER_INDEX_DIRS[tier_name]
    csv_path = DATA_DIR / domain / "sample.csv"
    current_hash = compute_data_hash(csv_path)

    if not force and not is_domain_stale(tier_dir, domain, current_hash):
        print(f"  [{tier_name}/{domain}] Embeddings up-to-date — SKIPPING")
        return False

    print(f"  [{tier_name}/{domain}] Computing embeddings...")

    # Load domain data
    data_df = load_domain_data(domain)
    composite_texts = [
        build_composite_text(row["query"], row["ai_response"])
        for _, row in data_df.iterrows()
    ]
    metadata = _build_url_metadata(data_df)

    # Get embedder
    if tier_name == "tfidf":
        embedder = _get_tfidf_embedder()
        if embedder is None:
            print(f"  [{tier_name}/{domain}] SKIPPED: No fitted vectorizer. Build taxonomy first.")
            return False
    elif tier_name == "sentence_transformer":
        embedder = SentenceTransformerEmbedder()
    elif tier_name == "genai":
        if not GEMINI_API_KEY:
            print(f"  [{tier_name}/{domain}] SKIPPED: GEMINI_API_KEY not set.")
            return False
        embedder = GoogleGenAIEmbedder()
    else:
        return False

    # Compute embeddings
    vectors = embedder.embed_batch(composite_texts)
    print(f"    {vectors.shape[0]} vectors, dim={vectors.shape[1]}")

    # Save as .npz
    save_domain_embeddings(tier_dir, domain, vectors, metadata, current_hash)
    print(f"    Saved → {tier_dir / 'embeddings' / f'{domain}.npz'}")
    return True


# ---------------------------------------------------------------------------
# Phase 2: Rebuild FAISS url_response index from cached .npz
# ---------------------------------------------------------------------------

def rebuild_url_response_index(tier_name: str):
    """Rebuild a tier's url_response FAISS index from all cached .npz files."""
    tier_dir = TIER_INDEX_DIRS[tier_name]

    domains = list_embedded_domains(tier_dir)
    if not domains:
        print(f"  [{tier_name}] No cached embeddings found — skipping url_response rebuild")
        return

    print(f"  [{tier_name}] Rebuilding url_response index from domains: {domains}")

    vectors, metadata = combine_all_domain_embeddings(tier_dir)
    index = FAISSIndex(dimension=vectors.shape[1])
    index.build_index(vectors, metadata)
    index.save(tier_dir / "url_response")
    print(f"  [{tier_name}] url_response index: {index.size} vectors, dim={vectors.shape[1]}")


# ---------------------------------------------------------------------------
# Main orchestrator
# ---------------------------------------------------------------------------

def build_indices(
    tiers: Optional[List[str]] = None,
    domains: Optional[List[str]] = None,
    force: bool = False,
    rebuild_index_only: bool = False,
    force_taxonomy: bool = False,
):
    """Build FAISS indices with incremental per-domain embedding.

    Args:
        tiers: Tier names to process. None = all.
        domains: Domain names to embed. None = all new/changed.
        force: Re-embed even if cached.
        rebuild_index_only: Skip embedding, just rebuild FAISS from cached .npz.
        force_taxonomy: Rebuild taxonomy indices even if they exist.
    """
    tiers = tiers or VALID_TIERS
    for t in tiers:
        if t not in VALID_TIERS:
            print(f"Unknown tier: '{t}'. Valid: {VALID_TIERS}")
            return

    available_domains = list_domains()
    if not available_domains:
        print(f"No domain data found in {DATA_DIR}")
        return

    target_domains = domains or available_domains
    for d in target_domains:
        if d not in available_domains:
            print(f"Unknown domain: '{d}'. Available: {available_domains}")
            return

    # --- Taxonomy Phase (domain-independent) ---
    if not rebuild_index_only:
        taxonomy_df = load_taxonomy()
        categories = get_purchase_intent_categories(taxonomy_df)
        taxonomy_paths = [cat["full_path"] for cat in categories]
        taxonomy_metadata = _build_taxonomy_metadata(categories)
        print(f"Taxonomy categories: {len(taxonomy_paths)}")

        for tier_name in tiers:
            tier_dir = TIER_INDEX_DIRS[tier_name]
            if force_taxonomy or not _taxonomy_exists(tier_dir):
                if tier_name == "tfidf":
                    build_tfidf_taxonomy(taxonomy_paths, taxonomy_metadata)
                elif tier_name == "sentence_transformer":
                    build_sentence_transformer_taxonomy(taxonomy_paths, taxonomy_metadata)
                elif tier_name == "genai":
                    build_genai_taxonomy(taxonomy_paths, taxonomy_metadata)
            else:
                print(f"  [{tier_name}] Taxonomy exists — skipping (use --force-taxonomy to rebuild)")

    # --- Phase 1: Per-domain embedding ---
    if not rebuild_index_only:
        print(f"\n--- Phase 1: Embedding domains {target_domains} ---")
        tiers_needing_rebuild = set()

        for tier_name in tiers:
            for domain in target_domains:
                computed = embed_domain_for_tier(domain, tier_name, force=force)
                if computed:
                    tiers_needing_rebuild.add(tier_name)
                else:
                    # Even if this domain was cached, we still need to rebuild
                    # if other domains were computed
                    pass

        # If nothing was recomputed but force was used, still rebuild
        if force:
            tiers_needing_rebuild = set(tiers)
    else:
        tiers_needing_rebuild = set(tiers)

    # --- Phase 2: Rebuild FAISS url_response indices ---
    # Always rebuild for tiers that had new embeddings, or if --rebuild-index
    rebuild_tiers = tiers_needing_rebuild if not rebuild_index_only else set(tiers)

    if rebuild_tiers:
        print(f"\n--- Phase 2: Rebuilding FAISS url_response indices for {sorted(rebuild_tiers)} ---")
        for tier_name in sorted(rebuild_tiers):
            rebuild_url_response_index(tier_name)

    print(f"\n=== Done! ===")
    for tier_name in tiers:
        tier_dir = TIER_INDEX_DIRS[tier_name]
        domains_cached = list_embedded_domains(tier_dir)
        print(f"  [{tier_name}] Embedded domains: {domains_cached}")


# ---------------------------------------------------------------------------
# Migration: convert existing vectors.npy → per-domain .npz
# ---------------------------------------------------------------------------

def migrate_existing_embeddings(source_domain: str = "basketball"):
    """One-time migration: extract existing url_response vectors.npy + metadata.json
    into per-domain .npz files.

    This preserves existing embeddings (especially GenAI) without re-calling APIs.
    """
    print(f"\n=== Migrating existing embeddings as '{source_domain}' domain ===")

    # Compute hash for the source CSV (for future staleness checks)
    csv_path = DATA_DIR / source_domain / "sample.csv"
    if csv_path.exists():
        data_hash = compute_data_hash(csv_path)
    else:
        data_hash = "migrated_no_csv"
        print(f"  Warning: {csv_path} not found — using placeholder hash")

    migrated = []
    for tier_name, tier_dir in TIER_INDEX_DIRS.items():
        url_response_dir = tier_dir / "url_response"
        vectors_path = url_response_dir / "vectors.npy"
        metadata_path = url_response_dir / "metadata.json"

        if not vectors_path.exists() or not metadata_path.exists():
            print(f"  [{tier_name}] No existing url_response data — skipping")
            continue

        vectors = np.load(str(vectors_path))
        with open(metadata_path, "r") as f:
            metadata = json.load(f)

        # Add source_domain to metadata if not present
        for m in metadata:
            if "source_domain" not in m:
                m["source_domain"] = source_domain

        save_domain_embeddings(tier_dir, source_domain, vectors, metadata, data_hash)
        print(f"  [{tier_name}] Migrated {vectors.shape[0]} vectors → embeddings/{source_domain}.npz")
        migrated.append(tier_name)

    if migrated:
        print(f"\nMigration complete: {migrated}")
        print(f"You can now run: python index_builder.py --domain <new_domain>")
    else:
        print("Nothing to migrate.")


# ---------------------------------------------------------------------------
# Legacy compat
# ---------------------------------------------------------------------------

def rebuild_all(skip_genai: bool = False):
    """Rebuild all FAISS indices from scratch (legacy convenience wrapper)."""
    tiers = ["tfidf", "sentence_transformer"]
    if not skip_genai:
        tiers.append("genai")
    build_indices(tiers=tiers, force=True, force_taxonomy=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Build FAISS indices for embedding tiers.")
    parser.add_argument(
        "--tiers",
        nargs="+",
        choices=VALID_TIERS,
        default=None,
        help="Tiers to build. Default: all. Example: --tiers tfidf genai",
    )
    parser.add_argument(
        "--domain",
        nargs="+",
        default=None,
        help="Domain(s) to embed. Default: all new/changed. Example: --domain travel",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-embed even if cached embeddings are up-to-date.",
    )
    parser.add_argument(
        "--rebuild-index",
        action="store_true",
        help="Skip embedding, just rebuild FAISS url_response from cached .npz files.",
    )
    parser.add_argument(
        "--force-taxonomy",
        action="store_true",
        help="Rebuild taxonomy indices even if they exist.",
    )
    parser.add_argument(
        "--migrate",
        action="store_true",
        help="One-time: convert existing vectors.npy to per-domain .npz (default domain: basketball).",
    )
    parser.add_argument(
        "--migrate-domain",
        default="basketball",
        help="Domain name for migration source (default: basketball).",
    )
    parser.add_argument(
        "--skip-genai",
        action="store_true",
        help="(Legacy) Skip GenAI tier.",
    )
    args = parser.parse_args()

    if args.migrate:
        migrate_existing_embeddings(source_domain=args.migrate_domain)
    else:
        # Handle legacy --skip-genai flag
        if args.skip_genai and args.tiers is None:
            args.tiers = ["tfidf", "sentence_transformer"]

        build_indices(
            tiers=args.tiers,
            domains=args.domain,
            force=args.force,
            rebuild_index_only=args.rebuild_index,
            force_taxonomy=args.force_taxonomy,
        )
