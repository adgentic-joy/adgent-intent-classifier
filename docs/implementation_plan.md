# AEO Purchase Intent Classifier — Implementation Plan

## Overview

This document describes the phased implementation of the AEO Purchase Intent Classifier, a system that classifies AI-cited URLs by purchase intent using a 3-tier embedding approach with ensemble classification.

## Architecture

### Core Pipeline

1. **Data Ingestion**: Load multi-domain AI-cited URLs (274 across basketball + travel) and 864 IAB Purchase Intent categories
2. **3-Tier Embedding**: Embed taxonomy and data using TF-IDF, MiniLM, and Gemini Embeddings
3. **FAISS Indexing**: Build vector similarity indices for fast retrieval
4. **Ensemble Classification**: Combine 6 rankers (3 tiers x 2 metrics) via weighted voting
5. **Visualization**: Streamlit UI with 6 interactive pages + Jupyter notebook

### Embedding Tiers

| Tier | Method | Dimension | Weight | Purpose |
|------|--------|-----------|--------|---------|
| 1 | TF-IDF (sklearn) | ~1000 | 1.0 | Baseline — keyword matching |
| 2 | MiniLM (all-MiniLM-L6-v2) | 384 | 2.0 | Semantic understanding |
| 3 | Gemini Embeddings (gemini-embedding-001) | 768 | 3.0 | Deep contextual embeddings |

### Classification

For each URL:
- Each tier produces a query vector from the composite text (query + AI response)
- Each query vector is searched against the taxonomy FAISS index using **cosine similarity** and **dot product** = 6 rankers total
- **Ensemble voter** applies weighted scoring: `weight × (1 / rank) × raw_similarity`
- Top 3-4 intents returned with aggregate score and tier consensus

## Phase 1: Foundation & Data Pipeline

**Files**: `config.py`, `data_loader.py`, `preprocessor.py`, `requirements.txt`

- Project configuration and dependency management
- CSV/TSV data loading with HTML entity cleaning
- Taxonomy parser extracting 864 Purchase Intent categories
- Text preprocessing: composite text builder, price sensitivity detector, brand extractor

## Phase 2: Embedding Engine & FAISS Indices

**Files**: `embedding_engine.py`, `faiss_index.py`, `domain_embeddings.py`, `index_builder.py`

- Three embedder classes (TFIDFEmbedder, SentenceTransformerEmbedder, GoogleGenAIEmbedder)
- FAISSIndex class supporting both cosine similarity and dot product search
- Per-domain embedding cache (`domain_embeddings.py`): `.npz` files with SHA256 staleness detection
- Two-phase incremental index builder: Phase 1 embeds per-domain → Phase 2 combines into unified FAISS

## Phase 3: Ensemble Classifier

**Files**: `classifier.py`, `url_context.py`, `brand_analyzer.py`

- PurchaseIntentClassifier with single-tier and ensemble classification modes
- EnsembleVoter implementing weighted voting across 6 rankers
- Optional LLM re-ranking via Gemini for explanations
- URL context enrichment using Gemini's URL Context tool
- Brand visibility scoring and gap detection

## Phase 4: Streamlit UI

**Files**: `app.py`, `ui_utils.py`, `pages/1-5*.py`

Six interactive pages with a shared domain selector in the sidebar:
1. **Classify URL**: Real-time classification with tier breakdown and per-tier comparison view
2. **Dataset Explorer**: Filterable table with persistent batch classification ("Classify & Save") and CSV export
3. **Similar URLs**: Embedding-based similarity search with cross-domain support and domain filtering
4. **Brand Intelligence**: Visibility scores, gap analysis, competitor comparison per domain
5. **Analytics**: Aggregate charts, embedding comparison, brand heatmaps with domain breakdown
6. **Publisher Affinity**: Compare AI responses with top traffic publisher websites for ad targeting

## Phase 5: Jupyter Notebook

**File**: `notebooks/purchase_intent_classifier_poc.ipynb`

Self-contained notebook (15 cells) walking through the entire pipeline from data loading to export. Does not import from `src/` for maximum shareability.

## Phase 6: Documentation

**Files**: `README.md`, `docs/product_ideas.md`, `docs/implementation_plan.md`

- README with quickstart, architecture diagram, and project structure
- 12 product ideas for the AEO platform
- This implementation plan

## Phase 7: Multi-Domain Architecture

**Files**: `config.py`, `data_loader.py`, `domain_embeddings.py`, `index_builder.py`, `ui_utils.py`, all pages

- Data reorganized from single `data.csv` to `data/<domain>/sample.csv` (basketball, travel)
- `domain_embeddings.py`: Per-domain `.npz` embedding cache with SHA256 hash-based staleness detection
- `index_builder.py` refactored into two-phase incremental build:
  - Phase 1: Embed per-domain → `data/indices/<tier>/embeddings/<domain>.npz`
  - Phase 2: Combine all `.npz` → unified FAISS `url_response` index
- Taxonomy indices are domain-independent (864 categories, built once)
- New CLI flags: `--domain`, `--rebuild-index`, `--force-taxonomy`, `--migrate`
- Domain selector widget (`ui_utils.render_domain_selector()`) shared across all Streamlit pages
- Adding a new domain requires only: placing `data/<domain>/sample.csv` and running `python index_builder.py --domain <name>`

## Phase 8: Persistent Classification Results

