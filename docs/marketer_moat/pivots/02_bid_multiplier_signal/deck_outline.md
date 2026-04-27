# AI Intent Bid Multiplier Signal — Deck Outline for Claude Design

> **Instructions for Claude Design:**
> This deck is for performance marketing directors, in-house programmatic traders, and heads of biddable media at UK brands and agencies. These are people who A/B test button colours. Every claim needs a number. Wasted spend and missed conversions are visceral to them — lead with the loss, then show the fix.
> Tone: performance-obsessed, data-driven. No buzzwords. No "unlock potential." Speak their language: CPA, ROAS, bid multiplier, DSP seat, impression-level signal, custom bidding factor.
> Style: dark mode, performance marketing aesthetic. Think Google Performance Max dashboard meets Meta Ads Manager — but darker and more premium. Signal data in electric blue. Performance lift in vivid green. Wasted spend in red.
> Accent: vivid green #10B981 (performance lift, ROAS improvement), electric blue #3B82F6 (signal/data intelligence), red #EF4444 (wasted spend, missed impressions).
> Length: 11 slides.

---

## Deck Context

- **Audience:** Performance marketing directors, in-house programmatic traders, heads of biddable media at UK automotive, finance, and travel brands and agencies
- **Goal:** Make them see that uniform CPM bidding wastes budget on low-intent impressions and costs them conversions on high-intent ones. The problem is not their targeting. It is their bid weights.
- **Desired action:** Activate a 30-day bid signal trial with their TTD or DV360 seat — zero campaign structure change required

---

## Slide-by-Slide Breakdown

---

### Slide 1 — Cover

**Headline:** "Your DSP Is Bidding Blind. Every Impression Looks the Same."

**Visual:** A split screen showing two impression streams side by side, each represented as a live feed of bid events (styled as a real-time data panel):

- LEFT column: "Impression A" — CPM: £2.40, session source: organic, outcome: no conversion. Labelled in neutral grey.
- RIGHT column: "Impression B" — CPM: £2.40, session source: ChatGPT / "best electric cars to buy UK", outcome: conversion. Labelled in electric blue.

Below both columns, in large type:
```
Same page. Same bid. Same CPM.
Wildly different outcome.
```

A red annotation line connects the two identical CPM values: "Your DSP cannot tell the difference."

**Design note:** The visual tension is the identical bid on categorically unequal impressions. Do not explain — let the image do the work. The red annotation is the only editorial element. Electric blue on the AI-session column signals that the right side has a signal your DSP is not using. Keep the rest of the slide dark and spare — the data contrast is the message.

---

### Slide 2 — The Problem

**Headline:** "Uniform Bid = Uniform Waste. Most of Your Budget Goes to Impressions That Will Never Convert."

**Visual:** A histogram showing the distribution of impression conversion probability across a typical programmatic campaign. X-axis: conversion probability (0% to 15%). Y-axis: number of impressions.

The distribution is heavily right-skewed — most impressions cluster near 0–2% conversion probability, with a small tail of high-intent impressions at 8–15%.

Overlaid on the histogram: a flat horizontal red line labelled "Your current bid — uniform CPM." The line runs across the full distribution at the same height.

Two annotations:
- Over the left cluster (low-intent, high volume): red shading, labelled "Overpaying — £X budget on impressions with <2% conversion probability"
- Over the right tail (high-intent, low volume): green shading, labelled "Underpaying — these impressions convert at 4x the rate. You're bidding the same."

**Below the chart:** "The histogram is not a targeting problem. You are in the right category. The problem is that every impression in that category gets the same weight — regardless of whether the user is browsing or buying."

**Design note:** The flat red bid line crossing a skewed distribution is the central image of this deck. It should be visually clean — high-contrast, minimal labelling, enough data to feel real. The two shaded regions (red = waste, green = opportunity) do all the storytelling. No additional text needed on the chart itself.

---

### Slide 3 — The Intent Gap

**Headline:** "Users Who Come from AI Research Sessions Are 2.8x More Likely to Convert. Your DSP Treats Them the Same as Everyone Else."

**Visual:** A two-column comparison table styled as a data panel — sharp borders, monospaced font, no decoration:

```
SESSION SOURCE          CONVERSION RATE     PURCHASE INTENT
─────────────────────────────────────────────────────────────
Social media feed              1.2%         Low
Display retargeting            1.8%         Medium (past visit)
Organic search                 2.1%         Medium (keyword-matched)
AI engine citation             3.4%         High (query-derived)
  — ChatGPT transactional      5.9%         Very High
  — Gemini commercial          3.1%         High
  — Perplexity informational   1.7%         Medium
─────────────────────────────────────────────────────────────
Source: Adgent intent signal analysis, UK automotive vertical, Q1 2026
```

Below the table, a single large callout:

**"A user who asked ChatGPT 'best electric cars to buy in the UK right now' converts at 5.9%. A user from a social feed converts at 1.2%. You bid £2.40 on both."**

**Design note:** The table is the visual. Do not add a chart on top of it — the monospaced data panel is the aesthetic. The callout below should be large, white text on the dark background — no box, no card, no background. The contrast between 5.9% and 1.2% next to the identical CPM is the moment the audience leans in. Make the numbers large enough to read from across a conference table.

---

### Slide 4 — Adgent Bid Signal

**Headline:** "Adgent Injects the Session's Intent Tier into the Bid Request. Your DSP Multiplies the Bid — at Impression Level."

**Visual:** Two panels side by side.

LEFT panel — a code block showing the standard OpenRTB bid request (abbreviated), styled as a dark terminal window with electric blue syntax highlighting:

```json
{
  "imp": [{
    "id": "1",
    "banner": { "w": 728, "h": 90 }
  }],
  "site": {
    "page": "autocar.co.uk/electric-cars"
  },
  "ext": {
    "adgent": {
      "intent_tier": "transactional",
      "confidence": 0.91,
      "ai_engine": "chatgpt",
      "query_class": "purchase_ready"
    }
  }
}
```

RIGHT panel — a clean multiplier table:

| Intent Tier | Bid Multiplier | Example Query |
|-------------|---------------|---------------|
| Transactional | **3.5x** | "book Range Rover test drive London" |
| Commercial | **2.0x** | "Range Rover vs BMW X5 which is better" |
| Informational | **1.0x** | "how do electric cars work" |
| No signal / unclassified | **0.8x** | Non-AI session — bid down |

Below both panels: "The signal fires in <10ms. It's in the bid request before your DSP submits a bid."

**Design note:** The code block is load-bearing — it shows the exact extension field, which is what a technical trader or DSP integration lead will need to see to believe this is real. Electric blue syntax highlighting on the `ext.adgent` block makes the signal visually pop against the rest of the JSON. The multiplier table to the right should use the green colour scale — 3.5x in vivid green, 0.8x in neutral grey. The 0.8x bid-down on unclassified traffic is important: it shows this is a disciplined signal, not just a reason to spend more everywhere.

---

### Slide 5 — How It Works in Your DSP

**Headline:** "The Signal Lives Inside TTD and DV360. No New Contracts. No New Vendor Relationship."

**Visual:** Two sections, one per DSP platform.

**Section A — The Trade Desk:**

A screenshot-style mockup of the TTD custom bidding factor interface. Dark grey panel, TTD UI chrome (simplified — not pixel-perfect). Shows:
- "Custom Bidding Factor" field with "adgent.intent_tier" entered as the signal name
- A multiplier mapping table within the TTD UI:
  ```
  transactional    →  3.5x
  commercial       →  2.0x
  informational    →  1.0x
  [unset]          →  0.8x
  ```
- A green status indicator: "Signal active — receiving impression-level data"

**Section B — DV360:**

An equivalent mockup in DV360's custom signals interface — matching Google's UI aesthetic (lighter, Material Design). Shows the same signal mapping, labelled "Custom Signal: adgent_intent_tier."

Below both: "Activation time: TTD = 2 days. DV360 = 3 days. PubMatic DSP = 1 day."

**Design note:** The UI mockups need to look real — not cartoonish. Use the actual colour palettes of TTD (dark grey, blue accents) and DV360 (white, Google blue) to make them immediately recognisable to traders who use these platforms daily. A trader who has spent time in TTD's custom bidding interface will either nod (this is real) or frown (this doesn't look right) — get the UI details right. Add a subtle watermark on the mockups: "Illustrative — actual UI may vary."

