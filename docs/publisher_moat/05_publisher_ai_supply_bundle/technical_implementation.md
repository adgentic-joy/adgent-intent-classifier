# Publisher AI Supply Bundle — Technical Implementation

> **For:** Data Scientist / AI Engineer
> **Goal:** Build the technical layer for the Adgent AI Intent Supply Network — publisher verification scoring, OpenRTB bid signal injection, PubMatic Deal ID creation, and the reporting pipeline for post-campaign attribution.
> **Note:** This product depends on Idea 2 (Floor Price API) and Idea 3 (Attribution Dashboard) being operational first. Build those first. This is the layer on top.

---

## System Overview

```
PREREQUISITES:
  - Attribution Dashboard (tag installed on publisher sites, ClickHouse data flowing)
  - ACS scoring pipeline (url_scores + domain_scores tables populated)
  - Floor Price API (AI referrer detection + intent tier Redis cache)

┌─────────────────────────────────────────────────────────────────┐
│  PUBLISHER VERIFICATION LAYER                                   │
│                                                                 │
│  publisher_qualification_scorer → qualification_status          │
│  deal_id_generator → PubMatic API deal creation                 │
│  publisher_registry → verified_publishers table                 │
└──────────────────────┬──────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│  SIGNAL INJECTION (per ad request, in real-time)                │
│                                                                 │
│  Floor Price API response → enriched with bundle metadata       │
│  Publisher Prebid adapter → injects Adgent Deal targeting       │
│  OpenRTB extension → ai_intent custom object in bid request     │
└──────────────────────┬──────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│  PUBMATIC DEAL ID MANAGEMENT                                    │
│                                                                 │
│  Deal taxonomy: vertical × intent tier                          │
│  PubMatic API: create/update deals, manage floors, set targeting│
│  Deal ID routing: Prebid passes deal_id to PubMatic SSP         │
└──────────────────────┬──────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│  REPORTING PIPELINE                                             │
│                                                                 │
│  PubMatic deal win/loss data → PostgreSQL                       │
│  Publisher revenue reports: deal vs open market comparison      │
│  Advertiser post-campaign: AI intent attribution, ROAS          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Publisher Qualification Scoring

```python
# supply_bundle/qualification.py

QUALIFICATION_THRESHOLDS = {
    'min_monthly_ai_sessions': 100_000,    # minimum AI-driven sessions per month
    'min_ai_traffic_pct': 0.15,            # 15%+ of traffic must be AI-driven
    'min_domain_acs': 40.0,                # ACS of at least 40/100
    'min_commercial_or_trans_pct': 0.45,   # 45%+ of AI sessions must be commercial/trans intent
    'min_monthly_total_sessions': 500_000, # minimum total publisher scale
}

def compute_publisher_qualification_score(publisher_id: str) -> dict:
    """
    Compute a qualification score (0–100) for a publisher.
    Returns score + pass/fail + breakdown.
    """
    # Fetch 30-day session stats from ClickHouse
    stats = clickhouse.query("""
        SELECT
            countIf(is_ai = 1) AS ai_sessions,
            count() AS total_sessions,
            round(100.0 * countIf(is_ai = 1) / count(), 1) AS ai_traffic_pct,
            round(100.0 * countIf(is_ai = 1 AND intent_tier IN ('commercial', 'transactional')) 
                  / NULLIF(countIf(is_ai = 1), 0), 1) AS commercial_trans_pct
        FROM sessions_enriched
        WHERE publisher_id = %(pid)s
          AND date >= today() - 30
    """, pid=publisher_id).one()
    
    # Fetch domain ACS from scoring pipeline
    domain_acs = db.query(
        "SELECT acs_total FROM domain_scores WHERE publisher_id = %s",
        publisher_id
    ).scalar() or 0
    
    # Compute individual criterion scores
    criteria = {
        'ai_sessions': {
            'value': stats.ai_sessions,
            'threshold': QUALIFICATION_THRESHOLDS['min_monthly_ai_sessions'],
            'passes': stats.ai_sessions >= QUALIFICATION_THRESHOLDS['min_monthly_ai_sessions'],
            'score': min(stats.ai_sessions / QUALIFICATION_THRESHOLDS['min_monthly_ai_sessions'], 2.0) * 25,
        },
        'ai_traffic_pct': {
            'value': stats.ai_traffic_pct,
            'threshold': QUALIFICATION_THRESHOLDS['min_ai_traffic_pct'] * 100,
            'passes': stats.ai_traffic_pct >= QUALIFICATION_THRESHOLDS['min_ai_traffic_pct'] * 100,
            'score': min(stats.ai_traffic_pct / 30, 1.0) * 25,  # 30% = 100 score
        },
        'domain_acs': {
            'value': domain_acs,
            'threshold': QUALIFICATION_THRESHOLDS['min_domain_acs'],
            'passes': domain_acs >= QUALIFICATION_THRESHOLDS['min_domain_acs'],
            'score': min(domain_acs / 100, 1.0) * 25,
        },
        'intent_quality': {
            'value': stats.commercial_trans_pct,
            'threshold': QUALIFICATION_THRESHOLDS['min_commercial_or_trans_pct'] * 100,
            'passes': stats.commercial_trans_pct >= QUALIFICATION_THRESHOLDS['min_commercial_or_trans_pct'] * 100,
            'score': min(stats.commercial_trans_pct / 70, 1.0) * 25,  # 70% = 100 score
        },
    }
    
    all_pass = all(c['passes'] for c in criteria.values())
    total_score = sum(c['score'] for c in criteria.values())
    
    return {
        'publisher_id': publisher_id,
        'qualification_score': round(total_score, 1),
        'qualifies': all_pass,
        'criteria': criteria,
        'recommended_tiers': determine_deal_tiers(stats, domain_acs),
    }


