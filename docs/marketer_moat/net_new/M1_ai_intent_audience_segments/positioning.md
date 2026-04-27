# M1 — AI Intent Audience Segments: Marketer Positioning

> **For:** Co-founder / Business Strategy
> **Product:** Adgent builds and sells programmatic audience segments derived from AI session behaviour — not cookies, not demographic proxies. The first intent-based audience product built from AI citation data rather than behavioural tracking.

---

## One-Line Pitch

"The first programmatic audience segments built from AI session intent — not cookies, not behavioural proxies."

---

## The Problem

Existing audience products have a structural blind spot: they have no concept of what a user was researching in an AI engine before arriving anywhere on the open web.

- **Third-party data segments are stale and blunt.** "Finance > Mortgages" is a catch-all containing users who read a mortgage article four weeks ago, users who searched "what is a mortgage" once, and users who are actively applying right now. The segment treats them identically.
- **DMP segments are cookie-dependent and eroding.** The behavioural signals that power DMP segments — page views, click patterns, session history — are degrading as third-party cookies are phased out. The match rates on standard intent segments have fallen 30–60% in two years.
- **Contextual targeting can't capture AI research behaviour.** A page about mortgage rates might attract an AI-referred buyer who spent 40 minutes asking ChatGPT about fixed vs variable rates before clicking through — or it might attract someone who found it via a Google news alert. Contextual has no mechanism to tell the difference.
- **Lookalike audiences are circular.** They're trained on past converters, which means they optimise for the audience you already have, not the in-market buyer you haven't reached yet.
- **The result:** a user who spent 30 minutes asking ChatGPT about mortgages is in the highest purchase-intent state of their journey — but no current audience product captures this. They're lumped into "Finance > Mortgages" alongside users who casually read an article a month ago, paying the same CPM for categorically different intent quality.

The AI research session is now a significant part of the consumer purchase journey across automotive, finance, travel, and consumer electronics. It is invisible to every existing audience product.

---

## Our Solution

**Adgent AI Intent Segments** — programmatic audience segments built from publisher-side AI session data, classified by intent tier, AI engine, vertical, and cited publisher. Distributed via the cookieless identity infrastructure already in use across the programmatic ecosystem.

These are not cookie-based. They are not behavioural proxies. They are derived from what users were actually researching in AI engines, matched to pseudonymous IDs via ID5, and made available for DSP activation through existing programmatic pipes.

---

## Segment Taxonomy

Five segment types, each targeting a distinct point in the AI-driven purchase journey:

| Segment | Definition | Signal | Lookback |
|---------|-----------|--------|----------|
| **AI-Transactional** | Users who had a transactional-intent AI session (e.g., "apply for a mortgage now", "book flights to Barcelona this weekend") | Highest-intent; user is at decision point | 7 days |
| **AI-Commercial** | Users in active comparison/research via AI (e.g., "best mortgage rates UK 2026", "cheapest electric cars under £30k") | Active consideration; comparing options | 30 days |
| **AI-Engine Specific** | Users segmented by which AI engine they used: ChatGPT, Gemini, Perplexity | Different engine = different user profile; ChatGPT skews older/professional, Perplexity skews tech-literate researcher | 30 days |
| **AI-Publisher Visitor** | Users who visited a specific AI-cited publisher page in the same session or within 48 hours of an AI research session | Highest contextual relevance — user followed AI's recommendation to a specific page | 14 days |
| **AI-Vertical Deep** | Users with AI sessions spanning multiple verticals in a short window (e.g., finance + automotive = new car financing buyer) | Cross-sell signal; multi-vertical AI behaviour predicts imminent major purchase | 14 days |

---

## Distribution Partners

| Partner | Activation Type | Use Case |
|---------|----------------|----------|
| **LiveRamp IdentityLink** | CTV + display activation at scale | Largest identity graph; enables cross-device matching and CTV activation |
| **Permutive** | Publisher-side first-party segment push | Activates on premium publisher inventory without leaving the publisher's first-party data infrastructure |
| **Audigent** | Premium publisher audience curation | Access to premium publisher supply via Audigent's Hadron ID ecosystem |
| **ID5** | Cookieless identity resolution | Backbone of the segment — pseudonymous ID5 Universal IDs used throughout; user-resettable, GDPR-compliant |

