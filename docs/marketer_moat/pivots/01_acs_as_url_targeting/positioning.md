# ACS as URL Targeting Intelligence — Marketer Positioning

> **For:** Co-founder / Business Strategy
> **Pivot:** The AI Citability Score (built for publishers to improve their content) flips into a programmatic targeting signal — telling media buyers exactly which publisher URLs to whitelist, prioritise, and bid premiums on.

---

## One-Line Pitch

"Stop guessing which URLs to whitelist. The AI Citability Score gives media buyers a data-derived ranking of every publisher URL by how heavily AI engines recommend it to in-market audiences — sorted by vertical, intent tier, and engine."

---

## The Problem

Programmatic URL targeting is one of the most time-consuming, imprecise tasks a trader does.

- **Whitelists are built on gut feel.** A trader managing a car brand campaign sits down, browses autocar.co.uk and carmagazine.co.uk, adds them to the whitelist — and that's it. There's no systematic signal telling them which URLs actually attract AI-driven, in-market audiences.
- **IAB categories are too broad.** "Automotive > Cars" contains 50,000 URLs. A trader can't manually evaluate them. They default to recognisable brand names, missing dozens of high-performing mid-tier publishers.
- **Brand safety tools tell you what to avoid, not what to prioritise.** IAS and DoubleVerify flag bad inventory. They have zero signal on which inventory attracts AI-intent audiences that are most likely to convert.
- **Contextual signals don't capture AI citation behaviour.** A page about electric cars might be excellent context. But if ChatGPT never cites it, the audience arriving there has no AI-intent quality premium. You can't tell the difference from IAB taxonomy alone.
- **The result:** traders overpay for low-quality contextual inventory and underspend on the URLs where AI is actively sending in-market buyers.

---

## Our Solution: ACS-Powered URL Targeting Catalogue

The same AI Citability Score used by publishers to measure their content performance becomes a **targeting filter for media buyers**:

**What traders get:**
- A searchable, filterable catalogue of publisher URLs ranked by ACS
- Filters: vertical (automotive, finance, travel), intent tier (transactional, commercial, informational), AI engine (ChatGPT, Gemini, Perplexity), geography, recency
- Export formats: CSV whitelist, The Trade Desk site list, DV360 targeting file, PubMatic publisher targeting
- Weekly refresh: the catalogue updates as new citation data arrives
- "ACS Whitelist Builder": set minimum ACS threshold + vertical → instant export of qualifying URLs

**Example output:**

```
UK Automotive — Commercial Intent — ACS Whitelist (min. ACS: 55)
Generated: 16 April 2026

URL                              ACS   Intent    Top Engine    Citations/wk
──────────────────────────────────────────────────────────────────────────
autocar.co.uk/electric-cars       82   Commercial  ChatGPT        340
carmagazine.co.uk/best-evs        77   Commercial  Gemini         280
topgear.com/car-reviews/evs       74   Commercial  ChatGPT        251
whatcar.com/best/electric          71   Commercial  Perplexity     198
autoexpress.co.uk/electric-cars   68   Commercial  ChatGPT        187
...47 more URLs above threshold
```

**One-click export** to DSP targeting format — replaces a manual process that takes a trader 2–3 hours per campaign.

---

## Why This Is a Distinct Marketer Product

The ACS was designed so publishers could ask: "How do I rank higher?"
The URL Targeting Catalogue asks: "Where are the audiences I should buy?"

Same underlying data. Completely different user. Different integration point (DSP whitelist vs publisher dashboard). Different pricing model.

The publisher sees their own score. The marketer sees everyone else's scores — an aggregated, ranked view across the publisher ecosystem. Publishers never get this cross-publisher view; only advertisers do.

---

## Target Customer

### Primary: Programmatic Trader / Campaign Manager
- At a media agency or in-house trading desk
- Manages URL targeting lists across multiple campaigns/clients
- Currently spends 2–4 hours per campaign building whitelists manually
- Evaluated on delivery, CPM efficiency, and ROAS — not analytical exploration
- Will adopt any tool that saves time AND improves campaign performance

### Secondary: Performance Marketing Director / Head of Programmatic
- Owns the targeting strategy across multiple campaigns
- Currently frustrated that traders default to the same 20 URL whitelists across every campaign
- Wants systematic, evidence-based targeting
- Will champion a tool that demonstrates a ROAS lift in a pilot

