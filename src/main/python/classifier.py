"""
Ensemble Purchase Intent Classifier.

Classification pipeline:
  1. For each embedding tier (TF-IDF, SentenceTransformer, GenAI):
     - Search taxonomy FAISS index using cosine similarity → top-K
     - Search taxonomy FAISS index using dot product → top-K
  2. Ensemble: weighted voting across all 6 rankers (3 tiers x 2 metrics)
  3. Optional: LLM re-ranking via Gemini for explanations
"""

import json
import pickle
from collections import Counter, defaultdict
from pathlib import Path
from typing import List, Dict, Optional, Tuple

import numpy as np

from config import (
    TFIDF_INDEX_DIR,
    SENTENCE_TRANSFORMER_INDEX_DIR,
    GENAI_INDEX_DIR,
    TIER_WEIGHTS,
    CANDIDATE_TOP_K,
    FINAL_TOP_K,
    ENSEMBLE_TOP_K,
    GEMINI_API_KEY,
    GEMINI_LLM_MODEL,
)
from faiss_index import FAISSIndex
from preprocessor import build_composite_text


class EnsembleVoter:
    """Weighted voting across multiple rankers to determine final purchase intents."""

    def __init__(self, tier_weights: Optional[Dict[str, float]] = None):
        self.tier_weights = tier_weights or TIER_WEIGHTS

    def vote(
        self,
        ranker_results: Dict[str, List[Tuple[Dict, float]]],
        top_k: int = FINAL_TOP_K,
    ) -> List[Dict]:
        """Aggregate results from multiple rankers via weighted voting.

        Args:
            ranker_results: {ranker_name: [(metadata, score), ...]}
                ranker_name format: "{tier}_{metric}" e.g. "tfidf_cosine"
            top_k: number of final intents to return

        Returns:
            List of {full_path, score, contributing_tiers, rank_details}
        """
        # Accumulate weighted scores per intent path
        intent_scores = defaultdict(float)
        intent_contributions = defaultdict(list)
        intent_metadata = {}

        for ranker_name, results in ranker_results.items():
            # Parse tier and metric from ranker key (e.g. "sentence_transformer_dot_product")
            # Can't use rsplit("_", 1) because both tier names and metric names contain underscores
            if ranker_name.endswith("_dot_product"):
                tier_name = ranker_name[: -len("_dot_product")]
                metric = "dot_product"
            elif ranker_name.endswith("_cosine"):
                tier_name = ranker_name[: -len("_cosine")]
                metric = "cosine"
            else:
                tier_name = ranker_name.rsplit("_", 1)[0]
                metric = ranker_name.rsplit("_", 1)[1]
            weight = self.tier_weights.get(tier_name, 1.0)

            for rank, (meta, raw_score) in enumerate(results):
                path = meta["full_path"]

                # Score: weight * (1 / (rank + 1)) * raw_similarity
                # This rewards both high similarity and high rank position
                position_score = 1.0 / (rank + 1)
                weighted_score = weight * position_score * max(raw_score, 0)

                intent_scores[path] += weighted_score
                intent_contributions[path].append({
                    "ranker": ranker_name,
                    "tier": tier_name,
                    "metric": metric,
                    "rank": rank + 1,
                    "raw_score": round(raw_score, 4),
                })
                intent_metadata[path] = meta

        # Sort by aggregate score
        sorted_intents = sorted(intent_scores.items(), key=lambda x: x[1], reverse=True)

        # Normalize scores to 0-1 range
        max_score = sorted_intents[0][1] if sorted_intents else 1.0

        results = []
        for path, score in sorted_intents[:top_k]:
            normalized_score = score / max_score if max_score > 0 else 0
            contributing_tiers = list(set(
                c["tier"] for c in intent_contributions[path]
            ))
            results.append({
                "full_path": path,
                "score": round(normalized_score, 4),
                "contributing_tiers": contributing_tiers,
                "tier_agreement": len(contributing_tiers),
                "rank_details": intent_contributions[path],
                "metadata": intent_metadata.get(path, {}),
            })

        return results


