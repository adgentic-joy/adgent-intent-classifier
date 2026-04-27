# Campaign Attribution Pivot: AI-Assisted Conversion Attribution

**Product area:** Marketer moat — campaign ROAS decomposition  
**Pivot source:** Publisher-side AI Traffic Attribution Dashboard  
**Status:** Positioning v1 — April 2026

---

**One-line pitch:** See which of your programmatic impressions hit users mid-AI-research-session — and prove those impressions drove your conversions.

---

## The Problem

Standard programmatic attribution models — last-click, linear, time-decay, data-driven — share a fundamental blind spot: they have no concept of AI session intent.

When a user spends 20 minutes querying ChatGPT about electric vehicles, reads three cited publisher pages comparing battery range and total cost of ownership, then clicks a BMW display ad two days later, that conversion gets recorded the same way as a click from a user who tapped a random banner mid-scroll. The AI research session — the moment when purchase intent was formed and shaped — is entirely invisible in the attribution chain.

The result is systematic misallocation:

- Publishers whose content is heavily cited by AI engines appear to underperform on last-click metrics, because their audience converts via indirect paths
- Campaigns running on AI-cited inventory get deprioritised in favour of bottom-funnel placements that harvest intent rather than build it
- ROAS calculations for upper- and mid-funnel activity are structurally understated for the portion of the audience that used AI to research their purchase

This is not a data quality problem. It is a model design problem. Current attribution infrastructure was built before generative AI search existed as a meaningful consumer behaviour. It does not have a variable for it.

---

## Our Solution

Adgent intercepts at two distinct points in the conversion journey and joins them statistically — without crossing user-level PII across the publisher/advertiser boundary.

**Point 1 — Publisher-side AI session detection**

Adgent's Attribution Dashboard, deployed across our publisher install base, identifies when a page view originates from or is closely preceded by an AI engine referral. This produces a session-level signal: this page, at this time, was part of an active AI research session. No user ID is stored. No PII leaves the publisher environment.

**Point 2 — Advertiser conversion pixel**

A lightweight JS tag (3 lines) placed on the advertiser's confirmation or thank-you page records conversion events with standard contextual metadata: timestamp, campaign parameters, and a privacy-safe cohort identifier.

**The match**

Adgent runs a statistical co-occurrence model: for a given advertiser campaign and conversion window, what proportion of conversions came from users whose browsing cohort overlaps with the cohort that had AI session activity on cited publisher pages within that window? The output is a probability-weighted attribution adjustment, not a deterministic user-level join.

**Output: AI-Assisted Attribution Report**

The report answers a question current attribution tools cannot: of all the conversions your campaign drove, how many came from users who were in active AI research mode before they converted?

---

## Key Output Metric

**AI-Assisted Conversion Rate (AACR):** the percentage of recorded conversions attributable, with statistical confidence, to users who had a prior AI research session on a cited publisher page within the conversion window.

Available breakdowns:

| Dimension | Example output |
|---|---|
| By campaign | "Brand awareness campaign: 41% AI-assisted" |
| By publisher | "Publisher A: 2.3x AI-assist rate vs Publisher B" |
| By vertical | "EV category: 34% of converters had AI session in prior 7 days" |
| By intent tier | "High-intent AI sessions (3+ queries): 58% conversion uplift" |
| By AI engine | "ChatGPT-referred sessions vs Perplexity-referred sessions" |

---

## Why This Is Distinct from the Publisher Product

The publisher Attribution Dashboard and the marketer attribution product ask fundamentally different questions from different positions in the data stack.

| Dimension | Publisher product | Marketer product |
|---|---|---|
| Core question | How much of my traffic comes from AI engines? | How many of my conversions came from users in AI research mode? |
| Data owner | Publisher (their own traffic) | Advertiser (their own conversions) |
| Primary metric | AI-referred traffic share by page/section | AI-Assisted Conversion Rate by campaign |
| Commercial buyer | Publisher revenue/strategy teams | Performance marketing directors, media agencies |
| Data join | Publisher session data only | Publisher AI signal + advertiser conversion event (statistical, no PII) |
| Value proposition | Prove AI citation value to advertisers | Reallocate budget toward AI-intent inventory |

The two products share underlying infrastructure — publisher AI session detection — but serve different buyers with different purchase motivations and different budget lines.

---

## Target Customer

**Primary:** Performance marketing directors at brands with long consideration cycles and high programmatic spend — automotive, finance, travel, insurance, consumer electronics.

**Secondary:** Media agencies running conversion-tracked programmatic campaigns on behalf of clients in these verticals.

**Qualifying signals:**
- Active programmatic display spend (TTD, DV360, or equivalent DSP)
- Conversion pixel infrastructure already in place
- Frustration with upper-funnel attribution opacity — particularly the "it works but we can't prove it" problem with brand and consideration campaigns

**Not a fit (yet):** pure e-commerce brands with sub-24-hour purchase cycles, direct response only with no consideration phase.

---

