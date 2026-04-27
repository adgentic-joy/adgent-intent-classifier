"""
Shared Streamlit UI components and utilities.
"""

import streamlit as st
from typing import List, Dict, Optional, Tuple


# Color scheme — Anthropic-inspired warm palette
COLORS = {
    "primary": "#bb5a38",
    "success": "#6b8f71",
    "warning": "#b08d57",
    "danger": "#c25650",
    "info": "#7a8b99",
    "tfidf": "#c4644a",
    "sentence_transformer": "#b08d57",
    "genai": "#5a9a6b",
    "ensemble": "#bb5a38",
}

TIER_LABELS = {
    "tfidf": "TF-IDF",
    "sentence_transformer": "MiniLM",
    "genai": "Gemini Embeddings",
}

# Ordered list for consistent left-to-right display (quality ascending)
TIER_ORDER = ["tfidf", "sentence_transformer", "genai"]


def _score_color(score: float) -> str:
    """Return a color string based on score threshold."""
    if score >= 0.8:
        return COLORS["success"]
    elif score >= 0.5:
        return COLORS["warning"]
    return COLORS["danger"]


def _leaf_name(full_path: str) -> str:
    """Extract the leaf category name from a full taxonomy path."""
    return full_path.split(">")[-1].strip()


def render_intent_card(intent: Dict, index: int = 0):
    """Render a purchase intent result as a styled card.

    Uses native Streamlit components to avoid HTML rendering issues.
    """
    path = intent.get("full_path", "Unknown")
    score = intent.get("score", 0)
    reason = intent.get("reason", "")
    contributing = intent.get("contributing_tiers", [])
    agreement = intent.get("tier_agreement", 0)

    color = _score_color(score)

    with st.container(border=True):
        col_name, col_score = st.columns([4, 1])
        with col_name:
            st.markdown(f"**#{index + 1} {path}**")
        with col_score:
            st.markdown(
                f'<span style="font-size:1.3em;font-weight:700;color:{color};float:right;">'
                f'{score:.2f}</span>',
                unsafe_allow_html=True,
            )

        # Progress bar
        st.progress(min(max(score, 0.0), 1.0))

        # Reason (from LLM re-ranking)
        if reason:
            st.caption(reason)

        # Tier badges
        tier_text = ", ".join(TIER_LABELS.get(t, t) for t in contributing)
        if contributing:
            badges = " ".join(
                f'<span style="background-color:{COLORS.get(t, "#999")};color:white;'
                f'padding:2px 8px;border-radius:10px;font-size:0.75em;margin-right:4px;">'
                f'{TIER_LABELS.get(t, t)}</span>'
                for t in contributing
            )
            st.markdown(
                f'<span style="font-size:0.8em;color:#888;">Tiers agreed ({agreement}): </span>'
                f'{badges}',
                unsafe_allow_html=True,
            )