class PurchaseIntentClassifier:
    """Multi-tier ensemble classifier for purchase intent."""

    def __init__(self, skip_genai: bool = False):
        self.taxonomy_indices = {}
        self.url_indices = {}
        self.embedders = {}
        self.voter = EnsembleVoter()
        self._tfidf_vectorizer = None
        self._skip_genai = skip_genai
        self._loaded = False

    def load_indices(self):
        """Load all pre-built FAISS indices."""
        # TF-IDF
        tfidf_tax_path = TFIDF_INDEX_DIR / "taxonomy"
        tfidf_url_path = TFIDF_INDEX_DIR / "url_response"
        if tfidf_tax_path.exists():
            self.taxonomy_indices["tfidf"] = FAISSIndex.load(tfidf_tax_path)
            self.url_indices["tfidf"] = FAISSIndex.load(tfidf_url_path)
            # Load fitted vectorizer
            vec_path = TFIDF_INDEX_DIR / "vectorizer.pkl"
            if vec_path.exists():
                with open(vec_path, "rb") as f:
                    self._tfidf_vectorizer = pickle.load(f)

        # Sentence Transformer
        st_tax_path = SENTENCE_TRANSFORMER_INDEX_DIR / "taxonomy"
        st_url_path = SENTENCE_TRANSFORMER_INDEX_DIR / "url_response"
        if st_tax_path.exists():
            self.taxonomy_indices["sentence_transformer"] = FAISSIndex.load(st_tax_path)
            self.url_indices["sentence_transformer"] = FAISSIndex.load(st_url_path)

        # GenAI
        if not self._skip_genai:
            genai_tax_path = GENAI_INDEX_DIR / "taxonomy"
            genai_url_path = GENAI_INDEX_DIR / "url_response"
            if genai_tax_path.exists():
                self.taxonomy_indices["genai"] = FAISSIndex.load(genai_tax_path)
                self.url_indices["genai"] = FAISSIndex.load(genai_url_path)

        self._load_embedders()
        self._loaded = True
        print(f"Loaded indices for tiers: {list(self.taxonomy_indices.keys())}")

    def _load_embedders(self):
        """Initialize embedders for real-time classification."""
        from embedding_engine import TFIDFEmbedder, SentenceTransformerEmbedder, GoogleGenAIEmbedder

        if "tfidf" in self.taxonomy_indices and self._tfidf_vectorizer:
            embedder = TFIDFEmbedder()
            embedder.vectorizer = self._tfidf_vectorizer
            embedder.is_fitted = True
            embedder.dimension = len(self._tfidf_vectorizer.vocabulary_)
            self.embedders["tfidf"] = embedder

        if "sentence_transformer" in self.taxonomy_indices:
            self.embedders["sentence_transformer"] = SentenceTransformerEmbedder()

        if "genai" in self.taxonomy_indices and not self._skip_genai:
            if GEMINI_API_KEY:
                try:
                    self.embedders["genai"] = GoogleGenAIEmbedder()
                except Exception as e:
                    print(f"  Warning: GenAI embedder failed to initialize: {e}")
            else:
                print("  Info: GenAI embedder skipped (no GEMINI_API_KEY). "
                      "Pre-computed vectors will be used for dataset queries.")

    def classify_single_tier(
        self,
        query: str,
        ai_response: str,
        tier_name: str,
        metric: str = "cosine",
        top_k: int = CANDIDATE_TOP_K,
        url_context: Optional[str] = None,
        query_vector: Optional[np.ndarray] = None,
    ) -> List[Tuple[Dict, float]]:
        """Classify using a single tier and metric.

        If ``query_vector`` is provided, the embedding step is skipped.
        If not provided and no embedder is available, falls back to
        looking up a pre-computed vector from the url_response index.
        """
        if query_vector is None:
            if tier_name in self.embedders:
                composite = build_composite_text(query, ai_response, url_context)
                query_vector = self.embedders[tier_name].embed_text(composite)
            else:
                # Fallback: pre-computed vector from url_response index
                query_vector = self.lookup_url_vector(tier_name, query)
                if query_vector is None:
                    return []

        index = self.taxonomy_indices[tier_name]
        return index.search(query_vector, top_k=top_k, metric=metric)

    def classify_ensemble(
        self,
        query: str,
        ai_response: str,
        top_k: int = FINAL_TOP_K,
        url_context: Optional[str] = None,
    ) -> List[Dict]:
        """Run all available rankers and ensemble vote.

        For tiers without an embedder (e.g. genai when API key is missing),
        automatically falls back to pre-computed vectors from the url_response
        index.  The lookup is done once per tier and reused across metrics.
        """
        if not self._loaded:
            self.load_indices()

        ranker_results = {}

        for tier_name in self.taxonomy_indices:
            # Resolve query vector: embedder first, pre-computed fallback
            tier_vector = None
            if tier_name not in self.embedders:
                tier_vector = self.lookup_url_vector(tier_name, query)
                if tier_vector is None:
                    continue  # no embedder AND no pre-computed vector

            for metric in ["cosine", "dot_product"]:
                ranker_key = f"{tier_name}_{metric}"
                try:
                    results = self.classify_single_tier(
                        query, ai_response, tier_name, metric,
                        top_k=ENSEMBLE_TOP_K, url_context=url_context,
                        query_vector=tier_vector,
                    )
                    ranker_results[ranker_key] = results
                except Exception as e:
                    print(f"  Warning: {ranker_key} failed: {e}")

        return self.voter.vote(ranker_results, top_k=top_k)

    def classify_with_llm(
        self,
        query: str,
        ai_response: str,
        candidates: Optional[List[Dict]] = None,
        top_k: int = FINAL_TOP_K,
        url_context: Optional[str] = None,
    ) -> List[Dict]:
        """Optional LLM re-ranking: send candidates to Gemini for explanations."""
        if not GEMINI_API_KEY:
            return candidates or []

        if candidates is None:
            candidates = self.classify_ensemble(query, ai_response, top_k=10, url_context=url_context)

        from google import genai
        from google.genai import types

        client = genai.Client(api_key=GEMINI_API_KEY)

        candidate_list = "\n".join(
            f"{i+1}. {c['full_path']} (ensemble score: {c['score']})"
            for i, c in enumerate(candidates[:10])
        )

        prompt = f"""Given this user query: "{query}"
And this AI response excerpt: "{ai_response[:1500]}"

These are candidate IAB Purchase Intent categories ranked by embedding similarity:
{candidate_list}

Select the top {top_k} most relevant categories. For each, provide:
- category_path: the exact IAB path from the list above
- score: your confidence 0.0-1.0
- reason: one sentence explaining why this category applies

Return ONLY a JSON array like:
[{{"category_path": "...", "score": 0.95, "reason": "..."}}]
"""

        try:
            response = client.models.generate_content(
                model=GEMINI_LLM_MODEL,
                contents=prompt,
            )
            text = response.text.strip()
            # Extract JSON from response
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                text = text.split("```")[1].split("```")[0]

            llm_results = json.loads(text)

            # Merge LLM results with ensemble data
            enriched = []
            for lr in llm_results[:top_k]:
                # Find matching ensemble result
                match = next(
                    (c for c in candidates if c["full_path"] == lr["category_path"]),
                    None,
                )
                enriched.append({
                    "full_path": lr["category_path"],
                    "score": lr["score"],
                    "reason": lr["reason"],
                    "ensemble_score": match["score"] if match else 0,
                    "contributing_tiers": match.get("contributing_tiers", []) if match else [],
                    "tier_agreement": match.get("tier_agreement", 0) if match else 0,
                })
            return enriched

        except Exception as e:
            print(f"  LLM re-ranking failed: {e}. Returning ensemble results.")
            return candidates[:top_k]

    def classify_batch(
        self,
        data_df,
        use_llm: bool = False,
        top_k: int = FINAL_TOP_K,
        progress_callback=None,
    ) -> list:
        """Batch classify entire dataset. Returns list of classification results."""
        if not self._loaded:
            self.load_indices()

        all_results = []
        total = len(data_df)

        for i, (_, row) in enumerate(data_df.iterrows()):
            query = row["query"]
            ai_response = row["ai_response"]

            if use_llm:
                result = self.classify_with_llm(query, ai_response, top_k=top_k)
            else:
                result = self.classify_ensemble(query, ai_response, top_k=top_k)

            all_results.append(result)

            if progress_callback:
                progress_callback(i + 1, total)
            elif (i + 1) % 20 == 0:
                print(f"  Classified {i + 1}/{total}")

        return all_results

    def find_similar_urls(
        self,
        query: str,
        ai_response: str,
        tier_name: str = "sentence_transformer",
        top_k: int = 10,
        metric: str = "cosine",
        source_domain: Optional[str] = None,
        query_vector: Optional[np.ndarray] = None,
    ) -> List[Tuple[Dict, float]]:
        """Find similar URLs from the dataset using URL/response index.

        Args:
            source_domain: If set, filter results to this data domain only.
            query_vector: Optional pre-computed vector to skip embedding.
        """
        if tier_name not in self.url_indices:
            return []

        if query_vector is None:
            if tier_name in self.embedders:
                composite = build_composite_text(query, ai_response)
                query_vector = self.embedders[tier_name].embed_text(composite)
            else:
                # Fallback: pre-computed vector from url_response index
                query_vector = self.lookup_url_vector(tier_name, query)
                if query_vector is None:
                    return []

        # Fetch extra results if we need to filter
        fetch_k = top_k * 3 if source_domain else top_k
        results = self.url_indices[tier_name].search(query_vector, top_k=fetch_k, metric=metric)

        if source_domain:
            results = [
                (meta, score) for meta, score in results
                if meta.get("source_domain") == source_domain
            ][:top_k]

        return results

    # ------------------------------------------------------------------
    # Publisher Affinity
    # ------------------------------------------------------------------

    def lookup_url_vector(
        self,
        tier_name: str,
        query: str,
        url: Optional[str] = None,
    ) -> Optional[np.ndarray]:
        """Look up a pre-computed vector from the url_response FAISS index.

        Matches by query text (and optionally URL) against stored metadata.
        Returns the raw vector if found, None otherwise.
        """
        if tier_name not in self.url_indices:
            return None

        index = self.url_indices[tier_name]
        if index.raw_vectors is None:
            return None

        for i, meta in enumerate(index.metadata):
            if meta.get("query") == query:
                if url and meta.get("url") != url:
                    continue
                return index.raw_vectors[i]

        return None

    def find_similar_publishers(
        self,
        query: str,
        ai_response: str,
        tier_name: str = "sentence_transformer",
        top_k: int = 10,
        metric: str = "cosine",
        url_context: Optional[str] = None,
        query_vector: Optional[np.ndarray] = None,
    ) -> List[Tuple[Dict, float]]:
        """Find publisher websites whose content is similar to an AI response.

        Searches the publisher FAISS index (separate from url_response).
        Lazy-loads the publisher index on first call.

        If ``query_vector`` is provided (e.g. a pre-computed vector looked up
        from the url_response index), the embedding step is skipped entirely
        — no API call is needed.
        """
        # Lazy-load publisher indices
        if not hasattr(self, "_publisher_indices"):
            self._publisher_indices = {}
        if tier_name not in self._publisher_indices:
            from config import TIER_INDEX_DIRS
            pub_dir = TIER_INDEX_DIRS[tier_name] / "publisher"
            if not pub_dir.exists() or not (pub_dir / "cosine.faiss").exists():
                return []
            self._publisher_indices[tier_name] = FAISSIndex.load(pub_dir)

        # Use pre-computed vector if provided; otherwise embed at runtime
        if query_vector is None:
            if tier_name not in self.embedders:
                return []
            composite = build_composite_text(query, ai_response, url_context)
            embedder = self.embedders[tier_name]
            query_vector = embedder.embed_text(composite)

        return self._publisher_indices[tier_name].search(
            query_vector, top_k=top_k, metric=metric
        )

    def find_ai_responses_for_publisher(
        self,
        publisher_vector: "np.ndarray",
        tier_name: str = "sentence_transformer",
        top_k: int = 10,
        metric: str = "cosine",
        source_domain: Optional[str] = None,
    ) -> List[Tuple[Dict, float]]:
        """Find AI-cited URLs whose content is similar to a publisher website.

        Uses a pre-computed publisher embedding to search url_response FAISS.
        """
        if tier_name not in self.url_indices:
            return []

        fetch_k = top_k * 3 if source_domain else top_k
        results = self.url_indices[tier_name].search(
            publisher_vector, top_k=fetch_k, metric=metric
        )

        if source_domain:
            results = [
                (meta, score) for meta, score in results
                if meta.get("source_domain") == source_domain
            ][:top_k]

        return results

    @staticmethod
    def results_to_dataframe(data_df, batch_results, top_k: int = 4):
        """Convert classify_batch() output to a flat CSV-ready DataFrame.

        Args:
            data_df: Source DataFrame (with url, domain, query, brand_mentions, source_domain).
            batch_results: List[List[Dict]] from classify_batch().
            top_k: Number of intent columns to include.

        Returns:
            pd.DataFrame with columns:
                url, domain, source_domain, query, brand_mentions,
                intent_1, score_1, ..., intent_N, score_N
        """
        import pandas as pd

        rows = []
        for i, (_, row) in enumerate(data_df.iterrows()):
            if i >= len(batch_results):
                break
            intents = batch_results[i]
            entry = {
                "url": row["url"],
                "domain": row["domain"],
                "source_domain": row.get("source_domain", ""),
                "query": row["query"],
                "brand_mentions": row["brand_mentions"],
            }
            for k in range(top_k):
                if k < len(intents):
                    entry[f"intent_{k+1}"] = intents[k]["full_path"]
                    entry[f"score_{k+1}"] = round(intents[k]["score"], 4)
                else:
                    entry[f"intent_{k+1}"] = ""
                    entry[f"score_{k+1}"] = 0.0
            rows.append(entry)

        return pd.DataFrame(rows)
