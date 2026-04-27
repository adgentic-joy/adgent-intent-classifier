# Advertiser Deal Discovery Dashboard

**Pivot from:** Publisher AI Supply Bundle (publisher-side Deal ID packaging via PubMatic)
**Pivot to:** Demand-side self-serve activation interface for Adgent's AI-intent Deal IDs

---

> **One-line pitch:** Browse, evaluate, and activate AI-intent verified Deal IDs for your vertical — in the time it takes to fill out a brief.

---

## The Problem

Premium programmatic deals (PMPs, Deal IDs) are the industry's worst-kept secret: they consistently outperform open market on viewability, brand safety, and conversion rates. Yet most programmatic traders default to open market for the majority of their spend. The reason is not the quality of the inventory — it is the process required to access it.

**The typical deal activation journey looks like this:**

1. Trader hears about a deal through a publisher rep or SSP account manager
2. Trader passes the lead to their agency investment team
3. Investment team requests a formal proposal from the publisher
4. Legal review of data terms and deal contract (1–2 weeks)
5. Deal ID is manually configured in the DSP by the trader or a trafficking team
6. Flights run for 2–3 weeks before any meaningful fill data exists

Total elapsed time: **3–6 weeks from discovery to data.** For a campaign with a 4-week flight, the deal never even gets a fair test.

**The underlying frictions:**

- No self-serve discovery mechanism exists. Finding a premium deal requires knowing the right person at the right SSP or publisher — it is a relationship-gated market.
- Every deal requires a sales conversation. Even low-commitment test deals require a meeting, a brief, and an email chain.
- Deal configuration in DSPs is manual and error-prone. Traders enter Deal IDs by hand and hope the floor CPMs match.
- There is no standardised way to preview deal performance before activating. Fill rate, clearing price, and impression volume are disclosed after commitment, not before.

The result: traders who would buy premium AI-intent inventory cannot reach it efficiently, and publishers who produce that inventory cannot monetise it at scale. Open market wins by default — not on merit, but on friction.

---

## Our Solution

**The Adgent Deal Discovery Dashboard** is a marketplace-style self-serve interface for Adgent's AI-intent Deal IDs. It eliminates every friction point in the deal activation journey.

### Core Features

**Browse and filter the deal catalogue**
Traders can explore Adgent's full inventory of 18 AI-intent verified Deal IDs using structured filters:
- Vertical (Automotive, Finance, Travel, Health, Technology, Home & Property)
- Intent tier (Transactional, Commercial, Informational)
- CPM floor range (slider, £2.00–£12.00)
- Minimum fill rate threshold

Each deal card shows: deal ID, vertical, intent tier, CPM floor, average clearing price, 7-day fill rate, and weekly impression volume.

**Publisher composition transparency**
- Default (free) view: anonymised publisher composition by domain category and DA range
- Pro tier view: named publishers, ranked by impression share within the deal

**Live performance data before activation**
Traders see actual deal performance — not projections — before committing spend. Fill rate trends, average clearing prices, and impression volume are updated daily.

**One-click DSP activation**
Select a deal, choose your DSP (The Trade Desk or DV360), enter your campaign or line item ID, and confirm. The deal is live within 24 hours. No procurement process. No manual Deal ID entry. No trafficking tickets.

**Per-deal bid rules**
Traders can set bid rules directly in the dashboard: max CPM, frequency caps, and dayparting. These sync to the DSP integration layer automatically.

### Deal Taxonomy

Adgent's initial 18 Deal IDs span 6 verticals and 3 intent tiers, following a standardised naming convention:

| Deal ID | Vertical | Intent Tier | CPM Floor | Description |
|---|---|---|---|---|
| ADGENT-AUTO-UK-TRANS | Automotive | Transactional | £6.00 | Users mid-funnel: "best deals on [make/model]", finance quotes |
| ADGENT-AUTO-UK-COMM | Automotive | Commercial | £4.50 | Users comparing: "reliability of [model]", ownership cost |
| ADGENT-AUTO-UK-INFO | Automotive | Informational | £2.50 | Users researching: "how does [feature] work" |
| ADGENT-FIN-UK-TRANS | Finance | Transactional | £7.00 | Users ready to act: "best ISA rate", "open current account" |
| ADGENT-FIN-UK-COMM | Finance | Commercial | £5.00 | Users comparing products: "ISA vs stocks and shares" |
| ADGENT-FIN-UK-INFO | Finance | Informational | £3.00 | Users educating: "what is an ISA", "how does inflation work" |
| ADGENT-TRAV-UK-TRANS | Travel | Transactional | £5.50 | Users booking: "cheap flights to [destination]", hotel deals |
| ADGENT-TRAV-UK-COMM | Travel | Commercial | £4.00 | Users planning: "best time to visit [destination]" |
| ADGENT-TRAV-UK-INFO | Travel | Informational | £2.00 | Users exploring: "visa requirements", "packing list" |
| ADGENT-HLTH-UK-TRANS | Health | Transactional | £6.50 | Users seeking solutions: "buy [supplement]", "book private GP" |
| ADGENT-HLTH-UK-COMM | Health | Commercial | £4.50 | Users comparing: "NHS vs private physio" |
| ADGENT-HLTH-UK-INFO | Health | Informational | £2.50 | Users researching: "symptoms of [condition]" |
| ADGENT-TECH-UK-TRANS | Technology | Transactional | £5.00 | Users purchasing: "best laptop under £1000", "buy [product]" |
| ADGENT-TECH-UK-COMM | Technology | Commercial | £3.50 | Users evaluating: "[product] vs [product]", review aggregation |
| ADGENT-TECH-UK-INFO | Technology | Informational | £2.00 | Users learning: "how does [tech] work", explainers |
| ADGENT-HOME-UK-TRANS | Home & Property | Transactional | £6.00 | Users buying: "conveyancing costs", "buy [appliance]" |
| ADGENT-HOME-UK-COMM | Home & Property | Commercial | £4.00 | Users comparing: "mortgage rates", "estate agents near me" |
| ADGENT-HOME-UK-INFO | Home & Property | Informational | £2.50 | Users learning: "how to remortgage", "planning permission" |

Intent tiers follow IAB taxonomy intent signals augmented by Adgent's AI-citation classification model.

---

## Why This Is Distinct

It is important to be clear about the boundary between this product and the Publisher AI Supply Bundle.

| Dimension | Publisher AI Supply Bundle | Advertiser Deal Discovery Dashboard |
|---|---|---|
| Customer | Publishers, SSPs | Programmatic traders, agency desks, in-house trading teams |
| Function | Build the network — publisher BD, PubMatic integration, Deal ID creation and packaging | Activate the network — demand-side discovery, evaluation, and one-click activation |
| Who sees it | Publishers and Adgent ops team | Buyers only. Publishers never see this UI |
| Revenue mechanism | Packaging fee + media take-rate from publishers | Media take-rate from buyers (same pool, demand-side view) |
| Build phase | Supply side, must come first | Demand side, activates once supply is live |

The Supply Bundle is the factory. The Deal Discovery Dashboard is the storefront. Both are required for the marketplace to function; neither replaces the other.

---

## Target Customer

**Primary:** Programmatic traders at independent and holding company agencies (GroupM, Publicis, Havas trading desks). Job titles: Programmatic Trader, Senior Programmatic Trader, Biddable Executive.

**Secondary:** In-house trading desks at DTC brands running their own programmatic spend. Job titles: Performance Marketing Manager, Head of Paid Media, Programmatic Lead.

**Tertiary:** Campaign managers at performance-focused SMBs using managed DSP access through agencies or resellers.

**Common characteristics across all three:**
- Operate under campaign deadlines of days, not weeks
- Evaluate new inventory sources on fill rate and clearing price first, editorial quality second
- Are power users of The Trade Desk or DV360 but rarely have time to test new deal structures
- Will re-activate any deal that shows a positive CPM lift signal within the first 7 days

---

## Why Now

Three forces have converged to make the timing unusually strong:

**1. AI-cited traffic is a new and unmonetised signal.** ChatGPT, Gemini, and Perplexity now refer significant traffic to publishers. This traffic exhibits demonstrably higher intent than organic search referrals for transactional queries. No existing deal product packages this signal. Adgent has first-mover advantage in the UK.

**2. Buyers are primed for self-serve.** The success of The Trade Desk's open market, Amazon's self-serve DSP, and LinkedIn's Campaign Manager has trained a generation of traders to expect click-to-activate purchasing. The programmatic deal market has not caught up — it is still relationship-gated and friction-heavy. The market is ready for a self-serve layer.

**3. PubMatic's infrastructure eliminates the technical barrier.** Deal IDs distributed through PubMatic are already compatible with all major DSPs. Adgent does not need to build SSP relationships from scratch — the integration layer exists. What does not exist is the buyer-facing activation layer. That is the gap we fill.

---

## Revenue Model

| Stream | Mechanism | Rate | Notes |
|---|---|---|---|
| Media take-rate | % of media cleared through Adgent Deal IDs | 15% | Applied to all tiers. No floor minimum. |
| Pro subscription | Monthly SaaS fee for named publisher transparency + priority deal access | £299/month | Per seat. Annual option at £2,690 (25% discount). |
| Enterprise | Custom pricing for agency groups with >£500k/month Adgent spend | TBD | Includes dedicated deal packaging + white-label reporting API. |

**Unit economics at scale (illustrative):**

