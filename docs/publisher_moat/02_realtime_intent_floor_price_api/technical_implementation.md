# Real-Time Intent Floor Price API — Technical Implementation

> **For:** Data Scientist / AI Engineer
> **Goal:** Build a sub-50ms intent floor price API that integrates with Prebid.js and Google Ad Manager to dynamically adjust programmatic floor prices based on AI referral intent detection.

---

## System Overview

```
USER SESSION BEGINS (AI citation click)
              │
              ▼
┌─────────────────────────────────────────────────────────┐
│  PUBLISHER PAGE LOAD                                    │
│                                                         │
│  adgent-floors.js fires (async, non-blocking)           │
│  Reads: document.referrer, window.location.href         │
└──────────────────┬──────────────────────────────────────┘
                   │ POST /v1/floor-signal
                   ▼
┌─────────────────────────────────────────────────────────┐
│  ADGENT FLOOR API  (target: p99 < 50ms)                 │
│                                                         │
│  Step 1: AI Referrer Detector                           │
│  Step 2: URL → Intent Tier Lookup (Redis)               │
│  Step 3: Multiplier Calculator                          │
│  Step 4: Return {floor_multiplier, intent_tier, ...}    │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│  PREBID.JS ADAPTER (client-side)                        │
│                                                         │
│  Applies multiplier to pbjs floor config                │
│  bid_floor = base_floor × floor_multiplier              │
│  Bid request sent to SSPs with updated floor            │
└─────────────────────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│  BACKGROUND: LOGGING & ANALYTICS                        │
│                                                         │
│  Log every floor event → PostgreSQL (async, not         │
│  in the critical path)                                  │
│  Used for: A/B reporting, multiplier calibration        │
└─────────────────────────────────────────────────────────┘
```

---

## Step 1: AI Referrer Detection

### Known AI Engine Domains

```python
# ai_referrer_detector.py

AI_ENGINE_MAP = {
    # OpenAI / ChatGPT
    'chat.openai.com': 'chatgpt',
    'chatgpt.com': 'chatgpt',
    'openai.com': 'chatgpt',
    
    # Google Gemini
    'gemini.google.com': 'gemini',
    'bard.google.com': 'gemini',
    
    # Anthropic Claude
    'claude.ai': 'claude',
    
    # Perplexity
    'perplexity.ai': 'perplexity',
    
    # Microsoft Copilot / Bing AI
    'copilot.microsoft.com': 'copilot',
    'bing.com': 'copilot',       # Bing AI answers
    
    # Other AI search engines
    'you.com': 'you',
    'phind.com': 'phind',
    'kagi.com': 'kagi',
    'brave.com': 'brave_leo',
}

# UTM patterns (some AI tools pass utm_source)
AI_UTM_SOURCES = {
    'chatgpt.com', 'chat.openai.com', 'gemini', 'perplexity',
    'claude', 'copilot', 'bingai'
}

def detect_ai_referrer(referrer: str, utm_source: str = None) -> dict:
    """
    Returns: {is_ai: bool, engine: str|None, confidence: float}
    """
    if not referrer and not utm_source:
        return {'is_ai': False, 'engine': None, 'confidence': 0.0}
    
    # Primary: referrer domain match
    if referrer:
        try:
            from urllib.parse import urlparse
            domain = urlparse(referrer).netloc.replace('www.', '').lower()
            if domain in AI_ENGINE_MAP:
                return {
                    'is_ai': True,
                    'engine': AI_ENGINE_MAP[domain],
                    'confidence': 1.0,
                    'referrer_domain': domain
                }
        except Exception:
            pass
    
    # Secondary: UTM source match
    if utm_source and utm_source.lower() in AI_UTM_SOURCES:
        return {
            'is_ai': True,
            'engine': utm_source.lower(),
            'confidence': 0.85,
            'detection_method': 'utm_source'
        }
    
    return {'is_ai': False, 'engine': None, 'confidence': 0.0}
```

