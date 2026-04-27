"""
AEO Purchase Intent Classifier — Streamlit App (Main Entry Point).

Run with: streamlit run src/main/python/app.py
"""

import sys
from pathlib import Path

# Add python directory to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st

st.set_page_config(
    page_title="Overview",
    page_icon="👾",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("Adgent Classifier and Lookalikes")
st.markdown("""
### AI Engine Optimization — Intent Classification and Lookalike Platform

This platform classifies AI-cited URLs by **purchase intent** using the IAB taxonomy,
leveraging a **3-tier embedding system** (TF-IDF → MiniLM → Gemini Embeddings)
with **ensemble classification** for robust intent matching.

---

**Navigate using the sidebar** to access different tools:

| Page | Description |
|------|-------------|
| **Classify** | Real-time purchase intent classification for any URL/query/response |
| **Explore** | Browse and filter all classified URLs with intent breakdowns |
| **Similarity** | Find the most similar URLs by embedding distance |
| **Brand Intelligence** | Brand visibility scores, gap analysis, and competitor comparison |
| **Analytics** | Aggregate dashboards: intent distribution, embedding comparison, trends |
| **Publisher Affinity** | Compare AI-cited content with top traffic publisher websites for ad targeting |

---

#### Architecture: 3-Tier Incremental Embedding

| Tier | Method | Quality | Cost |
|------|--------|---------|------|
| 1 | TF-IDF | Baseline (keyword matching) | Free |
| 2 | MiniLM (all-MiniLM-L6-v2) | Good (semantic understanding) | Free (local) |
| 3 | Gemini Embeddings (gemini-embedding-001) | Best (deep contextual) | API cost |

The **ensemble classifier** combines 6 rankers (3 tiers × 2 similarity metrics: cosine + dot product)
via weighted voting to produce robust, explainable purchase intent classifications.

---
""")

# --- Domain & Index Summary ---
try:
    from config import TFIDF_INDEX_DIR, SENTENCE_TRANSFORMER_INDEX_DIR, GENAI_INDEX_DIR, TIER_INDEX_DIRS
    from data_loader import list_domains, load_domain_data
    from domain_embeddings import list_embedded_domains

    # Domain summary
    domains = list_domains()
    if domains:
        st.subheader("Data Domains")
        domain_cols = st.columns(len(domains))
        for col, domain in zip(domain_cols, domains):
            with col:
                try:
                    df = load_domain_data(domain)
                    st.metric(domain.capitalize(), f"{len(df)} URLs")
                except Exception:
                    st.metric(domain.capitalize(), "Error loading")

        # Show per-tier embedding status
        st.markdown("**Embedding Status by Tier:**")
        for tier_name, tier_dir in TIER_INDEX_DIRS.items():
            embedded = list_embedded_domains(tier_dir)
            if embedded:
                st.write(f"  {tier_name}: {', '.join(embedded)} ({len(embedded)} domains)")
            else:
                st.write(f"  {tier_name}: no cached embeddings")
    else:
        st.warning("No data domains found. Add domain folders to `src/main/resources/data/`.")

    # Tier availability
    tiers_available = []
    if (TFIDF_INDEX_DIR / "taxonomy").exists():
        tiers_available.append("TF-IDF")
    if (SENTENCE_TRANSFORMER_INDEX_DIR / "taxonomy").exists():
        tiers_available.append("MiniLM")
    if (GENAI_INDEX_DIR / "taxonomy").exists():
        tiers_available.append("Gemini Embeddings")

    if tiers_available:
        st.success(f"Taxonomy indices loaded: {', '.join(tiers_available)}")
    else:
        st.warning(
            "No taxonomy indices found. Run `python src/main/python/index_builder.py` to build them."
        )
except Exception as e:
    st.error(f"Configuration error: {e}")

st.sidebar.title("adgent.ai")
st.sidebar.markdown("Navigate to a page using the sidebar menu above.")
