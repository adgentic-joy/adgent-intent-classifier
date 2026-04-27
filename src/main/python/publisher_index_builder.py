"""
Build publisher FAISS indices for the Publisher Affinity feature.

Three-phase process:
  Phase 0 (Fetch):  Fetch URL context for publisher URLs via Gemini
  Phase 1 (Embed):  Embed publisher contexts using available tiers
  Phase 2 (Index):  Build FAISS publisher indices from embeddings

Usage:
  python publisher_index_builder.py                     # Full pipeline
  python publisher_index_builder.py --top-only          # Only 18 premium publishers
  python publisher_index_builder.py --fetch-only        # Only fetch URL contexts
  python publisher_index_builder.py --embed-only        # Embed from cached contexts
  python publisher_index_builder.py --rebuild-index     # Rebuild FAISS from saved vectors
  python publisher_index_builder.py --tiers genai       # Specific tiers only
  python publisher_index_builder.py --force             # Re-do everything
"""

import argparse
import json
import pickle
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

from config import (
    TIER_INDEX_DIRS,
    TFIDF_INDEX_DIR,
    GEMINI_API_KEY,
)
from publisher_loader import (
    get_unique_publisher_urls,
    load_publisher_contexts,
    save_publisher_contexts,
    get_unfetched_publishers,
    build_publisher_composite_text,
    get_all_publisher_metadata,
)
from faiss_index import FAISSIndex


VALID_TIERS = ["tfidf", "sentence_transformer", "genai"]


# ---------------------------------------------------------------------------
# Phase 0: Fetch URL Contexts
# ---------------------------------------------------------------------------

def fetch_publisher_contexts(
    target_urls: Optional[List[str]] = None,
    force: bool = False,
    progress_callback=None,
) -> Dict[str, Optional[str]]:
    """Fetch URL contexts for publisher websites via Gemini.

    Args:
        target_urls: Specific URLs to fetch. None = all unfetched publishers.
        force: Re-fetch even if already cached.
        progress_callback: Callable(current, total) for progress updates.

    Returns:
        Dict of {pageURL: context_string_or_None}
    """
    from url_context import fetch_url_context

    if force and target_urls:
        to_fetch = target_urls
    elif force:
        to_fetch = get_unique_publisher_urls(include_full=True)
    else:
        to_fetch = get_unfetched_publishers(target_urls)

    if not to_fetch:
        print("All publisher contexts are already cached.")
        return load_publisher_contexts()

    print(f"\nFetching URL contexts for {len(to_fetch)} publishers...")
    new_contexts: Dict[str, Optional[str]] = {}
    for i, url in enumerate(to_fetch):
        if progress_callback:
            progress_callback(i, len(to_fetch))
        print(f"  [{i + 1}/{len(to_fetch)}] Fetching {url}...")
        try:
            # Construct full URL — publisher domains need https://
            full_url = url if url.startswith("http") else f"https://{url}"
            ctx = fetch_url_context(full_url, query="")
            new_contexts[url] = ctx
            if ctx:
                print(f"    -> {len(ctx)} chars fetched")
            else:
                print(f"    -> No content returned")
        except Exception as e:
            print(f"    -> Error: {e}")
            new_contexts[url] = None

        # Rate-limit: 1.5 sec between calls to be gentle on Gemini API
        if i < len(to_fetch) - 1:
            time.sleep(1.5)

    # Merge with existing cache and save
    save_publisher_contexts(new_contexts)
    print(f"Saved {len(new_contexts)} new contexts to cache.")
    return load_publisher_contexts()


# ---------------------------------------------------------------------------
# Phase 1: Embed Publishers
# ---------------------------------------------------------------------------

def _get_tfidf_embedder():
    """Load fitted TF-IDF embedder from saved vectorizer (same as taxonomy vocabulary)."""
    from embedding_engine import TFIDFEmbedder

    vec_path = TFIDF_INDEX_DIR / "vectorizer.pkl"
    if not vec_path.exists():
        print("WARNING: TF-IDF vectorizer not found. Build taxonomy indices first.")
        return None
    embedder = TFIDFEmbedder()
    with open(vec_path, "rb") as f:
        embedder.vectorizer = pickle.load(f)
    embedder.is_fitted = True
    embedder.dimension = len(embedder.vectorizer.vocabulary_)
    return embedder


def _get_embedder(tier_name: str):
    """Get the appropriate embedder for a tier."""
    if tier_name == "tfidf":
        return _get_tfidf_embedder()
    elif tier_name == "sentence_transformer":
        from embedding_engine import SentenceTransformerEmbedder
        return SentenceTransformerEmbedder()
    elif tier_name == "genai":
        if not GEMINI_API_KEY:
            print("WARNING: GEMINI_API_KEY not set. Skipping genai tier.")
            return None
        from embedding_engine import GoogleGenAIEmbedder
        return GoogleGenAIEmbedder()
    return None


def _build_publisher_metadata_list(
    publisher_urls: List[str],
    contexts: Dict[str, Optional[str]],
) -> List[Dict]:
    """Build metadata list for FAISS index, one entry per publisher."""
    all_meta = get_all_publisher_metadata()
    result = []
    for url in publisher_urls:
        meta = all_meta.get(url, {"page_url": url})
        meta["page_url"] = url
        # Include a short context preview in metadata
        ctx = contexts.get(url, "")
        meta["url_context_preview"] = (ctx or "")[:200]
        result.append(meta)
    return result


