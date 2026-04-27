# M2 — Competitive AI Visibility: Technical Implementation

> **For:** Data Scientist / AI Engineer
> **Goal:** Build the brand entity extraction pipeline, SOV calculation engine, competitor tracking system, sentiment classifier, and alert infrastructure for the Competitive AI Visibility product.

---

## System Overview

```
┌──────────────────────────────────────────────────────────────────┐
│  INPUT: CITATION EVENTS                                          │
│                                                                  │
│  citation_events table: query_id, query_text, ai_engine,         │
│  response_text, cited_urls, vertical, intent_tier, timestamp     │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│  BRAND ENTITY EXTRACTION                                         │
│                                                                  │
│  spaCy en_core_web_lg NER (ORG entities)                         │
│  + Custom brand dictionaries (automotive, finance, travel)       │
│  → brand_mention_candidates per response                         │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│  BRAND DISAMBIGUATION & NORMALISATION                            │
│                                                                  │
│  Alias resolution ("VW" → "Volkswagen", "Barclays Bank" →        │
│  "Barclays"), competitor config filtering, deduplication         │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│  SENTIMENT CLASSIFICATION                                        │
│                                                                  │
│  distilbert-base-uncased fine-tuned on brand mention contexts    │
│  → positive / neutral / negative per brand mention               │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│  WRITE: brand_mentions TABLE (ClickHouse)                        │
│                                                                  │
│  (query_id, brand_name, ai_engine, vertical, intent_tier,        │
│   sentiment, mention_date, source_urls)                          │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│  WEEKLY BATCH: SOV CALCULATION ENGINE                            │
│                                                                  │
│  Per (brand, vertical, engine, week):                            │
│    SOV = brand_mentions / total_mentions_in_vertical             │
│  → sov_weekly TABLE (ClickHouse)                                 │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│  SERVING LAYER                                                   │
│                                                                  │
│  FastAPI → Redis SOV cache → Dashboard (Next.js)                 │
│  Weekly Resend digest emails per brand client                    │
└──────────────────────────────────────────────────────────────────┘
```

---

## Data Schema

### brand_mentions table (ClickHouse)

```sql
CREATE TABLE brand_mentions (
    mention_id      UUID         DEFAULT generateUUIDv4(),
    query_id        UUID         NOT NULL,
    query_text      String       NOT NULL,
    brand_name      String       NOT NULL,   -- normalised canonical name
    ai_engine       Enum8(
                        'chatgpt'    = 1,
                        'gemini'     = 2,
                        'perplexity' = 3,
                        'claude'     = 4,
                        'copilot'    = 5,
                        'grok'       = 6
                    )            NOT NULL,
    vertical        String       NOT NULL,   -- 'automotive', 'finance', 'travel'
    intent_tier     Enum8(
                        'transactional'  = 1,
                        'commercial'     = 2,
                        'informational'  = 3,
                        'navigational'   = 4
                    ),
    sentiment       Enum8(
                        'positive' = 1,
                        'neutral'  = 2,
                        'negative' = 3
                    ),
    mention_context String,                  -- 200-char window around the brand mention
    source_urls     Array(String),           -- cited URLs from the same AI response
    mention_date    Date         NOT NULL,
    created_at      DateTime     DEFAULT now()
)
ENGINE = MergeTree()
PARTITION BY toYYYYMM(mention_date)
ORDER BY (vertical, brand_name, ai_engine, mention_date);
```

### sov_weekly table (ClickHouse)

```sql
CREATE TABLE sov_weekly (
    brand           String    NOT NULL,
    vertical        String    NOT NULL,
    ai_engine       String    NOT NULL,
    week_start      Date      NOT NULL,     -- Monday of the ISO week
    mention_count   UInt32    NOT NULL,
    total_mentions  UInt32    NOT NULL,     -- sum of all tracked brands in vertical+engine+week
    sov_pct         Float32   NOT NULL,     -- brand_mentions / total_mentions * 100
    rank_in_vertical UInt8   NOT NULL,      -- 1 = most mentioned brand this week
    sov_prev_week   Nullable(Float32),      -- SOV from prior week (for delta)
    sov_delta       Nullable(Float32)       -- sov_pct - sov_prev_week
)
ENGINE = MergeTree()
ORDER BY (vertical, ai_engine, week_start, rank_in_vertical);
```

---

## Brand Entity Extraction

### Custom Brand Dictionaries

Maintain vertical-specific JSON files for brand names that spaCy's NER misses — abbreviations, product names treated as common nouns, or brands with unusual capitalisation.

