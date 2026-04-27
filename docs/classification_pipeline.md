# Classification Pipeline — How It Works

How a URL gets classified from raw text to ranked purchase intents.

---

## Pipeline Overview

```
Input: (query, ai_response, url)
         │
         ▼
┌─────────────────────────────────┐
│  1. Composite Text Construction │   preprocessor.py → build_composite_text()
│  "Query: ... | Response: ..."   │
└─────────────┬───────────────────┘
              │
              ▼
┌─────────────────────────────────┐
│  2. Optional: URL Context       │   url_context.py → fetch_url_context()
│  Gemini fetches + summarizes    │   Appended: "| URL Context: ..."
│  the actual webpage             │
└─────────────┬───────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────────────┐
│  3. Embed composite text with each available tier       │
├───────────────┬───────────────────┬─────────────────────┤
│  TF-IDF       │ MiniLM            │ Gemini              │
│  (1000-dim)   │ (384-dim)         │ (768-dim)           │
│  weight=1     │ (384-dim)         │ weight=3            │
│               │ weight=2          │                     │
└───────┬───────┴─────────┬─────────┴──────────┬──────────┘
        │                 │                    │
        ▼                 ▼                    ▼
┌───────────────┬─────────────────┬────────────────────────┐
│  4. FAISS search: taxonomy index (864 categories)        │
│  Each tier × 2 metrics (cosine + dot product) = 6 rankers│
└───────────────┬─────────────────┬────────────────────────┘
        │                 │                    │
        └─────────────────┼────────────────────┘
                          ▼
              ┌───────────────────────┐
              │  5. Ensemble Voting   │   classifier.py → EnsembleVoter.vote()
              │  Weighted aggregation │
              │  across all rankers   │
              └───────────┬───────────┘
                          │
                          ▼
              ┌───────────────────────┐
              │  6. Optional: LLM     │   classifier.py → classify_with_llm()
              │  Re-ranking (Gemini)  │   Adds explanations + reorders
              └───────────┬───────────┘
                          │
                          ▼
              Top 4 Purchase Intents
              with scores, reasons, tier consensus
```

---

## 1. Composite Text Construction

**Source:** `preprocessor.py` → `build_composite_text()`

The raw inputs (query, AI response, optional URL context) are combined into a single string for embedding:

```
"Query: best basketball shoes under 100 | Response: Here are top picks for basketball shoes... | URL Context: Nike product page featuring basketball footwear..."
```

| Component | Source | Max Length | Purpose |
|-----------|--------|-----------|---------|
| Query | User's original question | Unlimited | Primary intent signal |
| Response | AI engine output (ChatGPT, Claude, etc.) | 2,000 chars | Product/topic context |
| URL Context | Gemini-fetched page summary (optional) | 500 chars | Enrichment from actual page content |

**Why this format?** The query carries the strongest intent signal ("basketball shoes under 100" → budget footwear). The AI response adds product context and brand mentions. URL context fills gaps when the AI response is vague.

---

## 2. URL Context Enrichment (Optional)

**Source:** `url_context.py` → `fetch_url_context()`

This is **not** a web scraper. It uses Google Gemini's `UrlContext()` tool — a special capability where Gemini itself fetches, reads, and understands the page:

```python
tools = [types.Tool(url_context=types.UrlContext())]
response = client.models.generate_content(
    model="gemini-3-pro-preview",
    contents=prompt,
    config=types.GenerateContentConfig(tools=tools),
)
```

Gemini returns a ~200-word summary focused on: product categories, brands, price ranges, target audience, and purchase-relevant information.

**When it helps:** When the AI response says "check out this link" without much product detail. The URL context fills in what's actually on the page.

**Cost:** One Gemini API call per URL (~$0.001). Adds 1–3 seconds of latency.

---

## 3. The 3-Tier Embedding Architecture

Each tier converts the composite text into a vector in a different embedding space:

| Tier | Model | Dimension | Weight | What It Captures | Cost |
|------|-------|-----------|--------|-----------------|------|
| 1. TF-IDF | sklearn TfidfVectorizer | ~1,000 | 1.0 | Keyword overlap only — "basketball" matches "basketball" | Free |
| 2. MiniLM | all-MiniLM-L6-v2 | 384 | 2.0 | Semantic meaning — "basketball shoes" ≈ "hoops sneakers" | Free (local) |
| 3. Gemini Embeddings | gemini-embedding-001 | 768 | 3.0 | Deep context — understands that "shoes for flat courts" implies basketball | API cost |

**Source:** `embedding_engine.py`

### TF-IDF — The Baseline

