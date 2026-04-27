# M5 — AI-Intent ROAS Decomposition: Marketer Positioning

> **For:** Co-founder / Business Strategy
> **Product:** Adgent ROAS Decomposition — campaign measurement that breaks ROAS down by AI intent signal tier. The first measurement product to show advertisers exactly how much of their return is attributable to AI-intent impressions, and which intent tier is driving it.

---

## One-Line Pitch

"Break your ROAS down by AI intent signal — see exactly which impression type drives conversions, and reallocate budget accordingly."

---

## The Problem

Standard ROAS metrics are campaign-level averages. Averages hide the signal.

A campaign showing 2.5x blended ROAS looks healthy. The media plan looks efficient. Budget gets renewed. No one questions it. But decompose that 2.5x by impression type and a different picture emerges:

| Impression Type | ROAS |
|----------------|------|
| Non-AI impressions | 0.8x |
| AI-Informational impressions | 1.6x |
| AI-Commercial impressions | 3.4x |
| AI-Transactional impressions | 6.2x |

The blended number obscures a 7x range in return on a single campaign. No current measurement tool — not DV360 reporting, not TTD dashboards, not Nielsen MMM, not Analytic Partners — shows this breakdown. They are all structurally blind to the AI intent dimension because none of them have access to session-level AI intent signal.

The consequence is systematic misallocation. Budget decisions based on blended ROAS consistently underinvest in the highest-value impression types and fail to penalise the lowest-value. When a marketing effectiveness team presents ROAS to a CFO, they are presenting an average that conceals where the money is actually working.

This is not a reporting gap. It is a budget strategy gap. Every quarter an advertiser runs on blended ROAS, they leave efficiency on the table.

---

## Our Solution

**Adgent ROAS Decomposition** — connects DSP impression logs, Adgent AI intent signals, and advertiser conversion data to produce intent-tier-level ROAS breakdown across every campaign.

The data flow:

1. **DSP impression logs** — TTD Log Level Data or DV360 Log Level exports, ingested daily. Contains impression ID, publisher domain, bid price, timestamp, campaign ID.
2. **Intent signal join** — each impression is matched to the Adgent intent tier for that publisher URL at impression time (using the `url_intent_history` table — the tier active at impression time, not current).
3. **Conversion data** — advertiser conversion pixel (the same pixel built in M3/Attribution Dashboard) feeds conversion value and session fingerprint.
4. **ROAS decomposition engine** — joins all three data sources, computes conversion_value / media_spend per intent tier.

**Output: intent-tier-level ROAS**

```
Transactional AI impressions:    ROAS = X
Commercial AI impressions:       ROAS = Y
Informational AI impressions:    ROAS = Z
Non-AI impressions:              ROAS = W

Budget reallocation:  shift N% of budget from W to X
Expected ROAS uplift: +34% at same total spend
```

This is campaign measurement made AI-aware — the equivalent of incrementality testing applied to the AI intent dimension. Advertisers get a number they can act on, not just a number they can report.

---

## The AI Impact Report

The primary deliverable is a quarterly **AI Impact Report** — a structured PDF/dashboard summarising the AI intent contribution to campaign performance.

**Report sections:**

| Section | Content |
|---------|---------|
| **Executive Summary** | Campaign ROAS vs industry benchmark. % of conversions attributable to AI-intent impressions. One headline finding. |
| **ROAS by Intent Tier** | Bar chart: ROAS for each tier (transactional / commercial / informational / non-AI). Indexed against blended baseline. |
| **Budget Efficiency Score** | Actual ROAS as a % of optimal ROAS if budget were fully reallocated to top-performing intent tiers. E.g. 62% — meaning 38% of ROAS potential is unrealised. |
| **12-Week Trend** | ROAS by intent tier over the trailing quarter. Identifies if AI-intent ROAS is improving or degrading as campaign matures. |
| **Recommended Reallocation** | Specific: move £X from publisher cohort W to publisher cohort X. Projected ROAS impact. Priority actions ranked by expected uplift. |

The quarterly AI Impact Report is not a vanity metric report. It is a budget decision document. It goes to the Head of Performance Marketing, into the agency's client review pack, and in high-maturity clients, into the CFO quarterly marketing effectiveness review.

Once a client uses AI Impact Report metrics in a board pack or client deliverable, cancellation is structurally difficult.

---

## Target Customer

