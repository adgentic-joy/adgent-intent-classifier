"""
3-Tier Embedding Engine: TF-IDF, Sentence Transformers, Google GenAI.

Demonstrates incremental quality improvement:
  Tier 1 (TF-IDF) → keyword matching baseline
  Tier 2 (Sentence Transformers) → semantic understanding
  Tier 3 (Google GenAI) → deep contextual embeddings
"""

import time
import numpy as np
from typing import List, Dict, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

from config import (
    GEMINI_API_KEY,
    GENAI_EMBEDDING_MODEL,
    GENAI_EMBEDDING_DIM,
    GENAI_TASK_TYPE,
    SENTENCE_TRANSFORMER_MODEL,
    SENTENCE_TRANSFORMER_DIM,
    GENAI_REQUESTS_PER_MINUTE,
    GENAI_BATCH_SIZE,
)


class TFIDFEmbedder:
    """Tier 1: TF-IDF baseline embeddings."""

    def __init__(self, max_features: int = 1000):
        self.vectorizer = TfidfVectorizer(
            max_features=max_features,
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
        )
        self.is_fitted = False
        self.dimension = max_features

    def fit(self, taxonomy_texts: List[str]):
        """Fit the TF-IDF vectorizer on taxonomy paths only.

        In production, only taxonomy definitions are known upfront.
        New texts (queries, AI responses) are projected into this
        taxonomy-defined feature space via transform().
        """
        self.vectorizer.fit(taxonomy_texts)
        self.dimension = len(self.vectorizer.vocabulary_)
        self.is_fitted = True

    def embed_batch(self, texts: List[str]) -> np.ndarray:
        """Transform texts into the taxonomy-fitted TF-IDF space."""
        if not self.is_fitted:
            raise RuntimeError("Call fit() with the full corpus before embedding.")
        sparse_matrix = self.vectorizer.transform(texts)
        dense = sparse_matrix.toarray().astype(np.float32)
        return dense

    def embed_text(self, text: str) -> np.ndarray:
        """Embed a single text."""
        return self.embed_batch([text])[0]

    @property
    def tier_name(self) -> str:
        return "tfidf"


class SentenceTransformerEmbedder:
    """Tier 2: Sentence Transformer embeddings (local, no API cost)."""

    def __init__(self, model_name: str = SENTENCE_TRANSFORMER_MODEL):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model_name)
        self.dimension = SENTENCE_TRANSFORMER_DIM

    def embed_batch(self, texts: List[str], batch_size: int = 64) -> np.ndarray:
        """Embed a batch of texts."""
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=len(texts) > 50,
            convert_to_numpy=True,
        )
        return embeddings.astype(np.float32)

    def embed_text(self, text: str) -> np.ndarray:
        """Embed a single text."""
        return self.embed_batch([text])[0]

    @property
    def tier_name(self) -> str:
        return "sentence_transformer"


class GoogleGenAIEmbedder:
    """Tier 3: Google GenAI embeddings (highest quality, API cost).

    Uses gemini-embedding-001 with configurable dimensions and task types.
    Embeddings are L2-normalized after retrieval (required for dim < 3072).
    No batch endpoint — each text is a separate API call.
    """

    def __init__(self, api_key: Optional[str] = None):
        from google import genai
        from google.genai import types
        self.client = genai.Client(api_key=api_key or GEMINI_API_KEY)
        self._types = types
        self.model_name = GENAI_EMBEDDING_MODEL
        self.dimension = GENAI_EMBEDDING_DIM
        self.task_type = GENAI_TASK_TYPE
        self._request_count = 0
        self._window_start = time.time()

    def _rate_limit(self):
        """Simple rate limiter."""
        self._request_count += 1
        if self._request_count >= GENAI_REQUESTS_PER_MINUTE:
            elapsed = time.time() - self._window_start
            if elapsed < 60:
                time.sleep(60 - elapsed + 1)
            self._request_count = 0
            self._window_start = time.time()

    def _normalize(self, embedding: np.ndarray) -> np.ndarray:
        """L2-normalize embedding (required for dim < 3072)."""
        norm = np.linalg.norm(embedding)
        return embedding / norm if norm > 0 else embedding

    def embed_text(self, text: str) -> np.ndarray:
        """Embed a single text using gemini-embedding-001."""
        self._rate_limit()
        result = self.client.models.embed_content(
            model=self.model_name,
            contents=text,
            config=self._types.EmbedContentConfig(
                task_type=self.task_type,
                output_dimensionality=self.dimension,
            ),
        )
        emb = np.array(result.embeddings[0].values, dtype=np.float32)
        return self._normalize(emb)

    def embed_batch(self, texts: List[str], batch_size: int = None) -> np.ndarray:
        """Embed texts one-by-one with rate limiting (no batch API available)."""
        batch_size = batch_size or GENAI_BATCH_SIZE
        all_embeddings = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            for text in batch:
                emb = self.embed_text(text)
                all_embeddings.append(emb)

            if i + batch_size < len(texts):
                time.sleep(0.5)  # Brief pause between batches

        return np.array(all_embeddings, dtype=np.float32)

    @property
    def tier_name(self) -> str:
        return "genai"


class MultiTierEmbedder:
    """Orchestrates all 3 embedding tiers."""

    def __init__(self, use_genai: bool = True, api_key: Optional[str] = None):
        self.tfidf = TFIDFEmbedder()
        self.sentence_transformer = SentenceTransformerEmbedder()
        self.genai = GoogleGenAIEmbedder(api_key=api_key) if use_genai else None
        self.tiers = {
            "tfidf": self.tfidf,
            "sentence_transformer": self.sentence_transformer,
        }
        if self.genai:
            self.tiers["genai"] = self.genai

    def fit_tfidf(self, taxonomy_texts: List[str]):
        """Fit TF-IDF on taxonomy paths only (not data texts)."""
        self.tfidf.fit(taxonomy_texts)

    def embed_all_tiers(self, texts: List[str]) -> Dict[str, np.ndarray]:
        """Embed texts with all available tiers. Returns {tier_name: vectors}."""
        results = {}
        for name, embedder in self.tiers.items():
            print(f"  Embedding with {name}...")
            results[name] = embedder.embed_batch(texts)
        return results

    def get_tier(self, tier_name: str):
        """Get a specific tier's embedder."""
        return self.tiers.get(tier_name)

    @property
    def available_tiers(self) -> List[str]:
        return list(self.tiers.keys())