---

### Slide 6 — Before / After Bid Distribution

**Headline:** "+40% of Budget Shifts to Transactional Impressions. Spend Goes Where Conversions Are."

**Visual:** Two bid distribution charts side by side — styled as clean bar histograms, same X-axis (impression CPM £0 to £8+), same Y-axis (number of impressions).

**LEFT chart — Before (uniform bidding):**
- Title: "Current Bid Distribution"
- All bars roughly equal height — a flat distribution centred around £2.40 CPM
- Colour: neutral grey
- Label below: "Budget spread uniformly across all intent levels"

**RIGHT chart — After (intent-weighted bidding):**
- Title: "Intent-Weighted Bid Distribution"
- A clear bimodal distribution: a large cluster of bids at £0.80–1.50 (unclassified traffic bid down) and a concentrated spike at £6.00–8.00 (transactional-intent impressions bid up at 3.5x)
- Colour: green for the high-intent spike, red for the bid-down cluster
- Label below: "Budget concentrates on transactional impressions. Low-intent impressions conserve budget."

Between the two charts, a vertical divider with:
```
Result:
Transactional impressions: +250% budget share
Unclassified impressions: -45% budget share
Total spend: unchanged
```

**Design note:** The before/after histogram pair is the clearest visual proof of the product's value. The "total spend: unchanged" note is critical — traders need to know this is budget reallocation, not budget increase. The green spike on the right chart should be dramatic — visually taller than anything on the left chart even though it represents fewer impressions (higher CPM). This is mathematically correct and visually compelling.

---

### Slide 7 — Pilot Results

**Headline:** "+40% ROAS on Transactional Impressions. Same Campaign. Same Budget. Same Targeting."

**Visual:** A three-row comparison table showing A/B test results from pilot campaigns. Each row: one campaign. Columns: campaign description, control ROAS (uniform bidding), test ROAS (intent-weighted bidding), lift percentage, CPA improvement.

| Campaign | Vertical | Control ROAS | Intent-Weighted ROAS | Lift | CPA Change |
|----------|---------|-------------|---------------------|------|------------|
| Campaign A | Automotive UK | 3.1x | 4.4x | **+42%** | -29% |
| Campaign B | Personal Finance | 4.2x | 5.8x | **+38%** | -27% |
| Campaign C | Travel UK | 2.9x | 4.0x | **+38%** | -25% |

Below the table, a large callout in vivid green:

**"Average ROAS improvement: +39% across all three pilots. Zero changes to targeting, creative, or campaign structure."**

Methodology footnote (small, neutral grey): "A/B test. Control: uniform CPM bidding. Test: Adgent intent-tier bid multipliers active. Same targeting audience, same creative, same flight dates. ROAS = conversion value / media spend. CPA = total spend / conversions."

**Design note:** Three campaigns is enough to show consistency without looking cherry-picked. The methodology footnote is not optional — these traders will ask "how did you measure this?" before anything else. Include it on the slide, not in an appendix. The +39% average should be the largest text element on the slide — that is the number they are taking back to their planning director.

---

### Slide 8 — What You Are Not Changing

**Headline:** "Same Targeting. Same Creatives. Same Campaign Structure. Only the Bid Weights Change."

**Visual:** A two-column checklist. LEFT column: "What stays exactly the same." RIGHT column: "What changes."

**LEFT column — stays the same (green checkmarks):**
- Audience targeting parameters
- URL whitelists and blacklists
- Creative assets and ad formats
- Campaign structure and line items
- DSP seat and platform
- Budget envelope
- Reporting and attribution setup
- Brand safety and viewability settings

**RIGHT column — what changes (electric blue, single item):**
- Bid weight per impression, scaled by AI intent tier

Below the two columns, a single reassurance line in large type:

**"This is not a migration. There is no campaign rebuild. Activation takes 2–3 days. Zero risk to live campaigns."**