- **Fit on taxonomy paths only** (864 categories). New query texts are projected into the taxonomy's vocabulary space via `transform()`.
- Captures: exact and near-exact keyword matches. "Basketball Equipment" matches queries containing "basketball."
- Misses: synonyms, paraphrases, implicit intent.

### MiniLM — Semantic Understanding

- Pre-trained on 1B+ sentence pairs. No fitting needed.
- Captures: "affordable basketball shoes" is close to "budget sneakers for hoops" even with zero keyword overlap.
- Misses: deep contextual nuance, multi-hop reasoning.

### Gemini Embeddings — Deep Contextual

- Uses `gemini-embedding-001` with `SEMANTIC_SIMILARITY` task type.
- Embeddings are L2-normalized (required for dimensions < 3,072).
- Captures: "shoes for playing on flat indoor courts" → understands this implies basketball/volleyball, not running.
- Cost: one API call per text (~$0.001 per 1K chars).

---

## 4. FAISS Search — Dual Metrics

**Source:** `faiss_index.py` → `FAISSIndex`

For each tier, we search the pre-built taxonomy FAISS index using **two** similarity metrics:

### Cosine Similarity
Vectors are L2-normalized, then inner product = cosine similarity. Range: [-1, 1] but typically [0, 1] for text embeddings.

**What it measures:** Direction only. "How topically aligned is this query with this taxonomy category?" Ignores vector magnitude.

### Dot Product
Raw vectors, inner product. Range: unbounded.

**What it measures:** Both direction and magnitude. A longer vector (higher-confidence embedding) paired with a similar direction produces a higher score. Rewards both relevance and embedding confidence.

### Why Both?
An intent that scores high on **both** cosine and dot product is more reliable than one that scores high on just one. The ensemble voting captures this — an intent surfaced by both metrics of the same tier gets two votes instead of one.

### Index Type: `IndexFlatIP`
Brute-force exact search. With 864 taxonomy vectors (~2.6 MB), the entire index fits in CPU cache and search completes in < 0.1 ms. See `docs/faiss_index_analysis.md` for scaling guidance.

---

## 5. Single-Tier Classification

**Source:** `classifier.py` → `PurchaseIntentClassifier.classify_single_tier()`

This is the atomic classification unit. It takes one tier + one metric and returns ranked taxonomy matches:

```python
def classify_single_tier(self, query, ai_response, tier_name, metric, top_k=15, url_context=None):
    composite = build_composite_text(query, ai_response, url_context)
    query_vector = self.embedders[tier_name].embed_text(composite)
    return self.taxonomy_indices[tier_name].search(query_vector, top_k=top_k, metric=metric)
```

**Returns:** `[(metadata_dict, raw_score), ...]` — a list of (taxonomy category metadata, similarity score) tuples, sorted by descending score.

During ensemble classification, this is called **6 times**: once per (tier, metric) combination:

| Call | Tier | Metric | Ranker Key |
|------|------|--------|------------|
| 1 | tfidf | cosine | `tfidf_cosine` |
| 2 | tfidf | dot_product | `tfidf_dot_product` |
| 3 | sentence_transformer | cosine | `sentence_transformer_cosine` |
| 4 | sentence_transformer | dot_product | `sentence_transformer_dot_product` |
| 5 | genai | cosine | `genai_cosine` |
| 6 | genai | dot_product | `genai_dot_product` |

Each returns up to `ENSEMBLE_TOP_K` (10) candidates.

---

## 6. Ensemble Voting Algorithm

**Source:** `classifier.py` → `EnsembleVoter.vote()`

This is the core algorithm that merges results from all 6 rankers into a final ranked list.

### The Scoring Formula

For each candidate intent surfaced by a ranker:

```
weighted_score = tier_weight × (1 / (rank + 1)) × max(raw_score, 0)
```

The total score for an intent path is the **sum of weighted_score** across all rankers that surfaced it.

### Component Breakdown

**`tier_weight`** — Quality premium

| Tier | Weight | Effect |
|------|--------|--------|
| TF-IDF | 1.0 | Baseline influence |
| MiniLM | 2.0 | 2× the influence of TF-IDF |
| Gemini Embeddings | 3.0 | 3× the influence of TF-IDF |

If Gemini's rank-1 pick disagrees with TF-IDF's rank-1 pick, Gemini wins (its contribution is 3× larger). This encodes the belief that higher-quality embeddings deserve more influence.

**`1 / (rank + 1)`** — Reciprocal rank weighting