```python
# brand_dicts/automotive_brands.json
{
  "canonical_brands": [
    "Tesla", "BMW", "Volkswagen", "Audi", "Mercedes-Benz",
    "Hyundai", "Kia", "Peugeot", "Renault", "Nissan",
    "Ford", "Vauxhall", "Volvo", "Jaguar", "Land Rover",
    "Porsche", "MINI", "Fiat", "Skoda", "SEAT"
  ],
  "aliases": {
    "VW": "Volkswagen",
    "Merc": "Mercedes-Benz",
    "Benz": "Mercedes-Benz",
    "RR": "Rolls-Royce",
    "LR": "Land Rover",
    "BYD Auto": "BYD"
  }
}

# brand_dicts/finance_brands.json
{
  "canonical_brands": [
    "Barclays", "HSBC", "Lloyds", "NatWest", "Santander",
    "Halifax", "Nationwide", "Metro Bank", "Monzo", "Starling",
    "First Direct", "TSB", "Virgin Money", "Revolut", "Chase"
  ],
  "aliases": {
    "Barclays Bank": "Barclays",
    "HSBC UK": "HSBC",
    "Lloyds Bank": "Lloyds",
    "NatWest Bank": "NatWest",
    "Nationwide Building Society": "Nationwide"
  }
}
```

### Brand Extraction Pipeline

```python
# brand_extraction/extractor.py

import json
import re
from pathlib import Path
from typing import Optional
import spacy

nlp = spacy.load("en_core_web_lg")

class BrandExtractor:
    """
    Extract brand mentions from AI response text.
    Uses spaCy NER for initial ORG entity detection,
    then supplements with custom brand dictionaries.
    """

    def __init__(self, vertical: str):
        dict_path = Path(f"brand_dicts/{vertical}_brands.json")
        with open(dict_path) as f:
            brand_data = json.load(f)

        self.canonical_brands = set(brand_data["canonical_brands"])
        self.aliases = brand_data.get("aliases", {})

        # Build a regex pattern for direct string matching (case-insensitive)
        all_terms = list(self.canonical_brands) + list(self.aliases.keys())
        # Sort by length desc so longer matches win ("Land Rover" before "Rover")
        sorted_terms = sorted(all_terms, key=len, reverse=True)
        pattern = r'\b(' + '|'.join(re.escape(t) for t in sorted_terms) + r')\b'
        self.brand_pattern = re.compile(pattern, re.IGNORECASE)

    def normalise(self, raw_name: str) -> Optional[str]:
        """Resolve alias to canonical name."""
        # Direct canonical match
        for brand in self.canonical_brands:
            if raw_name.lower() == brand.lower():
                return brand
        # Alias lookup
        for alias, canonical in self.aliases.items():
            if raw_name.lower() == alias.lower():
                return canonical
        return None

    def extract(self, response_text: str) -> list[dict]:
        """
        Extract all brand mentions from an AI response text.
        Returns a list of {brand, mention_context, method} dicts.
        """
        mentions = {}   # brand_name → list of contexts (deduplicate per response)

        # Method 1: spaCy NER — catches ORG entities including proper nouns
        doc = nlp(response_text)
        for ent in doc.ents:
            if ent.label_ == "ORG":
                canonical = self.normalise(ent.text)
                if canonical:
                    context = self._extract_context(response_text, ent.start_char, ent.end_char)
                    mentions.setdefault(canonical, []).append({
                        "brand": canonical,
                        "mention_context": context,
                        "method": "spacy_ner"
                    })

        # Method 2: Regex dictionary match — catches brands NER misses
        for match in self.brand_pattern.finditer(response_text):
            raw = match.group(0)
            canonical = self.normalise(raw)
            if canonical and canonical not in mentions:
                context = self._extract_context(response_text, match.start(), match.end())
                mentions.setdefault(canonical, []).append({
                    "brand": canonical,
                    "mention_context": context,
                    "method": "dict_match"
                })

        # Return one record per brand (first mention; context is most informative)
        return [v[0] for v in mentions.values()]

    def _extract_context(self, text: str, start: int, end: int, window: int = 200) -> str:
        """Return up to `window` chars of text centred on the match."""
        ctx_start = max(0, start - window // 2)
        ctx_end = min(len(text), end + window // 2)
        return text[ctx_start:ctx_end].strip()
```

### Running Extraction on Citation Events