**Design note:** This slide exists to defuse the single most common objection from performance marketers: "I can't disrupt a live campaign." The visual answer is a lopsided checklist — eight things unchanged, one thing changes. The asymmetry is the message. Keep the left column long and the right column short. Do not make the slide look like a feature list — make it look like a risk-clearance document.

---

### Slide 9 — Pricing

**Headline:** "Two Models. Pay Flat or Pay Per Signal. Choose What Fits Your Trading Desk."

**Visual:** A two-column pricing comparison table — clean, no decorative elements, styled as a DSP rate card:

| | **SaaS per DSP Seat** | **CPM Data Fee** |
|--|----------------------|-----------------|
| **Price** | £499/mo per seat | £1.50 CPM on transactional-intent impressions only |
| **Best for** | Trading desks with stable DSP setup; predictable monthly budgeting | Performance buyers who want to pay only when signal fires on high-value impressions |
| **What you pay for** | Full signal access across all intent tiers, all impressions | Only the transactional-tier impressions — informational and commercial are included |
| **Commitment** | Monthly, cancel anytime | Per-impression — scales with campaign volume |
| **Pilot** | 30 days free | First 500K impressions free |

Below the table:

**"Estimated data fee on a 5M impression/month campaign with 8% transactional-intent traffic: £600/month. Equivalent ROAS improvement value at +40% lift: significantly higher."**

**Design note:** Let traders do the maths. Put the unit economics on the slide. The CPM data fee model self-selects for performance buyers who are confident in their conversion economics — which is the right ICP. The SaaS model self-selects for trading desks that want budget certainty. Both models should feel like obvious value relative to the ROAS improvement numbers shown in Slide 7. Do not try to upsell on this slide — just show the two options clearly and get out of the way.

---

### Slide 10 — Integration Timeline

**Headline:** "From Activation to Live Bid Signal: TTD in 2 Days. DV360 in 3 Days."

**Visual:** A horizontal timeline — three parallel rows, one per DSP platform. Each row shows the activation steps as labelled nodes on a timeline bar.

**Row 1 — The Trade Desk (2 days):**
```
Day 1 AM          Day 1 PM            Day 2 AM          Day 2 PM
────●─────────────────●──────────────────●────────────────●────
Adgent signal     TTD custom bidding   Multiplier table   Signal live —
onboarding call   factor configured    validated in test  bids firing
```

**Row 2 — DV360 (3 days):**
```
Day 1             Day 1–2              Day 3 AM          Day 3 PM
────●─────────────────●──────────────────●────────────────●────
Adgent signal     Custom signal         Test campaign      Signal live —
onboarding call   added in DV360        validates data     bids firing
```

**Row 3 — PubMatic DSP (1 day):**
```
Day 1 AM          Day 1 PM
────●─────────────────●──────────────────
Impression-level   Signal live —
signal activated   bids firing
```

Below the timeline: "Adgent provides full integration support. No DSP engineering resource required — activation is configuration, not development."

