# ACS URL Targeting Catalogue — Deck Outline for Claude Design

> **Instructions for Claude Design:**
> This deck is for programmatic traders, campaign managers, and agency heads of programmatic. They are sceptical of new data products — they've been oversold before. The tone must be evidence-first: show the problem with data, show the solution with a working example, prove it with a pilot result. No hype. No buzzwords beyond what the industry uses natively.
> Tone: precision and speed. These are people who run spreadsheets for breakfast. Speak their language: CPM, ROAS, whitelist, DSP, floor price, TTD.
> Style: dark trading-floor aesthetic. Think Bloomberg Terminal meets The Trade Desk UI. Dense, data-forward, professional. Dark mode with electric blue accents.
> Accent: electric blue #3B82F6 (data, precision) + green #10B981 (performance gains) + amber #F59E0B (AI signal, new intelligence).
> Length: 12 slides.

---

## Deck Context

- **Audience:** Programmatic traders, campaign managers, heads of programmatic at UK agencies and in-house trading desks
- **Goal:** Make them feel the pain of gut-feel whitelisting, then show ACS as the obvious systematic replacement
- **Desired action:** Start a free 30-day pilot — import their current whitelist, get it scored with ACS, see the gaps

---

## Slide-by-Slide Breakdown

---

### Slide 1 — Cover

**Headline:** "Your Whitelist Is Guesswork. There's a Better Signal."

**Sub-headline:** "Adgent ACS URL Targeting — data-ranked publisher URLs by AI engine citation quality, sorted by vertical, intent tier, and engine"

**Visual:** Dark terminal interface mockup showing a URL catalogue table:

```
ADGENT URL TARGETING CATALOGUE
UK Automotive — Commercial Intent — ACS ≥ 55
──────────────────────────────────────────────────────────
URL                              ACS   CPM £   Citations/wk
autocar.co.uk/electric-cars       82    5.80      340
carmagazine.co.uk/best-evs        77    5.20      280
topgear.com/car-reviews/evs       74    4.90      251
whatcar.com/best/electric          71    4.60      198
autoexpress.co.uk/electric-cars   68    4.40      187
──────────────────────────────────────────────────────────
47 more URLs above threshold  [EXPORT TO TTD]  [EXPORT TO DV360]
```

**Design note:** Open with the product. Traders respond to "show me the thing" not "here's the problem." The terminal aesthetic signals this is a data tool, not a marketing pitch.

---

### Slide 2 — The Problem: How Whitelists Are Built Today

**Headline:** "Every trader builds their whitelist the same way. None of it is systematic."

**Visual:** Illustrated workflow (slightly ironic, honest):

```
Step 1: Campaign brief arrives
Step 2: Trader opens a browser tab
Step 3: Types "best car websites UK" into Google
Step 4: Adds autocar.co.uk, carmagazine.co.uk, topgear.com
Step 5: Sends whitelist to client
Step 6: Campaign runs

Time spent: 2–3 hours
Evidence used: personal knowledge + Google search
Signal quality: gut feel
```

**Below:** "This is how £150B of programmatic spend gets targeted every year. The whitelist is the most consequential targeting decision a trader makes — and it has no data behind it."

**Design note:** The honest, slightly blunt depiction of the manual process will resonate. Traders know this is how it works. They're not embarrassed — they just don't have an alternative. Show you understand their reality before showing the solution.

---

### Slide 3 — Why This Matters More Now

**Headline:** "Without cookies, your whitelist is your audience."

**Visual:** Three-column comparison of targeting methods, post-cookie:

| Signal | Status | Quality |
|--------|--------|---------|
| Third-party cookie audiences | Degrading | Was: good intent proxy. Now: unreliable |
| IAB contextual taxonomy | Surviving | Broad topic match. 50,000 URLs in "Automotive" |
| URL whitelist | **Growing in importance** | Highest-precision contextual signal left |

**Bold callout:** "In a cookieless world, which specific URLs you bid on determines your audience quality. The whitelist IS the targeting strategy."

**Below:** "Traders who can build better whitelists faster will win more budget and deliver better ROAS. ACS is the edge."