### JavaScript Detection (Client-side, runs before Prebid)

```javascript
// adgent-floors.js (minified target: <3KB)
(function(window, document) {
  'use strict';
  
  const AI_ENGINES = new Set([
    'chat.openai.com', 'chatgpt.com', 'gemini.google.com',
    'claude.ai', 'perplexity.ai', 'copilot.microsoft.com',
    'you.com', 'phind.com', 'bard.google.com'
  ]);
  
  function getAdgentSignal(callback) {
    const referrer = document.referrer || '';
    const url = window.location.href;
    const params = new URLSearchParams(window.location.search);
    const utmSource = params.get('utm_source') || '';
    
    let referrerDomain = '';
    try {
      referrerDomain = new URL(referrer).hostname.replace('www.', '');
    } catch(e) {}
    
    const isAI = AI_ENGINES.has(referrerDomain) || 
                 AI_ENGINES.has(utmSource.toLowerCase());
    
    if (!isAI) {
      // Non-AI traffic: return baseline multiplier immediately (no API call needed)
      callback({ floor_multiplier: 1.0, intent_tier: null, is_ai: false });
      return;
    }
    
    // AI traffic detected: call API for intent-based multiplier
    const payload = {
      referrer: referrer,
      url: url,
      utm_source: utmSource,
      pid: window.ADGENT_PUBLISHER_ID || ''
    };
    
    // Use fetch with a 40ms timeout (leave 10ms margin before Prebid auction)
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 40);
    
    fetch('https://floors.adgent.ai/v1/floor-signal', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      signal: controller.signal
    })
    .then(r => r.json())
    .then(data => {
      clearTimeout(timeout);
      callback(data);
    })
    .catch(() => {
      // On timeout or error: safe fallback (1.5x for any AI traffic, no intent)
      callback({ floor_multiplier: 1.5, intent_tier: 'unknown', is_ai: true });
    });
  }
  
  // Expose globally for Prebid integration
  window.adgentGetFloorSignal = getAdgentSignal;
  
})(window, document);
```

---

## Step 2: URL → Intent Tier Lookup (Redis)

### Redis Schema

```
Key:   "floor:url:{normalised_url_hash}"
Value: JSON string
TTL:   86400 seconds (24 hours)

Example value:
{
  "intent_tier": "commercial",
  "intent_confidence": 0.84,
  "category": "automotive",
  "last_cited": "2026-04-15T14:23:00Z",
  "citation_count_30d": 47,
  "ai_engines": ["chatgpt", "gemini"]
}
```

### URL Normalisation

```python
import hashlib
from urllib.parse import urlparse, urlunparse

def normalise_url(url: str) -> str:
    """
    Normalise URL for consistent cache key generation.
    Strips tracking params, normalises path.
    """
    STRIP_PARAMS = {'utm_source', 'utm_medium', 'utm_campaign', 'utm_content',
                    'utm_term', 'gclid', 'fbclid', 'ref', 'source'}
    
    parsed = urlparse(url.lower().strip())
    
    # Strip tracking query params
    from urllib.parse import parse_qs, urlencode
    params = parse_qs(parsed.query)
    clean_params = {k: v for k, v in params.items() if k not in STRIP_PARAMS}
    clean_query = urlencode(clean_params, doseq=True)
    
    clean = urlunparse((
        parsed.scheme,
        parsed.netloc.replace('www.', ''),
        parsed.path.rstrip('/'),
        '',
        clean_query,
        ''  # strip fragment
    ))
    return clean

def url_cache_key(url: str) -> str:
    normalised = normalise_url(url)
    url_hash = hashlib.md5(normalised.encode()).hexdigest()[:16]
    return f"floor:url:{url_hash}"
```

### Redis Population (nightly batch)