Segments are distributed in formats native to each partner's ingestion pipeline: CSV for LiveRamp S3 drops, REST API for Permutive cohort creation, JSON for Audigent segment onboarding, and the ID5 Partner API for ID resolution.

---

## Segment Refresh

| Intent Tier | Refresh Cadence | Rationale |
|-------------|----------------|-----------|
| AI-Transactional | Daily | 7-day lookback; high decay rate — transactional intent is time-critical |
| AI-Commercial | Weekly | 30-day lookback; commercial intent is more durable but still time-sensitive |
| AI-Informational / AI-Vertical Deep | Bi-weekly | Lower urgency; signals broad awareness rather than imminent purchase |

---

## Target Customer

### Primary: Data-Driven Programmatic Buyer
- At a performance-focused media agency or in-house trading desk
- Responsible for audience strategy across brand and performance campaigns
- Currently using third-party intent data from Oracle, Lotame, or Bombora — frustrated with match rate degradation and stale signals
- Evaluated on CPA, ROAS, and audience quality metrics — will adopt any data product with a verifiable performance edge

### Secondary: DMP/CDP Team at Brands
- Manages the brand's first-party data infrastructure
- Actively looking for third-party signals to enrich first-party segments
- AI intent data is a novel enrichment layer they cannot build themselves

### Tertiary: Audience Strategy Lead at Agency
- Owns the data/audience strategy for the agency's client roster
- Pitches audience solutions to planning and buying teams
- Will champion a new data product if it gives the agency a differentiated capability to sell to clients

**Priority verticals for initial segment activation:**
1. Automotive (deepest citation graph; high AI query volume)
2. Personal Finance (mortgages, insurance — highest CPM value; intent data commands premium)
3. Travel (strong seasonal intent cycles; clear transactional signals)

---

## Why Now

- **The third-party cookie is dead in practice, if not yet in law.** Match rates on cookie-based intent segments have degraded to the point where programmatic buyers are actively evaluating alternatives. AI intent segments are cookieless by design.
- **AI is now a mainstream research channel.** ChatGPT, Gemini, and Perplexity collectively handle hundreds of millions of commercial queries per month. A meaningful percentage of in-market buyers for every major vertical are using AI as their primary research tool before purchase. This audience is invisible to every existing data product.
- **Publisher first-party data has created new infrastructure.** Permutive, ID5, and LiveRamp have built the pipes for cookieless audience activation. The segment distribution infrastructure now exists — what's been missing is a novel signal to push through it.
- **Intent data is the fastest-growing programmatic data category.** Buyers who can't use cookie-based behavioural data are willing to pay premium CPMs for high-quality intent signals. Adgent sits at the intersection of this demand and a genuinely new signal.

---

## Revenue Model

| Model | Price | Target Customer |
|-------|-------|----------------|
| **CPM Data Fee — Transactional** | £2.00 CPM | Performance buyers on high-value verticals (finance, automotive) |
| **CPM Data Fee — Commercial** | £1.25 CPM | Brand and performance buyers in active campaign flight |
| **CPM Data Fee — Informational / Engine / Vertical Deep** | £0.50 CPM | Brand awareness buyers; enrichment use cases |
| **SaaS API — Direct DSP Activation** | £999/mo | Trading desks and DSP teams who want to pull segments programmatically into their own stack |
| **Data Partnership — LiveRamp Marketplace** | Revenue share (40/60 Adgent/LiveRamp) | Passive distribution at scale; no direct sales effort |

**Unit economics rationale:** Transactional AI intent segments are worth a £2.00 CPM premium over contextual because the user's AI session is a near-real-time purchase signal. This is competitive with B2B intent data providers (Bombora: £2–4 CPM) but serves a broader consumer audience and is verifiably fresher.

---

## Competitive Landscape

