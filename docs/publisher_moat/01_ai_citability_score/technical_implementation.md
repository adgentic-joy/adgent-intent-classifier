# AI Citability Score — Technical Implementation

> **For:** Data Scientist / AI Engineer
> **Goal:** Design and build the AI Citability Score (ACS) computation pipeline, scoring algorithm, and API serving layer.

---

## System Overview

```
┌──────────────────────────────────────────────────────────────────┐
│  DATA INGESTION LAYER                                            │
│                                                                  │
│  LLM Query Runner → Citation Events (query, url, engine,         │
│                      position, timestamp, response_text)         │
└──────────────────────────────┬───────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────┐
│  ENRICHMENT LAYER                                                │
│                                                                  │
│  Intent Classifier → intent_tier per citation event              │
│  Domain Resolver  → normalised domain per URL                    │
│  Category Tagger  → vertical (automotive, finance, etc.)         │
└──────────────────────────────┬───────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────┐
│  SCORE COMPUTATION (nightly batch)                               │
│                                                                  │
│  7-component ACS formula → url_scores table                      │
│  Domain aggregation       → domain_scores table                  │
│  Category benchmarks      → category_benchmarks table            │
└──────────────────────────────┬───────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────┐
│  SERVING LAYER                                                   │
│                                                                  │
│  REST API  GET /v1/score?url=...  GET /v1/score?domain=...       │
│  Redis cache (24hr TTL) for live API requests                    │
│  Dashboard backend (publisher-facing SaaS)                       │
└──────────────────────────────────────────────────────────────────┘
```

---

## Data Requirements

### Input: citation_events table

| Column | Type | Description |
|--------|------|-------------|
| `event_id` | UUID | Primary key |
| `query_id` | UUID | FK to queries table |
| `query_text` | TEXT | Original query sent to LLM |
| `url` | TEXT | Full URL cited |
| `domain` | TEXT | Normalised domain (e.g., `autocar.co.uk`) |
| `engine` | ENUM | `chatgpt`, `gemini`, `claude`, `perplexity`, `grok`, `copilot` |
| `position` | INT | 1-indexed position of this URL in the AI response |
| `intent_tier` | ENUM | `informational`, `commercial`, `transactional`, `navigational` |
| `intent_confidence` | FLOAT | 0.0–1.0 |
| `category` | TEXT | IAB-style vertical (e.g., `Automotive`) |
| `response_excerpt` | TEXT | First 500 chars of AI response (for co-citation analysis) |
| `created_at` | TIMESTAMP | UTC |

### Derived: url_scores table

| Column | Type | Description |
|--------|------|-------------|
| `url` | TEXT | Normalised URL |
| `domain` | TEXT | Domain |
| `category` | TEXT | Vertical |
| `acs_total` | FLOAT | 0–100 composite score |
| `component_freq` | FLOAT | 0–1 normalised frequency score |
| `component_position` | FLOAT | 0–1 position score |
| `component_breadth` | FLOAT | 0–1 query breadth |
| `component_intent` | FLOAT | 0–1 intent quality |
| `component_engines` | FLOAT | 0–1 multi-engine coverage |
| `component_recency` | FLOAT | 0–1 recency decay |
| `component_cocite` | FLOAT | 0–1 co-citation authority |
| `computed_at` | TIMESTAMP | Last batch run time |
| `citation_count` | INT | Total citations in scoring window |
| `distinct_queries` | INT | Number of distinct queries this URL was cited for |

---

## Score Algorithm

### Component 1: Citation Frequency Score (weight: 0.25)

```python
def citation_frequency_score(url: str, window_days: int = 30) -> float:
    """
    Normalised citation count within the scoring window.
    Uses log-normalisation to prevent viral URLs from dominating.
    """
    count = db.query(
        "SELECT COUNT(*) FROM citation_events "
        "WHERE url = %s AND created_at > NOW() - INTERVAL '%s days'",
        url, window_days
    ).scalar()
    
    # Category max for normalisation (p95 of all URLs in same category)
    category_p95 = get_category_p95_citation_count(get_category(url), window_days)
    
    if category_p95 == 0:
        return 0.0
    
    # Log-normalise then cap at 1.0
    return min(math.log1p(count) / math.log1p(category_p95), 1.0)
```

### Component 2: Citation Position Score (weight: 0.20)