```python
# populate_floor_cache.py — runs after ACS batch completes

import redis
import json

r = redis.Redis(host='redis-host', port=6379, decode_responses=True)

def populate_floor_cache():
    """
    Load all citation_events data into Redis for real-time lookup.
    Pre-compute intent tier and multiplier per URL.
    """
    rows = db.query("""
        SELECT 
            url,
            MODE() WITHIN GROUP (ORDER BY intent_tier) AS dominant_intent,
            AVG(intent_confidence) AS avg_confidence,
            category,
            MAX(created_at) AS last_cited,
            COUNT(*) AS citation_count_30d,
            ARRAY_AGG(DISTINCT engine) AS engines
        FROM citation_events
        WHERE created_at > NOW() - INTERVAL '30 days'
        GROUP BY url, category
    """).all()
    
    pipe = r.pipeline(transaction=False)
    
    for row in rows:
        key = url_cache_key(row.url)
        value = json.dumps({
            'intent_tier': row.dominant_intent,
            'intent_confidence': round(row.avg_confidence, 3),
            'category': row.category,
            'last_cited': row.last_cited.isoformat(),
            'citation_count_30d': row.citation_count_30d,
            'ai_engines': row.engines
        })
        pipe.setex(key, 86400, value)
    
    pipe.execute()
    print(f"Loaded {len(rows)} URLs into floor cache")
```

---

## Step 3: Floor Multiplier Calculator

### Intent Tier → Multiplier Table

```python
# multipliers.py

# Base multipliers by intent tier
# Calibrated from initial pilot data; update quarterly based on bid outcome analysis
INTENT_MULTIPLIERS = {
    'transactional':  4.0,   # User is ready to buy/book — highest advertiser value
    'commercial':     2.5,   # User is comparing/researching — strong value
    'informational':  1.3,   # AI-driven but early funnel — modest premium
    'navigational':   1.5,   # Brand-aware, loyalty opportunity
    'unknown':        1.5,   # AI-confirmed but unclassified intent
}

NON_AI_MULTIPLIER = 1.0  # No adjustment for non-AI traffic

# Category-specific overrides (finance is worth more than general)
CATEGORY_ADJUSTMENTS = {
    'finance':     1.2,    # Finance advertiser CPMs are naturally higher
    'automotive':  1.1,
    'travel':      1.0,
    'technology':  1.0,
    'health':      1.15,
}

def calculate_floor_multiplier(
    intent_tier: str,
    intent_confidence: float,
    category: str,
    is_ai: bool
) -> dict:
    """
    Returns floor multiplier and metadata for logging.
    """
    if not is_ai:
        return {
            'floor_multiplier': NON_AI_MULTIPLIER,
            'intent_tier': None,
            'reasoning': 'non_ai_traffic'
        }
    
    base = INTENT_MULTIPLIERS.get(intent_tier, 1.5)
    
    # Scale down by confidence (low confidence → drift toward 1.0)
    # confidence=1.0 → full multiplier; confidence=0.5 → 50% of extra lift
    extra_lift = base - 1.0
    confidence_scaled = 1.0 + (extra_lift * intent_confidence)
    
    # Apply category adjustment
    cat_adj = CATEGORY_ADJUSTMENTS.get(category, 1.0)
    final_multiplier = round(confidence_scaled * cat_adj, 2)
    
    # Cap at 5.0x to avoid fill rate collapse
    final_multiplier = min(final_multiplier, 5.0)
    
    return {
        'floor_multiplier': final_multiplier,
        'intent_tier': intent_tier,
        'intent_confidence': intent_confidence,
        'category': category,
        'reasoning': f'{intent_tier}_{category}_confidence_{intent_confidence:.2f}'
    }
```

---

## Step 4: Main API Handler

