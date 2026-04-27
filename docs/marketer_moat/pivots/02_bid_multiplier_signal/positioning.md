# AI Intent Bid Multiplier Signal — Marketer Positioning

> **For:** Co-founder / Business Strategy
> **Pivot:** The publisher-side Real-Time Intent Floor Price API (which dynamically raises floor prices for AI-intent traffic) reframed as a demand-side bid enhancement signal — telling DSP buyers to bid MORE on impressions that originate from AI-intent sessions, with explicit multipliers per intent tier.

---

## One-Line Pitch

"Stop bidding the same CPM on every impression. Adgent's AI Intent Bid Signal tells your DSP to bid 3–4x more on impressions from active AI researchers — and flat on everyone else."

---

## The Problem

DSPs are flying blind at impression level.

- **Intent quality is invisible inside the bid request.** A user who just finished a ChatGPT session researching "best electric cars to buy in the UK" and a user who stumbled onto the same page from a Facebook scroll look identical to a DSP. Both generate the same impression. Both receive the same bid. One is about to convert. The other is not.
- **Bid strategies are blunt instruments.** Performance advertisers typically operate in one of two modes: bid high across their target category (accepting wasted spend on low-intent impressions) or set hard CPM caps (missing high-intent impressions that deserved a premium). Neither mode captures intent quality at impression level.
- **Contextual and audience signals don't bridge the gap.** IAB contextual categories tell you a page is about cars. First-party audiences tell you a user visited a car brand's site. Neither tells you that this user, right now, is mid-way through an active purchase research session initiated from an AI engine. The intent signal is in the session, not the page.
- **The result is systematic misallocation.** High-intent impressions get generic bids; low-intent impressions get the same bid. Budget concentrates on volume, not quality. ROAS suffers not because targeting is wrong, but because bid weighting treats all impressions as equal.
- **The cost is measurable.** A transactional-intent impression — where the user's AI query was "book Range Rover test drive London" — converts at a rate 3.5x higher than an unclassified impression on the same page. Bidding the same CPM on both is a structural ROAS leak.

---

## Our Solution

Adgent injects the session's intent tier into the OpenRTB bid request as a custom extension field: `ext.adgent.intent_tier`. DSPs that support custom bidding signals — The Trade Desk's custom bidding factors, DV360's custom signals, PubMatic's impression-level signal layer — can read this field and apply a bid multiplier at the individual impression level.

**How it works:**

1. **AI referral detection** — when a session originates from a recognised AI engine (ChatGPT, Gemini, Claude, Perplexity, Copilot), Adgent flags it in real-time
2. **Intent tier lookup** — the landing URL is matched against Adgent's citation graph to retrieve the purchase intent tier the AI was serving when it cited this page
3. **Signal injection** — `ext.adgent.intent_tier` is populated in the OpenRTB bid request before it reaches the DSP
4. **DSP bid multiplier applied** — the DSP's custom bidding logic reads the extension and scales the bid accordingly

**Multiplier table:**

| Intent Tier | Signal | Bid Multiplier | Rationale |
|-------------|--------|---------------|-----------|
| Transactional | "book / buy / get a quote" query | **3.5x** | User is at the bottom of the purchase funnel; proven conversion uplift |
| Commercial | "best / compare / review" query | **2.0x** | Active evaluation; in-market but not yet at purchase moment |
| Informational | "how does / what is" query | **1.0x** | Research stage; no bid uplift, standard market rate |
| No signal / unclassified | Non-AI session | **0.8x** | Bid down on unclassified traffic to concentrate budget on intent-verified impressions |

The marketer gets real-time bid uplift on the highest-converting impressions — without changing their targeting list, creative, campaign structure, or DSP seat. The only thing that changes is the bid weight per impression.

---

## Why This Is Distinct from the Publisher Product

The Real-Time Intent Floor Price API and the AI Intent Bid Multiplier Signal are built on the same underlying data asset — Adgent's real-time intent classification of AI-referral sessions.

The products are mirror images applied to opposite sides of the auction:

| Dimension | Publisher Floor Price API | Marketer Bid Multiplier Signal |
|-----------|--------------------------|-------------------------------|
| Who uses it | Publisher Ad Ops / Yield Manager | Programmatic Trader / In-house Trading Desk |
| What it does | Raises the floor price the publisher will accept | Raises the bid the marketer submits |
| Where it lives | Supply side — Prebid.js / SSP | Demand side — DSP custom bidding logic |
| Integration point | Prebid adapter / GAM key-values | TTD custom bidding API / DV360 custom signals |
| Revenue model | Publisher earns more CPM per AI session | Marketer spends CPM budget more efficiently (higher ROAS) |
| Signal flow | Signal lifts the floor → advertisers pay more | Signal lifts the bid → publisher earns more |
| Buyer relationship | Sold to publisher; publisher benefits | Sold to marketer; marketer benefits |

Same data. Completely different workflow, buyer, integration, and value proposition. The publisher product extracts more revenue from the supply side. The marketer product concentrates budget on the demand side's highest-converting impressions. Both products create demand for the same signal — which means every publisher integration deepens the value of the marketer product, and vice versa.

**This is the flywheel:** publisher installs create signal in the bid stream. Marketers who activate the bid multiplier get the benefit of that signal at impression level. As publisher adoption grows, the signal coverage grows — making the marketer product more valuable without additional data collection effort.

---

## Target Customer

### Primary: Performance Programmatic Trader / In-House Trading Desk
- At an automotive, finance, or travel brand with an in-house biddable media function
- Manages DSP campaigns directly; controls bid strategies and custom signals
- Currently running uniform CPM bidding or broad floor-based strategies
- Evaluated on CPA, ROAS, and conversion volume — not impression volume
- Will trial any signal that demonstrably improves CPA on existing campaigns without requiring new creative or targeting changes

### Secondary: Head of Biddable Media / Performance Marketing Director
- Owns the media efficiency mandate across the brand's digital spend
- Frustrated that CPM-optimised campaigns don't translate to conversion-optimised outcomes
- Will approve a bid signal trial if the activation risk is zero (no campaign structure change) and measurement methodology is clear

### Verticals to prioritise first:
1. **Automotive** — high AI query volume for purchase decisions; transactional intent CPM premium is highest
2. **Personal Finance** — mortgage, insurance, investment queries are high-intent and high-value; conversion economics justify multipliers
3. **Travel** — "book / compare flights / hotels" queries are transactional; AI research sessions have clear purchase moments

---

## Why Now

- **The Trade Desk and DV360 now support impression-level custom bidding signals.** The infrastructure for applying a per-impression multiplier from an external data source exists and is production-ready. This was not possible at scale two years ago.
- **AI referral traffic is material and growing.** Platforms like ChatGPT, Gemini, and Perplexity are now meaningful referral sources for publisher sites in automotive, finance, and travel. The signal pool is large enough to be statistically significant inside a campaign.
- **Cookieless targeting has forced performance teams to rethink bid strategy.** Without third-party cookies, behavioural audience signals are degrading. Session-level intent signals derived from AI referrals are cookieless by construction — they are more valuable now than they were in a cookie-rich environment.
- **Uniform bidding is a known problem with no current solution.** Smart bidding algorithms optimise for outcome probability but are trained on historical conversion data. They cannot respond to a real-time session-level signal that has never existed before. Adgent fills this gap.

---

## Revenue Model

| Model | Price | Best for |
|-------|-------|---------|
| **SaaS per DSP seat** | £499/mo per seat | Trading desks with a stable DSP setup; predictable budgeting |
| **CPM data fee** | £1.50 CPM on transactional-intent impressions only | Performance-focused buyers who want to pay only when the signal fires on high-value impressions |

**Recommended approach:** Lead with the CPM data fee model for new customer acquisition — it aligns cost directly with signal value and eliminates upfront commitment. Convert high-volume buyers to the SaaS seat model once they can forecast impression volumes.

**Unit economics illustration (CPM model):**
- Marketer runs 5M impressions/month; 8% are transactional-intent (AI-driven, high-intent) = 400K impressions
- Data fee: 400K × £1.50 / 1000 = **£600/month per marketer**
- At 100 active marketers: **£60K/month platform revenue**

---

## Competitive Landscape