```python
# brand_extraction/run_extraction.py

from datetime import date, timedelta
from brand_extraction.extractor import BrandExtractor
from db import clickhouse_client, postgres_client

VERTICAL_ENGINES = {
    "automotive": BrandExtractor("automotive"),
    "finance":    BrandExtractor("finance"),
    "travel":     BrandExtractor("travel"),
}

def run_brand_extraction(since: date = None):
    """
    Pull unprocessed citation events and extract brand mentions.
    Writes results to brand_mentions table.
    """
    since = since or (date.today() - timedelta(days=1))

    rows = postgres_client.query("""
        SELECT
            query_id,
            query_text,
            response_text,
            ai_engine,
            vertical,
            intent_tier,
            cited_urls,
            created_at::date AS mention_date
        FROM citation_events
        WHERE created_at::date >= %s
          AND vertical IN ('automotive', 'finance', 'travel')
          AND response_text IS NOT NULL
          AND query_id NOT IN (
              SELECT DISTINCT query_id FROM brand_mentions
              WHERE mention_date >= %s
          )
        ORDER BY created_at
    """, since, since).all()

    batch = []

    for row in rows:
        extractor = VERTICAL_ENGINES.get(row.vertical)
        if not extractor:
            continue

        mentions = extractor.extract(row.response_text)

        for m in mentions:
            batch.append({
                "query_id":        str(row.query_id),
                "query_text":      row.query_text,
                "brand_name":      m["brand"],
                "ai_engine":       row.ai_engine,
                "vertical":        row.vertical,
                "intent_tier":     row.intent_tier,
                "sentiment":       None,            # filled by sentiment pass
                "mention_context": m["mention_context"],
                "source_urls":     row.cited_urls or [],
                "mention_date":    str(row.mention_date),
            })

    if batch:
        clickhouse_client.insert("brand_mentions", batch)
        print(f"Inserted {len(batch)} brand mentions from {len(rows)} citation events")
    else:
        print("No new citation events to process")
```

---

## Competitor Tracking Config

Each brand client is defined by a YAML config that specifies their competitor set and the query scope that defines their competitive battleground. The SOV calculation is scoped to these parameters.

```yaml
# configs/clients/bmw_uk.yaml

client_id: bmw_uk
brand_name: BMW
vertical: automotive
query_scope: ev_uk           # references a named query pool

competitors:
  - Tesla
  - Volkswagen
  - Audi
  - Mercedes-Benz
  - Hyundai

engines_to_track:
  - chatgpt
  - gemini
  - perplexity

alert_threshold_pct: 5.0     # alert if weekly SOV changes by ±5 points or more
contact_email: brand-intelligence@bmw-group.com

sov_baseline_week: "2026-01-06"   # first week of tracking (for trend anchoring)
```

```yaml
# configs/clients/barclays_uk.yaml

client_id: barclays_uk
brand_name: Barclays
vertical: finance
query_scope: mortgages_current_accounts_uk

competitors:
  - HSBC
  - Lloyds
  - NatWest
  - Nationwide
  - Santander

engines_to_track:
  - chatgpt
  - gemini
  - perplexity
  - copilot

alert_threshold_pct: 3.0
contact_email: digital-intelligence@barclays.com

sov_baseline_week: "2026-02-03"
```

```python
# competitor_config/loader.py

import yaml
from pathlib import Path
from dataclasses import dataclass

@dataclass
class ClientConfig:
    client_id: str
    brand_name: str
    vertical: str
    query_scope: str
    competitors: list[str]
    engines_to_track: list[str]
    alert_threshold_pct: float
    contact_email: str

def load_all_configs() -> list[ClientConfig]:
    config_dir = Path("configs/clients")
    configs = []
    for path in config_dir.glob("*.yaml"):
        with open(path) as f:
            data = yaml.safe_load(f)
        configs.append(ClientConfig(**{
            k: data[k] for k in ClientConfig.__dataclass_fields__
        }))
    return configs

def get_tracked_brands_for_vertical(vertical: str) -> set[str]:
    """All brands we need to track in a vertical (focal + competitors across all clients)."""
    tracked = set()
    for config in load_all_configs():
        if config.vertical == vertical:
            tracked.add(config.brand_name)
            tracked.update(config.competitors)
    return tracked
```

---

## SOV Calculation Engine

### SOV Batch Query (ClickHouse)