def render_tier_mini_card(item, rank: int, tier_key: str):
    """Render a compact intent card for tier comparison columns.

    Args:
        item: Either (metadata, score) tuple from single-tier or dict from ensemble.
        rank: 0-indexed rank position.
        tier_key: Tier identifier for color coding.
    """
    if isinstance(item, tuple):
        meta, score = item
        path = meta.get("full_path", "Unknown")
    else:
        path = item.get("full_path", "Unknown")
        score = item.get("score", 0)

    leaf = _leaf_name(path)
    color = COLORS.get(tier_key, "#999")
    score_color = _score_color(score)

    with st.container(border=True):
        st.markdown(
            f'<div style="border-left:3px solid {color};padding-left:8px;">'
            f'<span style="font-weight:600;font-size:0.9em;">#{rank + 1} {leaf}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )
        st.progress(min(max(score, 0.0), 1.0))
        st.caption(f"Score: {score:.4f}")
        # Show full path in a tooltip-like collapsed detail
        st.caption(f"_{path}_", help=path)


def render_tier_comparison_columns(
    per_tier_results: Dict[str, List[Tuple[Dict, float]]],
    ensemble_results: List[Dict],
    top_n: int = 5,
):
    """Render side-by-side tier comparison columns.

    Shows how each embedding tier independently classifies the same input,
    with the ensemble result as the rightmost column.

    Args:
        per_tier_results: {tier_name: [(metadata, score), ...]} from classify_single_tier
        ensemble_results: Final ensemble voted results (list of dicts)
        top_n: Number of results to show per tier
    """
    st.markdown("---")
    st.subheader("Tier-by-Tier Comparison")
    st.caption(
        "How each embedding tier independently classifies the same input. "
        "Quality improves left to right. "
        "Single-tier scores = raw cosine similarity. Ensemble scores = normalized aggregate."
    )

    # Determine active tiers in display order
    active_tiers = [t for t in TIER_ORDER if t in per_tier_results]
    column_keys = active_tiers + ["ensemble"]

    cols = st.columns(len(column_keys))

    for col, tier_key in zip(cols, column_keys):
        with col:
            if tier_key == "ensemble":
                color = COLORS["ensemble"]
                label = "Ensemble (Final)"
                items = ensemble_results[:top_n]
            else:
                color = COLORS.get(tier_key, "#999")
                label = TIER_LABELS.get(tier_key, tier_key)
                items = per_tier_results[tier_key][:top_n]

            # Colored column header
            st.markdown(
                f'<div style="background-color:{color};color:white;padding:8px 12px;'
                f'border-radius:8px;text-align:center;font-weight:600;margin-bottom:12px;'
                f'font-size:0.9em;">{label}</div>',
                unsafe_allow_html=True,
            )

            # Render mini-cards
            if items:
                for rank, item in enumerate(items):
                    render_tier_mini_card(item, rank, tier_key)
            else:
                st.info("No results")


def render_brand_badge(brand: str, color: str = "#4A90D9"):
    """Render a brand name as a badge."""
    return (
        f'<span style="background-color:{color};color:white;padding:4px 12px;'
        f'border-radius:16px;font-size:0.85em;margin:2px;">{brand}</span>'
    )


def render_brand_badges(brands: List[str]):
    """Render multiple brand badges."""
    badges = " ".join(render_brand_badge(b) for b in brands)
    st.markdown(f'<div style="margin:8px 0;">{badges}</div>', unsafe_allow_html=True)


def render_price_sensitivity_badge(sensitivity: str):
    """Render price sensitivity as a colored badge."""
    colors = {
        "budget": "#27AE60",
        "mid-range": "#F39C12",
        "premium": "#9B59B6",
    }
    color = colors.get(sensitivity, "#999")
    st.markdown(
        f'<span style="background-color:{color};color:white;padding:4px 16px;'
        f'border-radius:16px;font-size:0.9em;font-weight:600;">'
        f'{sensitivity.upper()}</span>',
        unsafe_allow_html=True,
    )


def render_recommendation_strength(strength: str):
    """Render recommendation strength as a styled indicator."""
    icons = {"strong": "+++", "moderate": "++", "weak": "+"}
    colors = {"strong": "#27AE60", "moderate": "#F39C12", "weak": "#E74C3C"}
    st.markdown(
        f'<span style="color:{colors.get(strength, "#999")};font-weight:700;'
        f'font-size:1.1em;">{icons.get(strength, "?")} {strength.capitalize()}</span>',
        unsafe_allow_html=True,
    )


def render_tier_comparison_table(results_by_tier: Dict[str, List[Dict]]):
    """Render a comparison table showing how each tier classified the same input.

    Legacy function kept for backward compatibility with other pages.
    Prefer render_tier_comparison_columns() for the Classify URL page.
    """
    import pandas as pd

    rows = []
    for tier, results in results_by_tier.items():
        for i, r in enumerate(results[:5]):
            rows.append({
                "Tier": TIER_LABELS.get(tier, tier),
                "Rank": i + 1,
                "Intent": r[0]["full_path"] if isinstance(r, tuple) else r.get("full_path", ""),
                "Score": f"{r[1]:.4f}" if isinstance(r, tuple) else f"{r.get('score', 0):.4f}",
            })

    if rows:
        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True, hide_index=True)


