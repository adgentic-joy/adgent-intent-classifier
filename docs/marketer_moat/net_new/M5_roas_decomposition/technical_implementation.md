# M5 — AI-Intent ROAS Decomposition: Technical Implementation

> **For:** Data Scientist / AI Engineer
> **Goal:** Build the data ingestion, intent-signal join, ROAS decomposition engine, budget optimisation layer, and report generator that power the AI Impact Report and real-time ROAS dashboard.

---

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│  DATA SOURCES                                                   │
│                                                                 │
│  A: DSP Impression Logs (TTD S3 / DV360 GCS — daily drop)      │
│  B: Adgent Intent Signal (url_intent_history — ClickHouse)      │
│  C: Advertiser Conversions (Adgent pixel — real-time ingest)    │
└──────────┬──────────────────┬────────────────┬──────────────────┘
           │                  │                │
           ▼                  ▼                ▼
┌─────────────────────────────────────────────────────────────────┐
│  INTENT SIGNAL JOIN (daily batch — runs after DSP log drop)     │
│                                                                 │
│  dsp_impressions × url_intent_history                           │
│  → impression_intent_enriched                                   │
│  Each impression tagged with intent_tier active at imp. time    │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  ROAS DECOMPOSITION ENGINE (daily + quarterly batch)            │
│                                                                 │
│  impression_intent_enriched × advertiser_conversions            │
│  → roas_by_intent_tier per campaign per period                 │
│  → budget_efficiency_score (actual / optimal ROAS × 100)       │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  REPORT GENERATOR (async — Celery)                              │
│                                                                 │
│  ReportGenerator → structured dict → WeasyPrint PDF            │
│  Quarterly AI Impact Report + real-time dashboard JSON          │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  DELIVERY LAYER                                                 │
│                                                                 │
│  FastAPI: real-time ROAS dashboard API (daily-refresh queries)  │
│  PDF export: AI Impact Report (quarterly, auto-delivered)       │
│  Email: quarterly report delivery via Resend                    │
└─────────────────────────────────────────────────────────────────┘
```

---

## ClickHouse Schema

### Core Tables

```sql
-- DSP impression logs (ingested from TTD/DV360 daily S3/GCS drops)
CREATE TABLE dsp_impressions (
    impression_id       String,
    advertiser_id       String,
    campaign_id         String,
    dsp                 LowCardinality(String),    -- 'ttd', 'dv360', 'xandr'
    publisher_domain    String,
    landing_url         String,                    -- page URL of the impression
    impression_ts       DateTime64(3),
    impression_date     Date,
    bid_cpm             Float32,                   -- winning bid in CPM £
    creative_id         Nullable(String),
    ad_format           Nullable(LowCardinality(String))
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(impression_date)
ORDER BY (advertiser_id, impression_date, campaign_id, publisher_domain)
TTL impression_date + INTERVAL 24 MONTH;

-- Intent tier history: stores intent tier per URL per week
-- Critical: attribution uses the tier active at impression time, not current tier
CREATE TABLE url_intent_history (
    url                 String,
    domain              String,
    intent_tier         LowCardinality(String),    -- 'transactional', 'commercial', 'informational', 'none'
    intent_confidence   Float32,
    week_start          Date,                      -- Monday of the ISO week
    updated_at          DateTime
) ENGINE = ReplacingMergeTree(updated_at)
ORDER BY (url, week_start)
SETTINGS index_granularity = 8192;

-- Enriched impression table: dsp_impressions joined with intent tier at impression time
CREATE TABLE impression_intent_enriched (
    impression_id       String,
    advertiser_id       String,
    campaign_id         String,
    dsp                 LowCardinality(String),
    publisher_domain    String,
    landing_url         String,
    impression_ts       DateTime64(3),
    impression_date     Date,
    bid_cpm             Float32,
    intent_tier         LowCardinality(String),    -- from url_intent_history at impression time
    intent_confidence   Nullable(Float32),
    is_ai_impression    UInt8                      -- 1 if intent_tier != 'none', 0 otherwise
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(impression_date)
ORDER BY (advertiser_id, impression_date, campaign_id, intent_tier);

-- Advertiser conversion events (from Adgent pixel)
CREATE TABLE advertiser_conversions (
    advertiser_id       String,
    session_fp          String,                    -- non-PII session fingerprint
    conversion_value    Nullable(Float32),         -- £ value of conversion
    conversion_url      String,
    referrer_domain     Nullable(String),
    ts                  DateTime64(3),
    date                Date MATERIALIZED toDate(ts),
    hour                UInt8 MATERIALIZED toHour(ts)
) ENGINE = MergeTree()
ORDER BY (advertiser_id, date, session_fp)
TTL date + INTERVAL 24 MONTH;
```

---

## Intent Signal Join

The core enrichment step: for each impression in `dsp_impressions`, look up the Adgent intent tier that was active for that publisher URL during the week of the impression. This ensures historical attribution is consistent — if a page's intent tier changed (e.g. an informational article was republished as a commercial comparison guide), the attribution reflects the tier the user experienced.

```sql
-- Intent signal join: dsp_impressions × url_intent_history
-- Run daily as a batch insert into impression_intent_enriched

INSERT INTO impression_intent_enriched
SELECT
    di.impression_id,
    di.advertiser_id,
    di.campaign_id,
    di.dsp,
    di.publisher_domain,
    di.landing_url,
    di.impression_ts,
    di.impression_date,
    di.bid_cpm,
    -- Look up intent tier active at impression time using week_start
    -- ASOF JOIN finds the most recent url_intent_history row <= impression week
    coalesce(uih.intent_tier, 'none') AS intent_tier,
    uih.intent_confidence,
    if(coalesce(uih.intent_tier, 'none') != 'none', 1, 0) AS is_ai_impression
FROM dsp_impressions di
ASOF LEFT JOIN url_intent_history uih
    ON di.landing_url = uih.url
    AND toMonday(di.impression_date) >= uih.week_start
WHERE di.impression_date = yesterday()   -- process previous day's logs
  AND di.impression_id NOT IN (
      SELECT impression_id FROM impression_intent_enriched
      WHERE impression_date = yesterday()
  );
```

For URLs not found in `url_intent_history` at URL level, fall back to domain-level dominant intent:

```python
# enrichment/intent_join.py

def enrich_with_domain_fallback(impressions: list[dict], week_start: str) -> list[dict]:
    """
    Two-pass intent enrichment:
    Pass 1: URL-level match against url_intent_history
    Pass 2: For unmatched URLs, domain-level fallback using dominant_intent per domain/week
    """
    # Build URL-level intent lookup for the week
    url_intent_map = {
        row['url']: {'tier': row['intent_tier'], 'confidence': row['intent_confidence']}
        for row in ch.execute("""
            SELECT url, intent_tier, intent_confidence
            FROM url_intent_history
            WHERE week_start = %(week_start)s
        """, {'week_start': week_start})
    }

    # Build domain-level fallback using dominant intent
    domain_intent_map = {
        row['domain']: {'tier': row['dominant_intent'], 'confidence': 0.35}
        for row in ch.execute("""
            SELECT
                domain,
                argMax(intent_tier, count) AS dominant_intent
            FROM (
                SELECT domain, intent_tier, count() AS count
                FROM url_intent_history
                WHERE week_start = %(week_start)s
                GROUP BY domain, intent_tier
            )
            GROUP BY domain
        """, {'week_start': week_start})
    }

    enriched = []
    for imp in impressions:
        url = imp['landing_url']
        domain = imp['publisher_domain']

        if url in url_intent_map:
            imp['intent_tier'] = url_intent_map[url]['tier']
            imp['intent_confidence'] = url_intent_map[url]['confidence']
        elif domain in domain_intent_map:
            imp['intent_tier'] = domain_intent_map[domain]['tier']
            imp['intent_confidence'] = domain_intent_map[domain]['confidence']
        else:
            imp['intent_tier'] = 'none'
            imp['intent_confidence'] = None

        imp['is_ai_impression'] = int(imp['intent_tier'] != 'none')
        enriched.append(imp)

    return enriched
```

---

## ROAS Decomposition Query

The core query that breaks campaign ROAS down by AI intent tier. Groups `impression_intent_enriched` by `intent_tier`, joins to `advertiser_conversions` via session fingerprint cohort matching, and computes `conversion_value / media_spend` per tier.

```sql
-- ROAS decomposition by intent tier
-- Parameters: advertiser_id, campaign_id, date_from, date_to

WITH
-- All impressions for the campaign, with intent tier and cost
campaign_impressions AS (
    SELECT
        impression_id,
        campaign_id,
        publisher_domain,
        landing_url,
        impression_ts,
        impression_date,
        bid_cpm / 1000.0 AS impression_cost_gbp,    -- CPM → per-impression cost
        intent_tier,
        intent_confidence,
        is_ai_impression
    FROM impression_intent_enriched
    WHERE advertiser_id = {advertiser_id:String}
      AND campaign_id = {campaign_id:String}
      AND impression_date BETWEEN {date_from:Date} AND {date_to:Date}
),

-- Spend summary per intent tier
spend_by_tier AS (
    SELECT
        intent_tier,
        count() AS impression_count,
        sum(impression_cost_gbp) AS media_spend_gbp
    FROM campaign_impressions
    GROUP BY intent_tier
),

-- Conversions: join advertiser_conversions to campaign_impressions
-- via session fingerprint cohort match (time-windowed, non-PII)
-- A conversion is attributed to the intent_tier of the impression
-- that occurred closest before conversion within a 7-day lookback
attributed_conversions AS (
    SELECT
        ci.intent_tier,
        count(DISTINCT ac.session_fp) AS conversions,
        sum(ac.conversion_value) AS conversion_value_gbp,
        avg(ac.conversion_value) AS avg_conversion_value
    FROM advertiser_conversions ac
    -- Cohort match: same session fingerprint, impression before conversion
    JOIN campaign_impressions ci
        ON ac.session_fp = ci.impression_id    -- simplified; see Attribution Engine for full cohort match
    WHERE ac.advertiser_id = {advertiser_id:String}
      AND ac.date BETWEEN {date_from:Date} AND {date_to:Date} + INTERVAL 7 DAY  -- conversion lookback
      AND ac.ts > ci.impression_ts
      AND dateDiff('day', ci.impression_ts, ac.ts) <= 7
    GROUP BY ci.intent_tier
),

-- Final ROAS decomposition
decomposition AS (
    SELECT
        st.intent_tier,
        st.impression_count,
        st.media_spend_gbp,
        coalesce(ac.conversions, 0) AS conversions,
        coalesce(ac.conversion_value_gbp, 0) AS conversion_value_gbp,
        coalesce(ac.avg_conversion_value, 0) AS avg_conversion_value,
        -- ROAS = conversion value / media spend
        round(
            coalesce(ac.conversion_value_gbp, 0) / nullIf(st.media_spend_gbp, 0),
            2
        ) AS roas,
        -- Share of total spend
        round(100.0 * st.media_spend_gbp / sum(st.media_spend_gbp) OVER (), 1) AS spend_pct
    FROM spend_by_tier st
    LEFT JOIN attributed_conversions ac USING (intent_tier)
)

SELECT
    intent_tier,
    impression_count,
    round(media_spend_gbp, 2) AS media_spend_gbp,
    conversions,
    round(conversion_value_gbp, 2) AS conversion_value_gbp,
    round(avg_conversion_value, 2) AS avg_order_value,
    roas,
    spend_pct,
    -- Blended ROAS baseline for comparison
    round(
        sum(conversion_value_gbp) OVER () / nullIf(sum(media_spend_gbp) OVER (), 0),
        2
    ) AS blended_roas
FROM decomposition
ORDER BY roas DESC;
```

**Example output:**

```
intent_tier       impressions    spend_gbp    conversions    conv_value     roas    spend_%    blended_roas
────────────────────────────────────────────────────────────────────────────────────────────────────────────
transactional       412,000       £34,200       1,240        £211,280       6.2x      13%        2.5x
commercial          980,000       £87,400       2,880        £290,880       3.4x      34%        2.5x
informational     1,840,000      £104,000       1,920        £110,400       1.1x      40%        2.5x
none (non-AI)       680,000       £34,000         320         £27,200       0.8x      13%        2.5x
────────────────────────────────────────────────────────────────────────────────────────────────────────────
BLENDED           3,912,000      £259,600       6,360        £639,760       2.5x     100%        2.5x
```

---

## Optimal ROAS Calculation

Given per-tier ROAS, compute the budget allocation that maximises total conversion value subject to the total spend constraint. This is the basis of the budget reallocation recommendation.

The optimisation: allocate more spend to higher-ROAS tiers, subject to:
- Total spend = original total spend (budget-neutral reallocation)
- Each tier has a max available impression pool (can't buy infinite transactional inventory)
- Minimum spend floor per tier (brand coverage requirement — cannot eliminate any tier)

```python
# decomposition/budget_optimiser.py

import numpy as np
from scipy.optimize import linprog
from dataclasses import dataclass
from typing import Optional

@dataclass
class IntentTierData:
    tier: str
    roas: float
    current_spend_gbp: float
    max_available_spend_gbp: float   # capacity constraint: finite transactional inventory
    min_spend_floor_gbp: float       # brand coverage: e.g. 5% of budget minimum per tier


def compute_optimal_allocation(
    tiers: list[IntentTierData],
    total_budget_gbp: float,
    min_floor_pct: float = 0.05      # minimum 5% of budget in any active tier
) -> dict:
    """
    Linear programme: maximise sum(spend_i * roas_i)
    subject to:
      sum(spend_i) == total_budget
      spend_i <= max_available_spend_i   (inventory cap per tier)
      spend_i >= min_spend_floor_i       (brand coverage floor)

    scipy.linprog minimises by convention → negate objective.
    """
    n = len(tiers)

    # Objective: minimise negative ROAS-weighted spend (= maximise conversion value)
    c = [-t.roas for t in tiers]

    # Inequality constraints: spend_i <= max_available_spend_i
    A_ub = np.eye(n)
    b_ub = [t.max_available_spend_gbp for t in tiers]

    # Equality constraint: sum(spend_i) == total_budget
    A_eq = np.ones((1, n))
    b_eq = [total_budget_gbp]

    # Bounds: min_spend_floor <= spend_i <= max_available (redundant with A_ub but explicit)
    bounds = [
        (t.min_spend_floor_gbp, t.max_available_spend_gbp)
        for t in tiers
    ]

    result = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method='highs')

    if result.success:
        optimal_spend = result.x
        optimal_conv_value = sum(s * t.roas for s, t in zip(optimal_spend, tiers))
        optimal_roas = optimal_conv_value / total_budget_gbp

        return {
            'optimal_roas': round(optimal_roas, 2),
            'optimal_conv_value_gbp': round(optimal_conv_value, 2),
            'allocations': [
                {
                    'tier': t.tier,
                    'optimal_spend_gbp': round(s, 2),
                    'current_spend_gbp': t.current_spend_gbp,
                    'spend_delta_gbp': round(s - t.current_spend_gbp, 2),
                    'spend_delta_pct': round(100 * (s - t.current_spend_gbp) / t.current_spend_gbp, 1)
                }
                for t, s in zip(tiers, optimal_spend)
            ]
        }
    else:
        raise ValueError(f"Optimisation failed: {result.message}")


# Example call — automotive campaign
tiers = [
    IntentTierData('transactional', roas=6.2, current_spend_gbp=34_200,
                   max_available_spend_gbp=80_000, min_spend_floor_gbp=12_980),
    IntentTierData('commercial',    roas=3.4, current_spend_gbp=87_400,
                   max_available_spend_gbp=150_000, min_spend_floor_gbp=12_980),
    IntentTierData('informational', roas=1.1, current_spend_gbp=104_000,
                   max_available_spend_gbp=200_000, min_spend_floor_gbp=12_980),
    IntentTierData('none',          roas=0.8, current_spend_gbp=34_000,
                   max_available_spend_gbp=34_000, min_spend_floor_gbp=12_980),
]

result = compute_optimal_allocation(tiers, total_budget_gbp=259_600)

# result['optimal_roas']  →  3.36x  (vs blended 2.5x = +34% ROAS at same spend)
# result['allocations']:
#   transactional: +£45,800 (shift UP — highest ROAS, was inventory-constrained)
#   commercial:    +£34,100 (shift UP)
#   informational: -£51,300 (shift DOWN — poor ROAS)
#   none:          -£28,600 (shift DOWN — worst ROAS)
```

---

## Budget Efficiency Score

The Budget Efficiency Score (BES) measures how close the current budget allocation is to optimal. A score of 100 means the budget is perfectly allocated by ROAS. A score of 62 means 38% of achievable ROAS is being left unrealised.

**Formula:**

```
Budget Efficiency Score = (Actual ROAS / Optimal ROAS) × 100
```

**Worked example — UK Automotive Campaign:**

```python
# decomposition/efficiency_score.py

def compute_budget_efficiency_score(
    actual_roas: float,
    optimal_roas: float
) -> dict:
    """
    Returns Budget Efficiency Score and the ROAS gap.

    Example:
      actual_roas  = 2.5x  (blended campaign ROAS)
      optimal_roas = 4.03x (if budget fully intent-weighted)
      BES = (2.5 / 4.03) × 100 = 62.0

    Interpretation: 38% of ROAS potential is unrealised.
    Every £1 of budget is generating £2.50 when it could generate £4.03.
    """
    bes = round((actual_roas / optimal_roas) * 100, 1)
    roas_gap = round(optimal_roas - actual_roas, 2)
    roas_uplift_pct = round(100 * (optimal_roas - actual_roas) / actual_roas, 1)

    return {
        'budget_efficiency_score': bes,
        'actual_roas': actual_roas,
        'optimal_roas': optimal_roas,
        'roas_gap': roas_gap,
        'roas_uplift_pct': roas_uplift_pct,
        'label': f"{bes}% — {100 - bes:.0f}% of ROAS potential unrealised"
    }


# Worked example
score = compute_budget_efficiency_score(actual_roas=2.5, optimal_roas=4.03)

# score = {
#     'budget_efficiency_score': 62.0,
#     'actual_roas': 2.5,
#     'optimal_roas': 4.03,
#     'roas_gap': 1.53,
#     'roas_uplift_pct': 61.2,
#     'label': '62.0% — 38% of ROAS potential unrealised'
# }

# Narrative for report:
# "At £259,600 quarterly media spend, this campaign is generating £2.50 of return
#  per £1 spent. Reallocating spend toward transactional and commercial AI intent
#  impressions — at the same total budget — would deliver £4.03 ROAS. The campaign
#  is currently operating at 62% budget efficiency. £398,000 in conversion value
#  is being left on the table each quarter."
```

---

## Attribution Model

### Methodology: Probabilistic Cohort Matching

Adgent ROAS Decomposition does not use deterministic user-level attribution. No user IDs are shared between the publisher side (AI session data) and the advertiser side (conversion data). Attribution is probabilistic, based on aggregate cohort matching.

**Matching mechanism:**

1. **Session fingerprint** — a non-PII, hourly-rotating hash of browser environment signals (UA prefix + screen dimensions + timezone + hour bucket). Same as the Attribution Dashboard. Expected cohort match rate: 55–65% across campaigns.

2. **Time-window cohort** — conversions within a 7-day lookback window of an AI session on a relevant publisher page are attributed to that session's intent tier. A conversion must post-date the impression.

3. **Domain co-occurrence** — the impression's `publisher_domain` is in the same vertical category as the advertiser. Prevents cross-vertical false matches.

4. **Probabilistic weight** — each matched conversion carries a match confidence score (0.0–1.0) derived from fingerprint similarity, time proximity, and domain relevance. Conversion value is weighted by confidence before ROAS calculation.

### Confidence Interval Calculation

ROAS estimates include 90% confidence intervals, derived by bootstrapping the matched conversion set.

```python
# attribution/confidence_intervals.py

import numpy as np
from typing import NamedTuple

class ROASEstimate(NamedTuple):
    point_estimate: float
    ci_lower_90: float
    ci_upper_90: float
    n_conversions: int
    match_rate_pct: float


def compute_roas_with_confidence(
    conversion_values: list[float],    # weighted conversion values for matched cohort
    media_spend_gbp: float,
    n_bootstrap: int = 1_000,
    confidence: float = 0.90
) -> ROASEstimate:
    """
    Bootstrap confidence interval for ROAS estimate.
    Accounts for sampling uncertainty in the probabilistic cohort match.

    Args:
        conversion_values: list of (conversion_value × match_confidence) for matched conversions
        media_spend_gbp: total media spend for this intent tier in the period
        n_bootstrap: number of bootstrap samples
        confidence: CI width (0.90 = 90% CI)
    """
    values = np.array(conversion_values)
    n = len(values)

    if n < 10:
        # Too few conversions for reliable CI — return point estimate with wide bounds
        point = values.sum() / media_spend_gbp if media_spend_gbp > 0 else 0.0
        return ROASEstimate(
            point_estimate=round(point, 2),
            ci_lower_90=0.0,
            ci_upper_90=round(point * 2.5, 2),
            n_conversions=n,
            match_rate_pct=0.0
        )

    # Bootstrap: resample with replacement, compute ROAS each time
    bootstrap_roas = np.array([
        np.random.choice(values, size=n, replace=True).sum() / media_spend_gbp
        for _ in range(n_bootstrap)
    ])

    alpha = (1 - confidence) / 2
    ci_lower = np.quantile(bootstrap_roas, alpha)
    ci_upper = np.quantile(bootstrap_roas, 1 - alpha)
    point = values.sum() / media_spend_gbp

    return ROASEstimate(
        point_estimate=round(point, 2),
        ci_lower_90=round(ci_lower, 2),
        ci_upper_90=round(ci_upper, 2),
        n_conversions=n,
        match_rate_pct=None  # populated by caller from matching engine
    )


# Example output for transactional tier:
# ROASEstimate(point_estimate=6.2, ci_lower_90=5.1, ci_upper_90=7.6,
#              n_conversions=1240, match_rate_pct=61.3)
# Report reads: "Transactional AI: 6.2x ROAS (90% CI: 5.1x – 7.6x, n=1,240 conversions)"
```

---

## `url_intent_history` Table

This table is the temporal spine of the attribution model. It ensures that when a campaign from Q4 2025 is decomposed in Q1 2026, the intent tier used for each impression reflects the tier that was active at impression time — not the current tier.

```sql
-- url_intent_history: one row per (url, week_start)
-- Populated by weekly batch from the Adgent classification pipeline

CREATE TABLE url_intent_history (
    url                 String,
    domain              String MATERIALIZED extractURLHost(url),
    intent_tier         LowCardinality(String),    -- 'transactional', 'commercial', 'informational'
    intent_confidence   Float32,
    dominant_query      Nullable(String),          -- representative query that drove this classification
    citation_count      UInt32,                    -- number of LLM citations observed this week
    week_start          Date,                      -- ISO Monday of the week this tier was observed
    updated_at          DateTime DEFAULT now()
) ENGINE = ReplacingMergeTree(updated_at)
PARTITION BY toYYYYMM(week_start)
ORDER BY (url, week_start);

-- Weekly batch: insert new intent tiers for the current week
-- Runs every Monday from the classification pipeline output
INSERT INTO url_intent_history (url, intent_tier, intent_confidence, dominant_query, citation_count, week_start)
SELECT
    url,
    intent_tier,
    intent_confidence,
    dominant_query,
    citation_count,
    toMonday(today()) AS week_start
FROM classification_pipeline_output
WHERE run_date = today();

-- Index for fast ASOF JOIN lookups in the decomposition query
-- ClickHouse ASOF JOIN requires ORDER BY on the join key and time column
-- The (url, week_start) PK in ORDER BY satisfies this requirement natively.

-- Useful diagnostic: check intent tier stability for a URL over time
SELECT
    url,
    week_start,
    intent_tier,
    intent_confidence,
    citation_count
FROM url_intent_history
WHERE url = 'https://www.autocar.co.uk/car-news/best-cars/best-electric-cars'
ORDER BY week_start DESC
LIMIT 12;
```

---

## AI Impact Report Generator

The `ReportGenerator` class takes a campaign's full decomposition data and produces a structured report dict, then renders it to PDF via WeasyPrint.

### Report Schema

```python
# reports/schemas.py

from dataclasses import dataclass, field
from typing import Optional

@dataclass
class IntentTierROAS:
    tier: str                        # 'transactional', 'commercial', 'informational', 'none'
    roas: float
    roas_ci_lower: float
    roas_ci_upper: float
    media_spend_gbp: float
    conversion_value_gbp: float
    conversions: int
    spend_pct: float                 # % of total campaign spend in this tier
    blended_roas: float              # campaign-level baseline for comparison


@dataclass
class BudgetReallocation:
    tier: str
    current_spend_gbp: float
    optimal_spend_gbp: float
    delta_gbp: float
    delta_pct: float
    direction: str                   # 'increase' or 'decrease'


@dataclass
class WeeklyTrend:
    week_start: str                  # ISO date string
    blended_roas: float
    transactional_roas: Optional[float]
    commercial_roas: Optional[float]
    informational_roas: Optional[float]
    non_ai_roas: Optional[float]


@dataclass
class AIImpactReport:
    # Metadata
    advertiser_id: str
    advertiser_name: str
    campaign_id: str
    campaign_name: str
    report_period_start: str
    report_period_end: str
    generated_at: str

    # Executive Summary
    blended_roas: float
    ai_assisted_conversion_rate_pct: float    # % of conversions with prior AI session
    total_media_spend_gbp: float
    total_conversion_value_gbp: float
    budget_efficiency_score: float            # 0–100
    optimal_roas: float
    roas_uplift_opportunity_pct: float        # (optimal - actual) / actual × 100

    # Core decomposition
    roas_by_tier: list[IntentTierROAS]

    # Budget reallocation
    reallocations: list[BudgetReallocation]
    projected_roas_post_reallocation: float

    # 12-week trend
    weekly_trend: list[WeeklyTrend]           # trailing 12 weeks

    # Footnotes
    attribution_methodology: str = (
        "Probabilistic cohort matching. No user-level IDs shared across publisher/advertiser boundary. "
        "ROAS estimates include 90% confidence intervals. Match rate: ~60%."
    )
    data_sources: list[str] = field(default_factory=lambda: [
        "DSP impression logs (TTD Log Level Data / DV360 Log Level)",
        "Adgent url_intent_history (weekly classification pipeline)",
        "Adgent conversion pixel"
    ])
```

### ReportGenerator Class

```python
# reports/generator.py

import json
from datetime import datetime
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML, CSS
from .schemas import AIImpactReport
from decomposition.roas_query import get_roas_decomposition
from decomposition.budget_optimiser import compute_optimal_allocation, IntentTierData
from decomposition.efficiency_score import compute_budget_efficiency_score
from decomposition.trend_query import get_weekly_trend
from attribution.matching_engine import compute_ai_assisted_conversions


class ReportGenerator:
    """
    Generates the quarterly AI Impact Report for a given advertiser campaign.

    Usage:
        generator = ReportGenerator(advertiser_id='adv_123', campaign_id='camp_456')
        report = generator.build_report(date_from='2025-10-01', date_to='2025-12-31')
        pdf_bytes = generator.render_pdf(report)
        report_dict = generator.to_dict(report)
    """

    TEMPLATE_DIR = Path(__file__).parent / 'templates'

    def __init__(self, advertiser_id: str, campaign_id: str):
        self.advertiser_id = advertiser_id
        self.campaign_id = campaign_id
        self.jinja = Environment(loader=FileSystemLoader(str(self.TEMPLATE_DIR)))

    def build_report(self, date_from: str, date_to: str) -> AIImpactReport:
        # 1. ROAS decomposition
        decomp_rows = get_roas_decomposition(
            self.advertiser_id, self.campaign_id, date_from, date_to
        )

        blended_roas = decomp_rows[0]['blended_roas']  # same across all rows
        total_spend = sum(r['media_spend_gbp'] for r in decomp_rows)
        total_conv_value = sum(r['conversion_value_gbp'] for r in decomp_rows)

        roas_by_tier = [
            IntentTierROAS(
                tier=r['intent_tier'],
                roas=r['roas'],
                roas_ci_lower=r.get('ci_lower', 0.0),
                roas_ci_upper=r.get('ci_upper', 0.0),
                media_spend_gbp=r['media_spend_gbp'],
                conversion_value_gbp=r['conversion_value_gbp'],
                conversions=r['conversions'],
                spend_pct=r['spend_pct'],
                blended_roas=blended_roas
            )
            for r in decomp_rows
        ]

        # 2. Budget optimisation
        tier_data = [
            IntentTierData(
                tier=r['intent_tier'],
                roas=r['roas'],
                current_spend_gbp=r['media_spend_gbp'],
                max_available_spend_gbp=r['media_spend_gbp'] * 2.5,  # assume 2.5x scale capacity
                min_spend_floor_gbp=total_spend * 0.05               # 5% floor per tier
            )
            for r in decomp_rows
        ]
        optimisation = compute_optimal_allocation(tier_data, total_spend)

        # 3. Budget efficiency score
        efficiency = compute_budget_efficiency_score(
            actual_roas=blended_roas,
            optimal_roas=optimisation['optimal_roas']
        )

        # 4. AI-assisted conversion rate
        ai_assisted = compute_ai_assisted_conversions(
            self.advertiser_id, self.campaign_id, lookback_days=90
        )

        # 5. 12-week trend
        trend = get_weekly_trend(self.advertiser_id, self.campaign_id, weeks=12)

        return AIImpactReport(
            advertiser_id=self.advertiser_id,
            advertiser_name=self._get_advertiser_name(),
            campaign_id=self.campaign_id,
            campaign_name=self._get_campaign_name(),
            report_period_start=date_from,
            report_period_end=date_to,
            generated_at=datetime.utcnow().isoformat(),
            blended_roas=blended_roas,
            ai_assisted_conversion_rate_pct=ai_assisted.get('ai_assisted_rate', 0.0),
            total_media_spend_gbp=total_spend,
            total_conversion_value_gbp=total_conv_value,
            budget_efficiency_score=efficiency['budget_efficiency_score'],
            optimal_roas=efficiency['optimal_roas'],
            roas_uplift_opportunity_pct=efficiency['roas_uplift_pct'],
            roas_by_tier=roas_by_tier,
            reallocations=[
                BudgetReallocation(
                    tier=a['tier'],
                    current_spend_gbp=a['current_spend_gbp'],
                    optimal_spend_gbp=a['optimal_spend_gbp'],
                    delta_gbp=a['spend_delta_gbp'],
                    delta_pct=a['spend_delta_pct'],
                    direction='increase' if a['spend_delta_gbp'] > 0 else 'decrease'
                )
                for a in optimisation['allocations']
            ],
            projected_roas_post_reallocation=optimisation['optimal_roas'],
            weekly_trend=trend
        )

    def render_pdf(self, report: AIImpactReport) -> bytes:
        """Render the AI Impact Report to PDF via WeasyPrint."""
        template = self.jinja.get_template('ai_impact_report.html')
        html_content = template.render(report=report)

        css = CSS(filename=str(self.TEMPLATE_DIR / 'report_styles.css'))
        pdf_bytes = HTML(string=html_content).write_pdf(stylesheets=[css])
        return pdf_bytes

    def to_dict(self, report: AIImpactReport) -> dict:
        """Serialise report to dict for dashboard API response."""
        import dataclasses
        return dataclasses.asdict(report)

    def _get_advertiser_name(self) -> str:
        # Lookup from advertiser registry
        row = ch.execute(
            "SELECT name FROM advertisers WHERE advertiser_id = %(id)s",
            {'id': self.advertiser_id}
        )
        return row[0]['name'] if row else self.advertiser_id

    def _get_campaign_name(self) -> str:
        row = ch.execute(
            "SELECT campaign_name FROM dsp_impressions WHERE advertiser_id = %(adv)s AND campaign_id = %(camp)s LIMIT 1",
            {'adv': self.advertiser_id, 'camp': self.campaign_id}
        )
        return row[0]['campaign_name'] if row else self.campaign_id
```

---

## Dashboard Queries

The real-time ROAS dashboard (daily refresh, FastAPI-served) is powered by the following core queries.

### ROAS by Intent Tier (Current Quarter, Daily Refresh)

```sql
-- Dashboard: ROAS by intent tier, current quarter to date
-- Refreshed daily after DSP log ingestion and intent join complete

SELECT
    iie.intent_tier,
    count(DISTINCT iie.impression_id) AS impressions,
    round(sum(iie.bid_cpm / 1000.0), 2) AS media_spend_gbp,
    count(DISTINCT ac.session_fp) AS conversions,
    round(sum(ac.conversion_value), 2) AS conversion_value_gbp,
    round(
        sum(ac.conversion_value) / nullIf(sum(iie.bid_cpm / 1000.0), 0),
        2
    ) AS roas,
    round(
        100.0 * sum(iie.bid_cpm / 1000.0) / sum(sum(iie.bid_cpm / 1000.0)) OVER (),
        1
    ) AS spend_share_pct
FROM impression_intent_enriched iie
LEFT JOIN advertiser_conversions ac
    ON ac.session_fp = iie.impression_id   -- cohort match (simplified)
    AND ac.advertiser_id = iie.advertiser_id
    AND ac.date BETWEEN iie.impression_date AND iie.impression_date + INTERVAL 7 DAY
WHERE iie.advertiser_id = {advertiser_id:String}
  AND iie.campaign_id = {campaign_id:String}
  AND iie.impression_date >= toStartOfQuarter(today())
GROUP BY iie.intent_tier
ORDER BY roas DESC;
```

### Week-over-Week ROAS Trend by Intent Tier

```sql
-- Dashboard: week-over-week ROAS trend for the trailing 12 weeks
-- Used for the "12-Week Trend" chart in the AI Impact Report and dashboard

SELECT
    toMonday(iie.impression_date) AS week_start,
    iie.intent_tier,
    round(sum(iie.bid_cpm / 1000.0), 2) AS media_spend_gbp,
    count(DISTINCT ac.session_fp) AS conversions,
    round(sum(ac.conversion_value), 2) AS conversion_value_gbp,
    round(
        sum(ac.conversion_value) / nullIf(sum(iie.bid_cpm / 1000.0), 0),
        2
    ) AS roas
FROM impression_intent_enriched iie
LEFT JOIN advertiser_conversions ac
    ON ac.session_fp = iie.impression_id
    AND ac.advertiser_id = iie.advertiser_id
    AND ac.date BETWEEN iie.impression_date AND iie.impression_date + INTERVAL 7 DAY
WHERE iie.advertiser_id = {advertiser_id:String}
  AND iie.campaign_id = {campaign_id:String}
  AND iie.impression_date >= today() - INTERVAL 12 WEEK
GROUP BY week_start, iie.intent_tier
ORDER BY week_start, roas DESC;
```

### Budget Reallocation Opportunity Calculator

```sql
-- Dashboard: "opportunity" metric shown on dashboard home
-- How much additional conversion value would this campaign generate
-- if budget were reallocated to the optimal allocation (from scipy output)?

WITH
current_performance AS (
    SELECT
        intent_tier,
        sum(bid_cpm / 1000.0) AS current_spend_gbp,
        -- ROAS from decomposition (pre-computed daily, stored in roas_decomposition_daily)
        rdd.roas
    FROM impression_intent_enriched iie
    JOIN roas_decomposition_daily rdd
        ON iie.advertiser_id = rdd.advertiser_id
        AND iie.campaign_id = rdd.campaign_id
        AND iie.intent_tier = rdd.intent_tier
        AND rdd.date = yesterday()
    WHERE iie.advertiser_id = {advertiser_id:String}
      AND iie.campaign_id = {campaign_id:String}
      AND iie.impression_date >= toStartOfQuarter(today())
    GROUP BY iie.intent_tier, rdd.roas
),
totals AS (
    SELECT
        sum(current_spend_gbp) AS total_spend,
        sum(current_spend_gbp * roas) AS actual_conv_value,
        -- optimal_conv_value: from pre-computed scipy output (stored in budget_optimisation_daily)
        bod.optimal_conv_value_gbp
    FROM current_performance cp
    CROSS JOIN (
        SELECT optimal_conv_value_gbp
        FROM budget_optimisation_daily
        WHERE advertiser_id = {advertiser_id:String}
          AND campaign_id = {campaign_id:String}
          AND date = yesterday()
    ) bod
)
SELECT
    round(actual_conv_value, 2) AS current_conv_value_gbp,
    round(optimal_conv_value_gbp, 2) AS optimal_conv_value_gbp,
    round(optimal_conv_value_gbp - actual_conv_value, 2) AS opportunity_gbp,
    round(100.0 * (optimal_conv_value_gbp - actual_conv_value) / actual_conv_value, 1) AS opportunity_pct,
    round(actual_conv_value / total_spend, 2) AS actual_roas,
    round(optimal_conv_value_gbp / total_spend, 2) AS optimal_roas
FROM totals;
```

---

## Async Report Generation (Celery)

Quarterly AI Impact Reports are generated asynchronously. Generation can take 30–90 seconds depending on campaign size.

```python
# tasks/report_tasks.py

from celery import Celery
from reports.generator import ReportGenerator
from notifications.email import send_report_email
import boto3

app = Celery('adgent', broker='redis://localhost:6379/0')

@app.task(bind=True, max_retries=3, default_retry_delay=300)
def generate_quarterly_ai_impact_report(
    self,
    advertiser_id: str,
    campaign_id: str,
    date_from: str,
    date_to: str,
    recipient_email: str
):
    """
    Async task: generate AI Impact Report PDF and email to recipient.
    Triggered quarterly (first day of each quarter) and on-demand via dashboard.
    """
    try:
        generator = ReportGenerator(advertiser_id=advertiser_id, campaign_id=campaign_id)
        report = generator.build_report(date_from=date_from, date_to=date_to)
        pdf_bytes = generator.render_pdf(report)

        # Upload PDF to S3
        s3 = boto3.client('s3')
        s3_key = f"reports/{advertiser_id}/{campaign_id}/ai-impact-report-{date_from}-{date_to}.pdf"
        s3.put_object(
            Bucket='adgent-reports',
            Key=s3_key,
            Body=pdf_bytes,
            ContentType='application/pdf',
            ServerSideEncryption='AES256'
        )

        # Generate pre-signed download URL (7-day expiry)
        download_url = s3.generate_presigned_url(
            'get_object',
            Params={'Bucket': 'adgent-reports', 'Key': s3_key},
            ExpiresIn=604_800   # 7 days
        )

        # Send email with report attached
        send_report_email(
            recipient=recipient_email,
            advertiser_name=report.advertiser_name,
            campaign_name=report.campaign_name,
            period=f"{date_from} – {date_to}",
            budget_efficiency_score=report.budget_efficiency_score,
            optimal_roas=report.optimal_roas,
            download_url=download_url,
            pdf_bytes=pdf_bytes
        )

        return {'status': 'success', 's3_key': s3_key, 'download_url': download_url}

    except Exception as exc:
        raise self.retry(exc=exc)
```

---

## Infrastructure

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Analytics storage | ClickHouse | Columnar; ROAS decomposition queries run in <500ms on billions of impression rows |
| Dashboard API | FastAPI + uvicorn | Async; handles concurrent dashboard queries without blocking |
| Report generation | WeasyPrint + Jinja2 | Python-native PDF; full CSS support for branded report layout |
| Async tasks | Celery + Redis | Report generation is slow (30–90s); must not block API requests |
| DSP log ingestion | Python + boto3 (S3) / google-cloud-storage (GCS) | TTD drops to S3; DV360 drops to GCS |
| Budget optimisation | scipy (linprog) | Fast LP solver; handles per-campaign optimisation in <100ms |
| Report storage | AWS S3 + presigned URLs | PDF reports stored durably; time-limited download links for security |
| Hosting | GCP Cloud Run (API + workers) | Scales to zero; Celery workers scale horizontally on report demand |
| Email delivery | Resend | Reliable transactional email; PDF attachment support |

---

## Performance Requirements

| Metric | Target |
|--------|--------|
| DSP log ingestion lag | < 2 hours after daily log drop (typically 6am UTC) |
| Intent signal join completion | < 4 hours after ingestion |
| Dashboard query latency | < 1 second for current-quarter ROAS by tier |
| Report generation time | < 90 seconds per campaign |
| Report PDF delivery (email) | < 15 minutes after generation trigger |
| Data freshness — dashboard | Daily (previous day complete by 10am UTC) |
| Data freshness — intent history | Weekly (Monday batch, complete by 6am UTC) |

---

## Implementation Phases

### Phase 1 — Data Ingestion + Intent Join (Weeks 1–3)
- [ ] TTD Log Level Data S3 ingestion pipeline
- [ ] DV360 Log Level Data GCS ingestion pipeline
- [ ] `url_intent_history` weekly batch pipeline from classification output
- [ ] Intent signal JOIN query (ASOF JOIN + domain fallback)
- [ ] `impression_intent_enriched` table populated for 2 test campaigns

### Phase 2 — ROAS Decomposition Engine (Weeks 4–6)
- [ ] Core decomposition SQL query validated against test data
- [ ] Cohort matching engine (session fingerprint join with conversion pixel)
- [ ] Bootstrap confidence interval calculation
- [ ] `roas_decomposition_daily` materialized view for dashboard queries

### Phase 3 — Budget Optimisation + Efficiency Score (Weeks 7–8)
- [ ] `compute_optimal_allocation` (scipy linprog) with inventory cap and floor constraints
- [ ] `compute_budget_efficiency_score` with worked example
- [ ] `budget_optimisation_daily` output table for dashboard

### Phase 4 — Report Generator + PDF (Weeks 9–11)
- [ ] `AIImpactReport` schema and `ReportGenerator` class
- [ ] Jinja2 HTML report template + WeasyPrint CSS
- [ ] Celery async task for report generation
- [ ] S3 upload + presigned URL generation
- [ ] Email delivery via Resend

### Phase 5 — Dashboard API + Pilot (Weeks 12–13)
- [ ] FastAPI endpoints: ROAS by tier, WoW trend, reallocation opportunity
- [ ] Dashboard frontend (Next.js — reuses Attribution Dashboard components)
- [ ] End-to-end pilot with Advertiser 1: impression log → decomposition → AI Impact Report delivered
- [ ] End-to-end pilot with Advertiser 2