```sql
-- sov_calculation.sql
-- Run weekly (Monday morning, covering the prior ISO week)
-- Parameterised: :week_start = Monday of the week to compute

INSERT INTO sov_weekly

WITH weekly_mentions AS (
    SELECT
        brand_name,
        vertical,
        ai_engine,
        toMonday(mention_date)      AS week_start,
        COUNT(*)                    AS mention_count
    FROM brand_mentions
    WHERE toMonday(mention_date) = {week_start:Date}
    GROUP BY brand_name, vertical, ai_engine, week_start
),

vertical_totals AS (
    -- Total brand mentions per (vertical, engine, week) across ALL tracked brands
    SELECT
        vertical,
        ai_engine,
        week_start,
        SUM(mention_count) AS total_mentions
    FROM weekly_mentions
    GROUP BY vertical, ai_engine, week_start
),

ranked AS (
    SELECT
        wm.brand_name,
        wm.vertical,
        wm.ai_engine,
        wm.week_start,
        wm.mention_count,
        vt.total_mentions,
        round(100.0 * wm.mention_count / vt.total_mentions, 2)  AS sov_pct,
        row_number() OVER (
            PARTITION BY wm.vertical, wm.ai_engine, wm.week_start
            ORDER BY wm.mention_count DESC
        ) AS rank_in_vertical
    FROM weekly_mentions wm
    JOIN vertical_totals vt
      ON wm.vertical = vt.vertical
     AND wm.ai_engine = vt.ai_engine
     AND wm.week_start = vt.week_start
)

SELECT
    r.brand_name                AS brand,
    r.vertical,
    r.ai_engine,
    r.week_start,
    r.mention_count,
    r.total_mentions,
    r.sov_pct,
    r.rank_in_vertical,
    prev.sov_pct                AS sov_prev_week,
    round(r.sov_pct - prev.sov_pct, 2) AS sov_delta
FROM ranked r
LEFT JOIN sov_weekly prev
    ON  r.brand     = prev.brand
    AND r.vertical  = prev.vertical
    AND r.ai_engine = prev.ai_engine
    AND prev.week_start = r.week_start - INTERVAL 7 DAY
ORDER BY r.vertical, r.ai_engine, r.rank_in_vertical;
```

### Weekly Batch Runner (Python)

```python
# sov_batch/weekly_sov.py — run every Monday at 06:00 UTC via cron

from datetime import date, timedelta
import logging
from db import clickhouse_client
from competitor_config.loader import load_all_configs

def get_last_monday(reference: date = None) -> date:
    """Return the most recently completed Monday (prior week)."""
    d = reference or date.today()
    days_since_monday = d.weekday()  # Monday = 0
    last_monday = d - timedelta(days=days_since_monday + 7)
    return last_monday

def run_weekly_sov_batch(week_start: date = None):
    week_start = week_start or get_last_monday()
    logging.info(f"Computing SOV for week starting {week_start}")

    clickhouse_client.command(
        "INSERT INTO sov_weekly " + open("sov_calculation.sql").read(),
        parameters={"week_start": str(week_start)}
    )

    row_count = clickhouse_client.query(
        "SELECT COUNT(*) FROM sov_weekly WHERE week_start = {week_start:Date}",
        parameters={"week_start": str(week_start)}
    ).first_row[0]

    logging.info(f"SOV batch complete: {row_count} brand/engine/vertical combinations written")
    return row_count

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_weekly_sov_batch()
```

---

## Sentiment Classification

### Training Data Examples

Each brand mention context is classified as positive, neutral, or negative in relation to the brand being discussed.

```python
TRAINING_EXAMPLES = [
    # Positive — brand recommended, praised, cited as a leader
    ("Tesla consistently leads in real-world EV range and charging network coverage, making it the top pick for most drivers.", "positive"),
    ("For a straightforward current account with no monthly fees, Monzo stands out as one of the best options available.", "positive"),
    ("BMW's iX offers one of the most refined EV driving experiences on the market, with excellent build quality.", "positive"),

    # Neutral — brand mentioned as an option without strong endorsement or criticism
    ("Among the EVs available under £40,000 are Tesla Model 3, Volkswagen ID.4, and Nissan Leaf.", "neutral"),
    ("HSBC, Barclays, and Lloyds all offer competitive mortgage rates in this range.", "neutral"),
    ("You could consider Tesla or BMW — both have strong dealer networks in the UK.", "neutral"),

    # Negative — brand mentioned with criticism, caveats, or as a counterexample
    ("Some users report reliability concerns with certain BMW EV models, particularly around software updates.", "negative"),
    ("Barclays has faced criticism for its customer service response times, which is worth considering.", "negative"),
    ("Tesla's build quality has received mixed reviews; panel gaps and interior fit are frequently mentioned as issues.", "negative"),
]
```

### Sentiment Inference