**Files**: `config.py`, `data_loader.py`, `classifier.py`, `pages/2_Dataset_Explorer.py`

- Classification results saved to `src/main/resources/classified_urls/<domain>/classified.csv`
- Dataset Explorer loads cached results on page open — no re-classification needed
- "Classify & Save" button runs ensemble per-domain, saves to disk, then reloads
- `data_loader.py`: `save_classified_results()`, `load_classified_results()`, `has_classified_results()`, `classified_results_info()`
- `classifier.py`: `results_to_dataframe()` utility converts batch results to flat CSV format
- CSV format: `url, domain, source_domain, query, brand_mentions, intent_1, score_1, ..., intent_4, score_4`
- Results persist across sessions and browser restarts

## Phase 9: Publisher Affinity

**Files**: `config.py`, `publisher_loader.py` (new), `publisher_index_builder.py` (new), `classifier.py`, `pages/6_Publisher_Affinity.py` (new)

Compare AI-cited URL content with top traffic publisher websites to identify advertising opportunities:

- **Publisher data**: 18 premium publishers + 396 unique domains across 13 IAB categories, 1,991 rows of country/platform/category breakdowns
- **3-phase build pipeline** (`publisher_index_builder.py`):
  - Phase 0: Fetch URL contexts via Gemini for publisher websites, cache to `publisher_contexts.json`
  - Phase 1: Embed publisher contexts using available tiers (reuses fitted TF-IDF vocabulary)
  - Phase 2: Build separate FAISS indices at `data/indices/<tier>/publisher/`
- **Deduplication**: 1,991 CSV rows → 396 unique pageURLs; fetch and embed once per domain
- **Separate FAISS index**: Publisher vectors stored independently — existing taxonomy and url_response indices are untouched
- **Two search directions**:
  - Forward: AI response → publisher FAISS → "Which publishers have similar content?"
  - Reverse: Publisher embedding → url_response FAISS → "Which AI-cited URLs match this publisher?"
- **3-tab Streamlit UI**:
  1. Find Similar Publishers — select AI response, search publisher index, results with IAB categories, traffic, eCPM
  2. Publisher Profile — select publisher, view metadata card, reverse search for matching AI-cited URLs
  3. Publisher Dashboard — summary metrics, country/platform/category filters, traffic charts, embedding status
- **CLI**: `python publisher_index_builder.py` with `--top-only`, `--fetch-only`, `--embed-only`, `--rebuild-index`, `--tiers`, `--force` flags

## Phase 10: Docker & Cloud Run Deployment

**Files**: `Dockerfile` (new), `.dockerignore` (new), `.gitignore` (new), `config.py`, `.streamlit/config.toml`, `requirements.txt`, `requirements-dev.txt` (new), `pages/1_Adgent_Classify.py`

Production deployment on Google Cloud Run with scale-to-zero billing:

- **Docker multi-stage build**: Stage 1 installs deps + pre-downloads MiniLM model (~90MB); Stage 2 copies only runtime artifacts into clean `python:3.11-slim`
- **API key security**: Hardcoded API key fallback removed from `config.py`; `GEMINI_API_KEY` must be injected at runtime via Cloud Run secrets
- **Production mode** (`PRODUCTION_MODE=true`): Disables Gemini API features (LLM re-ranking, URL context fetching) to prevent API key misuse. Core FAISS search works entirely offline.
- **Scale-to-zero**: `--min-instances 0` = $0 when idle; `--startup-cpu-boost` for faster cold starts
- **Requirements split**: `requirements.txt` (production) removes `jupyter` and `umap-learn` (~200-300MB savings); `requirements-dev.txt` extends it for development
- **Server config**: `.streamlit/config.toml` adds `headless=true`, `port=8080`, `address=0.0.0.0` (safe for both local dev and Docker)

## Key Technical Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Multi-tier embeddings | TF-IDF + ST + GenAI | Demonstrates incremental quality improvement |
| Ensemble voting | Weighted mode across 6 rankers | More robust than any single method |
| Both similarity metrics | Cosine + dot product | Capture different similarity aspects |
| FAISS IndexFlatIP | Brute-force exact search | 864+274 vectors makes exact search instant |
| Multi-domain data layout | `data/<domain>/sample.csv` | Easy to add domains without touching code |
| Incremental embedding | Per-domain .npz with SHA256 staleness | Avoids re-computing expensive GenAI embeddings |
| Persistent classification | Per-domain CSV on disk | Survives session restarts, avoids re-running ensemble |
| Self-contained notebook | No src/ imports | Enables easy sharing with stakeholders |
| Optional Gemini features | Works without API key | Tier 1+2 provide a strong baseline |
| Publisher separate FAISS | `<tier>/publisher/` directory | Keeps existing taxonomy/url_response indices untouched |
| Publisher deduplication | 1,991 rows → 396 unique URLs | Fetch and embed once per domain, aggregate metadata |
| No chunking for publishers | Gemini context ~200 words | Within MiniLM ~256 token limit; Gemini handles 2048+ |
| Multi-stage Docker build | Pre-download MiniLM in builder stage | Avoids 90MB download on cold start |
| Production mode gating | `PRODUCTION_MODE` env var | Disables Gemini API features to prevent key misuse |
| Cloud Run scale-to-zero | `--min-instances 0` | $0 billing when idle; pay only on access |