| Scenario | Monthly Adgent Deal Spend | Take-Rate Revenue | Pro Seats | Pro Revenue | Total MRR |
|---|---|---|---|---|---|
| Seed (5 traders) | £60,000 | £9,000 | 5 | £1,495 | £10,495 |
| Early (25 traders) | £350,000 | £52,500 | 20 | £5,980 | £58,480 |
| Growth (100 traders) | £1,800,000 | £270,000 | 75 | £22,425 | £292,425 |

The free entry point (no dashboard fee) maximises adoption. Pro upsell converts traders who have seen positive results and want to understand which publishers are driving performance.

---

## Competitive Landscape

| Competitor | Approach | Gap Adgent Fills |
|---|---|---|
| PubMatic Marketplace | SSP-native deal discovery, seller-curated packages | No AI-intent signal. No self-serve activation into buyer's existing DSP workflow. |
| Magnite DealX | Automated deal creation for publishers | Publisher-side tooling only. No buyer-facing browse or activation UI. |
| Index Exchange Marketplaces | Curated packages for brand-safe inventory | Editorial quality signal (brand safety), not intent signal. No self-serve. |
| TripleLift Native Marketplaces | Format-specific (native) inventory packages | Format-limited. No transactional intent classification. |
| Curate (PubMatic product) | Allows any buyer to build custom deals | Requires buyer to know which publishers to include. No AI-citation pre-filtering. |
| Open Market (TTD/DV360) | Instant activation, full inventory | No intent verification. No publisher commitment on deal quality. |

**Adgent's differentiated position:** The only self-serve deal marketplace where every impression is pre-verified as arriving from an AI-citation referral session, packaged by intent tier, and activatable in one click without a sales conversation.

---

## Moat

**Speed to activation is the primary moat.**

The biggest barrier to PMP adoption is not cost or quality — it is friction. Every friction point removed makes Adgent deals more likely to be tested. Every test that shows positive CPM lift creates a re-activation habit. Traders who activate once return.

The secondary moat is **data compounding.** The more deal volume flows through Adgent's network, the more accurate the fill rate, clearing price, and intent signal data becomes. Newer entrants to this market will have worse predictive data than Adgent, because they will have fewer activated campaigns to learn from.

The tertiary moat is **publisher exclusivity through the Supply Bundle.** AI-citation verified inventory is not available through any other deal marketplace. Publishers who sign with Adgent are not simultaneously packaging the same inventory for competitors. The deal network is defensible at the supply level.

**Network effect:** As more buyers activate deals, deal fill rates improve. Higher fill rates attract more publishers. More publishers improve deal diversity. Improved diversity attracts more buyers. Classic marketplace flywheel.

---

## Go-to-Market

**Phase 1 — Seeded pilot (Days 1–30):**
Recruit 5 agency traders through warm introductions. These are not enterprise deals — they are traders who have agreed to test one Adgent Deal ID against a live campaign. Provide white-glove onboarding: Adgent team configures the Deal ID in their DSP on their behalf. Goal: generate 7-day fill rate and CPM lift data.

**Phase 2 — Self-serve launch (Days 31–60):**
Launch the browse/filter UI with live performance data from Phase 1 campaigns. Remove white-glove onboarding requirement. Any trader can discover, evaluate, and activate a deal without speaking to Adgent. Promote via programmatic industry Slack communities, LinkedIn (programmatic trader persona), and Performance Marketing World editorial.

**Phase 3 — Pro tier and reporting (Days 61–90):**
Launch Pro tier with named publisher transparency. Open the Pro waitlist 2 weeks early to create urgency. Begin outbound to 20 agency trading desks with Phase 1 performance data as the lead asset. CTA: "Our pilot traders saw X% CPM lift vs open market on the same URLs — here is the deal catalogue."

---

## 90-Day Build Sprint

| Week | Deliverable | Owner |
|---|---|---|
| 1–2 | Deal Catalogue API — serves deal metadata (ID, vertical, intent tier, CPM floor, fill rate, clearing price, volume) from PubMatic data feed | Engineering |
| 3–4 | Browse and filter UI — deal cards, filter rail, sort options. No auth required at browse level. | Product / Design |
| 5–6 | Deal Detail view — publisher composition (anonymised), performance charts (fill rate trend, clearing price over time), impression volume/week | Engineering |
| 7–8 | TTD activation integration — OAuth handshake, campaign ID input, deal push to TTD Deal ID library | Engineering |
| 8–9 | DV360 activation integration — same flow via Google API | Engineering |
| 9–10 | Reporting dashboard — clearing price over time, fill rate, impression volume, estimated ROAS vs open market benchmark | Engineering / Data |
| 10–11 | Pro tier gate — auth wall, Stripe billing, named publisher unlock, priority deal badges | Engineering |
| 12 | Pilot with 5 agency traders — collect feedback, fix activation blockers, document CPM lift results | Product / GTM |

**Definition of done for the 90-day sprint:** 5 external traders have activated at least one Adgent Deal ID through the dashboard into a live campaign, without any manual intervention from the Adgent team.