```python
# sentiment/classifier.py

from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
from torch.nn.functional import softmax
import torch

MODEL_PATH = "models/brand_sentiment_distilbert"  # fine-tuned checkpoint

class BrandSentimentClassifier:
    """
    3-class sentiment classifier for brand mention contexts.
    Input: the text window surrounding a brand mention (200 chars).
    Output: positive / neutral / negative with confidence score.

    Model: distilbert-base-uncased fine-tuned on brand mention dataset.
    Inference: ~8ms per call on CPU; batch for throughput.
    """

    LABELS = ["positive", "neutral", "negative"]

    def __init__(self):
        self.tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
        self.model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
        self.model.eval()

    def classify(self, mention_context: str) -> dict:
        """Classify a single brand mention context."""
        inputs = self.tokenizer(
            mention_context,
            return_tensors="pt",
            truncation=True,
            max_length=128,
            padding=True
        )

        with torch.no_grad():
            logits = self.model(**inputs).logits
            probs = softmax(logits, dim=-1).squeeze().tolist()

        predicted_idx = probs.index(max(probs))
        return {
            "sentiment": self.LABELS[predicted_idx],
            "confidence": round(max(probs), 3),
            "scores": {
                label: round(prob, 3)
                for label, prob in zip(self.LABELS, probs)
            }
        }

    def classify_batch(self, contexts: list[str]) -> list[dict]:
        """Classify a batch of contexts (more efficient for nightly runs)."""
        inputs = self.tokenizer(
            contexts,
            return_tensors="pt",
            truncation=True,
            max_length=128,
            padding=True
        )

        with torch.no_grad():
            logits = self.model(**inputs).logits
            probs = softmax(logits, dim=-1).tolist()

        return [
            {
                "sentiment": self.LABELS[p.index(max(p))],
                "confidence": round(max(p), 3),
            }
            for p in probs
        ]


# Nightly sentiment enrichment pass
def run_sentiment_enrichment():
    """
    Find brand_mentions rows where sentiment is NULL.
    Run sentiment classifier and update.
    """
    classifier = BrandSentimentClassifier()

    rows = clickhouse_client.query("""
        SELECT mention_id, mention_context
        FROM brand_mentions
        WHERE sentiment IS NULL
          AND mention_context != ''
        LIMIT 50000
    """).named_results()

    batch_size = 64
    rows = list(rows)

    for i in range(0, len(rows), batch_size):
        chunk = rows[i:i + batch_size]
        contexts = [r["mention_context"] for r in chunk]
        results = classifier.classify_batch(contexts)

        updates = [
            {
                "mention_id": r["mention_id"],
                "sentiment": result["sentiment"]
            }
            for r, result in zip(chunk, results)
        ]

        # ClickHouse: use ALTER TABLE UPDATE (ReplacingMergeTree pattern)
        for update in updates:
            clickhouse_client.command(
                "ALTER TABLE brand_mentions UPDATE sentiment = {sentiment:String} "
                "WHERE mention_id = {mention_id:UUID}",
                parameters=update
            )

    print(f"Sentiment enrichment complete: {len(rows)} records updated")
```

---

## Query Attribution

For each brand, surface the specific queries that are driving competitor citations — and the queries where the client brand is absent.

```python
# query_attribution/top_queries.py

def get_top_queries_for_brand(
    brand_name: str,
    vertical: str,
    ai_engine: str,
    week_start: str,
    limit: int = 20
) -> list[dict]:
    """
    Return the top queries generating citations for this brand.
    Also returns the citation_rate (% of times this query cited the brand).
    """
    rows = clickhouse_client.query("""
        WITH query_totals AS (
            -- Total times each query was run this week
            SELECT query_text, COUNT(*) AS total_runs
            FROM citation_events
            WHERE vertical = {vertical:String}
              AND ai_engine = {engine:String}
              AND toMonday(created_at) = {week_start:Date}
            GROUP BY query_text
        ),
        brand_query_mentions AS (
            -- Times this brand appeared for each query
            SELECT bm.query_text, COUNT(*) AS brand_mentions
            FROM brand_mentions bm
            WHERE bm.brand_name = {brand:String}
              AND bm.vertical   = {vertical:String}
              AND bm.ai_engine  = {engine:String}
              AND toMonday(bm.mention_date) = {week_start:Date}
            GROUP BY bm.query_text
        )
        SELECT
            qt.query_text,
            qt.total_runs,
            COALESCE(bqm.brand_mentions, 0) AS brand_mentions,
            round(100.0 * COALESCE(bqm.brand_mentions, 0) / qt.total_runs, 1) AS citation_rate_pct
        FROM query_totals qt
        LEFT JOIN brand_query_mentions bqm ON qt.query_text = bqm.query_text
        ORDER BY qt.total_runs DESC, citation_rate_pct DESC
        LIMIT {limit:UInt32}
    """, parameters={
        "brand":      brand_name,
        "vertical":   vertical,
        "engine":     ai_engine,
        "week_start": week_start,
        "limit":      limit
    }).named_results()

    return list(rows)


def get_competitor_winning_queries(
    client_brand: str,
    competitor_brand: str,
    vertical: str,
    week_start: str,
    limit: int = 10
) -> list[dict]:
    """
    Return queries where the competitor is cited but the client brand is NOT.
    These are the priority gaps: queries the client is losing to a specific competitor.
    """
    rows = clickhouse_client.query("""
        WITH competitor_queries AS (
            SELECT DISTINCT query_text
            FROM brand_mentions
            WHERE brand_name  = {competitor:String}
              AND vertical    = {vertical:String}
              AND toMonday(mention_date) = {week_start:Date}
        ),
        client_queries AS (
            SELECT DISTINCT query_text
            FROM brand_mentions
            WHERE brand_name  = {client:String}
              AND vertical    = {vertical:String}
              AND toMonday(mention_date) = {week_start:Date}
        )
        SELECT
            cq.query_text,
            COUNT(*) AS competitor_mentions
        FROM competitor_queries cq
        JOIN brand_mentions bm
            ON bm.query_text = cq.query_text
           AND bm.brand_name = {competitor:String}
           AND toMonday(bm.mention_date) = {week_start:Date}
        WHERE cq.query_text NOT IN (SELECT query_text FROM client_queries)
        GROUP BY cq.query_text
        ORDER BY competitor_mentions DESC
        LIMIT {limit:UInt32}
    """, parameters={
        "client":     client_brand,
        "competitor": competitor_brand,
        "vertical":   vertical,
        "week_start": week_start,
        "limit":      limit
    }).named_results()

    return list(rows)
```

