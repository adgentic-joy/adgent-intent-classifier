"""
Configuration for the AEO Purchase Intent Classifier.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# --- API Keys ---
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

# --- Production Mode ---
# Set PRODUCTION_MODE=true to disable Gemini API features (LLM re-ranking, URL context)
PRODUCTION_MODE = os.environ.get("PRODUCTION_MODE", "false").lower() == "true"

# --- Model Constants ---
GENAI_EMBEDDING_MODEL = "gemini-embedding-001"
GENAI_EMBEDDING_DIM = 768  # configurable 128→3072, 768 = best tradeoff (MTEB 67.99)
GENAI_TASK_TYPE = "SEMANTIC_SIMILARITY"  # optimized for nearest-neighbor matching
SENTENCE_TRANSFORMER_MODEL = "all-MiniLM-L6-v2"
SENTENCE_TRANSFORMER_DIM = 384
GEMINI_LLM_MODEL = "gemini-2.0-flash"
GEMINI_URL_CONTEXT_MODEL = "gemini-3.1-flash-lite-preview" # "gemini-3-pro-preview"

# --- File Paths ---
RESOURCES_DIR = PROJECT_ROOT / "src" / "main" / "resources"
DATA_DIR = RESOURCES_DIR / "data"  # Multi-domain data: data/<domain>/sample.csv
CLASSIFIED_URLS_DIR = RESOURCES_DIR / "classified_urls"  # Per-domain classified results
TAXONOMY_TSV_PATH = RESOURCES_DIR / "iab_taxonomy.tsv"

INDICES_DIR = PROJECT_ROOT / "data" / "indices"
TFIDF_INDEX_DIR = INDICES_DIR / "tfidf"
SENTENCE_TRANSFORMER_INDEX_DIR = INDICES_DIR / "sentence_transformer"
GENAI_INDEX_DIR = INDICES_DIR / "genai"

# --- Multi-Domain Index Structure ---
EMBEDDINGS_SUBDIR = "embeddings"  # Per-domain raw vectors stored here
TIER_INDEX_DIRS = {
    "tfidf": TFIDF_INDEX_DIR,
    "sentence_transformer": SENTENCE_TRANSFORMER_INDEX_DIR,
    "genai": GENAI_INDEX_DIR,
}

# --- Publisher Affinity Paths ---
PUBLISHER_DATA_DIR = RESOURCES_DIR / "data" / "taxonomy" / "travel"
PUBLISHER_TOP_CSV = PUBLISHER_DATA_DIR / "top_ai_traffic_by_publisher_domain.csv"
PUBLISHER_FULL_CSV = PUBLISHER_DATA_DIR / "ai_traffic_by_country_publisher_and_platform.csv"
PUBLISHER_CONTEXTS_FILE = PUBLISHER_DATA_DIR / "publisher_contexts.json"

# --- Embedding Tier Configuration ---
TIER_WEIGHTS = {
    "tfidf": 1.0,
    "sentence_transformer": 2.0,
    "genai": 3.0,
}

# --- Classification Settings ---
CANDIDATE_TOP_K = 15  # Number of candidates from FAISS search
FINAL_TOP_K = 4       # Number of final intents to return
ENSEMBLE_TOP_K = 10   # Top-K from each ranker before voting

# --- Rate Limiting ---
GENAI_REQUESTS_PER_MINUTE = 300
GENAI_BATCH_SIZE = 50
