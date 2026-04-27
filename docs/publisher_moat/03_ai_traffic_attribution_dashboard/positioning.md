# AI Traffic Attribution Dashboard — Positioning & Business Strategy

> **For:** Co-founder / Business Strategy
> **Idea:** A lightweight analytics layer that tells publishers what Google Analytics cannot — how much of their traffic, engagement, and ad revenue is driven by AI citations — and benchmarks them against category peers.

---

## One-Line Pitch

"The analytics dashboard that finally answers: how much of your traffic comes from AI, which pages does ChatGPT recommend you for, and what is that audience actually worth to advertisers?"

---

## The Problem

Publishers are making strategic content and monetisation decisions with a critical blind spot: they cannot see their AI-driven traffic.

- **AI engines strip referrer headers.** ChatGPT, Claude, and others often send traffic as `(direct)` in Google Analytics. A publisher seeing "30% direct" may actually have 15% AI-driven traffic hiding inside that bucket.
- **No analytics tool differentiates AI referral sessions.** Google Analytics 4, Adobe Analytics, Chartbeat, Parse.ly — none have a native "AI-driven session" dimension. It's analytically invisible.
- **The gap is material and growing.** SimilarWeb data shows AI referral growing 3x YoY in categories like automotive, finance, and technology. Publishers cannot manage what they cannot measure.
- **Revenue attribution is completely missing.** Publishers cannot answer: "What % of my programmatic ad revenue comes from AI-driven sessions?" This number is critical as AI traffic grows — if it's high-value, they should be charging advertisers more (Floor Price API, Idea 2). If it's low-value, they need to understand why.
- **No competitive benchmarking exists.** A publisher doesn't know if their 12% AI traffic share is good or bad without a category benchmark.

---

## Our Solution

A lightweight analytics product — a JS tag + server-side pipeline + dashboard — that:

1. **Identifies AI-driven sessions** using multi-signal detection: referrer domain matching, UTM parameters, browser patterns, URL fragment analysis
2. **Attributes each AI session to an inferred query + intent tier** using our citation graph
3. **Measures the revenue value** of AI sessions vs non-AI sessions (joins with ad server logs)
4. **Benchmarks the publisher** against category peers ("Your automotive AI traffic is 12%; category average is 19%")
5. **Surfaces actionable insights**: "Your /electric-cars section gets 40% AI traffic but your /news section gets only 2%"

**The dashboard becomes the publisher's new weekly ritual** — like Chartbeat for AI traffic.

---

## Why This Is the Right First Product

The Attribution Dashboard has a unique strategic advantage over the other ideas: it is the **lowest-friction entry point** that creates the **most data collection opportunity**.

- Simple JS tag integration (5 minutes, no ad stack changes)
- Free tier creates viral distribution across the publisher ecosystem
- Every publisher who installs it gives us data to improve scores, multipliers, and content briefs
- Dashboard users naturally discover: "My AI traffic is high but my floor prices haven't moved" → upgrade path to Floor Price API
- "My pages with high AI traffic aren't ranked well on ACS" → upgrade path to AI Citability Score

**The Attribution Dashboard is the flywheel entry point for the entire platform.**

---

## Target Customer

### Primary Buyer
**Head of Audience / Analytics Manager** at a publisher with 500K–50M monthly visits.

- Responsible for traffic reporting to editorial and commercial teams
- Already uses GA4, Chartbeat, or Parse.ly for daily analytics
- Key pain point: explaining to the sales team why direct traffic is growing but organic is flat — they suspect AI but can't prove it
- Measure of success: can pull an "AI traffic contribution report" for the monthly all-hands

### Secondary Buyer
**VP Digital / CTO**

- Making platform investment decisions: should we invest in AEO? Should we hire an AI content specialist?
- Needs data to justify the decision — the dashboard provides it
- Will present AI traffic data at board level

### Smallest viable target
- Any publisher with >500K monthly visits in English-language content
- UK and US focus initially; expand to EU (requires localisation of LLM list)

---

## Why Now

- **GA4 migration created analytics fatigue** — publishers are already looking at alternative analytics tools. An AI-native dashboard fills a genuine gap.
- **Publishers need AI traffic evidence for commercial conversations.** "Our pages attract AI-recommended audiences" is becoming a selling point to advertisers. You need data to back that claim.
- **The cookie deprecation story** makes first-party audience measurement more valuable. This dashboard is a first-party signal, not third-party.
- **No one has shipped this yet.** There is no "AI traffic analytics" category product. We define it.

---

## Revenue Model