---

## SOV Trend Calculation

The 12-week rolling SOV trend feeds the main dashboard chart and the week-over-week alert system.

```python
# sov_batch/trend.py

def get_sov_trend(
    brand_name: str,
    vertical: str,
    ai_engine: str,
    weeks: int = 12
) -> list[dict]:
    """
    Return 12-week SOV trend for a brand in a vertical+engine combination.
    Used for the dashboard trend chart.
    """
    rows = clickhouse_client.query("""
        SELECT
            week_start,
            sov_pct,
            mention_count,
            total_mentions,
            rank_in_vertical,
            sov_delta
        FROM sov_weekly
        WHERE brand      = {brand:String}
          AND vertical   = {vertical:String}
          AND ai_engine  = {engine:String}
        ORDER BY week_start DESC
        LIMIT {weeks:UInt8}
    """, parameters={
        "brand":    brand_name,
        "vertical": vertical,
        "engine":   ai_engine,
        "weeks":    weeks
    }).named_results()

    trend = list(rows)

    # Attach a trend direction label for UI use
    if len(trend) >= 4:
        recent_avg = sum(r["sov_pct"] for r in trend[:4]) / 4
        older_avg = sum(r["sov_pct"] for r in trend[4:8]) / max(len(trend[4:8]), 1)
        direction = "growing" if recent_avg > older_avg + 1 else \
                    "declining" if recent_avg < older_avg - 1 else "stable"
    else:
        direction = "insufficient_data"

    return {
        "brand":      brand_name,
        "vertical":   vertical,
        "ai_engine":  ai_engine,
        "trend":      list(reversed(trend)),   # chronological for charting
        "direction":  direction,
        "current_sov": trend[0]["sov_pct"] if trend else None,
        "delta_1w":   trend[0]["sov_delta"] if trend else None,
    }
```

---

## Citation Source Attribution

Link brand mentions back to the publisher pages that AI engines are citing — so brands know which specific URLs are driving competitor citations.

```python
# citation_source/attribution.py

def get_citation_sources_for_brand(
    brand_name: str,
    vertical: str,
    week_start: str,
    limit: int = 20
) -> list[dict]:
    """
    For each URL cited in responses that mention the brand,
    return the count of how many times that URL co-appeared.
    These are the publisher pages generating the brand's citations.
    """
    rows = clickhouse_client.query("""
        SELECT
            arrayJoin(source_urls)  AS source_url,
            COUNT(*)                AS co_citation_count,
            uniqExact(query_text)   AS distinct_queries,
            groupArray(3)(query_text) AS sample_queries
        FROM brand_mentions
        WHERE brand_name = {brand:String}
          AND vertical   = {vertical:String}
          AND toMonday(mention_date) = {week_start:Date}
          AND length(source_urls) > 0
        GROUP BY source_url
        ORDER BY co_citation_count DESC
        LIMIT {limit:UInt32}
    """, parameters={
        "brand":      brand_name,
        "vertical":   vertical,
        "week_start": week_start,
        "limit":      limit
    }).named_results()

    return list(rows)
```

---

## Alert System

Weekly digest emails are sent to each brand client when their SOV changes by more than the configured threshold.

