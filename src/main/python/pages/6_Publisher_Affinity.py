"""
Page 6: Publisher Affinity.

Compare AI-cited URL responses with top travel publisher websites to find
content similarity and identify advertising opportunities.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import streamlit as st
import pandas as pd
import plotly.express as px

from ui_utils import (
    TIER_LABELS, COLORS, render_domain_selector,
    render_publisher_card, render_iab_badge, render_country_badge,
    render_similarity_bar,
)
from config import TIER_INDEX_DIRS

st.set_page_config(page_title="Publisher Affinity", page_icon="📡", layout="wide")
st.title("Publisher Affinity")
st.markdown("Compare AI-cited content with top travel publisher websites to find advertising opportunities.")


# ---------------------------------------------------------------------------
# Cached loaders
# ---------------------------------------------------------------------------

@st.cache_resource(show_spinner="👾 Loading Adgent Publisher Affinity")
def load_classifier():
    from classifier import PurchaseIntentClassifier
    clf = PurchaseIntentClassifier()
    try:
        clf.load_indices()
    except Exception:
        pass
    return clf


@st.cache_resource(show_spinner="🔍 Loading publisher indices...")
def load_publisher_indices():
    """Load publisher FAISS indices for all available tiers."""
    from faiss_index import FAISSIndex
    indices = {}
    for tier_name, tier_dir in TIER_INDEX_DIRS.items():
        pub_dir = tier_dir / "publisher"
        if pub_dir.exists() and (pub_dir / "cosine.faiss").exists():
            indices[tier_name] = FAISSIndex.load(pub_dir)
    return indices


@st.cache_data(show_spinner="📡 Loading publisher data...")
def load_publisher_data():
    from publisher_loader import (
        get_all_publisher_metadata,
        load_publisher_contexts,
        get_publisher_filter_options,
        load_full_publisher_data,
    )
    metadata = get_all_publisher_metadata()
    contexts = load_publisher_contexts()
    filters = get_publisher_filter_options()
    full_df = load_full_publisher_data()
    return metadata, contexts, filters, full_df


@st.cache_data(show_spinner="📊 Loading dataset...")
def load_ai_data(domain=None):
    from data_loader import load_domain_data
    return load_domain_data(domain)


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

selected_domain = render_domain_selector()
classifier = load_classifier()
publisher_indices = load_publisher_indices()
pub_metadata, pub_contexts, filter_options, full_pub_df = load_publisher_data()
data_df = load_ai_data(selected_domain)

# Sidebar status
st.sidebar.markdown("---")
st.sidebar.markdown("**Publisher Index Status**")
if publisher_indices:
    for tier, idx in publisher_indices.items():
        label = TIER_LABELS.get(tier, tier)
        has_embedder = tier in classifier.embedders
        has_url_index = tier in classifier.url_indices
        if has_embedder:
            st.sidebar.markdown(f"- ✅ {label}: {idx.size} publishers")
        elif has_url_index:
            st.sidebar.markdown(f"- ✅ {label}: {idx.size} publishers (dataset only — no API key for custom text)")
        else:
            st.sidebar.markdown(f"- ⚠️ {label}: index built ({idx.size}) but no embedder or pre-computed vectors")
else:
    st.sidebar.warning("No publisher indices built yet. Run `publisher_index_builder.py` first.")

# ---------------------------------------------------------------------------
# Tier / metric selectors (shared across tabs)
# ---------------------------------------------------------------------------

# A tier needs a publisher index AND either:
#   - a functional embedder (for custom text), OR
#   - a url_response index (for pre-computed vector lookup from dataset)
available_tiers = [
    t for t in TIER_INDEX_DIRS
    if t in publisher_indices and (t in classifier.embedders or t in classifier.url_indices)
]


def _format_number(n):
    """Format large numbers with K/M suffix."""
    if n is None or pd.isna(n):
        return "N/A"
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.0f}K"
    return str(int(n))


# ---------------------------------------------------------------------------
# TABS
# ---------------------------------------------------------------------------

tab1, tab2, tab3 = st.tabs([
    "Find Similar Publishers",
    "Publisher Profile",
    "Publisher Dashboard",
])


# ===== TAB 1: Find Similar Publishers (AI Response -> Publishers) ==========

with tab1:
    if not available_tiers:
        st.warning("No publisher indices available. Build them with `publisher_index_builder.py`.")
    elif data_df is None or data_df.empty:
        st.warning("No AI-cited URL data loaded.")
    else:
        # --- Input ---
        input_mode = st.radio(
            "Input mode", ["Select from dataset", "Enter custom text"],
            horizontal=True, key="pub_input_mode",
        )

        if input_mode == "Select from dataset":
            options = [
                f"[{i}] {row['query'][:60]}... — {row.get('domain', '')}"
                for i, row in data_df.iterrows()
            ]
            selected_idx = st.selectbox("Select a URL", range(len(options)), format_func=lambda i: options[i])
            row = data_df.iloc[selected_idx]
            query = row["query"]
            ai_response = row.get("ai_response", "")
            st.info(f"**Query:** {query[:120]}\n\n**Domain:** {row.get('domain', '')}")
        else:
            query = st.text_input("Query", placeholder="e.g., best flight deals to Europe")
            ai_response = st.text_area("AI Response", height=100, placeholder="Paste the AI response text...")

        # --- Controls ---
        col1, col2, col3 = st.columns(3)
        with col1:
            tier = st.selectbox(
                "Embedding Tier", available_tiers,
                format_func=lambda t: TIER_LABELS.get(t, t), key="pub_tier",
            )
        with col2:
            metric = st.selectbox("Similarity Metric", ["cosine", "dot_product"], key="pub_metric")
        with col3:
            top_k = st.slider("Number of Results", 3, 30, 10, key="pub_topk")

        # --- Search ---
        if st.button("Find Similar Publishers", type="primary", key="pub_search"):
            if not query or not ai_response:
                st.warning("Please provide both query and AI response.")
            else:
                with st.spinner("Searching publisher index..."):
                    # Try pre-computed vector first (no API call needed)
                    precomputed = None
                    if input_mode == "Select from dataset":
                        precomputed = classifier.lookup_url_vector(
                            tier, query, url=row.get("url"),
                        )

                    if precomputed is None and tier not in classifier.embedders:
                        st.error(
                            f"**{TIER_LABELS.get(tier, tier)}** requires an API key for custom text. "
                            f"Select a URL from the dataset or use a local tier (TF-IDF / MiniLM)."
                        )
                        results = []
                    else:
                        results = classifier.find_similar_publishers(
                            query, ai_response, tier_name=tier, top_k=top_k,
                            metric=metric, query_vector=precomputed,
                        )

                if not results:
                    if tier in classifier.embedders or (input_mode == "Select from dataset" and tier in classifier.url_indices):
                        st.info("No results found. The publisher index may not be built for this tier.")
                else:
                    st.session_state["pub_results"] = results

        # --- Post-search: Filters, Chart, Cards ---
        if st.session_state.get("pub_results"):
            results = st.session_state["pub_results"]

            st.success(
                f"Found {len(results)} similar publishers using "
                f"**{TIER_LABELS.get(tier, tier)}** ({metric})"
            )

            # Extract unique countries and IAB categories from results
            all_countries_in_results = sorted(set(
                c for meta, _ in results
                for c in (meta.get("countries", []) if isinstance(meta.get("countries"), list) else [])
            ))
            all_cats_in_results = sorted(set(
                c for meta, _ in results
                for c in (meta.get("iab_categories", []) if isinstance(meta.get("iab_categories"), list) else [])
            ))

            # Filter controls
            st.markdown("---")
            filter_col1, filter_col2 = st.columns(2)
            with filter_col1:
                sel_countries = st.multiselect(
                    "Filter by Country", all_countries_in_results, key="tab1_country_filter",
                )
            with filter_col2:
                sel_cats = st.multiselect(
                    "Filter by IAB Category", all_cats_in_results, key="tab1_cat_filter",
                )

            # Apply filters
            filtered = results
            if sel_countries:
                filtered = [
                    (m, s) for m, s in filtered
                    if any(c in sel_countries for c in m.get("countries", []))
                ]
            if sel_cats:
                filtered = [
                    (m, s) for m, s in filtered
                    if any(c in sel_cats for c in m.get("iab_categories", []))
                ]

            st.caption(f"Showing {len(filtered)} of {len(results)} results")

            # --- Plotly chart: Similarity by IAB Category ---
            chart_rows = []
            for meta, score in filtered:
                cats = meta.get("iab_categories", [])
                url = meta.get("page_url", "")
                # Truncate URL for chart legend
                short_url = url.replace("https://", "").replace("http://", "").split("/")[0]
                for cat in (cats if cats else ["Uncategorized"]):
                    chart_rows.append({
                        "Publisher": short_url,
                        "IAB Category": cat,
                        "Similarity": round(score, 4),
                    })

            if chart_rows:
                chart_df = pd.DataFrame(chart_rows)
                fig = px.bar(
                    chart_df.sort_values("Similarity", ascending=False),
                    x="IAB Category",
                    y="Similarity",
                    color="Publisher",
                    barmode="group",
                    title="Similarity Distribution by IAB Category",
                    color_discrete_sequence=[
                        COLORS["primary"], COLORS["success"], COLORS["warning"],
                        COLORS["info"], COLORS["genai"], COLORS["danger"],
                        COLORS["tfidf"], COLORS["sentence_transformer"],
                    ],
                )
                fig.update_layout(
                    xaxis_tickangle=-45,
                    plot_bgcolor="#f4f3ed",
                    paper_bgcolor="#f4f3ed",
                    height=420,
                    legend=dict(font=dict(size=10)),
                )
                st.plotly_chart(fig, use_container_width=True)

            # --- Publisher Cards ---
            st.markdown("---")
            st.subheader("Results")
            for rank, (meta, score) in enumerate(filtered):
                render_publisher_card(meta, score, rank + 1, contexts=pub_contexts)


# ===== TAB 2: Publisher Profile (Publisher -> AI Responses) ================

with tab2:
    if not pub_metadata:
        st.warning("No publisher data loaded.")
    else:
        # Publisher selector
        pub_urls = sorted(pub_metadata.keys())
        selected_pub = st.selectbox(
            "Select Publisher",
            pub_urls,
            format_func=lambda u: f"{'[Premium] ' if pub_metadata[u].get('is_premium') else ''}{u}",
            key="pub_profile_select",
        )

        if selected_pub:
            meta = pub_metadata[selected_pub]

            # ===== Styled Publisher Profile Card =====
            with st.container(border=True):
                # Header: URL + premium badge
                premium_html = (
                    f' <span style="background:{COLORS["primary"]};color:white;padding:4px 12px;'
                    f'border-radius:16px;font-size:0.65em;vertical-align:middle;">PREMIUM</span>'
                    if meta.get("is_premium") else ""
                )
                st.markdown(
                    f'<h2 style="margin-bottom:4px;">{selected_pub}{premium_html}</h2>',
                    unsafe_allow_html=True,
                )

                # Metrics row
                mc1, mc2, mc3, mc4 = st.columns(4)
                countries = meta.get("countries", [])
                platforms = meta.get("platforms", [])
                cats = meta.get("iab_categories", [])
                with mc1:
                    st.metric("Countries", len(countries) if isinstance(countries, list) else 0)
                with mc2:
                    st.metric("Platforms", len(platforms) if isinstance(platforms, list) else 0)
                with mc3:
                    st.metric("Total Requests", _format_number(meta.get("total_requests_max", 0)))
                with mc4:
                    ecpm = meta.get("ecpm_max", 0)
                    st.metric("eCPM", f"${ecpm:.2f}" if ecpm and not pd.isna(ecpm) else "N/A")

                # IAB Category badges
                if cats and isinstance(cats, list):
                    st.markdown("**Content Categories**")
                    badges_html = " ".join(render_iab_badge(c) for c in cats)
                    st.markdown(
                        f'<div style="margin:6px 0;">{badges_html}</div>',
                        unsafe_allow_html=True,
                    )

                # Country badges
                if countries and isinstance(countries, list):
                    st.markdown("**Geographic Reach**")
                    country_html = " ".join(render_country_badge(c) for c in countries)
                    st.markdown(
                        f'<div style="margin:6px 0;">{country_html}</div>',
                        unsafe_allow_html=True,
                    )

                # Traffic by country chart (if data available)
                if full_pub_df is not None and not full_pub_df.empty:
                    pub_rows = full_pub_df[full_pub_df["pageURL"] == selected_pub]
                    if (
                        not pub_rows.empty
                        and "Country" in pub_rows.columns
                        and "Total Requests" in pub_rows.columns
                    ):
                        country_traffic = (
                            pub_rows.groupby("Country")["Total Requests"]
                            .sum()
                            .sort_values(ascending=True)
                        )
                        if len(country_traffic) > 1:
                            fig = px.bar(
                                x=country_traffic.values,
                                y=country_traffic.index,
                                orientation="h",
                                labels={"x": "Total Requests", "y": "Country"},
                                title="Traffic by Country",
                                color_discrete_sequence=[COLORS["primary"]],
                            )
                            fig.update_layout(
                                height=max(200, len(country_traffic) * 40),
                                plot_bgcolor="#f4f3ed",
                                paper_bgcolor="#f4f3ed",
                                showlegend=False,
                                margin=dict(l=0, r=0, t=40, b=0),
                            )
                            st.plotly_chart(fig, use_container_width=True)

            # ===== URL Context (prominent, not hidden) =====
            ctx = pub_contexts.get(selected_pub)
            if ctx:
                with st.container(border=True):
                    st.markdown("**📄 URL Context Summary**")
                    st.markdown(ctx)
            else:
                st.info("No URL context fetched yet for this publisher.")

            # ===== Reverse Search: Publisher -> AI Responses =====
            st.markdown("---")
            st.subheader("Similar AI-Cited URLs")

            if not available_tiers:
                st.warning("No publisher indices built.")
            else:
                rc1, rc2, rc3 = st.columns(3)
                with rc1:
                    rev_tier = st.selectbox(
                        "Tier", available_tiers,
                        format_func=lambda t: TIER_LABELS.get(t, t),
                        key="pub_rev_tier",
                    )
                with rc2:
                    rev_metric = st.selectbox("Metric", ["cosine", "dot_product"], key="pub_rev_metric")
                with rc3:
                    rev_topk = st.slider("Results", 3, 20, 10, key="pub_rev_topk")

                if st.button("Find Similar AI Responses", key="pub_rev_search"):
                    pub_index = publisher_indices.get(rev_tier)
                    if not pub_index:
                        st.warning(f"Publisher index not available for {TIER_LABELS.get(rev_tier, rev_tier)}.")
                    else:
                        # Find this publisher's vector
                        pub_idx = None
                        for i, m in enumerate(pub_index.metadata):
                            if m.get("page_url") == selected_pub:
                                pub_idx = i
                                break

                        if pub_idx is None:
                            st.warning("Publisher not found in the index. It may not have been embedded.")
                        else:
                            pub_vector = pub_index.raw_vectors[pub_idx]
                            with st.spinner("Searching AI-cited URL index..."):
                                rev_results = classifier.find_ai_responses_for_publisher(
                                    pub_vector,
                                    tier_name=rev_tier,
                                    top_k=rev_topk,
                                    metric=rev_metric,
                                    source_domain=selected_domain,
                                )

                            if not rev_results:
                                st.info("No similar AI responses found.")
                            else:
                                st.success(f"Found {len(rev_results)} similar AI-cited URLs")
                                for url_meta, score in rev_results:
                                    with st.container(border=True):
                                        res_col1, res_col2 = st.columns([1, 3])
                                        with res_col1:
                                            st.markdown(
                                                render_similarity_bar(score),
                                                unsafe_allow_html=True,
                                            )
                                        with res_col2:
                                            domain = url_meta.get("domain", "")
                                            query_text = url_meta.get("query", "")[:120]
                                            st.markdown(f"**{domain}**")
                                            st.caption(query_text)
                                            brands = url_meta.get("brand_mentions", "")
                                            if brands and isinstance(brands, str) and brands.strip():
                                                st.caption(f"🏷️ Brands: {brands}")
                                            src_domain = url_meta.get("source_domain", "")
                                            if src_domain:
                                                st.caption(f"📁 {src_domain}")


# ===== TAB 3: Publisher Dashboard ==========================================

with tab3:
    if full_pub_df is None or full_pub_df.empty:
        st.warning("No publisher data loaded.")
    else:
        # --- Summary metrics ---
        total_unique = len(pub_metadata)
        embedded_count = sum(idx.size for idx in publisher_indices.values()) if publisher_indices else 0
        # Use first index size since all tiers have same publishers
        if publisher_indices:
            embedded_count = next(iter(publisher_indices.values())).size
        premium_count = sum(1 for m in pub_metadata.values() if m.get("is_premium"))
        n_categories = len(filter_options.get("iab_categories", []))

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric("Total Publishers", total_unique)
        with m2:
            st.metric("Embedded", embedded_count)
        with m3:
            st.metric("Premium", premium_count)
        with m4:
            st.metric("IAB Categories", n_categories)

        # --- Filters ---
        st.markdown("---")
        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            sel_countries = st.multiselect(
                "Filter by Country",
                filter_options.get("countries", []),
                key="dash_countries",
            )
        with fc2:
            sel_platforms = st.multiselect(
                "Filter by Platform",
                filter_options.get("platforms", []),
                key="dash_platforms",
            )
        with fc3:
            sel_categories = st.multiselect(
                "Filter by IAB Category",
                filter_options.get("iab_categories", []),
                key="dash_categories",
            )

        # Apply filters
        filtered_df = full_pub_df.copy()
        if sel_countries:
            filtered_df = filtered_df[filtered_df["Country"].isin(sel_countries)]
        if sel_platforms:
            filtered_df = filtered_df[filtered_df["Platform"].isin(sel_platforms)]
        if sel_categories and "IAB Publisher Domain Category" in filtered_df.columns:
            filtered_df = filtered_df[filtered_df["IAB Publisher Domain Category"].isin(sel_categories)]

        st.caption(f"Showing {len(filtered_df)} rows ({filtered_df['pageURL'].nunique()} unique publishers)")

        # --- Charts ---
        st.markdown("---")
        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            st.subheader("Traffic by IAB Category")
            if "IAB Publisher Domain Category" in filtered_df.columns:
                cat_traffic = (
                    filtered_df.groupby("IAB Publisher Domain Category")["Total Requests"]
                    .sum()
                    .sort_values(ascending=True)
                    .tail(15)
                )
                st.bar_chart(cat_traffic)

        with chart_col2:
            st.subheader("Top 15 Publishers by eCPM")
            if "eCPM" in filtered_df.columns:
                top_ecpm = (
                    filtered_df.groupby("pageURL")["eCPM"]
                    .max()
                    .sort_values(ascending=True)
                    .tail(15)
                )
                st.bar_chart(top_ecpm)

        # Country distribution
        if "Country" in filtered_df.columns:
            st.subheader("Publisher Distribution by Country")
            country_counts = filtered_df["pageURL"].groupby(filtered_df["Country"]).nunique()
            st.bar_chart(country_counts)

        # --- Full table ---
        st.markdown("---")
        st.subheader("Publisher Data")
        display_cols = [c for c in ["pageURL", "Country", "Platform", "IAB Publisher Domain Category", "Total Requests", "eCPM"] if c in filtered_df.columns]
        st.dataframe(
            filtered_df[display_cols].sort_values("Total Requests", ascending=False),
            use_container_width=True,
            hide_index=True,
        )

        # --- Embedding status ---
        st.markdown("---")
        st.subheader("Embedding Status")
        if publisher_indices:
            status_rows = []
            for tier_name, idx in publisher_indices.items():
                status_rows.append({
                    "Tier": TIER_LABELS.get(tier_name, tier_name),
                    "Built": "Yes",
                    "Vectors": idx.size,
                    "Dimension": idx.dimension,
                })
            # Show missing tiers
            for tier_name in TIER_INDEX_DIRS:
                if tier_name not in publisher_indices:
                    status_rows.append({
                        "Tier": TIER_LABELS.get(tier_name, tier_name),
                        "Built": "No",
                        "Vectors": 0,
                        "Dimension": "-",
                    })
            st.dataframe(pd.DataFrame(status_rows), use_container_width=True, hide_index=True)
        else:
            st.info("No publisher indices built yet.")