| Rank | Weight | Interpretation |
|------|--------|---------------|
| 1 | 1.000 | Full confidence in #1 pick |
| 2 | 0.500 | Half confidence |
| 3 | 0.333 | Third confidence |
| 5 | 0.200 | ... |
| 10 | 0.100 | Minimal but non-zero |

This is a standard information retrieval technique (related to Mean Reciprocal Rank). The insight: there is a **large quality gap** between rank 1 and rank 2, but a **small gap** between rank 9 and rank 10.

**`max(raw_score, 0)`** — Floor negatives

Dot product can produce negative scores for opposing vectors. These should not subtract from the aggregate. Cosine similarity for text embeddings is typically positive.

### Aggregation

Scores are **summed** across all rankers that surfaced the same intent path. An intent that appears in 5 of 6 rankers accumulates more evidence than one appearing in only 1.

### Normalization

After sorting by aggregate score, all scores are divided by the maximum score:

```
normalized_score = score / max_score
```

This produces a 0–1 range where the top intent is always 1.0. Scores are interpretable as "relative confidence compared to the best match."

### Worked Example

Query: *"best affordable basketball shoes"*

Suppose the intent **"Purchase Intent > Sporting Goods > Athletics Equipment > Basketball Equipment"** is returned by each ranker at these positions:

| Ranker | Rank | Raw Score | Calculation | Contribution |
|--------|------|-----------|-------------|-------------|
| `tfidf_cosine` | 2 | 0.45 | 1.0 × (1/3) × 0.45 | **0.150** |
| `tfidf_dot_product` | 3 | 0.38 | 1.0 × (1/4) × 0.38 | **0.095** |
| `sentence_transformer_cosine` | 1 | 0.82 | 2.0 × (1/2) × 0.82 | **0.820** |
| `sentence_transformer_dot_product` | 1 | 0.78 | 2.0 × (1/2) × 0.78 | **0.780** |
| `genai_cosine` | 1 | 0.91 | 3.0 × (1/2) × 0.91 | **1.365** |
| `genai_dot_product` | 1 | 0.88 | 3.0 × (1/2) × 0.88 | **1.320** |

**Total: 4.530**

Notice:
- TF-IDF contributes only 0.245 (5.4% of total) — it found the intent but ranked it lower
- MiniLM contributes 1.600 (35.3%) — ranked it #1, moderate weight
- Gemini contributes 2.685 (59.3%) — ranked it #1 with highest raw scores and highest weight

If the max score across all intents is 4.530 (this intent is the winner), its normalized score = **1.000**.

A competing intent like "Clothing > Footwear" might score:

| Ranker | Rank | Raw Score | Contribution |
|--------|------|-----------|-------------|
| `tfidf_cosine` | 1 | 0.52 | 0.520 |
| `tfidf_dot_product` | 1 | 0.48 | 0.480 |
| `sentence_transformer_cosine` | 3 | 0.61 | 0.407 |
| `genai_cosine` | 4 | 0.55 | 0.413 |

**Total: 1.820** → Normalized: 1.820 / 4.530 = **0.402**

TF-IDF ranks "Footwear" #1 (keyword match on "shoes"), but Gemini understands it's specifically *basketball* equipment and ranks it lower. The ensemble correctly promotes "Basketball Equipment" over "Footwear."

### Output

Each result in the final list includes:

| Field | Type | Description |
|-------|------|-------------|
| `full_path` | str | Full IAB taxonomy path |
| `score` | float | Normalized score (0–1, top intent = 1.0) |
| `contributing_tiers` | list | Which tiers voted for this intent |
| `tier_agreement` | int | Number of distinct tiers that surfaced it |
| `rank_details` | list | Full audit trail: per-ranker rank and raw score |

---

## 7. LLM Re-Ranking (Optional)

**Source:** `classifier.py` → `classify_with_llm()`

A two-stage process that adds Gemini's reasoning on top of ensemble results:

### Stage 1: Get Candidates
```python
candidates = self.classify_ensemble(query, ai_response, top_k=10, url_context=url_context)
```
Standard ensemble voting produces 10 candidates.

### Stage 2: Gemini Re-Ranks

The 10 candidates are sent to `gemini-2.0-flash` with a prompt:

> *"Given this query and AI response, here are 10 candidate IAB categories ranked by embedding similarity. Select the top 4, give each a confidence score 0-1, and explain why."*

Gemini returns a JSON array:
```json
[
  {"category_path": "Purchase Intent > ...", "score": 0.95, "reason": "The query explicitly asks for basketball shoes..."},
  {"category_path": "Purchase Intent > ...", "score": 0.72, "reason": "The budget constraint suggests price-sensitive shopping..."}
]
```