```python
# alerts/weekly_digest.py

import resend
from competitor_config.loader import load_all_configs
from sov_batch.trend import get_sov_trend
from query_attribution.top_queries import get_competitor_winning_queries
from datetime import date, timedelta

resend.api_key = "re_..."   # from environment

def send_weekly_digests(week_start: date = None):
    """
    Run every Monday after the SOV batch completes.
    Send digest email to each brand client with significant SOV movement.
    """
    week_start = week_start or (date.today() - timedelta(days=7))
    configs = load_all_configs()

    for config in configs:
        for engine in config.engines_to_track:
            trend = get_sov_trend(
                brand_name=config.brand_name,
                vertical=config.vertical,
                ai_engine=engine,
                weeks=4
            )

            if not trend["delta_1w"]:
                continue

            delta = abs(trend["delta_1w"])
            if delta < config.alert_threshold_pct:
                continue  # no significant movement this week

            direction = "up" if trend["delta_1w"] > 0 else "down"
            subject = (
                f"Your AI Share of Voice is {direction} {delta:.1f} pts this week "
                f"({engine.title()}, {config.vertical.title()})"
            )

            # Build competitor gap summary for the top competitor
            top_competitor = config.competitors[0]
            gap_queries = get_competitor_winning_queries(
                client_brand=config.brand_name,
                competitor_brand=top_competitor,
                vertical=config.vertical,
                week_start=str(week_start),
                limit=5
            )

            html_body = build_digest_html(
                brand=config.brand_name,
                engine=engine,
                vertical=config.vertical,
                current_sov=trend["current_sov"],
                delta=trend["delta_1w"],
                direction=direction,
                trend_data=trend["trend"],
                top_competitor=top_competitor,
                gap_queries=gap_queries
            )

            resend.Emails.send({
                "from": "insights@adgent.ai",
                "to": config.contact_email,
                "subject": subject,
                "html": html_body
            })

            print(f"Digest sent to {config.contact_email}: {subject}")


def build_digest_html(
    brand: str,
    engine: str,
    vertical: str,
    current_sov: float,
    delta: float,
    direction: str,
    trend_data: list,
    top_competitor: str,
    gap_queries: list
) -> str:
    """
    Build the weekly digest email body.
    Minimally styled — readable in plain email clients.
    """
    delta_str = f"+{delta:.1f}" if delta > 0 else f"{delta:.1f}"
    arrow = "▲" if direction == "up" else "▼"
    colour = "#059669" if direction == "up" else "#DC2626"

    gap_rows = "".join(
        f"<tr><td style='padding:4px 8px'>{q['query_text']}</td>"
        f"<td style='padding:4px 8px;color:#DC2626'>{q['competitor_mentions']}x cited</td></tr>"
        for q in gap_queries
    )

    return f"""
    <html><body style='font-family:Inter,sans-serif;color:#111;max-width:600px;margin:0 auto'>
      <h2 style='color:#1D4ED8'>Adgent AI Share of Voice — Weekly Update</h2>
      <p><strong>{brand}</strong> | {engine.title()} | {vertical.title()} vertical</p>

      <div style='background:#F9FAFB;border-radius:8px;padding:16px;margin:16px 0'>
        <p style='margin:0;font-size:14px;color:#6B7280'>Current AI Share of Voice</p>
        <p style='margin:4px 0;font-size:36px;font-weight:700;color:#111'>{current_sov:.1f}%</p>
        <p style='margin:0;font-size:18px;color:{colour}'>{arrow} {delta_str} pts week-over-week</p>
      </div>

      <h3>Queries where {top_competitor} is mentioned but you are not</h3>
      <table style='border-collapse:collapse;width:100%'>
        <thead><tr style='background:#F3F4F6'>
          <th style='padding:4px 8px;text-align:left'>Query</th>
          <th style='padding:4px 8px;text-align:left'>{top_competitor} mentions</th>
        </tr></thead>
        <tbody>{gap_rows}</tbody>
      </table>

      <p style='margin-top:24px;font-size:12px;color:#9CA3AF'>
        View your full dashboard at
        <a href='https://app.adgent.ai'>app.adgent.ai</a>
      </p>
    </body></html>
    """
```

---

## FastAPI Dashboard API

