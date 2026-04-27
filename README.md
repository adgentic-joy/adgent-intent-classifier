# AEO Purchase Intent Classifier

**AI Engine Optimization — Classifying AI-Cited URLs by Purchase Intent**

When users ask AI engines (ChatGPT, Claude, Gemini) product questions, the AI cites specific URLs. This platform classifies those URLs by **IAB Purchase Intent** categories, enabling brands to show targeted retargeting ads on the exact pages AI recommends — even if the AI didn't mention their brand.

## The Incremental Quality Story

This system demonstrates how classification quality improves as you invest in better embeddings:

| Tier | Method | Quality | Cost |
|------|--------|---------|------|
| 1 | TF-IDF | Baseline (keyword matching) | Free |
| 2 | MiniLM (all-MiniLM-L6-v2) | Good (semantic understanding) | Free (local) |
| 3 | Gemini Embeddings (gemini-embedding-001) | Best (deep contextual) | API cost |

The **ensemble classifier** combines 6 rankers (3 tiers x 2 similarity metrics) via weighted voting for robust, explainable results.

## Quick Start

```bash
# 1. Install dependencies
pip install -r src/main/python/requirements.txt

# 2. Set API key (optional — Tier 3 and LLM features require it)
export GEMINI_API_KEY="your-api-key-here"

# 3. Build FAISS indices (incremental, per-domain)
cd src/main/python
python index_builder.py                        # All tiers, all domains (needs GEMINI_API_KEY)
python index_builder.py --tiers tfidf sentence_transformer  # Tier 1+2 only (no API key needed)
python index_builder.py --domain travel        # Embed a specific domain only
python index_builder.py --domain travel --force # Re-embed even if cached
python index_builder.py --rebuild-index        # Rebuild FAISS from cached .npz (zero API cost)
python index_builder.py --force-taxonomy       # Force rebuild taxonomy indices
python index_builder.py --migrate              # One-time: convert existing vectors.npy → per-domain .npz

# 3b. Build Publisher Affinity indices (requires GEMINI_API_KEY for URL context fetching)
python publisher_index_builder.py                          # Full: fetch + embed + index (all 396 publishers)
python publisher_index_builder.py --top-only               # Only 18 premium publishers
python publisher_index_builder.py --fetch-only             # Only fetch URL contexts (no embedding)
python publisher_index_builder.py --embed-only --tiers sentence_transformer  # Embed from cached contexts
python publisher_index_builder.py --rebuild-index          # Rebuild FAISS from saved vectors (zero API cost)

# 4. Launch Streamlit UI
streamlit run src/main/python/app.py

# OR: Open the self-contained Jupyter notebook
jupyter notebook notebooks/purchase_intent_classifier_poc.ipynb
```

## Project Structure

```
adgent-intent-classifier/
├── README.md                           ← You are here
├── Dockerfile                          ← Multi-stage Docker build for Cloud Run
├── .dockerignore                       ← Excludes dev files from Docker image
├── .gitignore                          ← Standard Python + IDE ignores
├── docs/
│   ├── product_strategy.md             ← Comprehensive AEO product strategy (25 products)
│   ├── product_ideas.md                ← 12 product ideas for AEO
│   ├── implementation_plan.md          ← Detailed phased implementation plan
│   ├── classification_pipeline.md      ← How the classification pipeline works
│   ├── faiss_index_analysis.md         ← FAISS index comparison & scaling guide
│   └── google_gemini_reference.md      ← Gemini API reference (embeddings, URL context)
├── notebooks/
│   └── purchase_intent_classifier_poc.ipynb  ← Self-contained POC notebook
├── src/
│   └── main/
│       ├── resources/
│       │   ├── iab_taxonomy.tsv        ← IAB taxonomy (864 Purchase Intents)
│       │   ├── data/                   ← Multi-domain data
│       │   │   ├── basketball/
│       │   │   │   └── sample.csv      ← 199 AI-cited URLs (sports/footwear)
│       │   │   └── travel/
│       │   │       └── sample.csv      ← 75 AI-cited URLs (travel/leisure)
│       │   ├── data/taxonomy/travel/   ← Publisher Affinity data
│       │   │   ├── top_ai_traffic_by_publisher_domain.csv       ← 18 premium publishers
│       │   │   ├── ai_traffic_by_country_publisher_and_platform.csv ← 396 unique publishers
│       │   │   └── publisher_contexts.json  ← Cached URL contexts (auto-generated)
│       │   └── classified_urls/        ← Persistent classification results (auto-saved)
│       │       ├── basketball/
│       │       │   └── classified.csv  ← Per-URL intent classifications
│       │       └── travel/
│       │           └── classified.csv  ← Created after first classification
│       └── python/
│           ├── requirements.txt        ← Python dependencies
│           ├── config.py               ← Configuration and paths
│           ├── data_loader.py          ← Data loading, taxonomy parsing, classified results I/O
│           ├── preprocessor.py         ← Text cleaning and feature extraction
│           ├── embedding_engine.py     ← 3-tier embedding (TF-IDF, ST, GenAI)
│           ├── faiss_index.py          ← FAISS index with cosine + dot product
│           ├── domain_embeddings.py    ← Per-domain embedding cache (.npz) with staleness detection
│           ├── index_builder.py        ← Incremental 2-phase index builder
│           ├── classifier.py           ← Ensemble classifier with weighted voting
│           ├── url_context.py          ← URL enrichment via Gemini URL Context
│           ├── brand_analyzer.py       ← Brand visibility and gap analysis
│           ├── publisher_loader.py     ← Publisher CSV loading, dedup, metadata, context cache
│           ├── publisher_index_builder.py ← CLI to fetch, embed, and index publisher content
│           ├── app.py                  ← Streamlit main entry point
│           ├── ui_utils.py             ← Shared UI components (domain selector, intent cards)
│           └── pages/
│               ├── 1_Classify_URL.py   ← Real-time intent classifier
│               ├── 2_Dataset_Explorer.py ← Browse & classify URLs with persistent results
│               ├── 3_Similar_URLs.py   ← Find similar URLs by embeddings (cross-domain)
│               ├── 4_Brand_Intelligence.py ← Brand visibility + gap analysis
│               ├── 5_Analytics.py      ← Aggregate dashboards and charts
│               └── 6_Publisher_Affinity.py ← Publisher similarity + ad targeting
└── data/
    └── indices/                        ← Generated FAISS indices
        ├── tfidf/
        │   ├── taxonomy/               ← 864 taxonomy vectors (domain-independent)
        │   ├── url_response/           ← Combined URL vectors from all domains
        │   ├── embeddings/             ← Per-domain cached .npz files
        │   │   ├── basketball.npz
        │   │   └── travel.npz
        │   ├── vectorizer.pkl          ← Fitted TF-IDF vocabulary
        │   └── publisher/             ← Publisher Affinity FAISS index
        │       ├── cosine.faiss
        │       ├── dot_product.faiss
        │       ├── vectors.npy
        │       └── metadata.json
        ├── sentence_transformer/       ← Same structure as tfidf/
        └── genai/                      ← Same structure as tfidf/
```

