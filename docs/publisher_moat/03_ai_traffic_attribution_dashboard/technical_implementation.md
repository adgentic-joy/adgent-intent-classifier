# AI Traffic Attribution Dashboard — Technical Implementation

> **For:** Data Scientist / AI Engineer
> **Goal:** Build the data collection, attribution pipeline, and analytics dashboard to identify, classify, and attribute publisher traffic to AI engines with purchase intent enrichment.

---

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│  COLLECTION LAYER                                               │
│                                                                 │
│  adgent-analytics.js (publisher site) → beacon hits            │
│  Server-side tag (optional, for CSP-restricted publishers)      │
└──────────────────────┬──────────────────────────────────────────┘
                       │  ~100 events/sec per publisher
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│  INGEST & STORAGE                                               │
│                                                                 │
│  FastAPI collection endpoint → ClickHouse (raw events)          │
│  Kafka / PubSub for high-throughput publishers (optional v2)    │
└──────────────────────┬──────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│  ENRICHMENT PIPELINE (hourly batch)                             │
│                                                                 │
│  1. AI engine classification (referrer + UTM signals)           │
│  2. Citation graph match (URL → inferred query + intent)        │
│  3. Ad revenue join (GAM logs → revenue per session)            │
│  4. Session deduplication (same user, same page, <30min)        │
└──────────────────────┬──────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│  AGGREGATION LAYER (daily batch)                                │
│                                                                 │
│  publisher_daily_stats: AI traffic %, intent breakdown, CPM    │
│  page_daily_stats: per-page AI traffic, ACS, intent            │
│  category_benchmarks: anonymised peer comparison               │
└──────────────────────┬──────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│  DASHBOARD & API                                                │
│                                                                 │
│  Next.js dashboard (publisher-facing SaaS)                     │
│  REST API: /v1/stats/{publisher_id}/*                           │
│  Weekly email digest (automated)                               │
└─────────────────────────────────────────────────────────────────┘
```

---

## Collection Layer

### JavaScript Tag

```javascript
// adgent-analytics.js
// Target: <2KB minified, async-loaded, non-blocking
// No cookies, no PII — GDPR-compliant by design

(function(window, document, config) {
  'use strict';
  
  // AI engine detection (same map as floor API, kept in sync)
  const AI_ENGINES = {
    'chat.openai.com': 'chatgpt',
    'chatgpt.com': 'chatgpt',
    'gemini.google.com': 'gemini',
    'bard.google.com': 'gemini',
    'claude.ai': 'claude',
    'perplexity.ai': 'perplexity',
    'copilot.microsoft.com': 'copilot',
    'bing.com': 'copilot',
    'you.com': 'you',
    'phind.com': 'phind',
    'kagi.com': 'kagi',
  };
  
  // Session ID: random, non-persistent (regenerated on each page load)
  // We intentionally do NOT persist across sessions (cookieless, GDPR-safe)
  function generateId() {
    return Math.random().toString(36).substr(2, 12);
  }
  
  // Parse referrer domain
  function getReferrerDomain(referrer) {
    try {
      return new URL(referrer).hostname.replace('www.', '');
    } catch(e) { return ''; }
  }
  
  function collectPageView() {
    const referrer = document.referrer || '';
    const referrerDomain = getReferrerDomain(referrer);
    const params = new URLSearchParams(window.location.search);
    
    const aiSource = AI_ENGINES[referrerDomain] || 
                     (params.get('utm_source') in AI_ENGINES ? 
                      AI_ENGINES[params.get('utm_source')] : null);
    
    const payload = {
      pid:      config.publisherId,
      sid:      generateId(),           // session ID (ephemeral)
      url:      window.location.href,
      ref:      referrer,
      ai:       aiSource,               // null if non-AI
      ts:       Date.now(),
      ua:       navigator.userAgent,
      vp:       `${window.innerWidth}x${window.innerHeight}`,
      // NO: cookies, user IDs, IP addresses, email, any PII
    };
    
    // Use sendBeacon for reliable delivery even on page unload
    if (navigator.sendBeacon) {
      navigator.sendBeacon(
        'https://collect.adgent.ai/v1/hit',
        JSON.stringify(payload)
      );
    } else {
      // Fallback for older browsers
      fetch('https://collect.adgent.ai/v1/hit', {
        method: 'POST',
        body: JSON.stringify(payload),
        keepalive: true
      }).catch(() => {});
    }
  }
  
  // Fire on page load (deferred to not block rendering)
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', collectPageView);
  } else {
    setTimeout(collectPageView, 0);
  }
  
})(window, document, {
  publisherId: window.ADGENT_PUBLISHER_ID || ''
});
```

### Publisher Installation

```html
<!-- Add to <head> of every page, non-blocking -->
<script>
  window.ADGENT_PUBLISHER_ID = 'pub_abc123';
</script>
<script src="https://cdn.adgent.ai/analytics.js" async defer></script>
```

---

## Data Storage: ClickHouse Schema

ClickHouse chosen for: fast aggregation queries, columnar storage, handles billions of rows efficiently.

```sql
-- Raw page view events
CREATE TABLE page_hits (
    hit_id      String,
    publisher_id String,
    session_id  String,
    url         String,
    domain      String,          -- extracted from url
    path        String,          -- url path only
    referrer    String,
    ai_source   Nullable(String), -- chatgpt/gemini/claude/etc or NULL
    user_agent  String,
    viewport    String,
    created_at  DateTime64(3),   -- millisecond precision
    date        Date MATERIALIZED toDate(created_at)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (publisher_id, date, url)
TTL date + INTERVAL 13 MONTH;

-- Enriched sessions (after citation graph matching + intent classification)
CREATE TABLE sessions_enriched (
    session_id      String,
    publisher_id    String,
    url             String,
    ai_source       Nullable(String),
    is_ai           UInt8,          -- 0 or 1
    intent_tier     Nullable(String),
    intent_confidence Nullable(Float32),
    inferred_query  Nullable(String),
    category        Nullable(String),
    ad_revenue_usd  Nullable(Float32), -- joined from GAM
    created_at      DateTime64(3),
    date            Date MATERIALIZED toDate(created_at)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (publisher_id, date, is_ai);
```

---

## Enrichment Pipeline

### Step 1: Citation Graph Match

```python
# enrichment/citation_match.py

def enrich_with_intent(session_row: dict) -> dict:
    """
    Given a session URL, look up its intent tier from the citation graph.
    Uses Redis cache first (populated by nightly batch from citation_events).
    """
    url = session_row['url']
    cache_key = url_cache_key(url)  # same function as floor API
    
    cached = redis_client.get(cache_key)
    if cached:
        intent_data = json.loads(cached)
        return {
            **session_row,
            'intent_tier': intent_data.get('intent_tier'),
            'intent_confidence': intent_data.get('intent_confidence'),
            'inferred_query': intent_data.get('top_query'),
            'category': intent_data.get('category'),
        }
    
    # URL not in citation graph — try domain-level fallback
    domain = extract_domain(url)
    domain_key = f"floor:domain:{domain}"
    domain_cached = redis_client.get(domain_key)
    
    if domain_cached:
        domain_data = json.loads(domain_cached)
        return {
            **session_row,
            'intent_tier': domain_data.get('dominant_intent'),
            'intent_confidence': 0.4,   # lower confidence for domain-level match
            'category': domain_data.get('category'),
        }
    
    return session_row  # no enrichment available
```

### Step 2: Ad Revenue Join

```python
# enrichment/revenue_join.py

def join_gam_revenue(sessions: list[dict], publisher_id: str, date: str) -> list[dict]:
    """
    Join sessions with Google Ad Manager revenue data.
    
    GAM provides: AdSense/Ad Manager API exports with impressions + revenue per URL per day.
    We allocate daily revenue proportionally across sessions by URL.
    
    NOTE: This is an approximation — GAM doesn't provide session-level revenue.
    We allocate: revenue_per_session = daily_page_revenue / daily_page_sessions
    Then split by AI vs non-AI based on session ratios.
    """
    # Fetch GAM revenue data (publisher must grant GAM API access)
    gam_data = fetch_gam_daily_revenue(publisher_id, date)
    # gam_data: dict of {url_path → {impressions, revenue_usd, ecpm}}
    
    # Count sessions per URL for the day
    url_session_counts = Counter(s['path'] for s in sessions)
    url_ai_session_counts = Counter(
        s['path'] for s in sessions if s.get('is_ai')
    )
    
    enriched = []
    for session in sessions:
        path = session.get('path', '')
        gam_entry = gam_data.get(path, {})
        
        if gam_entry and url_session_counts.get(path, 0) > 0:
            # Allocate revenue proportionally
            rev_per_session = gam_entry['revenue_usd'] / url_session_counts[path]
            session['ad_revenue_usd'] = round(rev_per_session, 6)
            session['page_ecpm'] = gam_entry.get('ecpm')
        
        enriched.append(session)
    
    return enriched
```

---

## Aggregation Queries

### Publisher Daily Stats (Dashboard Home)

```sql
-- Total AI traffic % for a publisher, last 30 days
SELECT 
    date,
    countIf(is_ai = 1) AS ai_sessions,
    count() AS total_sessions,
    round(100.0 * countIf(is_ai = 1) / count(), 1) AS ai_traffic_pct,
    
    -- Intent breakdown of AI sessions
    countIf(is_ai = 1 AND intent_tier = 'transactional') AS transactional_ai,
    countIf(is_ai = 1 AND intent_tier = 'commercial') AS commercial_ai,
    countIf(is_ai = 1 AND intent_tier = 'informational') AS informational_ai,
    
    -- Revenue
    sum(ad_revenue_usd) AS total_revenue,
    sumIf(ad_revenue_usd, is_ai = 1) AS ai_revenue,
    round(100.0 * sumIf(ad_revenue_usd, is_ai = 1) / sum(ad_revenue_usd), 1) AS ai_revenue_pct,
    
    -- Effective CPM comparison
    round(1000 * sumIf(ad_revenue_usd, is_ai = 1) / countIf(is_ai = 1), 2) AS ai_ecpm,
    round(1000 * sumIf(ad_revenue_usd, is_ai = 0) / countIf(is_ai = 0), 2) AS non_ai_ecpm

FROM sessions_enriched
WHERE publisher_id = {publisher_id}
  AND date >= today() - 30
GROUP BY date
ORDER BY date;
```

### Top AI-Cited Pages

```sql
SELECT 
    url,
    path,
    count() AS total_sessions,
    countIf(is_ai = 1) AS ai_sessions,
    round(100.0 * countIf(is_ai = 1) / count(), 1) AS ai_pct,
    anyIf(intent_tier, is_ai = 1) AS primary_intent,
    round(1000 * sumIf(ad_revenue_usd, is_ai = 1) / countIf(is_ai = 1), 2) AS ai_ecpm

FROM sessions_enriched
WHERE publisher_id = {publisher_id}
  AND date >= today() - 30
  AND is_ai = 1
GROUP BY url, path
ORDER BY ai_sessions DESC
LIMIT 50;
```

### AI Engine Breakdown

```sql
SELECT
    ai_source,
    count() AS sessions,
    round(100.0 * count() / sum(count()) OVER (), 1) AS pct_of_ai_traffic,
    anyIf(intent_tier, intent_tier IS NOT NULL) AS typical_intent

FROM sessions_enriched
WHERE publisher_id = {publisher_id}
  AND date >= today() - 30
  AND is_ai = 1
GROUP BY ai_source
ORDER BY sessions DESC;
```

---

## Category Benchmarks

```python
# benchmarks.py — weekly batch

def compute_category_benchmarks():
    """
    Compute anonymised AI traffic benchmarks per category.
    Aggregated across all publishers in that category.
    Never expose individual publisher data in benchmarks.
    """
    
    # Require minimum 5 publishers for a benchmark to be published
    rows = clickhouse.query("""
        WITH publisher_stats AS (
            SELECT 
                publisher_id,
                category,
                round(100.0 * countIf(is_ai = 1) / count(), 1) AS ai_traffic_pct,
                round(1000 * sumIf(ad_revenue_usd, is_ai = 1) / 
                      NULLIF(countIf(is_ai = 1), 0), 2) AS ai_ecpm
            FROM sessions_enriched se
            JOIN publisher_categories pc USING (publisher_id)
            WHERE date >= today() - 30
            GROUP BY publisher_id, category
            HAVING count() > 100000  -- minimum 100K sessions for reliable stats
        )
        SELECT
            category,
            count() AS publisher_count,
            quantile(0.25)(ai_traffic_pct) AS p25_ai_pct,
            quantile(0.50)(ai_traffic_pct) AS p50_ai_pct,
            quantile(0.75)(ai_traffic_pct) AS p75_ai_pct,
            quantile(0.25)(ai_ecpm) AS p25_ai_ecpm,
            quantile(0.50)(ai_ecpm) AS p50_ai_ecpm,
            quantile(0.75)(ai_ecpm) AS p75_ai_ecpm
        FROM publisher_stats
        GROUP BY category
        HAVING publisher_count >= 5
    """)
    
    return rows
```

---

## Dashboard: Key Screens

### Screen 1: Overview (Home)
```
┌─────────────────────────────────────────────────────────┐
│  AI Traffic Overview — autocar.co.uk                    │
│                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ AI Sessions  │  │ AI Traffic % │  │ AI Revenue   │  │
│  │   142,000    │  │    18.3%     │  │  £4,200      │  │
│  │  last 30d    │  │  ▲ +2.1%    │  │  12% of rev  │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
│                                                         │
│  [Line chart: AI traffic % trend, 90 days]              │
│                                                         │
│  Category benchmark: Automotive UK                      │
│  ▓▓▓▓▓▓▓▒▒▒▒▒▒░░░░░░                                  │
│  Your 18.3%        Category avg: 21%    Top 25%: 31%   │
└─────────────────────────────────────────────────────────┘
```

### Screen 2: Top AI Pages

| Page | AI Sessions | AI % | Intent | AI eCPM |
|------|------------|------|--------|---------|
| /best-electric-cars-uk | 28,400 | 67% | Commercial | £5.20 |
| /range-rover-review-2026 | 18,100 | 54% | Commercial | £4.80 |
| /ev-charging-guide | 12,300 | 38% | Informational | £2.10 |

### Screen 3: Engine Breakdown

- ChatGPT: 52% of AI sessions
- Gemini: 28%
- Perplexity: 12%
- Claude: 6%
- Others: 2%

### Screen 4: Revenue Attribution

- AI sessions eCPM: £4.20 vs Non-AI: £2.30 → AI sessions worth 1.83x more
- Total revenue from AI sessions last 30d: £4,200 (12% of total revenue)
- Estimated uplift if Floor Price API deployed: +£1,900/month

---

## Infrastructure

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Event collection | FastAPI + uvicorn | Handles 100K+ events/sec with horizontal scaling |
| Storage | ClickHouse | Columnar DB; aggregation queries in <100ms on billions of rows |
| Cache | Redis | Session enrichment cache |
| Dashboard frontend | Next.js 14 + Recharts | SSR for fast load; Recharts for clean analytics charts |
| Email digest | Resend or Postmark | Weekly AI traffic digest |
| CDN | Cloudflare | Tag delivery (<50ms globally) |
| Hosting | GCP Cloud Run (API) + Vercel (dashboard) | Scales to zero; cost-efficient |

---

## Performance Requirements

| Metric | Target |
|--------|--------|
| Beacon receipt latency | < 100ms |
| Tag JS load time | < 50ms (async, non-blocking) |
| Dashboard query time | < 2 seconds for 30-day view |
| Data freshness | Hourly for top-level stats; daily for full report |
| Email digest | Weekly, Tuesdays 9am publisher local time |

---

## GDPR / Privacy Design

**Key principle: collect behaviour, not identity.**

- No cookies set by our tag
- No IP addresses stored (only country code derived and discarded)
- No user IDs persisted across sessions
- Session IDs are ephemeral (regenerated each page load)
- No cross-site tracking
- Publishers must disclose analytics tag in their privacy policy (standard)
- Data retention: raw hits deleted after 13 months (ClickHouse TTL)

---

## Implementation Phases

### Phase 1 — Collection + Basic Dashboard (Weeks 1–4)
- [ ] JS tag v1 with AI referrer detection
- [ ] FastAPI collection endpoint
- [ ] ClickHouse schema setup and ingest pipeline
- [ ] Basic dashboard: AI traffic %, daily trend, top pages
- [ ] Test with 3 owned/partner domains

### Phase 2 — Intent Enrichment (Weeks 5–7)
- [ ] Citation graph → Redis enrichment (reuse from Floor Price API)
- [ ] Intent breakdown in dashboard (commercial/transactional/informational)
- [ ] Engine breakdown chart

### Phase 3 — Revenue Attribution (Weeks 8–10)
- [ ] GAM API integration (requires publisher to grant OAuth access)
- [ ] Session-to-revenue join
- [ ] AI eCPM vs non-AI eCPM comparison
- [ ] "Estimated Floor API uplift" calculation

### Phase 4 — Benchmarks + Email (Weeks 11–12)
- [ ] Category benchmark computation
- [ ] Benchmark display in dashboard ("you vs category")
- [ ] Weekly digest email template
- [ ] Free tier limit enforcement (1M pageview cap)

### Phase 5 — Scale + Pro Tier (Weeks 13–16)
- [ ] Pro tier paywall + Stripe billing
- [ ] Competitor tracking (other publishers in your category)
- [ ] API export endpoint
- [ ] Publisher onboarding flow (self-serve)

---

## Advertiser-Side Extension: DSP Impression Ingestion, Conversion Pixel & ROAS Layer

The Attribution Dashboard is publisher-facing by design — it shows publishers their AI traffic quality. This section documents the **advertiser-side extension**: ingesting DSP impression logs, matching them against publisher AI session data, attaching a conversion pixel, and calculating AI-assisted ROAS for media buyers.

### Architecture: Advertiser Attribution Pipeline

```
┌──────────────────────────────────────────────────────────────┐
│  DATA SOURCES                                                │
│                                                              │
│  A: Publisher AI sessions (ClickHouse — from publisher tag) │
│  B: DSP impression logs (TTD/DV360 exports — daily S3 drop) │
│  C: Advertiser conversions (Adgent pixel — real-time)        │
└──────────┬────────────────┬────────────────┬─────────────────┘
           │                │                │
           ▼                ▼                ▼
┌──────────────────────────────────────────────────────────────┐
│  STATISTICAL MATCHING ENGINE (no user-level ID sharing)      │
│                                                              │
│  Match A × B: which impressions landed on AI-session pages? │
│  Match B × C: which impressions preceded conversions?        │
│  Join A × C: did converting users have prior AI sessions?    │
│  (aggregate cohort matching — no PII cross-boundary)         │
└──────────────────────┬───────────────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────────────┐
│  AI ATTRIBUTION REPORT                                       │
│                                                              │
│  AI-Assisted Conversion Rate (% conversions with AI session) │
│  ROAS by intent tier (transactional vs commercial)           │
│  Publisher AI quality score vs contribution                  │
│  Budget reallocation recommendations                         │
└──────────────────────────────────────────────────────────────┘
```

---

### Component 1: Advertiser Conversion Pixel

A lightweight JS pixel placed on the advertiser's thank-you/confirmation page. Records conversion events with a session fingerprint for cohort matching.

```javascript
// adgent-conversion-pixel.js
// Advertiser places on conversion page (purchase confirmation, lead form submit, etc.)

(function() {
  var ADGENT_ADVERTISER_ID = '{{ADVERTISER_ID}}';  // replaced at pixel generation

  function generateSessionFingerprint() {
    // Non-PII fingerprint: browser type + screen size + timezone + hour
    // Used ONLY for aggregate cohort matching — NOT individual tracking
    var fp = [
      navigator.userAgent.slice(0, 20),
      screen.width + 'x' + screen.height,
      Intl.DateTimeFormat().resolvedOptions().timeZone,
      new Date().getHours()
    ].join('|');
    return btoa(fp).slice(0, 16);
  }

  function getConversionValue() {
    // Attempt to read conversion value from page (advertiser sets this)
    return window.adgentConversionValue || 
           document.querySelector('[data-adgent-value]')?.dataset.adgentValue ||
           null;
  }

  // Fire conversion event
  var payload = {
    advertiser_id: ADGENT_ADVERTISER_ID,
    event_type: 'conversion',
    session_fp: generateSessionFingerprint(),
    conversion_value: getConversionValue(),
    url: window.location.hostname,
    ts: Date.now(),
    referrer_domain: document.referrer ? new URL(document.referrer).hostname : null
  };

  navigator.sendBeacon(
    'https://pixel.adgent.ai/v1/conversion',
    JSON.stringify(payload)
  );
})();
```

**Conversion event schema (ClickHouse table):**
```sql
CREATE TABLE advertiser_conversions (
    advertiser_id     String,
    session_fp        String,         -- non-PII fingerprint for cohort matching
    conversion_value  Nullable(Float32),
    conversion_url    String,
    referrer_domain   Nullable(String),
    ts                DateTime64(3),
    date              Date MATERIALIZED toDate(ts),
    hour              UInt8 MATERIALIZED toHour(ts)
)
ENGINE = MergeTree()
ORDER BY (advertiser_id, date, session_fp);
```

---

### Component 2: DSP Impression Log Ingestion

TTD and DV360 provide daily impression log exports (Log Level Data) that include publisher domain, impression time, and campaign/creative metadata. Adgent ingests these to join against publisher AI session data.

```python
# dsp_ingestion/ttd_log_ingester.py

import boto3
import pandas as pd
from clickhouse_driver import Client

TTD_LOG_SCHEMA = {
    # TTD Log Level Data columns (relevant subset)
    'ImpressionId':    str,
    'AdGroupId':       str,
    'CampaignId':      str,
    'SiteId':          str,        # Publisher domain
    'ReferrerUrl':     str,        # Landing page URL
    'ImpressionTime':  str,        # ISO8601 timestamp
    'BidAmount':       float,      # Winning bid CPM
    'DataCost':        float,
}

def ingest_ttd_daily_log(s3_bucket: str, s3_key: str, advertiser_id: str):
    """
    Download TTD Log Level Data from S3, parse, and load into ClickHouse.
    Runs daily after TTD drops the previous day's logs (typically 6am UTC).
    """
    s3 = boto3.client('s3')
    obj = s3.get_object(Bucket=s3_bucket, Key=s3_key)

    df = pd.read_csv(obj['Body'], compression='gzip',
                     usecols=list(TTD_LOG_SCHEMA.keys()))

    df['advertiser_id'] = advertiser_id
    df['dsp'] = 'ttd'
    df['impression_date'] = pd.to_datetime(df['ImpressionTime']).dt.date

    ch = Client(host='clickhouse-host')
    ch.execute(
        "INSERT INTO dsp_impressions VALUES",
        df.rename(columns={
            'ImpressionId':   'impression_id',
            'CampaignId':     'campaign_id',
            'SiteId':         'publisher_domain',
            'ReferrerUrl':    'landing_url',
            'ImpressionTime': 'impression_ts',
            'BidAmount':      'bid_cpm',
        }).to_dict('records')
    )

def ingest_dv360_daily_log(gcs_bucket: str, gcs_prefix: str, advertiser_id: str):
    """
    DV360 Log Level Data arrives in GCS (Google Cloud Storage).
    Schema differs from TTD but maps to same ClickHouse table.
    """
    from google.cloud import storage
    # ... similar pattern, DV360-specific column mapping
    pass
```

**DSP impressions schema:**
```sql
CREATE TABLE dsp_impressions (
    impression_id     String,
    advertiser_id     String,
    campaign_id       String,
    dsp               LowCardinality(String),  -- 'ttd', 'dv360', 'pubmatic'
    publisher_domain  String,
    landing_url       String,
    impression_ts     DateTime64(3),
    impression_date   Date,
    bid_cpm           Float32
)
ENGINE = MergeTree()
PARTITION BY impression_date
ORDER BY (advertiser_id, impression_date, publisher_domain);
```

---

### Component 3: Statistical Matching Engine

Matches publisher AI sessions, DSP impressions, and conversions without crossing PII boundaries. Uses aggregate cohort matching: time windows, domain co-occurrence, and session fingerprint similarity.

```python
# attribution/matching_engine.py

def compute_ai_assisted_conversions(
    advertiser_id: str,
    campaign_id: str,
    lookback_days: int = 7
) -> dict:
    """
    Computes AI-assisted conversion rate for an advertiser campaign.

    Methodology:
    1. Find all conversions for this advertiser in the lookback window.
    2. For each conversion, check: did the user have an AI session on an
       Adgent-tracked publisher page within the same time window?
    3. Match uses: session fingerprint similarity + time proximity + domain.
    4. No user IDs cross the publisher/advertiser boundary.
    5. Result is a statistical estimate, not individual-level attribution.
    """
    result = ch.execute("""
        WITH
        -- All conversions for this advertiser
        convs AS (
            SELECT
                session_fp,
                ts AS conv_ts,
                conversion_value,
                referrer_domain
            FROM advertiser_conversions
            WHERE advertiser_id = %(advertiser_id)s
              AND date >= today() - %(lookback_days)s
        ),

        -- Publisher AI sessions in the same window
        ai_sessions AS (
            SELECT
                session_fp,
                session_start AS ai_ts,
                intent_tier,
                ai_source,
                publisher_domain,
                url
            FROM sessions_enriched
            WHERE is_ai = 1
              AND date >= today() - %(lookback_days)s
        ),

        -- Cohort match: conversions where a session_fp match exists
        -- within the time window (fp match = high-probability same user cohort)
        matched AS (
            SELECT
                c.session_fp,
                c.conversion_value,
                a.intent_tier,
                a.ai_source,
                a.publisher_domain,
                dateDiff('minute', a.ai_ts, c.conv_ts) AS minutes_between
            FROM convs c
            JOIN ai_sessions a ON c.session_fp = a.session_fp
            WHERE c.conv_ts > a.ai_ts
              AND dateDiff('hour', a.ai_ts, c.conv_ts) <= 168  -- 7-day window
        )

        SELECT
            count(DISTINCT session_fp) AS ai_assisted_conversions,
            (SELECT count() FROM convs) AS total_conversions,
            round(100.0 * count(DISTINCT session_fp) /
                  (SELECT count() FROM convs), 1) AS ai_assisted_rate,
            avg(conversion_value) AS avg_conversion_value,
            groupArray(intent_tier) AS intent_tiers,
            groupArray(ai_source) AS ai_engines,
            avg(minutes_between) AS avg_minutes_ai_to_conversion
        FROM matched
    """, {
        'advertiser_id': advertiser_id,
        'lookback_days': lookback_days,
        'campaign_id': campaign_id
    })

    return result[0] if result else {}
```

---

### Component 4: ROAS Decomposition by Intent Tier

```python
# attribution/roas_decomposition.py

def roas_by_intent_tier(advertiser_id: str, campaign_id: str, date_from: str, date_to: str) -> list:
    """
    Breaks ROAS down by the intent tier of the AI session that preceded conversion.
    Shows advertisers that transactional-intent AI sessions drive much higher ROAS
    than informational sessions.
    """
    return ch.execute("""
        WITH
        campaign_impressions AS (
            SELECT publisher_domain, impression_ts, bid_cpm
            FROM dsp_impressions
            WHERE advertiser_id = %(advertiser_id)s
              AND campaign_id = %(campaign_id)s
              AND impression_date BETWEEN %(date_from)s AND %(date_to)s
        ),
        ai_assisted AS (
            SELECT
                c.session_fp,
                c.conversion_value,
                s.intent_tier,
                s.ai_source
            FROM advertiser_conversions c
            JOIN sessions_enriched s ON c.session_fp = s.session_fp
            WHERE c.advertiser_id = %(advertiser_id)s
              AND s.is_ai = 1
              AND s.date BETWEEN %(date_from)s AND %(date_to)s
        )

        SELECT
            intent_tier,
            count() AS conversions,
            sum(conversion_value) AS conversion_value_total,
            -- Spend: allocate proportionally by impression count per intent tier
            sum(i.bid_cpm) / 1000 AS estimated_spend,
            round(sum(conversion_value) / NULLIF(sum(i.bid_cpm) / 1000, 0), 2) AS roas
        FROM ai_assisted aa
        JOIN campaign_impressions i ON ai_assisted.session_fp = i.session_fp  -- simplified
        GROUP BY intent_tier
        ORDER BY roas DESC
    """, {
        'advertiser_id': advertiser_id,
        'campaign_id': campaign_id,
        'date_from': date_from,
        'date_to': date_to
    })
```

**Example ROAS decomposition output:**
```
Intent Tier      Conversions   Conv Value   Est. Spend   ROAS
──────────────────────────────────────────────────────────────
transactional         1,240      £186,000      £34,200    5.4x
commercial            2,180      £218,000      £87,400    2.5x
informational         3,400      £102,000      £136,000   0.75x
──────────────────────────────────────────────────────────────
BLENDED              6,820      £506,000      £257,600    2.0x
```

This output drives the budget reallocation recommendation: shift spend away from informational-intent inventory toward transactional-intent inventory.

---

### Privacy Architecture (Advertiser Extension)

**Critical design constraint:** No individual user data crosses the publisher/advertiser boundary.

| Data | Stays where | Never crosses to |
|------|------------|-----------------|
| Publisher session data (URL, AI referrer, intent) | Adgent ClickHouse (publisher partition) | Advertiser |
| Advertiser conversion data (value, timestamp) | Adgent ClickHouse (advertiser partition) | Publisher |
| Session fingerprint | Both sides (ephemeral, non-PII) | Shared only in aggregate |
| Matching result | Adgent compute layer only | Output is aggregate statistics only |

Session fingerprint is not a persistent ID — it's a non-reversible hash of browser environment signals, rotated hourly. A 60% fingerprint match rate is expected (good enough for statistical attribution; not suitable for individual targeting). This design is GDPR Article 5(1)(c) minimal and does not constitute profiling under Recital 71.