**Design note:** Connect the product to the macro trend. Cookieless targeting is a known industry pain — position ACS as the infrastructure bet for the new world, not just a nice-to-have.

---

### Slide 4 — The New Signal: AI Citation Quality

**Headline:** "Not all URLs are equal. AI citation data reveals which pages attract in-market buyers."

**Visual:** Two-URL comparison — same IAB category, different AI citation profile:

```
URL A: autocar.co.uk/news/car-news/article-xyz
  IAB Category: Automotive
  Monthly traffic: 180,000 sessions
  AI Citations/week: 4
  Intent tier: Informational
  ACS: 28

URL B: autocar.co.uk/electric-cars
  IAB Category: Automotive (same)
  Monthly traffic: 95,000 sessions
  AI Citations/week: 340
  Intent tier: Commercial
  ACS: 82

Open market CPM both URLs: £2.20 (identical — the DSP doesn't know the difference)
```

**Bold conclusion:** "URL A and URL B look identical to your DSP. To ChatGPT, one is a go-to recommendation for in-market EV buyers. The other isn't cited at all. ACS shows you which is which."

**Design note:** The identical CPM line is the tension. Same cost, categorically different audience quality. This is the "aha moment" for traders who live and die by CPM efficiency.

---

### Slide 5 — How ACS Works

**Headline:** "7 factors. One score. Derived from actual AI engine behaviour — not editorial guesswork."

**Visual:** Score breakdown — radar chart or horizontal bar showing each component:

```
AI Citability Score Components:

Citation Frequency    ████████████████████░░░  25%
  "How often does AI cite this URL for in-market queries?"

Citation Position     ████████████████░░░░░░░  20%
  "Does AI cite it first, or buried in a long list?"

Citation Breadth      ████████████░░░░░░░░░░░  15%
  "How many distinct query types trigger a citation?"

Intent Quality        ████████████░░░░░░░░░░░  15%
  "Are citing queries transactional/commercial intent?"

Multi-Engine Presence ████████░░░░░░░░░░░░░░░  10%
  "Cited by ChatGPT only, or also Gemini + Perplexity?"

Recency               ████████░░░░░░░░░░░░░░░  10%
  "Were citations this week, or months ago?"

Co-Citation Cluster   ████░░░░░░░░░░░░░░░░░░░   5%
  "What quality of URLs does AI cite alongside it?"
```

**Caption:** "ACS is updated weekly as new query data arrives. It's a live signal, not a static ranking."

**Design note:** The component breakdown builds trust — this isn't a black-box score. Show the methodology simply. Traders are analytical; they want to understand the signal before they trust it.

---

### Slide 6 — The Catalogue in Action

**Headline:** "Set your parameters. Get your whitelist. Export in 30 seconds."

**Visual:** Three-step UI flow mockup:

**Step 1 — Filter:**
```
Vertical: [Automotive ▼]   Intent: [Commercial ▼]
Engine:   [All ▼]          Min ACS: [55 ▼]
Geo:      [UK ▼]           Refresh: [Weekly ▼]
```

**Step 2 — Preview:**
```
52 URLs match your criteria
Average ACS: 68
Top engine: ChatGPT (61%), Gemini (27%), Perplexity (12%)
Intent breakdown: Commercial 100%, Transactional 0%

[Preview top 10]  [Expand all 52]
```

**Step 3 — Export:**
```
[📥 CSV Whitelist]
[📥 The Trade Desk Site List JSON]
[📥 DV360 Placement List]
[📥 PubMatic Publisher Targeting]
```

**Caption:** "Replaces 2–3 hours of manual research with a 30-second export. Every week."

**Design note:** The three-step UI shows simplicity without needing a full product demo. The export format options are key — traders need to see their specific DSP listed or they disengage immediately.

---

### Slide 7 — ACS Scoring Your Existing Whitelist

**Headline:** "Already have a whitelist? We'll tell you how good it actually is."

**Visual:** Whitelist audit report mockup for a sample UK Automotive campaign:

```
WHITELIST AUDIT REPORT
Campaign: UK Automotive Q2 2026 | 43 URLs submitted

Average ACS of submitted whitelist:  41
Average ACS of Adgent catalogue:     68

Your whitelist vs ACS benchmark:
──────────────────────────────────────────────
URL                          Your ACS  Benchmark
autocar.co.uk                    78        ✓ Above
carmagazine.co.uk                72        ✓ Above
whatcar.com                      61        ✓ Above
auto-trader.co.uk/news            29        ✗ Below (low AI citation rate)
evo.co.uk                        24        ✗ Below (informational only)

Missing high-ACS URLs you're not buying:
  topgear.com/car-reviews/evs     ACS: 74  (Gemini top citation)
  autoexpress.co.uk/electric-cars ACS: 68  (ChatGPT top citation)
  parkers.co.uk/electric-cars     ACS: 63  (ChatGPT rising signal)
```

**CTA:** "Your current whitelist average ACS is 41. Our recommended list averages 68. Start a free pilot to see your own gaps."

**Design note:** The whitelist audit is the best lead-gen mechanic. Every trader has a whitelist they're not 100% confident in. This turns their existing asset into the entry point for the product.

---

### Slide 8 — Pilot Results

**Headline:** "+31% ROAS on ACS-targeted campaigns vs standard agency whitelists"

**Visual:** A/B test result summary (3 campaigns):

| Campaign | Standard Whitelist ROAS | ACS Whitelist ROAS | ROAS Lift |
|----------|------------------------|-------------------|-----------|
| Auto Campaign A | 3.2x | 4.4x | +38% |
| Auto Campaign B | 2.8x | 3.5x | +25% |
| Finance Campaign | 4.1x | 5.3x | +29% |

**Below table:** "ACS whitelists consistently outperform manual whitelists across campaigns. Average: +31% ROAS lift."

**Methodology note (small):** "Measured over 6-week pilot. Control: trader's existing whitelist. Test: ACS-filtered whitelist, same floor price, same creative. ROAS = conversion value / media spend."

**Design note:** Traders need hard numbers, not directional signals. +31% ROAS is a number they can take to a client or a planning meeting. The methodology note shows you're not hiding anything.

---

### Slide 9 — DSP Integration

**Headline:** "Works inside the DSPs you already use. No new contracts."

**Visual:** Integration checklist:

```
The Trade Desk
  ✓ Export as TTD Site List JSON
  ✓ Import directly into campaign targeting
  ✓ Compatible with TTD Data Marketplace (coming Q3 2026)

DV360 (Google)
  ✓ Export as Placement List CSV
  ✓ Direct import into DV360 targeting
  ✓ Compatible with Audience Solutions

PubMatic
  ✓ Publisher-level targeting via Deal IDs
  ✓ Adgent Deal ID activation (AI-intent verified supply)

Xandr / Yahoo DSP
  ✓ CSV whitelist compatible
  ✓ Standard placement targeting import
```

**Bottom callout:** "If your DSP accepts a URL targeting list, it accepts Adgent ACS output."

**Design note:** Every DSP that matters needs to be listed. Missing one = the trader disengages. Show checkmarks, not capabilities. The Deal ID mention plants the seed for the broader Adgent ecosystem.

---

### Slide 10 — Pricing

**Headline:** "From free whitelist audit to full catalogue access."

**Visual:** Pricing table:

| | **Free Audit** | **Starter** | **Pro** | **Agency** |
|-|--------------|-------------|---------|------------|
| Price | Free | £299/mo | £799/mo | £3,499/mo |
| Whitelist scoring | ✓ | ✓ | ✓ | ✓ |
| URL catalogue access | Top 50 | Top 200 per vertical | Full (unlimited) | Full + white-label |
| Verticals | 1 | 1 | 5 | 20 |
| Export formats | CSV only | CSV + TTD | All formats | All formats |
| Refresh | — | Weekly | Real-time | Real-time |
| Seats | 1 | 1 | 3 | Unlimited |
| Client profiles | — | — | 5 | 20 |

**CTA (large, green):** "Score your whitelist free → adgent.ai/audit"

**Design note:** The free audit as the entry tier removes the purchase barrier entirely. A trader can prove value to their planning director before spending a penny. Lead with the free action.