## Architecture

```
Input: (query, ai_response, url)
         │
         ▼
┌─────────────────────────────────────────────┐
│           3-Tier Embedding Engine           │
├─────────────┬──────────────┬────────────────┤
│  TF-IDF     │ MiniLM       │ Gemini         │
│  (baseline) │ (semantic)   │ (best quality) │
│  weight=1   │ weight=2     │ weight=3       │
└──────┬──────┴──────┬───────┴───────┬────────┘
       │             │               │
       ▼             ▼               ▼
┌──────────┐  ┌──────────┐   ┌──────────┐
│ FAISS    │  │ FAISS    │   │ FAISS    │
│ cosine + │  │ cosine + │   │ cosine + │
│ dot prod │  │ dot prod │   │ dot prod │
└────┬─────┘  └────┬─────┘   └────┬─────┘
     │             │               │
     └─────────────┼───────────────┘
                   ▼
         ┌─────────────────┐
         │ Ensemble Voter  │
         │ (weighted mode) │
         └────────┬────────┘
                  ▼
         Top 3-4 Purchase Intents
         with scores + tier consensus
```

## Data

### Multi-Domain Structure

Data is organized by domain. Each domain has its own `sample.csv` under `src/main/resources/data/<domain>/`:

| Domain | URLs | Description |
|--------|------|-------------|
| basketball | 199 | Sports/footwear queries (shoes, equipment, apparel) |
| travel | 75 | Travel/leisure queries (destinations, hotels, flights) |
| **Total** | **274** | |

Each `sample.csv` contains: URL, domain, user query, AI response, brand mentions, and category.

To add a new domain: create `src/main/resources/data/<domain>/sample.csv` with the same column format, then run `python index_builder.py --domain <domain>`.

### Publisher Affinity Data

Publisher data for ad targeting is stored under `src/main/resources/data/taxonomy/travel/`:

| File | Rows | Unique Publishers | Description |
|------|------|-------------------|-------------|
| `top_ai_traffic_by_publisher_domain.csv` | 18 | 18 | Premium publishers with highest AI traffic |
| `ai_traffic_by_country_publisher_and_platform.csv` | 1,991 | 396 | All publishers by country, platform, IAB category |

Publisher URL contexts are fetched via Gemini and cached in `publisher_contexts.json`. Publisher FAISS indices are stored at `data/indices/<tier>/publisher/`.

### IAB Taxonomy

- **iab_taxonomy.tsv**: IAB Audience Taxonomy with 1,559 categories including 864 Purchase Intent categories organized hierarchically (up to 6 tiers deep).

### Classified Results (Persistent)

The Dataset Explorer page auto-saves classification results to `src/main/resources/classified_urls/<domain>/classified.csv`. Results are loaded automatically on page open — no re-classification needed across sessions.

## Streamlit UI Pages

All pages include a **domain selector** in the sidebar to filter by domain or view all domains combined.