| Competitor | Data Source | Intent Signal | Cookieless | AI Session Capture |
|-----------|-------------|--------------|------------|-------------------|
| **Oracle Audiences** | BlueKai DMP, behavioural | Page view history | No (cookie-dependent) | None |
| **Bombora B2B Intent** | B2B content consumption | Content topic co-op | Partial | None |
| **Lotame** | Third-party behavioural | Page view, demographic | Partial | None |
| **Peer39 Contextual** | Page-level IAB taxonomy | Contextual page topic | Yes | None |
| **LiveRamp Data Marketplace** | Aggregated third-party | Varies by seller | Yes (ID-based) | None |
| **Adgent AI Intent** | Publisher AI session data | AI query intent tier | Yes (ID5 native) | **Full session-level signal** |

**No existing audience product captures AI session intent. This segment category does not exist anywhere else.**

---

## Moat

1. **Session-level AI intent data is not inferrable from other signals.** Cookies can tell you a user visited a page. Contextual can tell you a page is about mortgages. Only Adgent can tell you a user spent 35 minutes in a transactional-intent AI session asking about fixed-rate mortgages before arriving on a publisher page. This signal cannot be reverse-engineered from behavioural or contextual data.

2. **The citation graph is 18 months in the making.** Segment quality depends on the density and accuracy of the underlying citation data. Every week of query running deepens the graph — which publisher pages are cited for which intent tiers, by which engines, in which verticals. A competitor starting today starts 18 months behind.

3. **Publisher install base creates ongoing segment replenishment.** As Adgent's publisher install base grows, session detection improves and segment populations grow. Each new publisher install makes the segments more valuable — a classic data network effect. Publishers benefit from the product (intent floor pricing, AI traffic attribution) so the installs are incentivised.

4. **ID5 and LiveRamp integrations create distribution stickiness.** Once a buyer is activating Adgent segments through their existing DSP workflow, the switching cost is real. Segments become embedded in campaign templates, audience strategies, and reporting frameworks.

---

## Go-to-Market

### Phase 1 — Signal Validation (Months 1–2)
- Run internal validation: compare AI-Transactional segment users' on-site behaviour (via publisher analytics) to users from standard contextual segments on the same pages
- Target: AI-Transactional segment users show 2x+ engagement depth vs standard contextual audience
- Use validation data to build the sales case and CPM pricing rationale

### Phase 2 — Paid Pilot with Three Buyers (Months 2–5)
- Target one automotive agency buyer, one finance performance buyer, one travel buyer
- Offer 30-day free segment access in exchange for campaign performance data sharing
- Measure: CTR vs standard DMP segment, CPA differential, match rate vs cookie-based competitors
- Use pilot data to build the case study pack for broader sales

### Phase 3 — Marketplace Distribution (Months 5–9)
- List AI Intent Segments in LiveRamp Data Marketplace and Audigent platform
- CPM-based revenue share; passive distribution to buyers already using LiveRamp
- This creates inbound demand from buyers who discover the segment category in the marketplace, without a direct sales motion

---

## 90-Day Build Sprint

| Days | Milestone |
|------|-----------|
| 1–10 | Segment taxonomy design: finalise 5 segment types, intent classification mapping, lookback windows, and refresh cadence |
| 11–20 | ID5 integration: implement ID5 Partner API for session fingerprint → ID5 Universal ID resolution; test match rates on existing session data |
| 21–30 | ClickHouse schema: build `audience_segments` table; implement `SegmentBuilder` class with all 5 segment methods; run first segment population |
| 31–45 | LiveRamp push: implement S3 segment drop pipeline; register as LiveRamp data partner; push first test segment |
| 46–55 | Permutive API integration: implement cohort push via Permutive Cohort API; test with 1 publisher partner |
| 56–65 | Audigent onboarding: complete Audigent data partner agreement; map segment taxonomy to Audigent segment format |
| 66–75 | First paid segment activation: transactional segment live with pilot buyer on automotive campaign; begin performance data collection |
| 76–90 | Performance case study: document CTR, CPA, and match rate vs DMP baseline; build sales pack; begin LiveRamp Marketplace listing application |
