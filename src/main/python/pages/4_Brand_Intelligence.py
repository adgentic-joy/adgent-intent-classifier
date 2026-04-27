"""
Page 4: Brand Intelligence.

Brand visibility scores, gap analysis, and competitor comparison.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from ui_utils import render_domain_selector
from brand_analyzer import (
    compute_brand_visibility,
    find_brand_gaps,
    compare_brands,
    get_top_brands,
)

st.set_page_config(page_title="Adgent Brand Intelligence", page_icon="🏷️", layout="wide")
st.title("Adgent Brand Intelligence")


@st.cache_data(show_spinner="👾 Loading Adgent Brand Intelligence")
def load_data(domain=None):
    from data_loader import load_domain_data, get_all_brands
    df = load_domain_data(domain)
    brands = get_all_brands(df)
    return df, brands


# Sidebar domain selector
selected_domain = render_domain_selector()

data_df, all_brands = load_data(selected_domain)

# --- Top Brands Overview ---
st.subheader("Top Brands by Visibility")

top_brands = get_top_brands(data_df, top_n=20)
top_brands_df = pd.DataFrame(top_brands)

fig = px.bar(
    top_brands_df.head(15),
    x="brand",
    y="mention_count",
    color="visibility_ratio",
    color_continuous_scale="Viridis",
    labels={"mention_count": "URLs Mentioning Brand", "visibility_ratio": "Visibility Ratio"},
    title="Top 15 Brands by Mention Frequency",
)
fig.update_layout(xaxis_tickangle=-45)
st.plotly_chart(fig, use_container_width=True)

# --- Single Brand Deep Dive ---
st.markdown("---")
st.subheader("Brand Deep Dive")

selected_brand = st.selectbox("Select a brand", all_brands)

if selected_brand:
    vis = compute_brand_visibility(selected_brand, data_df)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("URLs Mentioned", vis["url_count"], f"of {vis['total_urls']}")
    col2.metric("Visibility Ratio", f"{vis['visibility_ratio']:.1%}")
    col3.metric("Unique Queries", vis["query_count"])
    col4.metric("Avg Position", f"{vis['avg_position']:.2f}", help="0=start, 1=end of response")

    col_q, col_d = st.columns(2)
    with col_q:
        st.markdown("**Queries where brand appears:**")
        for q in vis["queries"][:10]:
            st.write(f"- {q}")
        if len(vis["queries"]) > 10:
            st.write(f"*...and {len(vis['queries']) - 10} more*")

    with col_d:
        st.markdown("**Domains:**")
        for d in vis["domains"][:10]:
            st.write(f"- {d}")

    # Gap Analysis
    st.markdown("---")
    st.subheader(f"Gap Analysis for {selected_brand}")
    st.markdown(
        f"*URLs where {selected_brand} should appear but doesn't "
        f"(similar queries, competing brands mentioned):*"
    )

    gaps = find_brand_gaps(selected_brand, data_df)
    if gaps:
        gaps_df = pd.DataFrame(gaps)
        st.dataframe(
            gaps_df[["query", "domain", "competing_brands", "similar_brand_query"]],
            use_container_width=True,
            hide_index=True,
        )
        st.info(f"Found **{len(gaps)} retargeting opportunities** for {selected_brand}")
    else:
        st.success(f"No gaps found — {selected_brand} has strong coverage!")

# --- Competitor Comparison ---
st.markdown("---")
st.subheader("Competitor Comparison")

col_a, col_b = st.columns(2)
with col_a:
    brand_a = st.selectbox("Brand A", all_brands, key="brand_a")
with col_b:
    brand_b = st.selectbox(
        "Brand B",
        [b for b in all_brands if b != brand_a],
        key="brand_b",
    )

if st.button("Compare Brands"):
    comparison = compare_brands(brand_a, brand_b, data_df)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"### {brand_a}")
        va = comparison["brand_a"]
        st.metric("Visibility", f"{va['visibility_ratio']:.1%}")
        st.metric("URLs", va["url_count"])
        st.metric("Queries", va["query_count"])

    with col2:
        st.markdown(f"### {brand_b}")
        vb = comparison["brand_b"]
        st.metric("Visibility", f"{vb['visibility_ratio']:.1%}")
        st.metric("URLs", vb["url_count"])
        st.metric("Queries", vb["query_count"])

    st.markdown("---")
    st.write(f"**Shared queries ({comparison['co_occurrence_count']}):** "
             f"{', '.join(comparison['shared_queries'][:5])}")
    st.write(f"**Unique to {brand_a} ({len(comparison['unique_to_a'])}):** "
             f"{', '.join(comparison['unique_to_a'][:5])}")
    st.write(f"**Unique to {brand_b} ({len(comparison['unique_to_b'])}):** "
             f"{', '.join(comparison['unique_to_b'][:5])}")
