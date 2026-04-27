# M4 — AI Intent Bid Automation Library: Marketer Positioning

> **For:** Co-founder / Business Strategy
> **Product:** Adgent builds a pre-built, open-core library of bid automation rules for programmatic campaigns — specifically engineered for AI-intent signals. Analogous to what Prebid.js did for header bidding: a community of shared, tested bid logic that any trading desk can deploy without writing custom algorithms from scratch.

---

## One-Line Pitch

"Pre-built bid automation rules for AI-intent signals — ready to deploy in The Trade Desk or DV360 custom bidding in under a day."

---

## The Problem

TTD and DV360 custom bidding is one of the most powerful levers available to a performance programmatic buyer. It allows a trading desk to write their own bidding algorithm — moving bids based on any signal they have access to, in any combination they choose.

In theory, this means any buyer with access to Adgent's AI intent signal in the bid stream should already be using it to adjust bids. In practice, almost nobody is — for three compounding reasons:

**1. Custom bidding requires data science skills most trading desks don't have.**
Writing a valid TTD custom bidding script requires JavaScript fluency, understanding of the signal API, and the ability to tune multiplier parameters against live campaign data. The majority of programmatic traders — even sophisticated ones — don't have this on their team. A head of biddable media at a mid-size agency is not writing JavaScript. Their platform engineers are busy. The rule never gets written.

**2. Standard optimisation goals paper over signal variation.**
Most campaigns run against tCPA or ROAS targets set at campaign or line-item level. These smoothing goals treat a transactional-intent AI impression identically to an informational one. The platform optimises toward aggregate performance, never exploiting the within-campaign variation in intent quality. The AI intent signal — already in the bid stream via Adgent publisher tags — is effectively invisible to the bidding algorithm.

**3. No one has pre-packaged the bid rules to use it.**
The AI intent signal is available in the bid stream through Adgent-tagged publisher inventory. The signal infrastructure exists. The custom bidding API exists. What does not exist is a ready-to-deploy catalogue of validated bid rules that a trading desk can import and configure without a data science engagement. Every buyer who wants to use AI intent in bidding is currently starting from zero.

The result: a genuinely differentiated signal sits unused in the bid stream because the translation layer — rules that turn signal values into bid multipliers — doesn't exist as a distributable product.

---

## Our Solution

**Adgent Bid Automation Library** — a catalogue of tested, deployable bid rules, pre-built for Adgent's AI intent signal and compatible with TTD and DV360 custom bidding script formats.

This is to custom bidding what Prebid.js is to header bidding: a community asset. Rules are open-core — the logic is visible and inspectable on GitHub; the signal data that powers them requires an Adgent subscription. Trading desks get the rules free; they pay for the signal.

Marketers can browse the catalogue, configure rule parameters via JSON, preview the generated script, and deploy to a linked DSP account in one click from the Adgent dashboard. No data science engagement required. No custom script writing. The rule is live in the campaign within 24 hours.

---

## Bid Rule Catalogue

Six rules at launch, covering the full range of use cases from basic intent-tiered multipliers to advanced composite scoring and competitive defence:

| # | Rule Name | Input Signals | Core Mechanism | Expected ROAS Lift | Complexity |
|---|-----------|--------------|----------------|--------------------|------------|
| 1 | **AI Intent Tier Multiplier** | `intent_tier` | Multiply bids by intent tier: Transactional=3.5x, Commercial=2.0x, Informational=1.0x | +28–38% | Low |
| 2 | **ACS-Weighted Bidding** | `acs_score` (URL-level) | Weight bids by the ACS score of the publisher URL; higher ACS = proportionally higher bid | +15–22% | Low |
| 3 | **Trend Momentum Bidding** | `velocity_index` | Increase bids when AI query velocity for the vertical is above 7-day baseline; scale down when trending cold | +12–18% | Medium |
| 4 | **Publisher Citation Quality Bid Floor** | `acs_score` | Never bid below £X CPM on URLs with ACS above threshold; protects access to premium AI-cited inventory | Retention metric | Low |
| 5 | **Composite Intent Score Bid** | `intent_tier` + `acs_score` + `velocity_index` | Normalise three signals into a single composite multiplier; most powerful, most configurable | +40–55% | High |
| 6 | **Defensive Bidding** | `competitor_sov_delta` | Raise bids aggressively when competitor share-of-voice in AI results is rising; protects category presence | SOV retention | Medium |