```python
# api/floor_signal.py (FastAPI, deployed on Cloud Run / Fly.io)

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import redis, json, asyncio, logging

app = FastAPI()
r = redis.asyncio.Redis(host='redis-host', decode_responses=True)

@app.post("/v1/floor-signal")
async def floor_signal(request: Request):
    try:
        body = await request.json()
        referrer = body.get('referrer', '')
        url = body.get('url', '')
        utm_source = body.get('utm_source', '')
        publisher_id = body.get('pid', '')
        
        # Step 1: AI referrer detection
        ai_info = detect_ai_referrer(referrer, utm_source)
        
        if not ai_info['is_ai']:
            return JSONResponse({
                'floor_multiplier': 1.0,
                'intent_tier': None,
                'is_ai': False,
                'engine': None
            })
        
        # Step 2: URL lookup in Redis
        cache_key = url_cache_key(url)
        cached = await r.get(cache_key)
        
        if cached:
            url_data = json.loads(cached)
        else:
            # URL not in citation graph — use AI-only multiplier without intent
            url_data = {
                'intent_tier': 'unknown',
                'intent_confidence': 0.5,
                'category': 'general'
            }
        
        # Step 3: Calculate multiplier
        result = calculate_floor_multiplier(
            intent_tier=url_data['intent_tier'],
            intent_confidence=url_data.get('intent_confidence', 0.5),
            category=url_data.get('category', 'general'),
            is_ai=True
        )
        
        result['is_ai'] = True
        result['engine'] = ai_info['engine']
        
        # Step 4: Log async (fire-and-forget — NOT in critical path)
        asyncio.create_task(log_floor_event(publisher_id, url, ai_info, result))
        
        return JSONResponse(result)
    
    except Exception as e:
        logging.error(f"Floor API error: {e}")
        # Safe fallback — always return a valid response
        return JSONResponse({'floor_multiplier': 1.5, 'is_ai': True, 'intent_tier': 'unknown'})


async def log_floor_event(publisher_id, url, ai_info, result):
    """Async logging — runs after response is sent."""
    try:
        await db.execute("""
            INSERT INTO floor_events 
            (publisher_id, url, engine, floor_multiplier, intent_tier, intent_confidence, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, NOW())
        """, publisher_id, url, ai_info.get('engine'), 
             result['floor_multiplier'], result['intent_tier'],
             result.get('intent_confidence'))
    except Exception as e:
        logging.warning(f"Floor event log failed: {e}")
```

---

## Prebid.js Integration

```javascript
// prebid-integration.js
// Publisher adds this AFTER adgent-floors.js and BEFORE pbjs.requestBids()

var adUnits = [...]; // publisher's existing ad units

// Wrap pbjs.requestBids to inject dynamic floors
var originalRequestBids = pbjs.requestBids.bind(pbjs);

pbjs.requestBids = function(bidConfig) {
  window.adgentGetFloorSignal(function(signal) {
    if (signal.floor_multiplier > 1.0) {
      // Apply multiplier to all floor prices
      pbjs.setConfig({
        floors: {
          enforcement: {
            floorDeals: true,
            bidAdjustment: true,
          },
          data: {
            floorProvider: 'adgent',
            currency: 'USD',
            modelVersion: 'intent-v1',
            schema: {
              fields: ['mediaType', 'size']
            },
            values: buildFloorValues(signal.floor_multiplier)
          }
        }
      });
      
      // Also pass as custom targeting for GAM (in case publisher uses GAM directly)
      pbjs.setTargetingForAdUnits(['adgent_intent=' + (signal.intent_tier || 'unknown')]);
    }
    
    // Proceed with original requestBids
    originalRequestBids(bidConfig);
  });
};

function buildFloorValues(multiplier) {
  var BASE_FLOORS = {
    'banner|300x250': 1.50,
    'banner|728x90': 1.20,
    'banner|320x50': 0.80,
    'video|640x480': 5.00,
    'native|1x1': 1.00,
  };
  
  var floors = {};
  Object.keys(BASE_FLOORS).forEach(function(key) {
    floors[key] = parseFloat((BASE_FLOORS[key] * multiplier).toFixed(2));
  });
  return floors;
}
```

---

## Google Ad Manager (GAM) Key-Value Integration

For publishers not on Prebid, pass intent signal as a custom key-value in the GPT ad request:

```javascript
// gam-integration.js
window.adgentGetFloorSignal(function(signal) {
  if (googletag && googletag.pubads) {
    googletag.pubads().setTargeting('adgent_intent', signal.intent_tier || 'none');
    googletag.pubads().setTargeting('adgent_is_ai', signal.is_ai ? '1' : '0');
    googletag.pubads().setTargeting('adgent_multiplier', String(signal.floor_multiplier));
  }
});
// In GAM: create line items with CPM floors keyed on adgent_intent
// e.g., adgent_intent = "transactional" → floor $6.00
// e.g., adgent_intent = "commercial"    → floor $3.75
```

---

## Infrastructure

| Component | Technology | Notes |
|-----------|-----------|-------|
| API server | Go (preferred) or FastAPI | Go gives better p99 latency; FastAPI fine for MVP |
| Cache | Redis 7.x | URL→intent lookups; <1ms reads |
| CDN / Edge | Cloudflare Workers | Run detection logic at edge for <10ms globally |
| Database | PostgreSQL | floor_events logging |
| Monitoring | Datadog or Grafana Cloud | Latency histogram, cache hit rate, multiplier distribution |

---

## Performance Requirements & SLAs

| Metric | Target | Failure mode |
|--------|--------|-------------|
| API p50 latency | < 10ms | — |
| API p99 latency | < 50ms | Client timeout → fallback to 1.5x |
| Cache hit rate | > 95% | On miss: return unknown intent multiplier |
| Availability | 99.9% uptime | Fallback in JS: always returns a value, never blocks auction |
| Throughput | 50K req/sec per instance | Horizontal auto-scale |

**Critical:** The JS client has a 40ms timeout. If the API does not respond in 40ms, the client returns a safe default (1.5x). The auction never waits for us.

---

## A/B Testing Framework

To prove revenue lift to publishers, implement A/B at the session level:

```python
# ab_test.py

import hashlib

def get_ab_group(session_id: str, publisher_id: str) -> str:
    """
    Deterministic A/B split based on session_id.
    50% control (floor_multiplier = 1.0 for all), 50% treatment (intent floors).
    """
    combined = f"{session_id}:{publisher_id}:floor_ab_v1"
    hash_val = int(hashlib.md5(combined.encode()).hexdigest()[:8], 16)
    return 'treatment' if hash_val % 2 == 0 else 'control'
```

A/B reporting query:
```sql
SELECT 
    ab_group,
    COUNT(*) AS sessions,
    AVG(floor_multiplier) AS avg_multiplier,
    SUM(bid_revenue) AS total_revenue,
    AVG(bid_revenue / sessions) AS revenue_per_session,
    (SUM(CASE WHEN bid_won THEN 1 END)::float / COUNT(*)) AS fill_rate
FROM floor_events f
JOIN ad_auction_outcomes a ON f.session_id = a.session_id
WHERE f.is_ai = true
  AND f.publisher_id = $1
  AND f.created_at > NOW() - INTERVAL '14 days'
GROUP BY ab_group;
```

---

## Implementation Phases

### Phase 1 — Core API (Weeks 1–2)
- [ ] AI referrer detection module (Python + JS)
- [ ] Redis cache population from citation_events
- [ ] Floor multiplier calculator
- [ ] FastAPI endpoint (non-production, localhost)
- [ ] Unit tests for all detection cases

### Phase 2 — Integration (Weeks 3–4)
- [ ] Prebid.js adapter (JavaScript)
- [ ] GAM key-value integration (JavaScript)
- [ ] Publisher integration guide (docs)
- [ ] Deploy API to staging (Cloud Run)

### Phase 3 — Pilot (Weeks 5–8)
- [ ] Onboard first pilot publisher
- [ ] Implement A/B test split
- [ ] Build publisher revenue dashboard (floor events, CPM lift, fill rate)
- [ ] Monitor and tune multipliers based on fill rate feedback

