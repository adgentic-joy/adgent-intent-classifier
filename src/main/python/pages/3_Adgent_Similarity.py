"""
Page 3: Similar URL Finder.

Select a URL from the dataset or enter new text, find the top N most
similar URLs by embedding distance across different tiers.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
import pandas as pd

from ui_utils import render_brand_badges, render_domain_selector, TIER_LABELS

st.set_page_config(page_title="Adgent Similarity", page_icon="🔗", layout="wide")
st.title("Adgent Similarity")
st.markdown("Find URLs with similar content, intent, and audience overlap.")


@st.cache_resource(show_spinner="👾 Loading Adgent Similarity")
def load_classifier():
    from classifier import PurchaseIntentClassifier
    clf = PurchaseIntentClassifier()
    try:
        clf.load_indices()
    except Exception:
        pass
    return clf


@st.cache_data(show_spinner="📊 Loading dataset...")
def load_data(domain=None):
    from data_loader import load_domain_data
    return load_domain_data(domain)


# Sidebar domain selector
selected_domain = render_domain_selector()

classifier = load_classifier()
data_df = load_data(selected_domain)

# --- Input ---
mode = st.radio("Input mode", ["Select from dataset", "Enter custom text"], horizontal=True)

if mode == "Select from dataset":
    selected_idx = st.selectbox(
        "Select a URL",
        range(len(data_df)),
        format_func=lambda i: f"[{i}] {data_df.iloc[i]['query'][:50]}... — {data_df.iloc[i]['domain']}",
    )
    row = data_df.iloc[selected_idx]
    query = row["query"]
    ai_response = row["ai_response"]
    st.info(f"**Query:** {query}\n\n**Domain:** {row['domain']}")
else:
    query = st.text_input("Query", placeholder="basketball shoes affordable")
    ai_response = st.text_area("AI Response", placeholder="Paste AI response...", height=150)

# Options
col_opt1, col_opt2, col_opt3 = st.columns(3)
with col_opt1:
    tier = st.selectbox(
        "Embedding Tier",
        [t for t in classifier.url_indices.keys()] if classifier._loaded else ["sentence_transformer"],
        format_func=lambda t: TIER_LABELS.get(t, t),
    )
with col_opt2:
    metric = st.selectbox("Similarity Metric", ["cosine", "dot_product"])
with col_opt3:
    top_k = st.slider("Number of results", 3, 20, 10)

# Cross-domain search option
search_all_domains = st.checkbox("Search across all domains", value=True)
search_domain = None if search_all_domains else selected_domain

# --- Search ---
if st.button("Find Similar URLs", type="primary", use_container_width=True):
    if not query or not ai_response:
        st.warning("Please provide both query and AI response.")
    elif not classifier._loaded:
        st.error("Classifier not loaded. Run `python index_builder.py` first.")
    else:
        with st.spinner("Searching..."):
            results = classifier.find_similar_urls(
                query, ai_response, tier_name=tier, top_k=top_k, metric=metric,
                source_domain=search_domain,
            )

        if not results:
            st.warning("No results found.")
        else:
            st.subheader(f"Top {len(results)} Similar URLs")
            st.markdown(f"*Using {TIER_LABELS.get(tier, tier)} embeddings with {metric} similarity*")

            # Results table
            rows = []
            for meta, score in results:
                rows.append({
                    "Similarity": f"{score:.4f}",
                    "Data Domain": meta.get("source_domain", ""),
                    "Website": meta.get("domain", ""),
                    "Query": meta.get("query", ""),
                    "Brands": meta.get("brand_mentions", ""),
                })

            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

            # Shared analysis
            st.markdown("---")
            col_shared1, col_shared2 = st.columns(2)

            with col_shared1:
                st.subheader("Shared Brands")
                from collections import Counter
                all_brands = Counter()
                for meta, _ in results:
                    brands = meta.get("brand_mentions", "")
                    if not isinstance(brands, str):
                        brands = ""
                    for b in brands.split(","):
                        b = b.strip()
                        if b:
                            all_brands[b] += 1
                if all_brands:
                    brand_df = pd.DataFrame(
                        all_brands.most_common(15),
                        columns=["Brand", "Occurrences"],
                    )
                    st.bar_chart(brand_df.set_index("Brand"))

            with col_shared2:
                st.subheader("Query Themes")
                all_queries = [meta.get("query", "") for meta, _ in results]
                unique_queries = list(set(all_queries))
                for q in unique_queries[:10]:
                    st.write(f"- {q}")

            # Detail expander
            with st.expander("Detailed Results"):
                for i, (meta, score) in enumerate(results):
                    st.markdown(f"""
                    **#{i + 1}** (similarity: {score:.4f})
                    - **URL:** `{meta.get('url', '')[:80]}...`
                    - **Domain:** {meta.get('domain', '')}
                    - **Data Domain:** {meta.get('source_domain', '')}
                    - **Query:** {meta.get('query', '')}
                    - **Brands:** {meta.get('brand_mentions', '')}
                    ---
                    """)