### Rule Standard: What Each Rule Ships With

Every rule in the library ships with:
- **Documentation:** plain-language explanation of the bidding logic, signal inputs, expected behaviour, and known failure modes
- **Configuration schema:** JSON parameters file that controls multipliers, floors, caps, and thresholds — no code editing required
- **TTD script output:** valid TTD custom bidding JavaScript, auto-generated from the rule configuration
- **DV360 script output:** equivalent DV360 custom bidding format, generated from the same configuration
- **Pilot performance data:** ROAS lift vs baseline from pilot campaign(s), broken out by vertical and intent tier
- **Recommended starting parameters:** sensible defaults per vertical (automotive, finance, travel) so buyers aren't starting blind

---

## Target Customer

### Primary: Performance Programmatic Trader at an Agency or In-House Desk
- Uses TTD or DV360 as their primary DSP
- Has access to custom bidding features but rarely uses them — no in-house script capability
- Responsible for ROAS or CPA performance on performance campaigns
- Will test any tactic with a credible ROAS lift claim if it can be deployed without a development sprint

### Secondary: In-House Trading Desk at a Brand
- Sophisticated enough to run custom bidding but doesn't have dedicated signal infrastructure
- Has brand-safe publisher relationships and wants to maximise value from AI-cited inventory
- Evaluates signal providers quarterly — adding a new signal to their bidding stack is a routine procurement decision

### Tertiary: Tech-Savvy Agency Programmatic Lead
- Runs the programmatic practice at a performance-focused agency
- Wants differentiated capability to package and sell to clients as proprietary methodology
- Will licence the library and white-label the rules approach as their own workflow

**Priority verticals for initial rules:** Automotive (deepest Adgent citation graph, clearest intent tiers), Personal Finance (highest CPM value, sharpest intent signal gradient), and Travel (strong seasonal velocity signal for Trend Momentum rule).

---

## Why Now

**Custom bidding adoption is growing but tooling is lagging.** TTD and DV360 have aggressively promoted custom bidding as a differentiator over the last 18 months. Trading desk teams know they should be using it. The blocker is tooling and pre-built logic — not willingness.

**AI intent is live in the bid stream.** Adgent publisher tags are active on growing numbers of publisher pages. The signal is already available at bid time. A bid rule library is the fastest path from signal availability to revenue on that signal.

**The Prebid.js analogy is understood by this audience.** Programmatic traders know Prebid.js. They understand an open-core library model. The positioning requires no education about the category — only about the signal quality.

**No competitor has pre-packaged AI intent bid rules.** Signal providers (contextual data, cookie-based intent) sell signal feeds. None of them ship the rules that convert those signals into bid multipliers. This is an unclaimed distribution channel.

---

## Revenue Model

| Tier | Price | What's Included | Target Customer |
|------|-------|----------------|----------------|
| **Library + Signal Feed** | £299/mo | Full rule catalogue access, Adgent signal API subscription (required to run any rule), TTD + DV360 script generation, dashboard deploy feature | In-house trading desks and agency programmatic teams |
| **Library + Vertical Playbook** | £799/mo | Everything in base tier, plus: pre-configured recommended rule parameters per vertical (automotive, finance, travel), quarterly rule performance reports, priority support | Performance-focused agencies managing multi-vertical spend |
| **Enterprise** | Custom | Everything above, plus: white-label script output, custom rule development, SLA on signal API uptime, dedicated account management | Large in-house trading desks and holding-company agency groups |