### Phase 4 — Scale (Weeks 9–12)
- [ ] Migrate API to Go for better latency at scale
- [ ] Cloudflare Workers edge deployment
- [ ] Open-source Prebid adapter contribution
- [ ] PubMatic SSP integration discussion

---

## DSP Bid Factor Connector (Marketer-Side Extension)

The Floor Price API is publisher-facing by design — it raises supply-side floors. This section documents the **demand-side extension**: surfacing the same `intent_tier` signal to DSP buyers so they can apply bid multipliers on the buy side, independently of publisher floor adjustments.

### Architecture: Signal Flow to DSP

```
ADGENT FLOOR API
(publisher-side, real-time)
        │
        │  ext.adgent.intent_tier published in OpenRTB bid request
        │  via Prebid → SSP → DSP bid stream
        ▼
┌─────────────────────────────────────────────────────────┐
│  DSP BID FACTOR CONNECTOR                               │
│                                                         │
│  Reads: ext.adgent.intent_tier from incoming bid req   │
│  Applies: per-intent bid multiplier                     │
│  Outputs: adjusted bid CPM to DSP auction engine        │
└─────────────────────────────────────────────────────────┘
        │
        ├── The Trade Desk: Custom Bidding Factor API
        ├── DV360: Custom Signals (Bid Strategies)
        └── PubMatic DSP: Deal-level signal targeting
```

### The Trade Desk: Custom Bidding Factor Integration

TTD exposes a Custom Bidding Factor API that allows data providers to register a signal and return a multiplier for any given impression at bid time.

**Registration (one-time):**
```python
# ttd_connector.py

TTD_CUSTOM_SIGNAL_CONFIG = {
    "signal_name": "adgent_intent_tier",
    "signal_version": "1.0",
    "description": "AI session intent tier (transactional/commercial/informational)",
    "bid_factor_endpoint": "https://api.adgent.ai/v1/ttd/bid-factor",
    "timeout_ms": 40,
    "fallback_factor": 1.0
}

# TTD calls our endpoint for each impression before bidding
# We return a bid factor (multiplier) within 40ms
```

**Bid factor endpoint:**
```python
# api/ttd_bid_factor.py

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()

TTD_BID_FACTORS = {
    'transactional': 3.5,
    'commercial':    2.0,
    'informational': 1.0,
    None:            0.8,   # unclassified — slight discount
}

@app.post("/v1/ttd/bid-factor")
async def ttd_bid_factor(request: Request):
    """
    TTD calls this endpoint for each eligible impression.
    Returns a bid factor (multiplier) for the DSP to apply.

    TTD bid request includes: site URL, impression ID, custom signal value.
    We read ext.adgent.intent_tier from the bid request extension.
    """
    body = await request.json()

    # TTD passes the custom signal value it received from the publisher's bid request
    intent_tier = body.get("custom_signals", {}).get("adgent_intent_tier")

    factor = TTD_BID_FACTORS.get(intent_tier, 1.0)

    return JSONResponse({
        "bid_factor": factor,
        "signal_used": intent_tier or "none",
        "version": "1.0"
    })
```

**How TTD applies it:**
```
Advertiser base bid:    £2.50 CPM
adgent_intent_tier:     "transactional"
Bid factor returned:    3.5
Final TTD bid:          £2.50 × 3.5 = £8.75 CPM

This bid competes in the publisher's auction — where the floor
has also been raised by the publisher-side Floor API to £6.00.
Both sides are optimising simultaneously.
```

---

### DV360: Custom Signals Integration

DV360 supports custom signals via its **Custom Bidding** feature. Advertisers can reference custom signal values in their bid strategies using DV360's scripting interface.

