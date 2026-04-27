"""
Per-domain embedding storage and management.

Stores raw embeddings as .npz files (one per domain per tier) with metadata
and a SHA256 hash of the source CSV for staleness detection.

Directory layout:
    data/indices/<tier>/embeddings/<domain>.npz
"""

import hashlib
import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from config import EMBEDDINGS_SUBDIR


def _embeddings_dir(tier_index_dir: Path) -> Path:
    """Get the embeddings subdirectory for a tier."""
    return tier_index_dir / EMBEDDINGS_SUBDIR


def compute_data_hash(csv_path: Path) -> str:
    """SHA256 hash of a CSV file for staleness detection."""
    h = hashlib.sha256()
    with open(csv_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def save_domain_embeddings(
    tier_index_dir: Path,
    domain: str,
    vectors: np.ndarray,
    metadata: List[Dict],
    data_hash: str,
) -> Path:
    """Save per-domain embeddings as a .npz file.

    Args:
        tier_index_dir: e.g. data/indices/genai
        domain: e.g. 'basketball'
        vectors: numpy array of shape (N, dim)
        metadata: list of metadata dicts (one per vector)
        data_hash: SHA256 of the source CSV

    Returns:
        Path to the saved .npz file.
    """
    emb_dir = _embeddings_dir(tier_index_dir)
    emb_dir.mkdir(parents=True, exist_ok=True)

    npz_path = emb_dir / f"{domain}.npz"
    np.savez_compressed(
        npz_path,
        vectors=vectors.astype(np.float32),
        metadata=np.array(json.dumps(metadata)),
        data_hash=np.array(data_hash),
    )
    return npz_path


def load_domain_embeddings(
    tier_index_dir: Path, domain: str
) -> Optional[Tuple[np.ndarray, List[Dict], str]]:
    """Load per-domain embeddings from .npz.

    Returns:
        (vectors, metadata, data_hash) or None if file doesn't exist.
    """
    npz_path = _embeddings_dir(tier_index_dir) / f"{domain}.npz"
    if not npz_path.exists():
        return None

    data = np.load(npz_path, allow_pickle=True)
    vectors = data["vectors"]
    metadata = json.loads(str(data["metadata"]))
    data_hash = str(data["data_hash"])
    return vectors, metadata, data_hash


def is_domain_stale(tier_index_dir: Path, domain: str, current_hash: str) -> bool:
    """Check if cached embeddings are stale (source CSV changed)."""
    result = load_domain_embeddings(tier_index_dir, domain)
    if result is None:
        return True  # No cache = stale
    _, _, cached_hash = result
    return cached_hash != current_hash


def list_embedded_domains(tier_index_dir: Path) -> List[str]:
    """List domain names that have cached embeddings."""
    emb_dir = _embeddings_dir(tier_index_dir)
    if not emb_dir.exists():
        return []
    return sorted(p.stem for p in emb_dir.glob("*.npz"))


def combine_all_domain_embeddings(
    tier_index_dir: Path,
) -> Tuple[np.ndarray, List[Dict]]:
    """Load and concatenate all per-domain embeddings.

    Returns:
        (stacked_vectors, merged_metadata)

    Raises:
        FileNotFoundError if no .npz files exist.
    """
    emb_dir = _embeddings_dir(tier_index_dir)
    if not emb_dir.exists():
        raise FileNotFoundError(f"No embeddings directory: {emb_dir}")

    npz_files = sorted(emb_dir.glob("*.npz"))
    if not npz_files:
        raise FileNotFoundError(f"No .npz files in {emb_dir}")

    all_vectors = []
    all_metadata = []

    for npz_path in npz_files:
        data = np.load(npz_path, allow_pickle=True)
        all_vectors.append(data["vectors"])
        all_metadata.extend(json.loads(str(data["metadata"])))

    stacked = np.vstack(all_vectors).astype(np.float32)
    return stacked, all_metadata
