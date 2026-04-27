# AI Traffic Attribution Dashboard — Deck Outline for Claude Design

> **Instructions for Claude Design:**
> This deck targets publisher analytics and strategy teams, plus investors in publisher-tech.
> Tone: data-driven, practical, and slightly urgent ("you're already missing this").
> Style: clean analytics/SaaS aesthetic — think Amplitude or Mixpanel product decks. Light mode is fine here (contrast to the darker decks for other products). White background, rich data visualisations.
> Accent colour: deep indigo/violet #6366F1 (analytics, intelligence) + green #10B981 for positive metrics.
> Length: 12 slides.

---

## Deck Context

- **Audience:** Publisher analytics leads, Head of Digital, VP Audience, adtech investors
- **Goal:** Convince them that AI traffic is a new, material, unmeasured category — and that this dashboard is the easiest way to start measuring and acting on it
- **Desired action:** Install the free tag today (frictionless conversion)

---

## Slide-by-Slide Breakdown

---

### Slide 1 — Cover

**Headline:** "What Google Analytics Isn't Telling You"

**Sub-headline:** "AI Traffic Attribution Dashboard — measure, understand, and monetise your AI-driven audience"

**Visual:** A simplified GA4-style dashboard with one prominent segment highlighted and labelled with a question mark: "AI Traffic: ???". The rest of the dashboard is normal (organic, direct, social).

**Design note:** The question mark is the tension-setter. Make it prominent. Visitors to your site from ChatGPT are the mystery you're about to solve.

---

### Slide 2 — The Context: AI Is Becoming a Traffic Source

**Headline:** "Your readers are now arriving via ChatGPT. Your analytics doesn't know."

**Visual:** Line chart with two trends:
- "AI engine referral share of publisher traffic" — steep upward curve
- "Google organic referral share" — gradually flattening

Source note: "SimilarWeb, UK publisher sample, 2023–2026"

**3 specific data points (small callouts on chart):**
- "ChatGPT: 100M+ daily active users"
- "Perplexity: fastest-growing AI search engine, 3x YoY"
- "AI-cited articles see 2.3x longer average session duration"

**Design note:** This slide establishes credibility and urgency in 10 seconds. Numbers need to feel real, not estimated.

---

### Slide 3 — The Attribution Gap

**Headline:** "ChatGPT sends you traffic. Your analytics calls it 'Direct.'"

**Visual:** Traffic source breakdown in a clean horizontal bar chart:
- Direct: 28% (large, dark grey)
- Organic Search: 44% (normal)
- Social: 12% (normal)
- Referral: 11% (normal)
- Email: 5% (normal)

Then same chart with a reveal: the "Direct" bar splits:
- Direct (truly direct): 15%
- **AI Traffic (hidden inside):** 13% — now highlighted in indigo

**Caption:** "For the average UK publisher in our automotive sample, 13% of 'direct' traffic is actually from AI citations."

**Design note:** The split reveal is the "aha moment" of the deck. Animate it if presenting live; for PDF, show both states side-by-side.

---

### Slide 4 — Why This Matters: AI Sessions Are Different

**Headline:** "AI-driven visitors aren't just more traffic — they're better traffic"

**Visual:** Three comparison panels (AI Sessions vs Non-AI Sessions):

| Metric | AI Sessions | Non-AI Sessions | Difference |
|--------|------------|----------------|------------|
| Avg. session duration | 4m 12s | 2m 34s | **+63%** |
| Pages per session | 3.2 | 1.9 | **+68%** |
| Return visit rate | 34% | 18% | **+89%** |
| eCPM achieved | £4.20 | £2.30 | **+83%** |

**Bold statement:** "These users asked an AI a question, got your article recommended, and came to read it. They're engaged. They're in a purchase journey. They're worth more."

**Design note:** The comparison table should use green up-arrows for every "Difference" cell. Make the quality gap undeniable.

---

### Slide 5 — Introducing the Dashboard