**Signal injection (via Adgent tag → DV360 floodlight):**
```javascript
// dv360-signal-bridge.js
// Runs after adgent-floors.js sets window.adgentIntentSignal

window.adgentGetFloorSignal(function(signal) {
  if (signal.intent_tier && window.gtag) {
    // Push intent signal to Google Tag Manager dataLayer
    // DV360 Custom Bidding reads this via floodlight custom variables
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({
      event: 'adgent_intent_signal',
      adgent_intent_tier: signal.intent_tier,
      adgent_is_ai: signal.is_ai,
      adgent_confidence: signal.intent_confidence
    });
  }
});
```

**DV360 Custom Bidding script (advertiser-side, provided as template):**
```javascript
// DV360 Custom Bidding Algorithm script
// Advertiser pastes this into their DV360 Custom Bidding configuration

function getBidMultiplier(signals) {
  var intentTier = signals.customVariable1; // mapped to adgent_intent_tier
  var multipliers = {
    'transactional': 3.5,
    'commercial':    2.0,
    'informational': 1.0
  };
  return multipliers[intentTier] || 1.0;
}

// Apply to base CPM
var baseCpm = bidRequest.baseCpm;
var multiplier = getBidMultiplier(bidRequest.signals);
return baseCpm * multiplier;
```

---

### PubMatic DSP: Deal-Level Signal Targeting

For buyers using PubMatic's demand-side platform, the intent signal is available as a deal parameter rather than a real-time bid factor. Adgent pre-configures deal IDs per intent tier; buyers select the deal ID matching their target intent.

**Deal-to-intent mapping:**
```python
PUBMATIC_DEAL_INTENT_MAP = {
    'ADGENT-AUTO-UK-TRANS-001':  'transactional',
    'ADGENT-AUTO-UK-COMM-001':   'commercial',
    'ADGENT-FIN-UK-TRANS-001':   'transactional',
    'ADGENT-FIN-UK-COMM-001':    'commercial',
    'ADGENT-TRAVEL-UK-TRANS-001':'transactional',
    'ADGENT-TRAVEL-UK-COMM-001': 'commercial',
}
# Buyers who activate a TRANS deal ID get only transactional-intent impressions
# Floor price enforced at deal level (not bid factor — no separate multiplier needed)
```

**Bid request extension (what PubMatic DSP buyers see):**
```json
{
  "id": "abc123-impression-id",
  "imp": [{
    "pmp": {
      "deals": [{
        "id": "ADGENT-AUTO-UK-TRANS-001",
        "bidfloor": 6.00,
        "bidfloorcur": "GBP"
      }]
    },
    "ext": {
      "adgent": {
        "intent_tier": "transactional",
        "intent_confidence": 0.91,
        "ai_traffic_pct": 0.34,
        "acs": 82
      }
    }
  }]
}
```

---

### Signal Coverage: Which Publishers Propagate the Signal

The DSP bid factor only works on impressions from publishers who have installed the Adgent Floor Price API tag. Coverage grows as publisher installs grow.

```python
# coverage_report.py — weekly diagnostic

def get_signal_coverage_by_vertical():
    """
    Report: what % of impressions in each vertical carry the adgent intent signal.
    Used to track signal propagation as publisher network grows.
    """
    return db.query("""
        SELECT
            vertical,
            COUNT(*) AS total_impressions_sampled,
            COUNTIF(ext_adgent_intent_tier IS NOT NULL) AS impressions_with_signal,
            ROUND(100.0 * COUNTIF(ext_adgent_intent_tier IS NOT NULL) / COUNT(*), 1)
                AS signal_coverage_pct,
            AVG(CASE WHEN ext_adgent_intent_tier = 'transactional' THEN 1 ELSE 0 END)
                AS pct_transactional
        FROM bid_stream_sample
        WHERE date >= CURRENT_DATE - 7
        GROUP BY vertical
        ORDER BY signal_coverage_pct DESC
    """)
```

**Target coverage milestones:**
- Month 3: 15% of UK Automotive impressions carry signal (3 publishers)
- Month 6: 35% of UK Automotive, 20% of Finance
- Month 12: 60%+ of top-3 verticals (signal becomes reliable for all TTD/DV360 buyers)