**Design note:** Timelines should look like a project management tool, not a slide illustration — clean horizontal bars, labelled nodes, matching colours per DSP (TTD's signature dark blue-grey, DV360 Google blue, PubMatic orange). The parallel layout makes the comparison scannable in under three seconds. The "1 day" for PubMatic should feel like a visual joke — a single node on an otherwise short bar. That contrast emphasises speed.

---

### Slide 11 — The Ask

**Headline:** "Activate a 30-Day Pilot. Measure CPA Improvement on Your Highest-Value Campaign. Zero Commitment."

**Visual:** A single, clean call-to-action layout — no clutter, maximum clarity.

Two distinct paths, each in a bordered box:

**Box A — For In-House Trading Desks:**
```
Run a 30-day bid signal pilot on one live campaign.
Control group: current uniform bidding.
Test group: Adgent intent-weighted bidding.
We report CPA by intent tier at day 15 and day 30.
No changes to targeting, creative, or campaign structure.

→ joy@adgent.ai
→ adgent.ai/bid-signal-trial
```

**Box B — For Agency Trading Desks:**
```
We'll pre-qualify your campaign:
  — Estimate transactional-intent impression volume
  — Model projected CPA improvement based on vertical
  — Show you the expected data fee cost vs ROAS uplift value

30-minute briefing. We come with numbers, not slides.

→ joy@adgent.ai
→ adgent.ai/agency-briefing
```

Below both boxes, in large vivid green:

**"Every week your campaigns run without intent-weighted bidding, your highest-intent impressions are being won at the wrong price."**

**Design note:** Two CTAs for two distinct buyers who may both be in the room. The in-house trader can activate today with no budget approval (pilot is free). The agency trading desk director needs a pre-qualification call — they need to show ROI to their client before starting. The closing green line is urgency framing — not hype, just true. Do not add a QR code. Do not add social media icons. This is a direct response close, not a brand awareness slide.

---

## Design System Guidance for Claude Design

**Colours:**
- Background: #0A0A0A (near-black — darker than terminal dark; performance dashboard aesthetic)
- Primary text: #F1F5F9 (off-white — slightly warm, not harsh pure white)
- Performance lift / positive signal: #10B981 (vivid green — ROAS improvement, above-average conversion, intent confirmed)
- Signal / data intelligence: #3B82F6 (electric blue — data flow, bid request extension, DSP integration)
- Wasted spend / missed opportunity: #EF4444 (red — uniform bid line, low-intent overspend, missed conversions)
- Neutral / unclassified signal: #6B7280 (grey — non-AI traffic, baseline)
- Table borders / dividers: #1E293B
- Code block background: #0F172A

**Typography:**
- Headlines: Space Grotesk Bold — aggressive, technical, performance-forward
- Large callout numbers (ROAS lifts, multipliers, CPAs): Space Grotesk ExtraBold 56px+ — these are the moments that land in the room
- Data tables and code blocks: IBM Plex Mono — signals precision and real data, not slides
- Body / supporting text: Inter Regular 16px
- Footnotes / methodology: Inter Regular 12px, #6B7280

**Visual style:**
- Performance marketing dashboard aesthetic — think the darkened version of a live Google Performance Max or Meta Ads Manager screen: data-dense, functional, no decoration
- Tables should look like real DSP interfaces — not slide cards. Sharp borders, subtle row alternation (#0F172A and #0A0A0A), monospaced values
- Code blocks: terminal-dark (#0F172A background), electric blue (#3B82F6) for JSON keys, white for values, vivid green (#10B981) for the `ext.adgent` block specifically
- Charts: minimal chrome — no gridlines, axis labels only, high contrast data series. Histograms use filled bars with no outline. No 3D effects.
- Flow diagrams / timelines: sharp right-angle connectors, no rounded arrows, node labels in IBM Plex Mono

**Key visual moments:**
- Slide 1: The identical CPM on two wildly different impressions — the red annotation connecting them is the hook
- Slide 3: The conversion rate table with the large callout — 5.9% vs 1.2%, same £2.40 bid. Read it from across the room.
- Slide 4: The OpenRTB code block with `ext.adgent.intent_tier` in electric blue — the moment it goes from concept to real engineering
- Slide 6: The before/after bid distribution histogram — bimodal vs flat. This is the product's value in one image.
- Slide 8: The lopsided checklist — eight things unchanged, one thing changes. The asymmetry is the reassurance.
- Slide 11: The closing green line — large, unboxed, final word

**What differentiates this deck from the publisher deck:**
- The publisher deck leads with the revenue leakage problem (publishers are giving away value). This deck leads with the bidding blindness problem (marketers are mismeasuring value).
- The publisher deck closes on CPM lift. This deck closes on ROAS improvement and CPA reduction — the metrics performance marketers are accountable for.
- Code blocks appear earlier in this deck (Slide 4) because the technical signal proof is a prerequisite for trader belief — they need to see the OpenRTB extension before they will take the multiplier table seriously.
- The "What You Are Not Changing" slide (Slide 8) has no equivalent in the publisher deck — traders have a higher activation anxiety than ad ops teams because live campaigns are high-stakes environments. The risk-clearance message must be explicit.
- Colour emphasis shifts: green (performance lift) leads over blue (data) in this deck, because the outcome language is ROAS/CPA, not signal/intelligence. Blue is reserved for signal-specific moments (the OpenRTB code block, DSP integration). Red carries more weight — wasted spend is a personal accountability issue for performance traders.