```python
def citation_position_score(url: str, window_days: int = 30) -> float:
    """
    Average inverse rank across all citations.
    Position 1 → score 1.0; position 5 → score 0.2; position 10+ → score 0.1
    """
    positions = db.query(
        "SELECT position FROM citation_events "
        "WHERE url = %s AND created_at > NOW() - INTERVAL '%s days'",
        url, window_days
    ).scalars()
    
    if not positions:
        return 0.0
    
    inverse_ranks = [1.0 / pos for pos in positions]
    return sum(inverse_ranks) / len(inverse_ranks)
```

### Component 3: Query Breadth Score (weight: 0.15)

```python
def query_breadth_score(url: str, window_days: int = 30) -> float:
    """
    How many distinct query topics does this URL get cited for?
    Uses distinct query_id count, normalised by category maximum.
    """
    distinct_query_count = db.query(
        "SELECT COUNT(DISTINCT query_id) FROM citation_events "
        "WHERE url = %s AND created_at > NOW() - INTERVAL '%s days'",
        url, window_days
    ).scalar()
    
    category_max = get_category_max_query_breadth(get_category(url))
    
    return min(distinct_query_count / max(category_max, 1), 1.0)
```

### Component 4: Intent Quality Score (weight: 0.15)

```python
INTENT_WEIGHTS = {
    'transactional': 1.0,   # highest value — user is ready to act
    'commercial':    0.8,   # high value — user is comparing/researching
    'informational': 0.4,   # medium value — awareness stage
    'navigational':  0.3,   # lower value — brand-specific, not broad audience
    None:            0.2,   # unclassified
}

def intent_quality_score(url: str, window_days: int = 30) -> float:
    """
    Weighted average of intent tiers across all citations for this URL.
    Commercial and transactional citations are worth more.
    """
    intent_rows = db.query(
        "SELECT intent_tier, intent_confidence FROM citation_events "
        "WHERE url = %s AND created_at > NOW() - INTERVAL '%s days'",
        url, window_days
    ).all()
    
    if not intent_rows:
        return 0.0
    
    weighted_sum = sum(
        INTENT_WEIGHTS.get(row.intent_tier, 0.2) * row.intent_confidence
        for row in intent_rows
    )
    return weighted_sum / len(intent_rows)
```

### Component 5: Multi-Engine Score (weight: 0.10)

```python
ENGINES = {'chatgpt', 'gemini', 'claude', 'perplexity', 'grok', 'copilot'}

def multi_engine_score(url: str, window_days: int = 30) -> float:
    """
    Fraction of tracked AI engines that have cited this URL.
    Cited by 3/6 engines → 0.5; all 6 → 1.0
    """
    cited_engines = db.query(
        "SELECT DISTINCT engine FROM citation_events "
        "WHERE url = %s AND created_at > NOW() - INTERVAL '%s days'",
        url, window_days
    ).scalars()
    
    return len(set(cited_engines) & ENGINES) / len(ENGINES)
```

### Component 6: Recency Score (weight: 0.10)

```python
def recency_score(url: str, half_life_days: int = 14) -> float:
    """
    Exponential decay from most recent citation.
    Half-life of 14 days: cited yesterday → ~0.95; cited 14 days ago → 0.5; 60 days ago → ~0.05
    """
    last_cited = db.query(
        "SELECT MAX(created_at) FROM citation_events WHERE url = %s",
        url
    ).scalar()
    
    if not last_cited:
        return 0.0
    
    days_ago = (datetime.utcnow() - last_cited).days
    return math.exp(-0.693 * days_ago / half_life_days)  # 0.693 = ln(2)
```

### Component 7: Co-citation Authority Score (weight: 0.05)

```python
def co_citation_authority_score(url: str, window_days: int = 30) -> float:
    """
    Average ACS of domains that appear in the same AI responses as this URL.
    High-quality company = higher score.
    Uses previous day's ACS scores (avoid circular dependency: compute this last).
    """
    co_cited_domains = db.query(
        """
        SELECT DISTINCT ce2.domain
        FROM citation_events ce1
        JOIN citation_events ce2
          ON ce1.query_id = ce2.query_id
          AND ce2.domain != %s
        WHERE ce1.url = %s
          AND ce1.created_at > NOW() - INTERVAL '%s days'
        """,
        get_domain(url), url, window_days
    ).scalars()
    
    if not co_cited_domains:
        return 0.5  # neutral default
    
    co_cited_scores = [
        get_cached_domain_acs(d) or 50.0  # fallback to category average
        for d in co_cited_domains
    ]
    return sum(co_cited_scores) / (100.0 * len(co_cited_scores))
```

### Composite Score