```python
# api/sov.py (FastAPI)

from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
import redis, json

app = FastAPI()
cache = redis.Redis(host="redis-host", decode_responses=True)
SOV_CACHE_TTL = 3600  # 1 hour

@app.get("/v1/sov/{brand}")
def get_brand_sov(
    brand: str,
    vertical: str = Query(...),
    engine: str = Query("chatgpt"),
    weeks: int = Query(12)
):
    """
    Return 12-week SOV trend + current competitor comparison for a brand.
    """
    cache_key = f"sov:{brand}:{vertical}:{engine}:{weeks}"
    cached = cache.get(cache_key)
    if cached:
        return JSONResponse(json.loads(cached))

    trend = get_sov_trend(brand, vertical, engine, weeks=weeks)

    # Load the client config to get competitor list
    from competitor_config.loader import load_all_configs
    config = next((c for c in load_all_configs() if c.brand_name == brand), None)
    competitors = config.competitors if config else []

    # Fetch latest SOV for each competitor
    latest_week = trend["trend"][-1]["week_start"] if trend["trend"] else None
    competitor_sov = []
    if latest_week:
        for comp in competitors:
            comp_trend = get_sov_trend(comp, vertical, engine, weeks=1)
            if comp_trend["current_sov"] is not None:
                competitor_sov.append({
                    "brand": comp,
                    "sov_pct": comp_trend["current_sov"]
                })

    result = {
        "brand": brand,
        "vertical": vertical,
        "ai_engine": engine,
        "current_sov": trend["current_sov"],
        "delta_1w": trend["delta_1w"],
        "direction": trend["direction"],
        "trend": trend["trend"],
        "competitors": sorted(competitor_sov, key=lambda x: x["sov_pct"], reverse=True)
    }

    cache.setex(cache_key, SOV_CACHE_TTL, json.dumps(result))
    return JSONResponse(result)


@app.get("/v1/sov/{brand}/query-gaps")
def get_query_gaps(
    brand: str,
    competitor: str = Query(...),
    vertical: str = Query(...),
    engine: str = Query("chatgpt"),
    week_start: str = Query(None)
):
    """
    Return queries where the competitor is cited but the focal brand is not.
    These are the content/PR priority gaps.
    """
    from sov_batch.trend import get_last_monday_str
    week = week_start or get_last_monday_str()

    gaps = get_competitor_winning_queries(brand, competitor, vertical, week, limit=20)
    return JSONResponse({
        "brand": brand,
        "competitor": competitor,
        "vertical": vertical,
        "engine": engine,
        "week_start": week,
        "gaps": gaps
    })
```

---

## Infrastructure

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Brand mentions store | ClickHouse | Columnar; fast GROUP BY aggregations for SOV at scale |
| SOV cache | Redis | Dashboard API reads sub-millisecond SOV from cache |
| Batch runner | Python + cron | Weekly SOV batch; upgrade to Airflow when >10 clients |
| API server | FastAPI (Cloud Run) | Lightweight; auto-scales, cost-efficient for startup |
| NER model | spaCy en_core_web_lg | Accurate ORG entity extraction; runs in batch, not real-time |
| Sentiment model | distilbert-base-uncased | Fast inference; fine-tuned on brand mention dataset |
| Email delivery | Resend API | Developer-friendly; reliable transactional email |
| Dashboard frontend | Next.js + Recharts | Fast iteration; good chart library for SOV trend lines |
| Model training | Hugging Face Transformers | Fine-tune distilbert on brand sentiment dataset |

---

## Performance Requirements

| Metric | Target | Notes |
|--------|--------|-------|
| Brand extraction throughput | 10K citation events/hr | Batch, not real-time; parallelise with ThreadPoolExecutor |
| Sentiment batch inference | 2K mentions/min | distilbert on CPU in batches of 64 |
| SOV batch job duration | < 30 min | For 20 clients × 5 verticals × 6 engines |
| Dashboard API response | < 200ms (cache hit) | Redis lookup + JSON serialisation |
| Alert email delivery | Monday before 09:00 | Client expectation: weekly digest before their working day |

---

## Implementation Phases

### Phase 1 — Brand Entity Extraction (Weeks 1–3)
- [ ] Build `BrandExtractor` with spaCy NER + custom dictionaries for automotive and finance verticals
- [ ] Implement alias resolution and canonical normalisation
- [ ] Write `brand_mentions` ClickHouse table schema and insert pipeline
- [ ] Unit tests: test extraction on 100 real response texts, manually validate output
- [ ] Run on full automotive citation corpus; review top extracted brands for accuracy

### Phase 2 — SOV Engine & Sentiment (Weeks 4–6)
- [ ] Implement `sov_weekly` ClickHouse table and batch SQL query
- [ ] Build weekly SOV batch runner with cron schedule
- [ ] Fine-tune distilbert sentiment classifier on 500 labelled brand mention examples
- [ ] Run sentiment enrichment pass on existing brand_mentions backlog
- [ ] Implement competitor tracking YAML config format and loader

### Phase 3 — Query Attribution & API (Weeks 7–9)
- [ ] Build query attribution: top queries per brand, competitor gap queries
- [ ] Build citation source attribution: publisher URLs driving brand citations
- [ ] Build FastAPI dashboard API with Redis caching
- [ ] Build SOV trend calculation (12-week rolling, direction label)
- [ ] Pilot with first brand client: BMW UK automotive

### Phase 4 — Alerts, Dashboard UI & Scale (Weeks 10–12)
- [ ] Build weekly digest email (Resend API) with SOV delta and gap queries
- [ ] Build Next.js dashboard: SOV trend chart, competitor comparison, query-level breakdown
- [ ] Add sentiment breakdown view (positive / neutral / negative per brand per week)
- [ ] Onboard second brand client: finance vertical (Barclays UK)
- [ ] Expand to Gemini and Perplexity in addition to ChatGPT