---

### Slide 11 — The Moat: Why This Data Doesn't Exist Anywhere Else

**Headline:** "No one else has this. Here's why it takes 18 months to build."

**Visual:** Three moat pillars:

**Pillar 1: The Citation Graph**
"We run 500,000+ LLM queries per month across ChatGPT, Gemini, and Perplexity. Every cited URL is logged, intent-classified, and scored. This historical citation graph can't be retroactively built — you had to be running queries in 2024 to have 2024 citation data."

**Pillar 2: Intent Classification at Scale**
"Not all citations are equal. Our classifier distinguishes a commercial-intent citation ('best EVs to buy') from an informational one ('how do EV batteries work?'). It took a year to build and validate the taxonomy. IAB can't do this — they classify pages, not query intent."

**Pillar 3: Weekly Freshness**
"AI citation patterns shift. A page that ChatGPT cited 6 months ago may no longer be in rotation. Our weekly refresh reflects current AI engine behaviour — not a static scrape. Competitors who try to build this will start with stale data."

**Design note:** This slide is for the sceptical Head of Programmatic who will ask "why can't IAS/DoubleVerify just add this?" Answer it before they ask.

---

### Slide 12 — The Ask

**Headline:** "Start your free whitelist audit in 10 minutes"

**Visual:** Two-path CTA:

**PATH A: Trader / Campaign Manager**
"Upload your current URL whitelist → get it ACS-scored → see the gaps in your campaign targeting"
→ Free. No card required. adgent.ai/audit

**PATH B: Head of Programmatic / Agency Director**
"30-day pilot: run one campaign with ACS-filtered whitelist, one with your standard whitelist. We'll report the ROAS differential."
→ Book a 20-minute briefing: adgent.ai/pilot

**Final line (large, electric blue):**
"Every week your campaigns run without ACS, you're buying inventory AI has stopped recommending."

**Design note:** Two distinct CTAs for two distinct buyers in the same organisation. The trader can start immediately (free audit). The director needs a business case framing (pilot with ROAS measurement). Close on urgency — the weekly refresh signal is a subtle loss-framing without being manipulative.

---

## Design System Guidance for Claude Design

**Colours:**
- Background: #0D1117 (near-black — terminal, data, precision)
- Primary text: #E6EDF3 (off-white)
- Primary accent: #3B82F6 (electric blue — data, precision, technology)
- Performance positive: #10B981 (green — ROAS lift, above-benchmark URLs)
- Performance gap: #EF4444 (red — below-benchmark URLs, missing signals)
- AI signal: #F59E0B (amber — citation quality, new intelligence layer)
- Table borders/dividers: #21262D

**Typography:**
- Headlines: Inter ExtraBold or Space Grotesk Bold — authoritative, technical
- Data tables / URL strings / ACS scores: IBM Plex Mono — terminal precision
- Body: Inter Regular 16px
- Large callout numbers (ROAS lifts, CPMs): Space Grotesk Bold 48px+

**Visual style:**
- Bloomberg Terminal / The Trade Desk UI aesthetic — dense, data-forward, no decoration
- Tables should look like real DSP interfaces — not slide mockups
- Terminal/CLI style for the URL catalogue (monospaced, tabular)
- No gradients, no illustrations, no stock photography
- Charts: minimal axes, no gridlines, high signal-to-noise ratio

**Key visual moments:**
- Slide 1: The terminal URL catalogue — open with the product, not the problem
- Slide 4: The identical CPM / different ACS comparison — the core insight in one frame
- Slide 6: The 3-step UI flow — speed and simplicity demonstrated visually
- Slide 7: The whitelist audit report — the lead-gen mechanic, make it look real
- Slide 12: The closing line in electric blue — urgency without hype

**What differentiates this deck from the publisher decks:**
- Lead with product, not problem (traders are impatient)
- Data-forward visual language throughout (no illustrations)
- ROAS is the only metric that matters — anchor every claim to it
- DSP compatibility is a prerequisite, not a feature — list it explicitly
- Free audit CTA removes all friction — traders can start before their director approves a budget