### Verticals to prioritise first:
1. Automotive (existing citation data depth)
2. Personal Finance (insurance, mortgages — high-value category)
3. Consumer Technology (electronics — heavy AI query volume)

---

## Why Now

- **Cookieless targeting has forced a reckoning.** Without third-party cookies, URL/contextual targeting is the fallback. Traders are now more dependent on URL whitelists than ever — making the quality of those lists critically important.
- **AI traffic to publisher sites is a new, unmeasured quality signal.** Before AI engines, all traffic was roughly equal. Now, pages with high AI citation rates attract a qualitatively different audience. This signal doesn't exist in any current targeting tool.
- **Traders are under pressure to prove ROAS.** A systematic URL targeting method that shows +X% ROAS vs gut-feel whitelists is a straightforward business case.

---

## Revenue Model

| Tier | Price | Included |
|------|-------|----------|
| **Starter** | £299/mo | Top 200 ACS URLs per vertical, weekly refresh, CSV export |
| **Pro** | £799/mo | Full catalogue (unlimited URLs), real-time refresh, all export formats, 5 verticals |
| **Enterprise** | £1,999+/mo | API access, custom vertical configuration, campaign performance tracking, dedicated CSM |
| **Agency Bundle** | £3,499/mo | Unlimited seats, 20 client profiles, white-label export |

**Also:** data licensing — sell ACS URL catalogue as a data feed to DSPs (The Trade Desk marketplace, DV360 Marketplace) at a CPM data fee (£0.20–0.50 CPM when targeting URLs from the catalogue).

---

## Competitive Landscape

| Tool | What it does | ACS Catalogue gap |
|------|-------------|-------------------|
| IAS / DoubleVerify | Brand safety URL exclusions | Tells you what to avoid; no quality signal |
| Peer39 / Oracle Contextual | IAB contextual URL classification | Topic-based only; no AI citation signal |
| Grapeshot (Oracle) | Keyword contextual targeting | Keyword-level, not URL-level quality |
| Similarweb / SEMrush | URL traffic and authority data | Traffic volume only; zero AI intent signal |
| Publisher direct lists | Publisher-provided URL packages | Self-reported; no independent quality verification |

**No tool ranks publisher URLs by AI citation quality and intent tier. This catalogue doesn't exist anywhere.**

---

## Moat

1. **Citation graph accumulation**: every week we run more LLM queries, more URLs get scored. The catalogue depth increases continuously — competitors can't retroactively build this.
2. **Cross-publisher view**: publishers see only their own ACS. Only we (and our advertiser customers) see the ranked view across the entire ecosystem.
3. **DSP integration stickiness**: once an agency imports our whitelist format into their DSP, they re-import weekly. Low-friction, high-retention workflow.

---

## Go-to-Market

### Phase 1 — Prove the signal (Months 1–2)
- Run a controlled test: campaigns using ACS-filtered whitelists vs standard agency whitelists
- Measure ROAS differential. Target: +25% ROAS on ACS-targeted campaigns
- Use test data to build the sales case

### Phase 2 — Agency trading desk outreach (Months 2–5)
- Direct outreach to programmatic directors at top 10 UK agencies
- Free 30-day pilot: import their current whitelists, score them with ACS, show the gaps
- "Your current whitelist has an average ACS of 41. Our recommended list averages 68."

### Phase 3 — DSP marketplace listing (Months 5–9)
- List as a data provider in The Trade Desk Data Marketplace and DV360 Data Partner centre
- CPM-based data fee: advertisers pay per impression when using ACS-filtered targeting
- This creates passive revenue at scale without direct sales effort

---

## 90-Day Build Sprint

| Days | Milestone |
|------|-----------|
| 1–15 | Build URL catalogue API: `/v1/urls?vertical=automotive&intent=commercial&min_acs=55&geo=GB` |
| 16–25 | Export formatters: CSV, TTD site list JSON, DV360 placement list format |
| 26–40 | Trader-facing UI: searchable catalogue, filter panel, export button |
| 41–55 | Pilot with 2 agency trading desks; A/B test ACS whitelist vs standard |
| 56–70 | Campaign performance tracking: import DSP ROAS data, compare to ACS score |
| 71–90 | TTD/DV360 data marketplace application |