**Headline:** "See your AI traffic in 60 seconds. Free."

**Visual:** Full dashboard mockup — clean, analytics-style, light mode:

Top row — 3 KPI cards:
- AI Sessions: 142,000 (▲ 18% vs last month)
- AI Traffic %: 18.3%
- AI Revenue: £4,200 (12% of total)

Middle row — 2 charts:
- Line chart: AI traffic % over 90 days
- Stacked bar: AI engine breakdown (ChatGPT 52%, Gemini 28%, Perplexity 12%, Claude 6%, Other 2%)

Bottom row — table: Top 10 AI-cited pages with intent tier badge

**Design note:** This is a product demo slide. Make it pixel-perfect. Add realistic numbers. Every publisher should look at it and think "I want this exact view for my site."

---

### Slide 6 — Intent Intelligence

**Headline:** "Not all AI sessions are equal. Intent tells you which ones to act on."

**Visual:** Intent breakdown visualisation for a sample publisher:

Donut chart: AI sessions by intent tier
- Commercial: 48% (dark indigo)
- Transactional: 22% (bright green — money!)
- Informational: 26% (light indigo)
- Unknown: 4% (grey)

Annotation: "22% of your AI traffic is transactional — users ready to buy. Are you serving them the right ads?"

**Below:** Intent tier descriptions (one line each):
- Transactional: "Ready to book, buy, or subscribe. Highest advertiser value."
- Commercial: "Comparing options, reading reviews. Strong purchase intent."
- Informational: "Learning and researching. Awareness-stage."

**Design note:** The insight that "you have 22% transactional AI traffic and probably don't know it" is the upsell moment for the Floor Price API. Don't explain the upsell — just surface the insight.

---

### Slide 7 — Revenue Attribution

**Headline:** "For the first time: see exactly what your AI traffic is worth in revenue"

**Visual:** Split revenue comparison — horizontal bar chart:

**Monthly Ad Revenue Source:**
- Non-AI sessions: £31,800 (showing eCPM: £2.30)
- AI sessions: £4,200 (showing eCPM: £4.20 — highlighted in green)

**Insight callout:** "AI sessions represent 18% of traffic but generate £4.20 eCPM vs £2.30 for non-AI — 83% higher. Yet floor prices treat them identically."

**Implication (subtle, bottom of slide):** "Explore how Intent Floor Pricing can capture this gap →"

**Design note:** This slide plants the seed for the Floor Price API upsell without hard-selling it. The data makes the argument for you.

---

### Slide 8 — Competitive Benchmarking

**Headline:** "How does your AI traffic compare to other publishers in your category?"

**Visual:** Benchmark histogram — bell curve shape:

```
Automotive UK Publishers — AI Traffic Share (n=47 publishers)

Frequency
    │        ░░
    │       ░░░░
    │      ░░░░░░░
    │     ░░░░░░░░░░
    │    ░░░░░░░░░░░░░░░
    │   ░░░░░░░░░░░░░░░░░░
    └──────────────────────────
    5%  10%  15%  20%  25%  30%  35%
              
    ▲ YOUR SCORE: 18.3%  |  Category avg: 21%  |  Top 25%: 28%
```

**Caption:** "You're slightly below category average. The top-quartile publishers in your vertical are getting 28%+ AI traffic. Here's what they're doing differently."

**Design note:** The benchmark chart should feel like an analytics product, not a marketing slide. Simple, precise, data-forward.

---

### Slide 9 — Setup: One Script Tag

**Headline:** "5-minute setup. Zero impact on page performance."

**Visual:** Code snippet (minimal):

```html
<!-- Add to <head> -->
<script>
  window.ADGENT_PUBLISHER_ID = 'YOUR_ID';
</script>
<script src="https://cdn.adgent.ai/analytics.js" 
        async defer></script>
```