def determine_deal_tiers(stats, domain_acs: float) -> list[str]:
    """
    Given publisher stats, determine which deal ID tiers they qualify for.
    """
    tiers = []
    
    if stats.ai_sessions >= 100_000:
        if stats.commercial_trans_pct >= 30:
            tiers.append('commercial')
        if stats.commercial_trans_pct >= 50:  # Strong transactional signal needed
            # Check if transactional intent is specifically high
            tiers.append('transactional')
    
    if not tiers:
        tiers = ['informational']  # Minimum tier for any qualified publisher
    
    return tiers
```

---

## Deal ID Taxonomy & PubMatic API

```python
# supply_bundle/deal_manager.py

DEAL_TAXONOMY = {
    # (vertical, intent_tier): deal_id_suffix
    ('automotive', 'commercial'):    'AUTO-UK-COMM',
    ('automotive', 'transactional'): 'AUTO-UK-TRANS',
    ('automotive', 'informational'): 'AUTO-UK-INFO',
    ('finance', 'commercial'):       'FIN-UK-COMM',
    ('finance', 'transactional'):    'FIN-UK-TRANS',
    ('travel', 'commercial'):        'TRAVEL-UK-COMM',
    ('travel', 'transactional'):     'TRAVEL-UK-TRANS',
    ('technology', 'commercial'):    'TECH-UK-COMM',
    ('health', 'commercial'):        'HEALTH-UK-COMM',
}

# CPM floors by deal type (£ GBP)
DEAL_FLOORS = {
    'transactional': 6.00,   # Premium floor for buy-ready audiences
    'commercial':    4.00,   # Strong research-stage intent
    'informational': 2.50,   # Base premium over open market
}

def generate_deal_id(vertical: str, intent_tier: str) -> str:
    suffix = DEAL_TAXONOMY.get((vertical, intent_tier))
    if not suffix:
        raise ValueError(f"No deal taxonomy for {vertical}/{intent_tier}")
    return f"ADGENT-{suffix}-001"