| Solution | What it does | Why it misses this |
|----------|-------------|-------------------|
| TTD Smart Bidding | Algorithmic bid optimisation from historical conversion data | Backward-looking; cannot respond to real-time AI-session intent signal |
| DV360 Smart Bidding (tCPA/tROAS) | Automated bid for target CPA/ROAS | Optimises on past conversions; no awareness of AI research session context |
| LiveRamp Data Marketplace | Audience data for targeting enrichment | Audience-level segments; not session-level, real-time intent signals |
| Oracle/Salesforce DMP segments | Third-party audience profiles | Cookie-dependent; cohort-level not impression-level; AI intent not included |
| IAS / DoubleVerify contextual | Brand safety and viewability signals | Quality signals, not purchase intent signals; no AI session context |
| Permutive / Audigent | First-party publisher audience data | Publisher-reported; no AI referral origin; not available cross-publisher in real-time |

**No existing DSP signal or data marketplace product knows that this specific impression originated from an AI research session at transactional intent. Adgent is the only source of this signal.**

---

## Moat

1. **Signal is already in the bid stream.** Every publisher that installs Adgent's Floor Price API contributes to signal coverage. Marketers who activate the bid multiplier are consuming signal that was built for publishers — at zero additional collection cost. The moat compounds as publisher adoption grows.
2. **Citation graph as the intent source.** The intent tier attached to each impression is derived from Adgent's citation graph — the record of which URLs AI engines cite for which query types at what intent level. This cannot be replicated without running the same query infrastructure for 12+ months across all major AI engines.
3. **Real-time delivery at bid speed.** The signal must arrive within the OpenRTB bid request window (~100ms). Adgent's edge-cached intent lookup runs at <10ms. Building a competing signal that matches this latency profile requires significant infrastructure investment, not just data acquisition.
4. **Demand-side stickiness once activated.** A trading desk that wires Adgent's custom signal into their TTD bidding logic will leave it running. The integration effort is front-loaded; the ongoing value is passive. Churn risk is very low once the bid multiplier is live in a campaign.
5. **Cookieless signal in a cookieless world.** Adgent's intent classification is derived from AI referral patterns and URL matching — no cookies involved. As cookie-based signals degrade further, this signal strengthens relative to alternatives.

---

## Go-to-Market

### Phase 1 — Validate with 3–5 in-house trading desks (Months 1–3)
- Direct outreach to performance marketing directors at UK automotive and finance brands
- Offer zero-commitment 30-day pilot: activate the signal on one existing campaign, measure CPA differential vs control
- Target: +35% ROAS on transactional-intent impressions vs unweighted control
- Build case study from pilot data before scaling outreach

### Phase 2 — DSP partnership for signal distribution (Months 3–6)
- Approach The Trade Desk with pilot data: "your custom bidding API can consume this signal today"
- Formalise as a verified custom bidding signal in TTD's marketplace — this positions Adgent alongside established data partners
- Simultaneously pursue DV360 custom signals programme for Google ecosystem buyers

### Phase 3 — Agency trading desk rollout (Months 4–8)
- Outreach to programmatic leads at top 10 UK media agencies
- Frame as a campaign improvement layer, not a new vendor relationship — works inside existing DSP seats
- Bundle with ACS URL Targeting Catalogue (Pivot 01) for agencies managing both whitelist and bid strategy

### Phase 4 — Expand to travel and finance verticals (Months 6–12)
- Each vertical requires intent tier recalibration (travel transactional queries differ from automotive)
- Multiplier tables tuned per vertical from pilot data
- CPM data fee pricing scales with conversion economics of each vertical

---

## 90-Day Build Sprint

| Days | Milestone |
|------|-----------|
| 1–10 | OpenRTB extension spec: define `ext.adgent.intent_tier` schema; document for DSP integration teams |
| 11–20 | Signal injection layer: server-side middleware to populate bid request extension in real-time (<10ms p95) |
| 21–30 | TTD custom bidding API integration: test custom bidding factor consumption of `ext.adgent.intent_tier` |
| 31–40 | DV360 custom signals integration: validate signal delivery via PubMatic impression-level signal layer |
| 41–55 | Deploy with first pilot marketer; A/B test intent-weighted bidding vs uniform bidding on same campaign |
| 56–70 | Campaign measurement dashboard: CPA by intent tier, bid multiplier distribution, ROAS differential |
| 71–80 | PubMatic impression-level signal formalisation; outreach to TTD marketplace team |
| 81–90 | Case study from pilot data; pitch deck for agency trading desk rollout; v2 multiplier calibration from pilot outcomes |