```python
COMPONENT_WEIGHTS = {
    'freq':     0.25,
    'position': 0.20,
    'breadth':  0.15,
    'intent':   0.15,
    'engines':  0.10,
    'recency':  0.10,
    'cocite':   0.05,
}

def compute_acs(url: str) -> dict:
    components = {
        'freq':     citation_frequency_score(url),
        'position': citation_position_score(url),
        'breadth':  query_breadth_score(url),
        'intent':   intent_quality_score(url),
        'engines':  multi_engine_score(url),
        'recency':  recency_score(url),
        'cocite':   co_citation_authority_score(url),
    }
    
    total = sum(score * COMPONENT_WEIGHTS[k] for k, score in components.items())
    acs = round(total * 100, 1)  # scale to 0–100
    
    return {
        'acs': acs,
        'components': {k: round(v * 100, 1) for k, v in components.items()},
        'computed_at': datetime.utcnow().isoformat(),
    }
```

---

## Domain-Level Aggregation

```python
def compute_domain_acs(domain: str) -> dict:
    """
    Domain ACS = weighted mean of page-level ACS scores.
    Weight by citation_count (more-cited pages count more).
    """
    page_scores = db.query(
        "SELECT acs_total, citation_count FROM url_scores WHERE domain = %s",
        domain
    ).all()
    
    if not page_scores:
        return {'acs': None, 'page_count': 0}
    
    total_weight = sum(row.citation_count for row in page_scores)
    weighted_acs = sum(
        row.acs_total * row.citation_count
        for row in page_scores
    ) / total_weight
    
    return {
        'acs': round(weighted_acs, 1),
        'page_count': len(page_scores),
        'top_pages': sorted(page_scores, key=lambda r: r.acs_total, reverse=True)[:10],
    }
```

---

## Category Benchmarks

```python
def compute_category_benchmarks(category: str) -> dict:
    """Compute percentile benchmarks for a category. Run weekly."""
    scores = db.query(
        "SELECT acs_total FROM url_scores WHERE category = %s",
        category
    ).scalars()
    
    arr = sorted(scores)
    n = len(arr)
    
    return {
        'category': category,
        'p25': arr[int(n * 0.25)],
        'p50': arr[int(n * 0.50)],  # median
        'p75': arr[int(n * 0.75)],
        'p90': arr[int(n * 0.90)],
        'mean': sum(arr) / n,
        'sample_size': n,
    }
```

---

## Batch Job (Nightly)

```python
# acs_batch.py — run via cron at 02:00 UTC daily

import logging
from concurrent.futures import ThreadPoolExecutor

def run_nightly_acs_batch():
    logging.info("ACS batch starting")
    
    # Step 1: get all URLs with citations in last 30 days
    active_urls = db.query(
        "SELECT DISTINCT url FROM citation_events "
        "WHERE created_at > NOW() - INTERVAL '30 days'"
    ).scalars()
    
    # Step 2: compute scores in parallel (CPU-bound, not I/O-bound at this scale)
    with ThreadPoolExecutor(max_workers=16) as executor:
        results = list(executor.map(compute_acs, active_urls))
    
    # Step 3: upsert to url_scores
    db.bulk_upsert('url_scores', results, conflict_key='url')
    
    # Step 4: aggregate to domain level
    active_domains = {get_domain(url) for url in active_urls}
    domain_results = [compute_domain_acs(d) for d in active_domains]
    db.bulk_upsert('domain_scores', domain_results, conflict_key='domain')
    
    # Step 5: recompute category benchmarks
    categories = db.query("SELECT DISTINCT category FROM url_scores").scalars()
    for cat in categories:
        benchmarks = compute_category_benchmarks(cat)
        db.upsert('category_benchmarks', benchmarks, conflict_key='category')
    
    logging.info(f"ACS batch complete: {len(results)} URLs, {len(domain_results)} domains")
```

---

## REST API

```python
# api/acs.py (FastAPI)

from fastapi import FastAPI, Query
import redis

app = FastAPI()
cache = redis.Redis(host='localhost', decode_responses=True)
CACHE_TTL = 86400  # 24 hours

@app.get("/v1/score")
def get_score(
    url: str = Query(None),
    domain: str = Query(None)
):
    if url:
        cache_key = f"acs:url:{url}"
        cached = cache.get(cache_key)
        if cached:
            return json.loads(cached)
        
        score = db.query(
            "SELECT * FROM url_scores WHERE url = %s", url
        ).one_or_none()
        
        if not score:
            return {"url": url, "acs": None, "message": "No citations found"}
        
        # Attach category benchmarks
        benchmarks = get_category_benchmarks(score.category)
        
        result = {
            "url": url,
            "domain": score.domain,
            "acs": score.acs_total,
            "components": extract_components(score),
            "benchmark": {
                "category": score.category,
                "your_percentile": compute_percentile(score.acs_total, benchmarks),
                "category_median": benchmarks['p50'],
                "category_p75": benchmarks['p75'],
            },
            "computed_at": score.computed_at.isoformat(),
        }
        
        cache.setex(cache_key, CACHE_TTL, json.dumps(result))
        return result
    
    if domain:
        # Similar logic for domain-level
        ...
```