class PubMaticDealManager:
    """
    Interface to PubMatic Partner API for deal management.
    Docs: https://developer.pubmatic.com/documentation/deals
    """
    
    def __init__(self, api_key: str, publisher_id: str):
        self.api_key = api_key
        self.publisher_id = publisher_id
        self.base_url = 'https://api.pubmatic.com/v2'
    
    def create_deal(
        self,
        deal_id: str,
        vertical: str,
        intent_tier: str,
        floor_price: float,
        advertiser_ids: list[int] = None
    ) -> dict:
        """
        Create a Private Marketplace deal in PubMatic.
        """
        payload = {
            'dealType': 'PREFERRED',         # or 'PRIVATE_AUCTION'
            'dealId': deal_id,
            'dealName': f'Adgent AI Intent: {vertical.title()} {intent_tier.title()} (UK)',
            'cpm': floor_price,
            'currency': 'GBP',
            'publisherId': self.publisher_id,
            'startDate': datetime.utcnow().strftime('%Y-%m-%d'),
            'customTargeting': {
                'adgent_intent': intent_tier,
                'adgent_vertical': vertical,
                'adgent_verified': '1',
            },
        }
        
        if advertiser_ids:
            payload['buyerIds'] = advertiser_ids  # Restrict to specific DSP buyers
        
        response = requests.post(
            f'{self.base_url}/deals',
            json=payload,
            headers={
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
        )
        response.raise_for_status()
        return response.json()
    
    def update_deal_floor(self, deal_id: str, new_floor: float) -> dict:
        """Update floor price for an existing deal (e.g., based on performance data)."""
        response = requests.patch(
            f'{self.base_url}/deals/{deal_id}',
            json={'cpm': new_floor},
            headers={'Authorization': f'Bearer {self.api_key}'}
        )
        response.raise_for_status()
        return response.json()
```

---

## OpenRTB Signal Injection

Inject Adgent intent metadata into the OpenRTB bid request using the `ext` field (OpenRTB 2.6 custom extension):

```python
# supply_bundle/openrtb_extension.py

def build_adgent_ext(
    floor_signal: dict,
    publisher_data: dict,
    page_acs: float = None
) -> dict:
    """
    Build the Adgent custom extension for the OpenRTB bid request.
    This is injected into impression.ext or site.ext.
    """
    return {
        'adgent': {
            'version': '1.0',
            
            # AI traffic signal
            'is_ai_session': floor_signal.get('is_ai', False),
            'ai_engine': floor_signal.get('engine'),          # chatgpt/gemini/claude/etc
            
            # Intent classification
            'intent_tier': floor_signal.get('intent_tier'),   # transactional/commercial/info
            'intent_confidence': floor_signal.get('intent_confidence', 0.0),
            
            # Publisher verification
            'publisher_verified': publisher_data.get('verified', False),
            'vertical': publisher_data.get('category'),        # automotive/finance/etc
            
            # Page quality
            'page_acs': page_acs,                             # 0–100 ACS score for this page
            
            # Deal routing
            'deal_id': floor_signal.get('applicable_deal_id'), # which Deal ID applies
            
            # Timestamp
            'signal_ts': int(time.time()),
        }
    }
```

### Prebid.js Bundle Adapter

```javascript
// adgent-bundle-adapter.js (extends adgent-floors.js)

pbjs.registerBidAdapter({
  code: 'adgent_bundle',
  
  buildRequests: function(bidRequests, bidderRequest) {
    var signal = window._adgentFloorSignal;  // already fetched by adgent-floors.js
    
    if (!signal || !signal.is_ai) {
      return [];  // Non-AI traffic: don't enter Adgent bundle deal
    }
    
    // Find applicable deal ID based on intent tier
    var dealId = getDealId(
      signal.intent_tier,
      window.ADGENT_PUBLISHER_VERTICAL
    );
    
    if (!dealId) return [];
    
    return bidRequests.map(function(bidRequest) {
      return {
        method: 'POST',
        url: 'https://bid.pubmatic.com/OpenRTBServer/pubmatic',  // PubMatic endpoint
        data: {
          // Standard OpenRTB fields
          id: bidRequest.bidId,
          imp: [{
            id: bidRequest.adUnitCode,
            banner: {
              format: bidRequest.sizes.map(s => ({w: s[0], h: s[1]}))
            },
            bidfloor: signal.floor_multiplier * window.ADGENT_BASE_FLOOR,
            bidfloorcur: 'GBP',
            // PubMatic deal extension
            pmp: {
              private_auction: 1,
              deals: [{
                id: dealId,
                bidfloor: signal.floor_multiplier * window.ADGENT_BASE_FLOOR,
                at: 1  // first price
              }]
            },
            // Adgent custom extension
            ext: {
              adgent: {
                is_ai_session: true,
                ai_engine: signal.engine,
                intent_tier: signal.intent_tier,
                intent_confidence: signal.intent_confidence,
                publisher_verified: true,
              }
            }
          }]
        }
      };
    });
  },
  
  interpretResponse: function(serverResponse) {
    // Standard PubMatic bid response parsing
    return serverResponse.body.seatbid?.[0]?.bid?.map(bid => ({
      requestId: bid.impid,
      cpm: bid.price,
      currency: 'GBP',
      width: bid.w,
      height: bid.h,
      ad: bid.adm,
      dealId: bid.dealid,
      meta: { advertiserDomains: bid.adomain || [] }
    })) || [];
  }
});

function getDealId(intentTier, vertical) {
  var DEALS = {
    'automotive:transactional': 'ADGENT-AUTO-UK-TRANS-001',
    'automotive:commercial':    'ADGENT-AUTO-UK-COMM-001',
    'finance:transactional':    'ADGENT-FIN-UK-TRANS-001',
    'finance:commercial':       'ADGENT-FIN-UK-COMM-001',
    'travel:transactional':     'ADGENT-TRAVEL-UK-TRANS-001',
    'travel:commercial':        'ADGENT-TRAVEL-UK-COMM-001',
  };
  var key = (vertical || 'unknown') + ':' + (intentTier || 'unknown');
  return DEALS[key] || null;
}
```

---

## Reporting Pipeline

### Publisher Revenue Report (vs Open Market)

```sql
-- Compare deal CPM vs open market CPM for same publisher, same pages
-- Uses PubMatic deal win data (import via PubMatic Reporting API)

SELECT
    p.publisher_id,
    p.publisher_name,
    
    -- Deal inventory
    COUNT(CASE WHEN d.deal_id IS NOT NULL THEN 1 END) AS deal_impressions,
    AVG(CASE WHEN d.deal_id IS NOT NULL THEN d.clearing_price END) AS deal_avg_cpm,
    SUM(CASE WHEN d.deal_id IS NOT NULL THEN d.clearing_price END) / 1000 AS deal_revenue_gbp,
    
    -- Open market inventory (same publisher, same pages, no deal)
    COUNT(CASE WHEN d.deal_id IS NULL THEN 1 END) AS open_impressions,
    AVG(CASE WHEN d.deal_id IS NULL THEN d.clearing_price END) AS open_avg_cpm,
    
    -- Lift
    round(
        (AVG(CASE WHEN d.deal_id IS NOT NULL THEN d.clearing_price END) -
         AVG(CASE WHEN d.deal_id IS NULL THEN d.clearing_price END)) /
        NULLIF(AVG(CASE WHEN d.deal_id IS NULL THEN d.clearing_price END), 0) * 100,
    1) AS cpm_lift_pct

FROM pubmatic_impressions d
JOIN publishers p USING (publisher_id)
WHERE d.date >= current_date - 30
  AND d.publisher_id IN (SELECT publisher_id FROM verified_publishers)
GROUP BY p.publisher_id, p.publisher_name
ORDER BY deal_revenue_gbp DESC;
```

### Advertiser AI Intent Attribution Report

```python
# reporting/advertiser_report.py

def generate_advertiser_attribution_report(
    advertiser_id: str,
    deal_ids: list[str],
    start_date: str,
    end_date: str
) -> dict:
    """
    Post-campaign report showing AI intent contribution to conversions.
    Requires advertiser to pass conversion pixel events.
    """
    
    # Impression data from PubMatic
    impressions = fetch_pubmatic_deal_data(deal_ids, start_date, end_date)
    
    # Conversion data (if advertiser has conversion pixel installed)
    conversions = fetch_conversion_events(advertiser_id, start_date, end_date)
    
    # Attribution: last-touch within 7 days
    attributed = attribute_conversions_to_impressions(impressions, conversions, window_days=7)
    
    return {
        'advertiser_id': advertiser_id,
        'period': f"{start_date} to {end_date}",
        'total_impressions': len(impressions),
        'by_intent_tier': {
            'transactional': {
                'impressions': sum(1 for i in impressions if i.intent_tier == 'transactional'),
                'conversions': sum(1 for c in attributed if c.intent_tier == 'transactional'),
                'cvr': compute_cvr(attributed, 'transactional'),
                'avg_cpm': compute_avg_cpm(impressions, 'transactional'),
            },
            'commercial': {
                'impressions': sum(1 for i in impressions if i.intent_tier == 'commercial'),
                'conversions': sum(1 for c in attributed if c.intent_tier == 'commercial'),
                'cvr': compute_cvr(attributed, 'commercial'),
                'avg_cpm': compute_avg_cpm(impressions, 'commercial'),
            },
        },
        'ai_engine_breakdown': compute_engine_breakdown(impressions),
        'roas_estimate': estimate_roas(attributed, advertiser_id),
    }
```

---

## Database Schema

```sql
-- Verified publisher registry
CREATE TABLE verified_publishers (
    publisher_id     VARCHAR(64) PRIMARY KEY,
    publisher_name   TEXT,
    domain           TEXT,
    category         TEXT,   -- automotive, finance, etc.
    qualification_score FLOAT,
    verified_at      TIMESTAMP,
    deal_tiers       TEXT[],  -- ['commercial', 'transactional']
    pubmatic_id      VARCHAR(64),  -- PubMatic publisher ID
    status           TEXT    -- 'active', 'suspended', 'pending'
);

-- Active deal IDs
CREATE TABLE active_deals (
    deal_id          VARCHAR(64) PRIMARY KEY,
    vertical         TEXT,
    intent_tier      TEXT,
    floor_price_gbp  FLOAT,
    publisher_ids    TEXT[],  -- publishers included in this deal
    advertiser_ids   TEXT[],  -- optional: restrict to specific buyers
    created_at       TIMESTAMP,
    status           TEXT,
    pubmatic_deal_id TEXT    -- PubMatic's internal deal ID
);

-- PubMatic impression data (imported nightly via Reporting API)
CREATE TABLE pubmatic_impressions (
    impression_id    VARCHAR(128) PRIMARY KEY,
    publisher_id     VARCHAR(64),
    deal_id          VARCHAR(64),
    intent_tier      TEXT,
    clearing_price   FLOAT,   -- winning CPM
    currency         TEXT DEFAULT 'GBP',
    url_path         TEXT,
    ai_engine        TEXT,
    date             DATE,
    hour             SMALLINT
);
```

---

## Infrastructure

| Component | Technology | Notes |
|-----------|-----------|-------|
| Publisher verification | Python batch job | Runs weekly; queries ClickHouse + PostgreSQL |
| Deal management | PubMatic Partner API | REST calls to create/update deals |
| Signal injection | Extension of Floor Price API | Adds deal_id to existing floor signal response |
| Prebid adapter | JavaScript | Extends existing adgent-floors.js |
| Impression data import | PubMatic Reporting API (nightly) | Imports clearing prices, deal win/loss |
| Reporting | FastAPI + Next.js | Publisher and advertiser dashboards |
| Database | PostgreSQL | Deal registry + reporting |

---

## Implementation Phases

### Phase 1 — Publisher Verification (Weeks 1–4)
*Requires Attribution Dashboard (Idea 3) data in ClickHouse and ACS pipeline (Idea 1) operational*

- [ ] `publisher_qualification_scorer` function
- [ ] `verified_publishers` table
- [ ] Manual verification workflow (no self-serve yet)
- [ ] Test qualification scoring on 3 pilot publishers

### Phase 2 — PubMatic Deal Creation (Weeks 5–8)
- [ ] `PubMaticDealManager` class with deal create/update
- [ ] Create first 2 Deal IDs for UK Automotive
- [ ] `active_deals` table
- [ ] Test deal in PubMatic sandbox environment

### Phase 3 — Signal Injection (Weeks 7–9)
*Requires Floor Price API (Idea 2) operational*

- [ ] Extend Floor Price API response with `applicable_deal_id` field
- [ ] Prebid bundle adapter JavaScript
- [ ] Test with pilot publisher: verify Deal IDs appear in bid requests

### Phase 4 — Pilot Launch (Weeks 10–14)
- [ ] Onboard 3 publisher partners
- [ ] Identify 2 advertiser buyers
- [ ] Go live with UK Automotive deals
- [ ] Import PubMatic reporting data nightly
- [ ] Build publisher revenue comparison report

### Phase 5 — Scale (Months 4–6)
- [ ] Expand to Finance vertical (2 more Deal IDs)
- [ ] Self-serve publisher onboarding portal
- [ ] Advertiser deal activation via PubMatic UI
- [ ] Automated deal floor optimisation (based on fill rate feedback)