def init_page_config(title: str = "AEO Purchase Intent Classifier"):
    """Initialize Streamlit page configuration."""
    st.set_page_config(
        page_title=title,
        page_icon="🎯",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def render_iab_badge(category: str) -> str:
    """Return an HTML badge span for an IAB category."""
    return (
        f'<span style="background-color:{COLORS["info"]};color:white;padding:3px 10px;'
        f'border-radius:12px;font-size:0.78em;margin:2px;display:inline-block;">'
        f'{category}</span>'
    )


def render_country_badge(country: str) -> str:
    """Return an HTML badge span for a country."""
    return (
        f'<span style="background-color:{COLORS["success"]};color:white;padding:3px 10px;'
        f'border-radius:12px;font-size:0.78em;margin:2px;display:inline-block;">'
        f'{country}</span>'
    )


def render_publisher_card(meta: Dict, score: float, rank: int, contexts: Optional[Dict] = None):
    """Render a publisher result as a styled card.

    Args:
        meta: Publisher metadata dict (page_url, countries, iab_categories, etc.)
        score: Similarity score (0-1).
        rank: Display rank (1-indexed).
        contexts: Optional dict of {page_url: context_text} for content preview.
    """
    import pandas as pd

    page_url = meta.get("page_url", "Unknown")
    is_premium = meta.get("is_premium", False)
    color = _score_color(score)

    premium_html = (
        f' <span style="background:{COLORS["primary"]};color:white;padding:2px 8px;'
        f'border-radius:10px;font-size:0.7em;vertical-align:middle;">PREMIUM</span>'
        if is_premium else ""
    )

    with st.container(border=True):
        # Row 1: Rank + URL + score
        col_name, col_score = st.columns([4, 1])
        with col_name:
            st.markdown(
                f'**#{rank}** {page_url}{premium_html}',
                unsafe_allow_html=True,
            )
        with col_score:
            st.markdown(
                f'<span style="font-size:1.3em;font-weight:700;color:{color};float:right;">'
                f'{score:.4f}</span>',
                unsafe_allow_html=True,
            )

        # Row 2: Progress bar
        st.progress(min(max(score, 0.0), 1.0))

        # Row 3: Key metrics
        mc1, mc2, mc3 = st.columns(3)
        with mc1:
            traffic = meta.get("total_requests_max", 0)
            if traffic and not pd.isna(traffic):
                if traffic >= 1_000_000:
                    traffic_str = f"{traffic / 1_000_000:.1f}M"
                elif traffic >= 1_000:
                    traffic_str = f"{traffic / 1_000:.0f}K"
                else:
                    traffic_str = str(int(traffic))
            else:
                traffic_str = "N/A"
            st.metric("Traffic", traffic_str)
        with mc2:
            ecpm = meta.get("ecpm_max", 0)
            st.metric("eCPM", f"${ecpm:.2f}" if ecpm and not pd.isna(ecpm) else "N/A")
        with mc3:
            countries = meta.get("countries", [])
            st.metric("Countries", len(countries) if isinstance(countries, list) else 0)

        # Row 4: IAB category badges
        cats = meta.get("iab_categories", [])
        if cats and isinstance(cats, list):
            badges_html = " ".join(render_iab_badge(c) for c in cats)
            st.markdown(
                f'<div style="margin:4px 0;">{badges_html}</div>',
                unsafe_allow_html=True,
            )

        # Row 5: Country badges
        if countries and isinstance(countries, list):
            country_html = " ".join(render_country_badge(c) for c in countries)
            st.markdown(
                f'<div style="margin:4px 0;">{country_html}</div>',
                unsafe_allow_html=True,
            )

        # Row 6: Content preview
        if contexts:
            ctx = contexts.get(page_url, "")
            if ctx:
                st.caption(f"📄 {str(ctx)[:200]}...")


def render_similarity_bar(score: float, max_width_px: int = 200) -> str:
    """Return inline HTML for a horizontal similarity bar.

    Args:
        score: Similarity score (0-1).
        max_width_px: Maximum bar width in pixels.

    Returns:
        HTML string for the similarity bar.
    """
    width = int(min(max(score, 0.0), 1.0) * max_width_px)
    color = _score_color(score)
    return (
        f'<div style="background:#e8e7dd;border-radius:6px;width:{max_width_px}px;height:24px;'
        f'position:relative;overflow:hidden;">'
        f'<div style="background:{color};width:{width}px;height:100%;border-radius:6px;"></div>'
        f'<span style="position:absolute;top:2px;left:8px;font-size:0.8em;font-weight:600;'
        f'color:#3d3a2a;">{score:.4f}</span>'
        f'</div>'
    )


def render_domain_selector() -> Optional[str]:
    """Render a domain selector in the sidebar.

    Returns:
        Domain name string, or None for "All Domains".
    """
    from data_loader import list_domains

    domains = list_domains()
    if not domains:
        return None

    options = ["All Domains"] + domains
    selected = st.sidebar.selectbox("Data Domain", options, key="domain_selector")
    return None if selected == "All Domains" else selected


def render_sidebar_status(classifier=None):
    """Render sidebar with system status."""
    st.sidebar.title("AEO Classifier")
    st.sidebar.markdown("---")

    if classifier and classifier._loaded:
        tiers = list(classifier.taxonomy_indices.keys())
        st.sidebar.success(f"Indices loaded: {len(tiers)} tiers")
        for tier in tiers:
            size = classifier.taxonomy_indices[tier].size
            st.sidebar.write(f"  {TIER_LABELS.get(tier, tier)}: {size} vectors")
    else:
        st.sidebar.warning("Indices not loaded. Run `python index_builder.py` first.")

    st.sidebar.markdown("---")
    st.sidebar.markdown("**Navigation**")