### Primary: Marketing Effectiveness and Analytics Teams
- Title: Head of Marketing Effectiveness, Senior Analyst (Performance), Marketing Analytics Lead
- Owns ROAS reporting and measurement methodology
- Frustrated that existing measurement tools cannot explain variance in campaign performance
- Evaluates new measurement products against: incrementality, attribution rigour, actionability of output
- Will champion a new measurement methodology if it produces budget decisions that hold up in quarterly review

### Secondary: Heads of Performance Marketing
- Title: Head of Performance Marketing, Director of Paid Media, VP Growth Marketing
- Owns the budget. Signs off on media plans.
- Primary motivation: maximise ROAS on constrained budget — especially in a cost-rationalisation environment
- Wants a defensible methodology for reallocation decisions ("here is why we're shifting 25% of budget to X")

### Tertiary: Media Agencies with Analytics Practices
- Title: Analytics Director, Data Science Lead, Strategy Partner
- Owns the measurement product they sell to clients
- A quarterly AI Impact Report is a billable deliverable — a recurring piece of work they can brand and present
- Agencies are early adopters of new measurement methodologies because it differentiates their analytics practice

### CFO-Adjacent: Marketing Finance and Operations
- Title: Marketing Finance Business Partner, VP Marketing Operations
- Responsible for marketing budget governance
- Needs ROAS reporting to stand up to financial scrutiny
- Values explainability and methodology rigour over dashboard complexity

**Priority verticals for initial launch:**
1. Automotive (highest AI query density in citation graph; strong dealer/OEM campaign spend)
2. Financial Services (highest CPM; rigorous measurement culture; board-level ROAS reporting)
3. Consumer Electronics (high transactional intent signal; product launch cycles create natural quarterly reporting cadence)

---

## Why Now

**Measurement is the right wedge into the advertiser relationship.** Audience segments (M1) and bid signals (M2) require DSP access and campaign setup changes. Measurement requires only a pixel and a data agreement. It is the lowest-friction entry point — and it generates the evidence that justifies further product adoption.

**AI is now material to campaign performance, and no one can measure it.** ChatGPT, Gemini, and Perplexity now drive a measurable share of commercial intent behaviour in automotive, finance, and consumer electronics. Advertisers know AI is affecting their funnel — they cannot quantify it. Adgent is the only company with the signal to show them.

**The measurement market is under-innovated.** Nielsen, Analytic Partners, and Ekimetrics have dominated marketing measurement for a decade with methodologies built for a pre-AI media environment. They use media mix modelling, which aggregates to channel level and has no concept of AI intent quality within a channel. The category is waiting for a new methodology.

**Board-level pressure on marketing effectiveness.** In the current environment, CFOs are demanding more rigour from marketing measurement. A measurement product that increases the precision of budget decisions — and produces a quarterly report that goes to the board — responds directly to this pressure.

---

## Revenue Model

| Tier | Price | Deliverable |
|------|-------|------------|
| **AI Impact Report — Quarterly** | £1,500/mo | Quarterly PDF + dashboard export. One campaign, one advertiser. Intent-tier ROAS decomposition, budget efficiency score, recommended reallocation. |
| **Real-Time ROAS Dashboard** | £3,500/mo | Daily-refresh dashboard across all campaigns, all intent tiers. Includes quarterly AI Impact Report. API access for reporting integrations. |
| **Agency Multi-Client** | £8,000/mo | Dashboard access for up to 10 client campaigns. White-label AI Impact Report with agency branding. Dedicated data analyst support for QBRs. |

**Revenue mechanics:** The quarterly report is the initial land. Once a client has seen their Budget Efficiency Score and acted on a reallocation recommendation, they want to see the impact — which requires the real-time dashboard. The £1,500 → £3,500 upgrade path is driven by client success, not a sales call.

---

## Competitive Landscape

| Competitor | Methodology | AI Intent Dimension |
|-----------|------------|---------------------|
| **Analytic Partners** | MMM (media mix modelling); channel-level attribution | None — aggregates to channel |
| **Ekimetrics** | Bayesian MMM; strong in FMCG/automotive Europe | None |
| **Nielsen Marketing Mix** | MMM; household panel for incrementality | None |
| **Rockerbox / Northbeam** | Multi-touch attribution; digital-native | None — impression-level but no intent signal |
| **DV360 Insights** | Native DSP reporting; impression-level | None |
| **Adgent ROAS Decomposition** | Intent-signal-weighted attribution | **Full session-level AI intent signal — the only one** |