### Why Two Stages?

Sending all 864 taxonomy categories to Gemini would be expensive and slow. The ensemble narrows the field to 10 strong candidates (~99% reduction), then Gemini applies reasoning that embeddings can't:

- "shoes for flat feet" → embeddings see footwear, Gemini understands the health/orthopedic angle
- "under $100" → embeddings don't process price intent, Gemini catches the budget signal

### Fallback

If the LLM call fails (network error, malformed JSON), the method silently falls back to raw ensemble results:

```python
except Exception as e:
    print(f"LLM re-ranking failed: {e}. Returning ensemble results.")
    return candidates[:top_k]
```

---

## 8. Ranker Name Parsing

A subtle but important detail in the voting algorithm.

Ranker names follow the format `{tier_name}_{metric}`, e.g., `sentence_transformer_dot_product`. The problem: both tier names and metric names contain underscores.

**Naive approach fails:**
```python
"sentence_transformer_dot_product".rsplit("_", 1)
→ ["sentence_transformer_dot", "product"]  # WRONG!
```

**Actual implementation** — explicit suffix matching:
```python
if ranker_name.endswith("_dot_product"):
    tier_name = ranker_name[:-len("_dot_product")]
    metric = "dot_product"
elif ranker_name.endswith("_cosine"):
    tier_name = ranker_name[:-len("_cosine")]
    metric = "cosine"
```

This correctly parses `sentence_transformer_dot_product` → tier=`sentence_transformer`, metric=`dot_product`.

---

## 9. Configuration Reference

**Source:** `config.py`

| Parameter | Value | Purpose |
|-----------|-------|---------|
| **Embedding & Classification** | | |
| `TIER_WEIGHTS` | {tfidf: 1.0, st: 2.0, genai: 3.0} | Ensemble voting weights |
| `CANDIDATE_TOP_K` | 15 | FAISS search depth per query |
| `FINAL_TOP_K` | 4 | Number of intents returned to user |
| `ENSEMBLE_TOP_K` | 10 | Per-ranker candidates fed to voting |
| `GENAI_EMBEDDING_MODEL` | gemini-embedding-001 | GenAI embedding model |
| `GENAI_EMBEDDING_DIM` | 768 | GenAI output dimensions |
| `GENAI_TASK_TYPE` | SEMANTIC_SIMILARITY | Embedding task type |
| `SENTENCE_TRANSFORMER_MODEL` | all-MiniLM-L6-v2 | ST model (384-dim) |
| `GEMINI_LLM_MODEL` | gemini-2.0-flash | LLM for re-ranking |
| `GEMINI_URL_CONTEXT_MODEL` | gemini-3-pro-preview | Model with URL fetching |
| `GENAI_REQUESTS_PER_MINUTE` | 300 | Rate limit for embedding API |
| `GENAI_BATCH_SIZE` | 50 | Batch size for embedding API calls |
| **File Paths (Multi-Domain)** | | |
| `DATA_DIR` | `src/main/resources/data/` | Multi-domain data root (`data/<domain>/sample.csv`) |
| `CLASSIFIED_URLS_DIR` | `src/main/resources/classified_urls/` | Persistent classification CSVs per domain |
| `TAXONOMY_TSV_PATH` | `src/main/resources/iab_taxonomy.tsv` | IAB taxonomy file |
| `EMBEDDINGS_SUBDIR` | `"embeddings"` | Subdirectory for per-domain `.npz` cache |
| `TIER_INDEX_DIRS` | {tfidf: ..., sentence_transformer: ..., genai: ...} | Maps tier names to their index directories |
| `INDICES_DIR` | `data/indices/` | Root for all FAISS index data |
| **Publisher Affinity** | | |
| `PUBLISHER_DATA_DIR` | `src/main/resources/data/taxonomy/travel/` | Publisher CSV source files |
| `PUBLISHER_TOP_CSV` | `...top_ai_traffic_by_publisher_domain.csv` | 18 premium publishers |
| `PUBLISHER_FULL_CSV` | `...ai_traffic_by_country_publisher_and_platform.csv` | 396 unique publishers |
| `PUBLISHER_CONTEXTS_FILE` | `...publisher_contexts.json` | Cached URL contexts for publishers |

---

## Related Documentation

- **[FAISS Index Analysis](faiss_index_analysis.md)** — Why IndexFlatIP is correct for our scale, and what to switch to when scaling
- **[Google Gemini Reference](google_gemini_reference.md)** — Embedding model details, task types, normalization rules, pricing
- **[Product Strategy](product_strategy.md)** — Business context for why this classification matters
