"""
Page 5: Analytics Dashboard.

Aggregate stats, embedding comparisons, intent distributions, brand heatmaps.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter

from ui_utils import TIER_LABELS, COLORS, render_domain_selector
from preprocessor import detect_price_sensitivity, extract_brands

st.set_page_config(page_title="Adgent Analytics", page_icon="📈", layout="wide")
st.title("Adgent Analytics")


@st.cache_data(show_spinner="📊 Loading dataset...")
def load_data(domain=None):
    from data_loader import load_domain_data, get_all_brands, get_unique_queries
    df = load_domain_data(domain)
    brands = get_all_brands(df)
    queries = get_unique_queries(df)
    return df, brands, queries


@st.cache_resource(show_spinner="👾 Loading Adgent Analytics")
def load_classifier():
    from classifier import PurchaseIntentClassifier
    clf = PurchaseIntentClassifier()
    try:
        clf.load_indices()
    except Exception:
        pass
    return clf


# Sidebar domain selector
selected_domain = render_domain_selector()

data_df, all_brands, unique_queries = load_data(selected_domain)
classifier = load_classifier()

# --- Summary Stats ---
st.subheader("Dataset Summary")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total URLs", len(data_df))
col2.metric("Unique Queries", len(unique_queries))
col3.metric("Unique Domains", data_df["domain"].nunique())
col4.metric("Unique Brands", len(all_brands))

# Show domain breakdown if viewing all domains
if selected_domain is None and "source_domain" in data_df.columns:
    st.markdown("**URLs by Data Domain:**")
    domain_counts = data_df["source_domain"].value_counts()
    cols = st.columns(len(domain_counts))
    for col, (domain, count) in zip(cols, domain_counts.items()):
        col.metric(domain.capitalize(), count)

# --- Price Sensitivity Distribution ---
st.markdown("---")
col_price, col_resp_len = st.columns(2)

with col_price:
    st.subheader("Price Sensitivity Distribution")
    sensitivities = [
        detect_price_sensitivity(row["query"], row["ai_response"])
        for _, row in data_df.iterrows()
    ]
    sens_counts = Counter(sensitivities)
    fig = px.pie(
        values=list(sens_counts.values()),
        names=list(sens_counts.keys()),
        color=list(sens_counts.keys()),
        color_discrete_map={"budget": "#27AE60", "mid-range": "#F39C12", "premium": "#9B59B6"},
        title="Price Sensitivity of Queries",
    )
    st.plotly_chart(fig, use_container_width=True)

with col_resp_len:
    st.subheader("AI Response Length Distribution")
    resp_lengths = data_df["ai_response"].str.len()
    fig = px.histogram(
        resp_lengths,
        nbins=30,
        labels={"value": "Response Length (chars)", "count": "Count"},
        title="Distribution of AI Response Lengths",
    )
    st.plotly_chart(fig, use_container_width=True)

# --- Brand Mention Analysis ---
st.markdown("---")
st.subheader("Brand Mention Analysis")

brand_counter = Counter()
for brands in data_df["brand_list"]:
    brand_counter.update(brands)

top_15_brands = brand_counter.most_common(15)
fig = px.bar(
    x=[b for b, c in top_15_brands],
    y=[c for b, c in top_15_brands],
    labels={"x": "Brand", "y": "Mention Count"},
    title="Top 15 Most Mentioned Brands",
    color=[c for b, c in top_15_brands],
    color_continuous_scale="Blues",
)
fig.update_layout(xaxis_tickangle=-45, showlegend=False)
st.plotly_chart(fig, use_container_width=True)

# --- Domain Distribution ---
st.subheader("Top Website Domains")
domain_counts = data_df["domain"].value_counts().head(15)
fig = px.bar(
    x=domain_counts.index,
    y=domain_counts.values,
    labels={"x": "Domain", "y": "URL Count"},
    title="Top 15 Domains by URL Count",
)
fig.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig, use_container_width=True)

# --- Brand Co-occurrence Heatmap ---
st.markdown("---")
st.subheader("Brand Co-occurrence Heatmap")
st.markdown("*Which brands appear together in the same AI responses?*")

top_10_brands = [b for b, _ in brand_counter.most_common(10)]
cooccurrence = pd.DataFrame(0, index=top_10_brands, columns=top_10_brands)

for brands in data_df["brand_list"]:
    present = [b for b in brands if b in top_10_brands]
    for i, b1 in enumerate(present):
        for b2 in present[i + 1 :]:
            cooccurrence.loc[b1, b2] += 1
            cooccurrence.loc[b2, b1] += 1

fig = px.imshow(
    cooccurrence,
    labels=dict(color="Co-occurrences"),
    title="Brand Co-occurrence Matrix (Top 10 Brands)",
    color_continuous_scale="YlOrRd",
)
st.plotly_chart(fig, use_container_width=True)

# --- Embedding Comparison (if indices are loaded) ---
if classifier._loaded and len(classifier.taxonomy_indices) > 1:
    st.markdown("---")
    st.subheader("Embedding Tier Comparison")
    st.markdown(
        "*How do different embedding tiers classify the same query? "
        "Shows the top-5 intents per tier for a sample query.*"
    )

    sample_idx = st.selectbox(
        "Select query to compare",
        range(min(20, len(data_df))),
        format_func=lambda i: data_df.iloc[i]["query"],
    )
    sample_row = data_df.iloc[sample_idx]

    tier_top5 = {}
    for tier_name in classifier.taxonomy_indices:
        if tier_name in classifier.embedders or tier_name in classifier.url_indices:
            try:
                results = classifier.classify_single_tier(
                    sample_row["query"],
                    sample_row["ai_response"],
                    tier_name,
                    "cosine",
                    top_k=5,
                )
                if results:
                    tier_top5[tier_name] = [
                        (meta["full_path"].split(">")[-1].strip(), round(score, 4))
                        for meta, score in results
                    ]
            except Exception:
                pass

    if tier_top5:
        comparison_rows = []
        for tier, results in tier_top5.items():
            for rank, (intent, score) in enumerate(results):
                comparison_rows.append({
                    "Tier": TIER_LABELS.get(tier, tier),
                    "Rank": rank + 1,
                    "Intent": intent,
                    "Score": score,
                })

        comp_df = pd.DataFrame(comparison_rows)
        fig = px.bar(
            comp_df,
            x="Intent",
            y="Score",
            color="Tier",
            barmode="group",
            facet_row="Rank",
            title="Top-5 Intents by Embedding Tier",
            height=600,
        )
        st.plotly_chart(fig, use_container_width=True)

# --- Query Word Cloud / Frequency ---
st.markdown("---")
st.subheader("Query Keyword Frequency")

all_words = Counter()
for q in data_df["query"]:
    words = q.lower().split()
    all_words.update(w for w in words if len(w) > 3)

top_words = all_words.most_common(20)
fig = px.bar(
    x=[w for w, c in top_words],
    y=[c for w, c in top_words],
    labels={"x": "Keyword", "y": "Frequency"},
    title="Top 20 Keywords in User Queries",
)
fig.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig, use_container_width=True)