The entire competitive set is limited by one common constraint: they have no AI intent signal. They can attribute to channel, to publisher, to creative, to placement — but none can attribute to AI intent tier because they do not have the underlying data. Adgent is the only measurement product built on session-level AI citation data.

---

## Moat

**The signal is the moat.** All measurement products are constrained by the quality of their signal inputs. MMM is constrained by the granularity of media spend data it can ingest. Multi-touch attribution is constrained by the ID graph it can match across. Adgent ROAS Decomposition is constrained only by the quality of the Adgent intent signal — which is the only session-level AI intent dataset that exists.

Three reinforcing moat layers:

1. **Data exclusivity.** The Adgent citation graph and publisher session data cannot be replicated from other sources. The AI intent tier for a given publisher URL at a given point in time is derived from proprietary LLM query data, publisher-side JS tag signals, and the citation classification model — none of which are available to competitors.

2. **Methodology lock-in.** Once a client's budget reallocation decisions, quarterly reviews, and board reporting are anchored to Adgent's Budget Efficiency Score methodology, switching to an alternative measurement product means rebuilding the baseline. This is not a data lock-in — it is a decision-making framework lock-in, which is considerably harder to unwind.

3. **Report-as-deliverable stickiness.** The quarterly AI Impact Report becomes a recurring output in the client's business rhythm. Agencies embed it in client QBRs. Advertisers reference it in board packs. The report is not just a feature — it is a meeting artefact. Meetings get scheduled around it. The meeting is the stickiness mechanism.

---

## Go-to-Market

### Phase 1 — Signal Validation and Internal Proof (Months 1–2)
- Run decomposition on 3 campaigns using existing DSP impression log data and the Attribution Dashboard conversion pixel
- Validate that intent-tier ROAS differential is statistically significant and directionally consistent across campaigns
- Document 2–3 case examples showing the delta between blended ROAS and intent-decomposed ROAS (internal use only at this stage)

### Phase 2 — Pilot with Two Advertisers (Months 2–4)
- One direct advertiser (automotive or finance); one through agency partner
- Provide full setup: impression log ingestion, pixel, ROAS decomposition engine, quarterly report
- Price: £0 for the pilot period in exchange for permission to use anonymised results as case study material
- Success metric: client uses AI Impact Report output to justify a budget reallocation decision

### Phase 3 — Agency Channel (Months 4–8)
- Approach 3 media agencies with analytics practices (PHD, Manning Gottlieb, Kinesso)
- Pitch the AI Impact Report as a white-label deliverable they present to clients
- Agency-reseller pricing: £8,000/mo for up to 10 client campaigns — agencies mark up to clients at £1,500–£3,500/client/mo
- Agencies create a recurring revenue model for Adgent without direct client sales overhead

### Phase 4 — Product-Led Expansion (Months 8–12)
- Clients on Quarterly Report tier shown a persistent "what you're leaving on the table" metric in the dashboard
- This metric — the Budget Efficiency Score gap — becomes the natural upsell trigger for the Real-Time Dashboard tier
- Target: 40% of Quarterly Report clients upgrade to Real-Time Dashboard within 6 months of first report

---

## 90-Day Build Sprint

| Days | Milestone |
|------|-----------|
| **1–10** | DSP impression log ingestion: TTD Log Level Data S3 pipeline + DV360 GCS pipeline → ClickHouse `dsp_impressions` table |
| **11–18** | Intent signal join: `url_intent_history` table (url, intent_tier, week) → impression-to-intent-tier JOIN query validated on sample data |
| **19–26** | Conversion pixel v2: extend existing Attribution Dashboard pixel with conversion_value field; test across 2 advertiser domains |
| **27–38** | ROAS decomposition engine: core SQL query (dsp_impressions × url_intent_history × advertiser_conversions); validate outputs match expected ranges |
| **39–48** | Budget efficiency score: optimal ROAS calculation via constrained optimisation (scipy); Budget Efficiency Score formula + worked example |
| **49–60** | AI Impact Report template: ReportGenerator class → structured dict → WeasyPrint PDF; report schema finalised; first draft rendered |
| **61–72** | Real-time dashboard: FastAPI endpoints for intent-tier ROAS, week-over-week trend, reallocation calculator; Celery async for report generation |
| **73–82** | Pilot setup with Advertiser 1: end-to-end test — impression log ingest → decomposition → first AI Impact Report delivered |
| **83–90** | Pilot setup with Advertiser 2: second pilot live; internal review of decomposition accuracy; case study data collection begins |