| Page | Description |
|------|-------------|
| **Classify URL** | Real-time classification — enter any query + AI response |
| **Dataset Explorer** | Browse URLs, batch classify with persistent save, download CSV |
| **Similar URLs** | Find N most similar URLs by embedding distance (cross-domain) |
| **Brand Intelligence** | Brand visibility scores, gap analysis, competitor comparison |
| **Analytics** | Intent distributions, brand heatmaps, embedding scatter plots |
| **Publisher Affinity** | Compare AI responses with top traffic publisher sites for ad targeting |

## Notebook

The Jupyter notebook (`notebooks/purchase_intent_classifier_poc.ipynb`) is **fully self-contained** — it does not import from `src/`. You can share it independently along with the data files. It walks through:

1. Data loading and exploration
2. Taxonomy processing (864 Purchase Intents)
3. Tier 1: TF-IDF embeddings + FAISS
4. Tier 2: Sentence Transformer embeddings + FAISS
5. Tier 3: Google GenAI embeddings + FAISS (optional)
6. Ensemble classification with weighted voting
7. Batch classification of all URLs
8. Visualizations (intent distribution, t-SNE, brand heatmap)
9. Similar URL search demo
10. Export classified data + FAISS indices

## Deployment (Docker + Cloud Run)

### Build Docker Image

```bash
# Build locally
docker build -t adgent-classifier .

# Or build via Cloud Build (recommended for Apple Silicon → AMD64)
export PROJECT_ID="your-gcp-project-id"
gcloud builds submit --tag gcr.io/${PROJECT_ID}/adgent-classifier
```

The Dockerfile uses a multi-stage build: Stage 1 installs dependencies and pre-downloads the MiniLM model (~90MB), Stage 2 copies only the runtime artifacts into a clean `python:3.11-slim` image.

### Deploy to Cloud Run (Scale-to-Zero)

```bash
export PROJECT_ID="adgent-qa"
export REGION="us-central1"

# Create a secret for the Gemini API key (optional)
echo -n "your-key" | gcloud secrets create gemini-api-key --data-file=-

# Deploy with scale-to-zero (pay only when accessed)
gcloud run deploy adgent-classifier \
    --image gcr.io/${PROJECT_ID}/adgent-classifier \
    --region ${REGION} \
    --platform managed \
    --allow-unauthenticated \
    --port 8080 \
    --memory 2Gi \
    --cpu 2 \
    --min-instances 0 \
    --max-instances 3 \
    --timeout 300 \
    --concurrency 10 \
    --set-env-vars "PRODUCTION_MODE=true" \
    --set-secrets "GEMINI_API_KEY=gemini-api-key:latest" \
    --no-cpu-throttling \
    --cpu-boost
```
For now this works with secrets configured
```bash
gcloud run deploy adgent-classifier \
    --image gcr.io/adgent-qa/adgent-classifier:latest \
    --region us-central1 \
    --platform managed \
    --allow-unauthenticated \
    --port 8080 \
    --memory 2Gi \
    --cpu 4 \
    --min-instances 0 \
    --max-instances 2 \
    --timeout 300 \
    --concurrency 10 \
    --set-env-vars "PRODUCTION_MODE=true" \
    --no-cpu-throttling \
    --cpu-boost \
    --project adgent-qa
```

### Production Mode

When `PRODUCTION_MODE=true` (set in Dockerfile by default), Gemini API features are disabled to prevent API key misuse:

| Feature | Production | Local Dev |
|---------|-----------|-----------|
| FAISS classification (all tiers) | ✅ Works offline | ✅ |
| Publisher Affinity search | ✅ Works offline | ✅ |
| Similarity search | ✅ Works offline | ✅ |
| LLM re-ranking (Gemini) | ❌ Disabled | ✅ Optional |
| URL context fetching (Gemini) | ❌ Disabled | ✅ Optional |
| Index building (CLI) | ❌ Read-only filesystem | ✅ CLI only |

**Important**: The `GEMINI_API_KEY` is **not** embedded in the Docker image. It must be injected at runtime via Cloud Run secrets or the `-e` flag. If omitted, all Gemini-dependent features gracefully degrade.

## Documentation

- **[Classification Pipeline](docs/classification_pipeline.md)** — How URLs get classified: embedding → FAISS search → ensemble voting algorithm with worked example → LLM re-ranking
- **[Product Strategy](docs/product_strategy.md)** — Comprehensive AEO product strategy: 25 products across 7 product lines, revenue model, GTM, and technical moats
- **[Google Gemini Reference](docs/google_gemini_reference.md)** — API reference for embeddings (gemini-embedding-001), text generation, URL context, pricing, and SDK usage
- **[FAISS Index Analysis](docs/faiss_index_analysis.md)** — Comparative analysis of FAISS index types (Flat, HNSW, IVF, PQ, SQ), scaling roadmap, and benchmarking guide
- **[Product Ideas](docs/product_ideas.md)** — 12 product ideas for the AEO platform
- **[Implementation Plan](docs/implementation_plan.md)** — Phased technical implementation plan
