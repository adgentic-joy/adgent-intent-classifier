"""
Page 1: Real-Time Purchase Intent Classifier.

Input a URL, query, and AI response → get top 3-4 purchase intents
with scores, reasons, and tier consensus information.

Includes a side-by-side tier comparison view showing how each
embedding tier independently classifies the same input.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
import pandas as pd

from ui_utils import (
    render_intent_card,
    render_brand_badges,
    render_price_sensitivity_badge,
    render_recommendation_strength,
    render_tier_comparison_columns,
    render_domain_selector,
    TIER_LABELS,
)
from preprocessor import detect_price_sensitivity, extract_brands, estimate_recommendation_strength

st.set_page_config(page_title="Adgent Classify", page_icon="👾", layout="wide")
st.title("Adgent Classify")
st.markdown("Enter a URL, query, and AI response to classify purchase intent.")


@st.cache_resource(show_spinner="👾 Loading Adgent Classify")
def load_classifier():
    from classifier import PurchaseIntentClassifier
    clf = PurchaseIntentClassifier()
    try:
        clf.load_indices()
    except Exception as e:
        st.error(f"Failed to load indices: {e}")
    return clf


@st.cache_data(show_spinner="📊 Loading dataset...")
def load_sample_data(domain=None):
    from data_loader import load_domain_data
    return load_domain_data(domain)


# Sidebar domain selector
selected_domain = render_domain_selector()

# Load resources
classifier = load_classifier()
sample_df = load_sample_data(selected_domain)

# --- Input Section ---
col_input, col_options = st.columns([3, 1])

with col_input:
    # Option to load from dataset
    use_sample = st.checkbox("Load from dataset sample")

    if use_sample:
        sample_idx = st.selectbox(
            "Select a row",
            range(len(sample_df)),
            format_func=lambda i: f"[{i}] {sample_df.iloc[i]['query'][:60]}... ({sample_df.iloc[i]['domain']})",
        )
        row = sample_df.iloc[sample_idx]
        url_input = st.text_input("URL", value=row["url"])
        query_input = st.text_input("Query", value=row["query"])
        response_input = st.text_area("AI Response", value=row["ai_response"][:2000], height=200)
        brands_in_data = row["brand_mentions"]
    else:
        url_input = st.text_input("URL", placeholder="https://example.com/article")
        query_input = st.text_input("Query", placeholder="basketball shoes affordable under 100")
        response_input = st.text_area(
            "AI Response",
            placeholder="Paste the AI-generated response here...",
            height=200,
        )
        brands_in_data = ""

with col_options:
    st.markdown("#### Options")
    from config import PRODUCTION_MODE
    if PRODUCTION_MODE:
        use_llm = False
        use_url_context = False
        st.caption("🔒 LLM re-ranking and URL context are disabled in production mode.")
    else:
        use_llm = st.checkbox("LLM re-ranking (Gemini)", value=False)
        use_url_context = st.checkbox("Fetch URL context", value=False)
    top_k = st.slider("Number of intents", 2, 8, 4)

# --- Classify Button ---
if st.button("Classify", type="primary", use_container_width=True):
    if not query_input or not response_input:
        st.warning("Please enter both a query and an AI response.")
    else:
        with st.spinner("Classifying..."):
            # Optional URL context
            url_context = None
            if use_url_context and url_input:
                from url_context import fetch_url_context
                with st.status("Fetching URL context..."):
                    url_context = fetch_url_context(url_input, query_input)
                    if url_context:
                        st.write(f"Context extracted ({len(url_context)} chars)")

            # Run ensemble classification (always, even for LLM mode)
            ensemble_results = classifier.classify_ensemble(
                query_input, response_input, top_k=top_k, url_context=url_context
            )

            # If LLM mode, also get LLM-reranked results
            if use_llm:
                results = classifier.classify_with_llm(
                    query_input, response_input,
                    candidates=ensemble_results[:10],
                    top_k=top_k, url_context=url_context,
                )
            else:
                results = ensemble_results

            # Run per-tier classification (cosine only) for comparison view
            # Includes tiers using pre-computed vectors (e.g. genai without API key)
            per_tier_results = {}
            for tier_name in classifier.taxonomy_indices:
                if tier_name in classifier.embedders or tier_name in classifier.url_indices:
                    try:
                        res = classifier.classify_single_tier(
                            query_input, response_input, tier_name, "cosine",
                            top_k=5, url_context=url_context,
                        )
                        if res:
                            per_tier_results[tier_name] = res
                    except Exception:
                        pass

        # --- Results Section ---
        st.markdown("---")
        col_results, col_meta = st.columns([2, 1])

        with col_results:
            st.subheader("Purchase Intents")
            for i, intent in enumerate(results):
                render_intent_card(intent, index=i)

        with col_meta:
            st.subheader("Metadata")

            # Brands
            st.markdown("**Brands Detected**")
            brands = extract_brands(brands_in_data) if brands_in_data else []
            if brands:
                render_brand_badges(brands)
            else:
                st.write("No brand data available")

            # Price Sensitivity
            st.markdown("**Price Sensitivity**")
            sensitivity = detect_price_sensitivity(query_input, response_input)
            render_price_sensitivity_badge(sensitivity)

            # Recommendation Strength
            st.markdown("**Recommendation Strength**")
            strength = estimate_recommendation_strength(response_input)
            render_recommendation_strength(strength)

            # Tier Agreement Summary
            st.markdown("**Tier Agreement**")
            for intent in results:
                tiers = intent.get("contributing_tiers", [])
                st.write(
                    f"  {intent['full_path'].split('>')[-1].strip()}: "
                    f"{len(tiers)}/{len(classifier.taxonomy_indices)} tiers"
                )

        # --- Per-Tier Comparison View ---
        if per_tier_results:
            render_tier_comparison_columns(
                per_tier_results, ensemble_results, top_n=5
            )