**Three reassurances (icons + one-liners):**
- 🔒 "GDPR-compliant by design: no cookies, no PII"
- ⚡ "Async, non-blocking: zero impact on Core Web Vitals"
- 🆓 "Free forever for up to 1M monthly pageviews"

**Design note:** Simplicity is the message. If it looks like a three-day integration, publishers won't do it. It should look like a 5-minute one.

---

### Slide 10 — Free vs Pro

**Headline:** "Start free. Upgrade when you see what you're missing."

**Visual:** Feature comparison table — 3 columns:

| Feature | Free | Pro £499/mo | Enterprise £1,999+/mo |
|---------|------|------------|----------------------|
| AI Traffic % (domain) | ✓ | ✓ | ✓ |
| Page-level breakdown | — | ✓ | ✓ |
| Intent tier analysis | — | ✓ | ✓ |
| Revenue attribution | — | ✓ | ✓ |
| Engine breakdown | — | ✓ | ✓ |
| Competitor benchmarks | — | 5 competitors | Unlimited |
| API export | — | — | ✓ |
| Pageview limit | 1M/mo | 50M/mo | Unlimited |

**CTA:** "Start Free — no credit card required"

**Design note:** Highlight the Pro column. Free should look genuinely useful (to drive installs), but Pro should have the "can't live without it" features (revenue attribution, intent, competitors).

---

### Slide 11 — The Network Effect

**Headline:** "Every publisher who joins makes the benchmarks more valuable"

**Visual:** Flywheel diagram:

1. Publisher installs tag → contributes AI traffic data
2. Benchmarks improve → more accurate category comparisons
3. Publishers see gaps → improve content and floor prices
4. Better content gets cited more by AI
5. More AI traffic → more data collected → loop

Centre of flywheel: "The Adgent AI Traffic Network"

**Annotation:** "We already track [X]M AI-driven sessions per month across [Y] publishers in UK automotive."

**Design note:** This slide is for investors and enterprise publishers. It makes the case that there's a data network effect, not just a single-publisher analytics tool.

---

### Slide 12 — The Ask

**Headline:** "Find out your AI traffic % right now"

**Visual:** Clean, minimal. Large input field:
"Enter your domain: [________________] → Get free report"

**Three paths:**
1. **For publishers:** "Install in 5 minutes at adgent.ai — free, no card needed"
2. **For media groups:** "Bulk onboarding for all your properties — enterprise plan"
3. **For investors:** "We have [X] publishers instrumented across automotive and finance. Raising [£X] to expand to 5 verticals."

**Final line:** "The publishers measuring AI traffic today will own it tomorrow."

**Design note:** Conviction close. Simple, no clutter. The domain input implies immediate value — you can see your own data before even signing up.

---

## Design System Guidance for Claude Design

**Colours:**
- Background: #FFFFFF (light mode — analytics feel)
- Primary text: #111827
- Primary accent: #6366F1 (indigo — intelligence, analytics)
- Positive metric: #10B981 (green — growth, revenue up)
- Neutral/secondary: #9CA3AF (grey)
- Warning/gap: #F59E0B (amber — something missing)

**Typography:**
- Headlines: Inter SemiBold 40–56px
- Sub-headlines: Inter Regular 20–24px
- Data labels: IBM Plex Mono 14px (for numbers, CPM values, %)
- Body: Inter Regular 15–16px

**Chart style:**
- Light background charts with solid fills
- Clean gridlines (#F3F4F6 — very subtle)
- Always annotate key data points directly
- Tables: alternating row shading (#FAFAFA, #FFFFFF)

**Dashboard mockup style:**
- Subtle box shadows on cards
- Rounded corners (8px)
- Green/amber/red status indicators for metrics (up = green, flat = amber)
- Chartbeat/Amplitude visual language — familiar to analytics buyers

**What makes this deck different from the others:**
- It's the most practical and accessible — a useful tool, not a strategic vision
- Lead with the free offer; remove every possible friction
- Data should feel abundant and specific, not illustrative