---

## Infrastructure & Stack

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Primary DB | PostgreSQL | Reliable, good for batch aggregations |
| At scale (>10M citations) | BigQuery | Cost-effective columnar storage |
| Cache | Redis | Sub-millisecond score lookups |
| Batch runner | Python + cron / Airflow | Simple; upgrade to Airflow when >5 jobs |
| API server | FastAPI | Async, fast, easy to document |
| Dashboard frontend | Next.js + Recharts | Rapid dev, good chart library |
| Hosting | GCP Cloud Run | Scales to zero, cost-efficient for a startup |

---

## Performance Requirements

| Metric | Target | Notes |
|--------|--------|-------|
| Score freshness | 24 hours | Nightly batch sufficient for v1 |
| API response time (cache hit) | < 50ms | Redis handles this easily |
| API response time (cache miss) | < 500ms | Postgres query |
| Batch job duration | < 2 hours | For 500K URLs; parallelised |
| Benchmark update | Weekly | Stable category averages |

---

## Implementation Phases

### Phase 1 — Core Score (Weeks 1–3)
- [ ] Implement all 7 score components in Python
- [ ] Write unit tests for each component (edge cases: zero citations, single citation, new URL)
- [ ] Set up PostgreSQL schema (citation_events, url_scores, domain_scores, category_benchmarks)
- [ ] Run batch job on existing automotive citation data
- [ ] Validate scores make intuitive sense: manually check top-5 and bottom-5 scoring URLs

### Phase 2 — API & Dashboard (Weeks 4–6)
- [ ] Build FastAPI service with Redis caching
- [ ] Build simple React dashboard (domain overview, top pages, benchmark comparison)
- [ ] Add score trend chart (7-day and 30-day history)
- [ ] Add engine breakdown chart (ACS per engine)

### Phase 3 — Improvement Recommendations (Weeks 7–9)
- [ ] Analyse structural patterns of top-ACS pages vs bottom-ACS pages in same category
- [ ] Generate rule-based recommendations (e.g., "pages with FAQs have +18 ACS on average")
- [ ] Surface top 3 recommendations per page with estimated ACS impact

### Phase 4 — Scale & Multi-vertical (Weeks 10–12)
- [ ] Expand query pool to Finance and Technology verticals
- [ ] Optimise batch job for 1M+ URLs (add parallelism, PostgreSQL partitioning by date)
- [ ] Add co-citation authority score (requires previous day's scores to be computed first)
- [ ] Consider migration to BigQuery for citations store

---

## Testing Strategy

```python
# tests/test_acs_components.py

def test_citation_frequency_zero_citations():
    score = citation_frequency_score("https://nonexistent.com/page")
    assert score == 0.0

def test_citation_frequency_normalisation():
    # URL with citations should score between 0 and 1
    score = citation_frequency_score("https://autocar.co.uk/electric-cars")
    assert 0.0 <= score <= 1.0

def test_position_score_first_always_beats_fifth():
    # Mock: url_a always cited first, url_b always cited fifth
    assert citation_position_score("url_a") > citation_position_score("url_b")

def test_recency_score_decay():
    # Recent citations score higher than old ones
    assert recency_score_at_days_ago(1) > recency_score_at_days_ago(30)

def test_composite_score_range():
    score = compute_acs("https://autocar.co.uk/electric-cars")
    assert 0.0 <= score['acs'] <= 100.0

def test_domain_aggregation_not_empty():
    result = compute_domain_acs("autocar.co.uk")
    assert result['acs'] is not None
    assert result['page_count'] > 0
```

---

## Key Dependencies

```
# requirements.txt additions
fastapi==0.110.0
redis==5.0.0
sqlalchemy==2.0.0
psycopg2-binary==2.9.9
numpy==1.26.0        # for percentile calculations
scipy==1.12.0         # for statistical benchmarks
apscheduler==3.10.0   # for cron-style batch scheduling
```
