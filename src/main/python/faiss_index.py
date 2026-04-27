"""
FAISS index wrapper supporting both cosine similarity and dot product search.
"""

import json
import faiss
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple, Optional


class FAISSIndex:
    """FAISS index with metadata support and dual similarity metrics."""

    def __init__(self, dimension: int):
        self.dimension = dimension
        self.cosine_index = None  # L2-normalized vectors → inner product = cosine
        self.dot_index = None     # Raw vectors → inner product = dot product
        self.metadata: List[Dict] = []
        self.raw_vectors: Optional[np.ndarray] = None

    def build_index(self, vectors: np.ndarray, metadata: List[Dict]):
        """Build both cosine and dot product indices from vectors."""
        assert vectors.shape[0] == len(metadata), (
            f"Vector count ({vectors.shape[0]}) != metadata count ({len(metadata)})"
        )
        self.raw_vectors = vectors.astype(np.float32).copy()
        self.metadata = metadata

        # Cosine similarity index: normalize vectors, then inner product = cosine sim
        normalized = vectors.astype(np.float32).copy()
        faiss.normalize_L2(normalized)
        self.cosine_index = faiss.IndexFlatIP(vectors.shape[1])
        self.cosine_index.add(normalized)

        # Dot product index: raw vectors, inner product
        self.dot_index = faiss.IndexFlatIP(vectors.shape[1])
        self.dot_index.add(vectors.astype(np.float32))

    def search_cosine(
        self, query_vector: np.ndarray, top_k: int = 10
    ) -> List[Tuple[Dict, float]]:
        """Search by cosine similarity. Returns [(metadata, score), ...]."""
        if self.cosine_index is None:
            raise RuntimeError("Index not built. Call build_index() first.")

        query = query_vector.astype(np.float32).reshape(1, -1).copy()
        faiss.normalize_L2(query)
        scores, indices = self.cosine_index.search(query, min(top_k, self.cosine_index.ntotal))

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0:
                results.append((self.metadata[idx], float(score)))
        return results

    def search_dot_product(
        self, query_vector: np.ndarray, top_k: int = 10
    ) -> List[Tuple[Dict, float]]:
        """Search by dot product. Returns [(metadata, score), ...]."""
        if self.dot_index is None:
            raise RuntimeError("Index not built. Call build_index() first.")

        query = query_vector.astype(np.float32).reshape(1, -1)
        scores, indices = self.dot_index.search(query, min(top_k, self.dot_index.ntotal))

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0:
                results.append((self.metadata[idx], float(score)))
        return results

    def search(
        self, query_vector: np.ndarray, top_k: int = 10, metric: str = "cosine"
    ) -> List[Tuple[Dict, float]]:
        """Search with specified metric ('cosine' or 'dot_product')."""
        if metric == "cosine":
            return self.search_cosine(query_vector, top_k)
        elif metric == "dot_product":
            return self.search_dot_product(query_vector, top_k)
        else:
            raise ValueError(f"Unknown metric: {metric}. Use 'cosine' or 'dot_product'.")

    def save(self, directory: Path):
        """Save indices and metadata to disk."""
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)

        if self.cosine_index:
            faiss.write_index(self.cosine_index, str(directory / "cosine.faiss"))
        if self.dot_index:
            faiss.write_index(self.dot_index, str(directory / "dot_product.faiss"))
        if self.raw_vectors is not None:
            np.save(str(directory / "vectors.npy"), self.raw_vectors)

        with open(directory / "metadata.json", "w") as f:
            json.dump(self.metadata, f, indent=2, default=str)

        # Save dimension info
        with open(directory / "index_info.json", "w") as f:
            json.dump({
                "dimension": self.dimension,
                "num_vectors": len(self.metadata),
            }, f)

    @classmethod
    def load(cls, directory: Path) -> "FAISSIndex":
        """Load indices and metadata from disk."""
        directory = Path(directory)

        with open(directory / "index_info.json", "r") as f:
            info = json.load(f)

        index = cls(dimension=info["dimension"])

        cosine_path = directory / "cosine.faiss"
        dot_path = directory / "dot_product.faiss"
        vectors_path = directory / "vectors.npy"

        if cosine_path.exists():
            index.cosine_index = faiss.read_index(str(cosine_path))
        if dot_path.exists():
            index.dot_index = faiss.read_index(str(dot_path))
        if vectors_path.exists():
            index.raw_vectors = np.load(str(vectors_path))

        with open(directory / "metadata.json", "r") as f:
            index.metadata = json.load(f)

        return index

    @property
    def size(self) -> int:
        """Number of vectors in the index."""
        return len(self.metadata)