def embed_publishers_for_tier(
    tier_name: str,
    publisher_urls: List[str],
    contexts: Dict[str, Optional[str]],
    force: bool = False,
) -> Optional[np.ndarray]:
    """Embed publisher contexts for a single tier.

    Args:
        tier_name: One of "tfidf", "sentence_transformer", "genai"
        publisher_urls: Ordered list of publisher URLs to embed
        contexts: Dict mapping URL -> context text
        force: Re-embed even if saved vectors exist

    Returns:
        numpy array of shape (N, dim), or None if tier unavailable.
    """
    tier_dir = TIER_INDEX_DIRS.get(tier_name)
    if not tier_dir:
        return None

    pub_dir = tier_dir / "publisher"
    vectors_path = pub_dir / "vectors.npy"

    # Check cache
    if not force and vectors_path.exists():
        existing = np.load(str(vectors_path))
        if existing.shape[0] == len(publisher_urls):
            print(f"  [{tier_name}] Using cached vectors ({existing.shape[0]} publishers)")
            return existing

    embedder = _get_embedder(tier_name)
    if embedder is None:
        return None

    # Build composite texts
    texts = []
    for url in publisher_urls:
        ctx = contexts.get(url)
        texts.append(build_publisher_composite_text(url, ctx))

    print(f"  [{tier_name}] Embedding {len(texts)} publishers...")
    vectors = embedder.embed_batch(texts)

    # Save vectors for future rebuilds
    pub_dir.mkdir(parents=True, exist_ok=True)
    np.save(str(vectors_path), vectors)
    print(f"  [{tier_name}] Saved vectors: {vectors.shape}")

    return vectors


# ---------------------------------------------------------------------------
# Phase 2: Build FAISS Index
# ---------------------------------------------------------------------------

def build_publisher_index(
    tier_name: str,
    vectors: np.ndarray,
    metadata: List[Dict],
) -> FAISSIndex:
    """Build and save publisher FAISS index for a tier.

    Saves to: data/indices/<tier>/publisher/
    """
    tier_dir = TIER_INDEX_DIRS[tier_name]
    pub_dir = tier_dir / "publisher"

    index = FAISSIndex(dimension=vectors.shape[1])
    index.build_index(vectors, metadata)
    index.save(pub_dir)

    print(f"  [{tier_name}] Publisher FAISS index saved: {vectors.shape[0]} vectors, dim={vectors.shape[1]}")
    return index


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------

def build_all(
    tiers: Optional[List[str]] = None,
    top_only: bool = False,
    fetch_only: bool = False,
    embed_only: bool = False,
    rebuild_index_only: bool = False,
    force: bool = False,
):
    """Orchestrate the full publisher index build pipeline."""
    if tiers is None:
        tiers = VALID_TIERS

    # Get target publisher URLs
    publisher_urls = get_unique_publisher_urls(include_full=not top_only)
    print(f"Target publishers: {len(publisher_urls)} unique domains")
    if top_only:
        print("  (--top-only: premium publishers only)")

    # Phase 0: Fetch
    if not embed_only and not rebuild_index_only:
        if not GEMINI_API_KEY:
            print("\nWARNING: GEMINI_API_KEY not set. Cannot fetch URL contexts.")
            print("Set the key or use --embed-only / --rebuild-index with cached data.")
            if not embed_only:
                return
        contexts = fetch_publisher_contexts(
            target_urls=publisher_urls, force=force
        )
    else:
        contexts = load_publisher_contexts()

    if fetch_only:
        print("\n--fetch-only: Done fetching. Exiting.")
        return

    # Filter to publishers with contexts
    urls_with_context = [u for u in publisher_urls if contexts.get(u)]
    if not urls_with_context:
        print("\nNo publisher contexts available. Run without --embed-only to fetch first.")
        return
    print(f"\nPublishers with contexts: {len(urls_with_context)} / {len(publisher_urls)}")

    # Build metadata
    metadata = _build_publisher_metadata_list(urls_with_context, contexts)

    # Phase 1 + 2: Embed and Index per tier
    for tier_name in tiers:
        print(f"\n--- Tier: {tier_name} ---")
        if rebuild_index_only:
            # Load saved vectors
            tier_dir = TIER_INDEX_DIRS.get(tier_name)
            if not tier_dir:
                continue
            vectors_path = tier_dir / "publisher" / "vectors.npy"
            if not vectors_path.exists():
                print(f"  [{tier_name}] No saved vectors found. Skipping.")
                continue
            vectors = np.load(str(vectors_path))
            print(f"  [{tier_name}] Loaded cached vectors: {vectors.shape}")
        else:
            vectors = embed_publishers_for_tier(
                tier_name, urls_with_context, contexts, force=force
            )
            if vectors is None:
                print(f"  [{tier_name}] Skipped (embedder unavailable).")
                continue

        # Build FAISS index
        build_publisher_index(tier_name, vectors, metadata)

    print("\nPublisher index build complete.")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Build publisher FAISS indices for Publisher Affinity."
    )
    parser.add_argument(
        "--tiers", nargs="+", choices=VALID_TIERS,
        help="Tiers to build. Default: all.",
    )
    parser.add_argument(
        "--top-only", action="store_true",
        help="Only process the 18 premium publisher domains.",
    )
    parser.add_argument(
        "--fetch-only", action="store_true",
        help="Only fetch URL contexts via Gemini (no embedding).",
    )
    parser.add_argument(
        "--embed-only", action="store_true",
        help="Skip fetching, embed from cached publisher_contexts.json.",
    )
    parser.add_argument(
        "--rebuild-index", action="store_true",
        help="Skip fetch+embed, rebuild FAISS from saved vectors.",
    )
    parser.add_argument(
        "--force", action="store_true",
        help="Re-fetch and re-embed everything.",
    )
    args = parser.parse_args()

    build_all(
        tiers=args.tiers,
        top_only=args.top_only,
        fetch_only=args.fetch_only,
        embed_only=args.embed_only,
        rebuild_index_only=args.rebuild_index,
        force=args.force,
    )


if __name__ == "__main__":
    main()