**Revenue model rationale:** The rules themselves are free on GitHub. This removes the "why should I pay for open source logic" objection. The payment is for the signal subscription (Adgent's core product) plus the deployment infrastructure (dashboard deploy, script generation). The library is the acquisition channel; the signal subscription is the revenue engine.

---

## Competitive Landscape

| Competitor | What They Offer | AI Intent Signal | Custom Bid Rules | Deployable Library |
|-----------|----------------|-----------------|-----------------|-------------------|
| **The Trade Desk (built-in)** | Koa AI bidding optimisation | No AI intent data | No | No |
| **DV360 (built-in)** | Smart Bidding (Google signals only) | No AI intent data | No | No |
| **Scope3 / GreenBidder** | Carbon/attention-weighted bidding | No | Rules for attention signals | No |
| **Adelaide (AU Score)** | Attention-based bid multipliers | No | Attention signal only | No |
| **IAS / DoubleVerify** | Brand safety/viewability bid factors | No AI intent | Brand safety rules only | No |
| **Adgent Bid Library** | AI intent + ACS + velocity bid rules | **Yes — core product** | **Yes — full catalogue** | **Yes — GitHub + dashboard** |

**The gap:** No existing signal provider or DSP ships pre-built bid rules for AI intent. The category does not exist yet.

---

## Moat

The bid rules themselves are not the moat. A competitor can read Rule 1 on GitHub and understand the multiplier logic in five minutes.

The moat is the signal that powers the rules.

**The AI intent signal cannot be replicated without publisher distribution.** Adgent's `intent_tier` and `acs_score` inputs come from Adgent's publisher tag network and proprietary citation graph — built from two years of real LLM query data across verticals. A competitor building an alternative signal starts 18 months behind on citation data density, and faces the publisher acquisition challenge Adgent has already solved.

**The ACS score requires the full 7-component scoring algorithm.** Publisher URL-level ACS — one of the key bid inputs for Rules 2, 4, and 5 — is computed from Adgent's citation graph. A substitute ACS signal doesn't exist anywhere else.

**Rules improve with data.** Rule performance is tracked per campaign in the `rule_performance_log` table. Over time, Adgent will have the largest dataset of AI intent bid rule performance across verticals — which informs recommended starting parameters and makes Adgent's vertical playbooks progressively more accurate.

**Open-core creates community stickiness.** Once a trading desk is running their campaigns on Adgent bid rules — tracked in their DSP, referenced in their reporting templates — switching away means rebuilding their bidding approach from scratch.

---

## Go-to-Market

### Phase 1 — Signal → Rules (Months 1–2)
- Build Rule 1 (Intent Tier Multiplier) in TTD format, with clean documentation and JSON config
- Pilot with 3 trading desks (1 automotive, 1 finance, 1 travel) — free signal access for 30 days in exchange for performance data sharing
- Instrument the `rule_performance_log` table to capture ROAS by rule vs baseline from day one

### Phase 2 — Library Launch (Months 3–4)
- Publish GitHub repo with Rules 1–3 (Intent Tier Multiplier, ACS-Weighted, Composite)
- Build dashboard deploy feature: select rule → configure parameters → deploy to linked DSP
- Launch DV360 script generator alongside TTD (parity at launch)
- Announce library publicly; outreach to TTD and DV360 certified partner programmes

### Phase 3 — Community + Catalogue (Months 5–9)
- Add Rules 4–6 (Bid Floor, Trend Momentum, Defensive Bidding)
- Open GitHub Issues for community rule requests
- Publish first vertical playbook (Automotive): recommended rule parameters backed by pilot data
- Target: 50 trading desks running at least one Adgent bid rule in live campaigns

---

## 90-Day Build Sprint

| Days | Milestone |
|------|-----------|
| 1–10 | Define `BidRule` base class (Python), `to_ttd_script()` and `to_dv360_script()` interface; design JSON config schema |
| 11–20 | Implement Rule 1 (Intent Tier Multiplier): Python class, TTD script generator, unit tests; validate against TTD custom bidding API |
| 21–30 | Implement Rule 2 (ACS-Weighted Bidding): Python class, script generators, unit tests; integrate with ACS URL catalogue endpoint |
| 31–40 | Implement Rule 5 (Composite Intent Score): Python class, composite score normalisation, script generators, unit tests |
| 41–50 | Build dashboard deploy feature: rule browser UI, JSON parameter editor, linked DSP account connector, deploy CTA |
| 51–60 | Publish GitHub repo: Rules 1, 2, 5 with documentation, README, config schema examples, and `CONTRIBUTING.md` |
| 61–75 | Pilot with 3 trading desks: live rule deployment, rule_performance_log instrumentation, ROAS tracking |
| 76–90 | First pilot performance report: ROAS lift vs baseline per rule per vertical; use data to set recommended starting parameters for vertical playbooks |
