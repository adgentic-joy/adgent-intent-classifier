# Real-Time Intent Floor Price API — Deck Outline for Claude Design

> **Instructions for Claude Design:**
> This deck is for publisher revenue/ad ops teams and adtech investors.
> It needs to be direct, numbers-first, and technically credible — not fluffy.
> Tone: no-nonsense, revenue-focused. Think a Bloomberg Terminal or a trading desk tool.
> Style: dark mode, financial/fintech aesthetic. Clean tables, precise numbers, no stock photo vibes.
> Dark green (#059669) as accent — money, yield, uplift. White text on #0D0D0D.
> Length: 13 slides.

---

## Deck Context

- **Audience:** Publisher Ad Ops Directors, Head of Programmatic, Yield Managers, adtech investors
- **Goal:** Convince them that AI-driven sessions are currently underpriced, that the fix is a one-line integration, and that the revenue lift is immediate and measurable
- **Desired action:** Schedule a pilot integration OR invest

---

## Slide-by-Slide Breakdown

---

### Slide 1 — Cover

**Headline:** "You're Charging $2 CPM for a $7 Audience"

**Sub-headline:** "The Intent Floor Price API — real-time yield optimisation for AI-driven publisher traffic"

**Visual:** A simple, dramatic split screen:
- LEFT: "$2.00 CPM" in grey (commodity)
- RIGHT: "$7.00 CPM" in bright green (intent-priced)
- Below: "Same page. Different visitor. AI Citability changes everything."

**Design note:** The price contrast is the entire pitch. Make the green number large and visceral.

---

### Slide 2 — The Missed Revenue

**Headline:** "Every month, publishers give away their most valuable traffic at generic prices"

**Visual:** Stacked bar chart showing publisher revenue breakdown:
- Bar 1 (current): "AI Traffic (12% of sessions)" shown in same grey as all other traffic
- Bar 2 (potential): "AI Traffic" highlighted in green, taller bar = "3x the value"
- Gap between the two bars labelled: "Uncaptured revenue: £3,000–£45,000/month"

**Key stat (large):** "Publishers with 10M monthly sessions leave an estimated £36,000/month on the table from AI traffic alone"

**Design note:** The gap in the bars is the tension. It should feel like money being left on the floor.

---

### Slide 3 — Why This Happens

**Headline:** "Your floor price doesn't know where a visitor came from"

**Visual:** Simple timeline flow:
1. User: "Best electric cars UK 2026" → ChatGPT
2. ChatGPT: Cites autocar.co.uk → high commercial intent
3. User clicks → lands on autocar.co.uk
4. Prebid auction fires: floor = £1.50 (same as always)
5. Advertiser wins at £1.52

**Bold annotation:** "The advertiser just bought a buyer-intent audience for £1.52 CPM. They'd have paid £5.00."

**Design note:** Show this as a numbered flow, not bullet points. Step 5 should feel like a punch — the injustice of it.

---

### Slide 4 — The Missing Signal

**Headline:** "Every yield tool you use is missing one signal"

**Visual:** Signal comparison table with icons:

| Signal | Google Signals | Prebid Floors | Audigent | **Adgent** |
|--------|--------------|---------------|----------|------------|
| Page context | ✓ | — | — | ✓ |
| Historical CPM | ✓ | ✓ | — | ✓ |
| First-party audience | — | — | ✓ | ✓ |
| **AI referral detected** | ✗ | ✗ | ✗ | **✓** |
| **Purchase intent tier** | ✗ | ✗ | ✗ | **✓** |

**Design note:** The last two rows should visually pop — those are the only rows with a checkmark in the Adgent column. Green checkmarks for us, red X for competitors on those rows.

---

### Slide 5 — How It Works

**Headline:** "Three steps. Zero auction latency impact."

**Visual:** Horizontal 3-step flow diagram:

```
[Step 1]           [Step 2]            [Step 3]
AI Referrer   →   Intent Lookup   →   Floor Applied
Detected          <10ms Redis         to Prebid Bid

"Visitor came      "This URL:          "Floor: £1.50
from ChatGPT"      commercial          → £3.75"
                   intent, 84%
                   confidence"
```

**Below flow:** "Total API time: 8–12ms average. Prebid timeout: 300ms. You have 288ms to spare."

**Design note:** Show the timing prominently. Latency anxiety is real in ad ops. Defuse it visually.

---

### Slide 6 — The Multiplier Table

**Headline:** "Intent-calibrated floors. Tuned per vertical."

**Visual:** Clean styled table:

| AI Intent Tier | Example Query | Floor Multiplier | CPM: £2 base → |
|----------------|--------------|-----------------|----------------|
| Transactional | "book Range Rover test drive London" | 4.0x | £8.00 |
| Commercial | "Range Rover vs BMW X5 which is better" | 2.5x | £5.00 |
| Informational | "how do electric cars work" | 1.3x | £2.60 |
| Unknown AI | (no intent data) | 1.5x | £3.00 |
| Non-AI traffic | — | 1.0x | £2.00 (unchanged) |

**Note below table:** "Non-AI traffic is never affected. Only AI-driven sessions get intent floors."

**Design note:** Use green colour scale from light (1.0x) to bright (4.0x) down the multiplier column. The table should feel like a pricing menu.

---

### Slide 7 — Revenue Model: Zero Risk

**Headline:** "We only make money when you make more money"

**Visual:** Simple revenue share flow diagram:

```
Publisher's AI Traffic
         ↓
Intent Floor Applied
         ↓
Higher CPM Achieved
         ↓
Incremental Lift (e.g., +£3,000/month)
         ↓
We take 15%    Publisher keeps 85%
(£450/month)   (£2,550/month)
```

**Bold statement:** "£0 setup cost. £0 risk. Just revenue you weren't capturing before."

**Design note:** This slide removes the last objection. Make it feel obvious and safe.

---

### Slide 8 — Integration: 3 Lines of Code

**Headline:** "One morning to integrate. Zero ongoing maintenance."

**Visual:** Code snippet mockup (styled terminal / dark code block):

```html
<!-- Step 1: Add our script (30 seconds) -->
<script src="https://cdn.adgent.ai/floors.js"
        data-publisher-id="YOUR_ID"></script>

<!-- Step 2: Prebid detects it automatically -->
<!-- No changes to your existing pbjs config -->

<!-- Step 3: Done. Intent floors are live. -->
```

**Below:** Integration support options:
- Prebid.js adapter (automatic)
- Google Ad Manager key-values (manual, 1 hour)
- Server-side API (custom, 1 day)

**Design note:** The simplicity of the code snippet is the entire message. It should look almost too easy.

---

### Slide 9 — Pilot Results (Illustrative)

**Headline:** "41% average CPM lift on AI-driven sessions in our pilot"

**Visual:** Before/after bar chart for 3 anonymised publishers:

| Publisher | Sector | AI Traffic % | CPM Before | CPM After | Lift |
|-----------|--------|-------------|-----------|-----------|------|
| Publisher A | Automotive UK | 14% | £2.10 | £4.30 | +105% |
| Publisher B | Personal Finance | 19% | £3.40 | £5.80 | +71% |
| Publisher C | Consumer Tech | 11% | £1.90 | £3.20 | +68% |

**Note:** "Fill rate impact: -3.2% average. Net revenue per session: +31%."

**Design note:** Show fill rate impact transparently — it builds trust. The net revenue number is what matters.

---

### Slide 10 — The Cookieless Angle

**Headline:** "Third-party cookies are gone. AI intent is cookieless."

**Visual:** Two-column comparison:

| Legacy Signal | AI Intent Signal |
|--------------|-----------------|
| Third-party cookie based | No cookies needed |
| Declining accuracy | Getting more accurate |
| GDPR/CCPA exposure | Session-level, no PII |
| Shared with 50+ buyers | Unique to Adgent |

**Bold statement below:** "As other targeting signals degrade, AI intent signals get stronger. We're building into the future, not the past."

**Design note:** This is the strategic/investor frame. Make it feel like a structural advantage, not a feature.

---

### Slide 11 — The Market

**Headline:** "A $14B programmatic floor price market, with zero intent-aware solutions"

**Visual:** Market sizing pyramid:
- Total programmatic display market: $200B+ globally
- Premium publisher inventory: ~$30B
- Intent-optimised inventory (our TAM): ~$14B (publishers with >10% AI traffic × intent CPM premium)
- Year 1 achievable: $5M ARR (100 publishers × £4,000/yr avg rev-share)

**Design note:** Bottom-up market sizing is more credible than top-down. Show the calculation, not just the number.

---

### Slide 12 — Why Adgent

**Headline:** "The signal is proprietary. No one else can build this tomorrow."

**Visual:** 3 pillars:

**Pillar 1: The Citation Graph**
"We know which URLs are cited for which AI queries at what intent tier. This data doesn't exist anywhere else."

**Pillar 2: Real-time Delivery**
"8ms API response. We've solved the latency problem that makes intent-based floors possible."

**Pillar 3: Revenue-Aligned**
"We win only when publishers win. No fee, no risk, pure upside alignment."

**Design note:** Three strong columns. No bullet points under each. One sentence = one conviction.

---

### Slide 13 — The Ask

**Headline:** "Ready to see what your AI traffic is actually worth?"

**Visual:** Two clear paths:

**For Publishers:**
- "Schedule a 30-minute pilot setup call"
- "We'll show you your estimated monthly lift before you integrate"
- Contact / calendar link

**For Investors:**
- "We're processing 500K+ intent signals/day across UK automotive and finance publishers"
- "Raising [X] to expand to 5 new verticals and 200+ publishers in 2026"
- Contact email

**Design note:** Dual CTA is intentional — this deck travels. Publishers share it with their investors. Make both paths easy. No complex funnel.

---

## Design System Guidance for Claude Design

**Colours:**
- Background: #0D0D0D
- Primary text: #FFFFFF
- Primary accent: #059669 (money green — uplift, revenue, positive)
- Secondary accent: #3B82F6 (electric blue — data, intelligence)
- Warning: #DC2626 (missed revenue, gaps)
- Table borders / neutral: #1F2937

**Typography:**
- Headlines: Inter Bold or Space Grotesk Bold — large, commanding
- Numbers/CPMs: Tabular variant of Inter or IBM Plex Mono — makes price comparisons clean
- Body text: Inter Regular 16px

**Visual style:**
- Financial/adtech aesthetic — think Bloomberg, not Airbnb
- Data-dense but clean — tables with subtle row striping
- Code blocks with dark terminal styling (#111827 background, #10B981 text)
- Flow diagrams with sharp right angles, not rounded arrows

**What NOT to do:**
- No stock photography
- No gradient backgrounds (too consumer/lifestyle)
- No rounded cards with drop shadows (too SaaS landing page)
- No icons that look like they came from Flaticon