| Tier | Price | Included | Target |
|------|-------|----------|--------|
| **Free** | $0/mo | AI traffic %, top 5 AI-cited pages, weekly email digest, up to 1M monthly pageviews | Self-serve adoption, email capture |
| **Pro** | $499/mo | Full intent breakdown, revenue attribution (requires GAM/DFP access), 5 competitor benchmarks, 3 seats, up to 50M pageviews | Mid-size publishers |
| **Enterprise** | $1,999+/mo | Unlimited pageviews, full team, API export, white-label, SSO, real-time (vs daily) dashboard | Large publishers, media groups |
| **Agency** | $299/publisher/mo | Portfolio management for agencies with 10+ publisher clients | Digital publishing agencies |

**Year 1 target:** 500 free installs (data + distribution), 100 Pro ($599K ARR), 10 Enterprise ($240K ARR) = **~$840K ARR**

**Path to $5M ARR:** 1,000 Pro + 50 Enterprise — achievable by Month 18 with organic distribution from free tier.

---

## Upsell Architecture

The Attribution Dashboard is the front door. The full platform journey is:

```
[Free: Dashboard] 
       ↓ "Your AI traffic is growing but floors aren't"
[Floor Price API] → immediate revenue lift
       ↓ "Your best AI pages have ACS of only 34"
[AI Citability Score] → content improvement
       ↓ "Write this AEO brief for your next article"
[AEO Content Briefs] → content creation workflow
       ↓ "Join our premium AI intent supply network"
[Publisher AI Supply Bundle] → premium CPMs
```

Each product solves the next pain revealed by the previous one.

---

## Competitive Landscape

| Tool | Overlap | Gap |
|------|---------|-----|
| Google Analytics 4 | Traffic analytics | No AI engine dimension; referrer attribution broken |
| Chartbeat | Real-time publisher analytics | No AI detection; no intent classification |
| Parse.ly | Content analytics with SEO integration | No AI referral; no intent layer |
| SimilarWeb | AI traffic estimates at domain level | Estimated, not actual; no page-level; no intent |
| Profound.io / Otterly.ai | Brand mentions in AI | Publisher-facing version doesn't exist |

**None of these can tell a publisher: "Your automotive reviews section gets 34% AI-driven traffic with 71% commercial intent." We can.**

---

## Our Moat

1. **Citation graph enables intent attribution**: no generic analytics tool can tell you the intent behind an AI session because they don't have the citation data. We do.
2. **Data from publishers improves our scoring models**: the more publishers install the tag, the better our citation graph becomes (they send us their actual AI traffic patterns).
3. **Benchmark database**: with 100+ publishers instrumented, our category benchmarks become genuinely valuable — publishers pay for peer comparison data.
4. **Integration lock-in**: publishers add the tag to their CMS template. It runs on every page indefinitely. Low churn, passive data collection.

---

## Go-to-Market

### Phase 1 — Self-Serve Free Tier (Months 1–3)
- Build free tier: domain-level AI traffic %, top cited pages, weekly email
- Launch landing page: "Find out your AI traffic % in 60 seconds — free forever"
- Publish "State of AI Publisher Traffic: UK Automotive 2026" report with aggregate data
- Target: 200 free installs, 20 Pro conversions

### Phase 2 — Sales-Assisted Pro (Months 3–6)
- Outbound to Head of Digital / Analytics teams at top 200 UK publishers
- Demo: "We already see you're getting 14% AI traffic — here's what you're missing"
- Target: 100 Pro subscribers

### Phase 3 — Platform Upsell (Months 6–12)
- Pro users with high AI traffic: pitch Floor Price API (direct revenue impact)
- Users who see low ACS for high-AI-traffic pages: pitch Content Briefs
- Target: 30% of Pro users upgrade to a second product within 6 months

---

## Risks & Mitigations

| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| AI engines start blocking referrer tracking | Medium | Multi-signal detection + probabilistic inference; keep updating detection methods |
| Publishers already have too many analytics tags | Medium | Async, non-blocking JS; <1KB impact on page performance |
| GDPR / cookie consent issues | Medium | Tag collects no PII; session-level, not user-level; GDPR-compliant by design |
| Google builds this natively into GA4 | Medium (18-24mo) | By then we have 500+ publishers and richer intent layer Google can't replicate |
| Free tier never converts to Pro | Low-Medium | Enforce pageview limit rigorously; revenue attribution is the Pro-only hook |

---

## 90-Day Build Sprint

| Days | Milestone |
|------|-----------|
| 1–10 | JS tag v1: AI referrer detection + beacon to collection endpoint |
| 11–20 | ClickHouse ingest + basic aggregation queries |
| 21–30 | Dashboard MVP: AI traffic %, top pages, weekly trend. Internal test on own domains. |
| 31–45 | Free tier public launch: self-serve onboarding, email capture |
| 46–60 | Revenue attribution: GAM log ingestion, session-to-revenue join |
| 61–75 | Competitor benchmarking: aggregate category stats, anonymised comparison |
| 76–90 | Pro tier paywall: billing, seat management, API export |