## Why Now

Three forces are converging in 2025–2026:

1. **AI search adoption is accelerating purchase research.** ChatGPT, Perplexity, Google AI Overviews and Gemini are now a primary research surface for high-consideration purchases. Consumers are spending longer in the AI research phase and shorter on traditional SERPs before converting.

2. **Cookie deprecation has fragmented last-click attribution anyway.** Performance teams are already being forced to adopt probabilistic and modelled attribution. Adgent's statistical matching approach fits naturally into an ecosystem that is already moving away from deterministic user-level tracking.

3. **Marketing effectiveness is back on the agenda.** After years of over-indexing on last-click performance, CFOs and CMOs are demanding proof of full-funnel contribution. AI attribution provides a new, evidence-based answer to a question the industry has been asking badly for a decade.

---

## Revenue Model

| Tier | Price | What's included |
|---|---|---|
| Attribution Dashboard | £1,500/month | Live AACR dashboard, campaign-level breakdowns, publisher-level breakdown, weekly report |
| AI Attribution Audit | £5,000/quarter | Full statistical attribution analysis, budget reallocation recommendations, exec-ready slide pack, two analyst review sessions |
| Agency bundle (in development) | Custom | Multi-client dashboard, white-label reporting, agency data connector |

Pilot pricing for first two advertiser clients: attribution audit at cost in exchange for publishable anonymised case study.

---

## Competitive Landscape

| Competitor | What they do | Why Adgent is different |
|---|---|---|
| Analytic Partners / MMM vendors | Marketing mix modelling, long-run effectiveness measurement | No AI session variable; quarterly cadence; £50K+ projects |
| IAS / DoubleVerify | Viewability, brand safety, attention measurement | No conversion attribution; no AI session signal |
| Northstar / Rockerbox | Multi-touch attribution for DTC | No publisher-side AI signal; no AI session concept |
| Google / Meta attribution | Walled-garden, self-reported | Platform-biased; no cross-publisher AI session data |
| Intent data vendors (Bombora, G2) | B2B intent signals from content consumption | B2B only; no AI engine session detection; no conversion matching |

**Adgent's unique position:** We are the only attribution product that holds publisher-side AI session detection data. That data does not exist anywhere else. A pure attribution software competitor cannot replicate it without a comparable publisher install base.

---

## Moat

The Adgent attribution moat is a data network effect, not a feature moat.

**Layer 1 — Publisher install base.** The marketer attribution product is only possible because Adgent has publisher-side AI session data from the Attribution Dashboard install base. Every additional publisher that installs the dashboard expands the coverage of the AI session signal — improving match rates and statistical confidence for advertiser clients.

**Layer 2 — Conversion data flywheel.** Each advertiser conversion pixel deployment adds a calibration dataset that improves the statistical matching model. Accuracy improves with scale on both sides of the join.

**Layer 3 — Vertical benchmarks.** As AACR data accumulates across campaigns, Adgent builds proprietary vertical benchmarks — "automotive AI-assist rate," "finance consideration window by AI engine" — that become standalone data products and deepen customer switching costs.

**Layer 4 — Attribution standard-setting.** If Adgent's AACR metric becomes the industry-standard measure of AI-assisted conversion, it is structurally difficult for a competitor to enter. We define the metric, we hold the underlying data, we publish the benchmarks.

---

## Go-to-Market

**Phase 1 — Proof of concept (months 1–3)**

Pilot with two advertiser clients recruited from publisher Attribution Dashboard relationships. Objective: generate publishable AACR data and a case study demonstrating budget reallocation impact. Offer audit at cost.

**Phase 2 — Agency channel (months 4–9)**

Target three to five media agencies whose programmatic clients overlap with the publisher Attribution Dashboard install base. Agency as reseller/integrator: they bring the advertiser relationship, Adgent provides the data layer and report. Revenue share model.

**Phase 3 — Direct to brand (months 10–18)**

Conference presence at programmatic/measurement events (Advertising Week, MeasureCamp, Attribution & Analytics Accelerator). Inbound via case study content and benchmark report releases. Target: 20 paying advertiser clients.

---

## 90-Day Build Sprint

| Week | Milestone |
|---|---|
| 1–2 | Conversion pixel v1 — lightweight JS tag, conversion event schema, server-side ingest |
| 3–4 | DSP impression log ingestion — TTD and DV360 data export connectors, campaign metadata normalisation |
| 5–7 | Statistical matching algorithm v1 — cohort co-occurrence model, conversion window parameterisation, confidence interval output |
| 8–9 | Attribution dashboard v1 — AACR by campaign, by publisher, by vertical; weekly report generation |
| 10–11 | Pilot onboarding — two advertiser clients, pixel installation support, first data run |
| 12 | Pilot readout — AACR results, budget reallocation recommendations, case study draft |

**Success criteria at day 90:** Two live advertiser pilots with statistically significant AACR output, at least one case study showing measurable budget reallocation decision driven by AI attribution data.
