"""
Page 2: Dataset Explorer.

Browse and filter all rows with classified purchase intents.
Classifications are persisted to disk per-domain so they survive session restarts.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
import pandas as pd

from ui_utils import render_intent_card, render_brand_badges, render_domain_selector, TIER_LABELS
from preprocessor import detect_price_sensitivity

st.set_page_config(page_title="Adgent Explore", page_icon="👾", layout="wide")
st.title("Adgent Explore")


@st.cache_resource(show_spinner="👾 Loading Adgent Explore")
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
    from data_loader import load_domain_data, get_all_brands
    df = load_domain_data(domain)
    brands = get_all_brands(df)
    return df, brands


# Sidebar domain selector
selected_domain = render_domain_selector()

# Load data
data_df, all_brands = load_data(selected_domain)
classifier = load_classifier()

# --- Classification Status ---
from data_loader import (
    list_domains,
    has_classified_results,
    classified_results_info,
    load_classified_results,
    save_classified_results,
)

# Show classification status per domain
domains_to_show = [selected_domain] if selected_domain else list_domains()
status_parts = []
for d in domains_to_show:
    info = classified_results_info(d)
    if info["exists"]:
        mod_date = info["modified"].strftime("%b %d, %H:%M") if info["modified"] else "unknown"
        status_parts.append(f"**{d.capitalize()}**: {info['row_count']} URLs classified ({mod_date})")
    else:
        status_parts.append(f"**{d.capitalize()}**: not classified")

st.markdown(" | ".join(status_parts))

# Load cached classified results
cached_classified_df = load_classified_results(selected_domain)

# --- Filters ---
st.sidebar.header("Filters")

query_filter = st.sidebar.text_input("Search queries", placeholder="basketball shoes...")
domain_filter = st.sidebar.multiselect(
    "Website Domains",
    sorted(data_df["domain"].unique()),
)
brand_filter = st.sidebar.multiselect("Brands", all_brands)

# Apply filters to source data
filtered_df = data_df.copy()
if query_filter:
    filtered_df = filtered_df[
        filtered_df["query"].str.contains(query_filter, case=False, na=False)
    ]
if domain_filter:
    filtered_df = filtered_df[filtered_df["domain"].isin(domain_filter)]
if brand_filter:
    brand_filter_lower = {b.lower() for b in brand_filter}
    filtered_df = filtered_df[
        filtered_df["brand_list"].apply(
            lambda brands: any(b.lower() in brand_filter_lower for b in brands)
        )
    ]

st.write(f"Showing **{len(filtered_df)}** of {len(data_df)} URLs")

# --- Classify & Save Button ---
col_btn1, col_btn2 = st.columns([1, 1])

with col_btn1:
    classify_btn = st.button("Classify & Save", type="primary", use_container_width=True)
with col_btn2:
    download_ready = cached_classified_df is not None
    # Download button (only if cached results exist)
    if download_ready:
        csv_export = cached_classified_df.to_csv(index=False)
        st.download_button(
            "Download Classified CSV",
            csv_export,
            "classified_urls.csv",
            "text/csv",
            use_container_width=True,
        )

if classify_btn and classifier._loaded:
    # Classify per-domain and save each separately
    target_domains = [selected_domain] if selected_domain else list_domains()

    for domain in target_domains:
        from data_loader import load_domain_data as _load_domain
        domain_df = _load_domain(domain)
        total = len(domain_df)
        st.write(f"Classifying **{domain}** ({total} URLs)...")

        progress = st.progress(0)
        status_text = st.empty()

        def progress_cb(current, total_count):
            progress.progress(current / total_count)
            status_text.text(f"  {domain}: {current}/{total_count}...")

        batch_results = classifier.classify_batch(domain_df, progress_callback=progress_cb)

        # Convert to flat DataFrame and save
        results_df = classifier.results_to_dataframe(domain_df, batch_results)
        save_classified_results(domain, results_df)

        progress.empty()
        status_text.success(f"{domain.capitalize()}: {total} URLs classified and saved!")

    st.rerun()

elif classify_btn and not classifier._loaded:
    st.error("Classifier not loaded. Run `python index_builder.py` first.")

# --- Table View ---
# If we have classified results, merge intent columns into the display
if cached_classified_df is not None:
    # Join classified intents onto the filtered data by URL
    display_df = filtered_df.copy()

    # Build lookup from URL → classified row
    classified_lookup = cached_classified_df.set_index("url")

    intent_cols = [c for c in cached_classified_df.columns if c.startswith("intent_") or c.startswith("score_")]

    for col in intent_cols:
        display_df[col] = display_df["url"].map(
            lambda u, c=col: classified_lookup.at[u, c] if u in classified_lookup.index else ""
        )

    show_cols = ["query", "domain", "brand_mentions", "intent_1", "score_1", "intent_2", "score_2"]
    if "source_domain" in display_df.columns:
        show_cols = ["source_domain"] + show_cols

    st.dataframe(
        display_df[show_cols].reset_index(drop=True),
        use_container_width=True,
        height=400,
    )
else:
    display_cols = ["domain", "query", "brand_mentions"]
    if "source_domain" in filtered_df.columns:
        display_cols = ["source_domain"] + display_cols
    st.dataframe(
        filtered_df[display_cols].reset_index(drop=True),
        use_container_width=True,
        height=400,
    )

# --- Detail View ---
st.markdown("---")
st.subheader("URL Detail")

if len(filtered_df) == 0:
    st.info("No URLs match the current filters.")
else:
    row_idx = st.number_input(
        "Select row index to inspect",
        min_value=0,
        max_value=len(filtered_df) - 1,
        value=0,
    )

if len(filtered_df) > 0:
    row = filtered_df.iloc[row_idx]

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown(f"**URL:** `{row['url'][:100]}...`")
        st.markdown(f"**Domain:** {row['domain']}")
        if "source_domain" in row:
            st.markdown(f"**Data Domain:** {row['source_domain']}")
        st.markdown(f"**Query:** {row['query']}")
        st.markdown(f"**Brands:** {row['brand_mentions']}")

        with st.expander("Full AI Response", expanded=False):
            st.write(row["ai_response"][:3000])

    with col2:
        st.markdown(f"**Price Sensitivity:** {detect_price_sensitivity(row['query'], row['ai_response'])}")

        # Show classification from cached results
        if cached_classified_df is not None:
            url = row["url"]
            match = cached_classified_df[cached_classified_df["url"] == url]
            if not match.empty:
                match_row = match.iloc[0]
                st.markdown("**Purchase Intents:**")
                for k in range(1, 5):
                    intent_col = f"intent_{k}"
                    score_col = f"score_{k}"
                    if intent_col in match_row and match_row[intent_col]:
                        path = match_row[intent_col]
                        score = match_row[score_col]
                        leaf = path.split(">")[-1].strip() if ">" in str(path) else path
                        st.write(f"  {k}. **{leaf}** ({score:.3f})")
