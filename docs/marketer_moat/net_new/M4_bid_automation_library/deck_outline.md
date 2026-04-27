# M4 — AI Intent Bid Automation Library: Deck Outline for Claude Design

> **Instructions for Claude Design:**
> Audience: technical programmatic traders, heads of biddable media at performance agencies, performance engineering teams managing TTD and DV360 custom bidding. This audience reads JavaScript. They know what a bid multiplier is. They have strong opinions about signal quality.
> Tone: technical credibility. Don't simplify the complexity — show the actual code, the actual numbers, the actual rule logic. This audience will distrust anything that doesn't show its working.
> Style: developer tool aesthetic. Think GitHub's UI crossed with a Bloomberg terminal. Dark mode with code-first visuals. Dense information displayed cleanly, not sparse marketing slides.
> Length: 11 slides.

---

## Design System

**Colour palette:**
- Background: `#111827` (near-black, warmer than pure black)
- Primary text: `#F9FAFB`
- Accent / technical: `#3B82F6` (electric blue — code, signal inputs, technical elements)
- Performance / lift: `#10B981` (green — ROAS lift, positive outcomes, "after" states)
- Signal / input: `#F59E0B` (amber — signal values, API data, input variables)
- Neutral / base: `#374151` (dark grey — borders, secondary UI, "before" states)
- Red / gap: `#EF4444` (for missing signals, failure states, problem framing)
- Code background: `#1F2937`

**Typography:**
- Headlines: `JetBrains Mono Bold` or `IBM Plex Mono Bold`, 42–56px, white — monospace headlines signal developer-tool credibility
- Sub-headlines: `Inter SemiBold`, 22–28px, `#D1D5DB`
- Body: `Inter Regular`, 15–17px, `#9CA3AF`
- Code blocks: `JetBrains Mono Regular`, 13px, syntax-highlighted on `#1F2937` background
- Data callouts / big numbers: `Inter Black`, 64–96px, electric blue `#3B82F6` or green `#10B981`
- Rule/table headers: `Inter SemiBold`, 13px, uppercase, letter-spacing 0.08em, `#6B7280`

**Code syntax highlighting:**
- Keywords: `#C084FC` (purple)
- Strings: `#34D399` (green)
- Numbers: `#F59E0B` (amber)
- Comments: `#6B7280` (grey)
- Function names: `#60A5FA` (blue)
- Variable names: `#F9FAFB` (white)

**Chart style:**
- Dark backgrounds with single-colour data series
- Minimal gridlines at `#1F2937`; no chartjunk
- Annotations directly on data points, not in separate legends
- Bar charts: electric blue for "with Adgent signal", dark grey for "baseline"
- Line charts: green for "after", grey for "before"

**Slide layout:**
- 16:9, `#111827` background throughout
- Left-aligned headlines; code/visual takes 55–65% of slide area
- Generous whitespace — minimum 48px margin on all sides
- Max 3 bullets per slide; ideally 0–1 (let the visual carry the content)
- Icons: Phosphor Icons or Heroicons, outline style, `#3B82F6`
- Tables: dark-mode style with `#1F2937` row backgrounds alternating with `#111827`

---

## Slide-by-Slide Breakdown

---

### Slide 1 — Cover

**Headline:** "Custom Bidding Algorithms Built for AI-Intent Signals. Ready to Deploy."

**Visual:**
A full-width code snippet panel — dark background (`#1F2937`), syntax-highlighted JavaScript — showing the generated TTD custom bidding script for Rule 1 (Intent Tier Multiplier). The code is legible, not blurred. Two annotation callouts overlaid in electric blue:
- An arrow pointing to `INTENT_MULTIPLIERS` dict: "Configured in JSON — no code editing required"
- An arrow pointing to the `adjustBid` return line: "+33.8% ROAS lift — automotive pilot, 7 campaigns"

Below the code panel, in small grey text: "Adgent Bid Automation Library — v1.0.0 — Open Core on GitHub"

The Adgent logo top-left. No sub-headline. The code is the pitch.

**Design note:** This is the only deck in the marketer moat stack where the cover slide shows code. It immediately signals which audience this is for. Buyers who don't recognise `adjustBid` as a TTD function will self-select out — that's intentional.

---

### Slide 2 — The Custom Bidding Problem

**Headline:** "The capability exists. The tooling doesn't."

**Visual:**
Two-column comparison panel.

LEFT column — "Building a custom bid rule from scratch" — numbered steps in dark grey cards, each with a time estimate in amber:
1. Get data science resource allocated — `2–4 weeks`
2. Understand TTD custom bidding JS API — `1 week`
3. Identify which signals to use — `1 week`
4. Write the algorithm — `1–2 weeks`
5. Test against live campaign — `2–3 weeks`
6. Debug signal latency issues — `unknown`
7. Go live — `6–12 weeks total`

Right column — "Using the Adgent Bid Automation Library" — same steps, but compressed into a single green card:
1. Browse catalogue → select rule → configure JSON → click Deploy
   `< 24 hours`

A bold dividing line between the columns. At the bottom of the LEFT column, in red: "This is why most trading desks never use custom bidding."

**Design note:** The asymmetry between the two columns should feel almost absurd — that's the point. The step count and time estimates on the left are the genuine barriers, not a straw man.

---

### Slide 3 — Why AI Intent Signals Need New Rules

**Headline:** "Uniform bidding treats a transactional AI user like an informational one. That's a 38% ROAS gap."

**Visual:**
A dual bar chart — two campaigns, same spend (£50,000), same inventory mix.

**Campaign A — Uniform tCPA bidding (baseline):**
- Bar broken into intent-tier segments: 15% transactional, 35% commercial, 50% informational
- Each segment shown at the same bid price (grey, flat line)
- ROAS: 4.2x (shown below the bar in grey)

**Campaign B — Intent-tier-weighted bidding (Adgent Rule 1):**
- Same inventory mix
- Transactional-tier impressions: blue bar, 3.5x higher bid
- Commercial-tier: blue bar, 2.0x higher bid
- Informational-tier: grey, 1.0x (baseline)
- ROAS: 5.8x (shown below the bar in green, `+38%` delta shown prominently)

A single annotation in the middle: "Identical spend. Identical inventory. 38% more revenue."

Below: small print in grey — "Pilot data: automotive vertical, 7 campaigns, August–October 2025. ROAS lift vs matched tCPA baseline."

**Design note:** The intent-tier colouring in Campaign B tells the story visually — you can see which impressions were bid up and which were held flat. The ROAS numbers should be large and in high-contrast colour.

---

### Slide 4 — The Bid Rule Catalogue

**Headline:** "Six rules. Every intent signal use case covered."

**Visual:**
A full-width dark-mode table — styled like a GitHub repository issue list. Six rows, one per rule. Columns:

| # | Rule Name | Input Signals | Expected ROAS Lift | Complexity | Status |
|---|-----------|---------------|--------------------|------------|--------|
| 1 | Intent Tier Multiplier | `intent_tier`, `intent_confidence` | +28–38% | `●○○○○` | `LIVE` |
| 2 | ACS-Weighted Bidding | `acs_score` | +15–22% | `●○○○○` | `LIVE` |
| 3 | Trend Momentum Bidding | `velocity_index` | +12–18% | `●●○○○` | `BETA` |
| 4 | Publisher Citation Quality Floor | `acs_score` | Retention | `●○○○○` | `BETA` |
| 5 | Composite Intent Score | `intent_tier` + `acs_score` + `velocity_index` | +40–55% | `●●●●○` | `LIVE` |
| 6 | Defensive Bidding | `competitor_sov_delta` | SOV retention | `●●●○○` | `COMING` |

`LIVE` badges in green; `BETA` in amber; `COMING` in grey. Complexity shown as filled/unfilled dots. Amber highlighting on the `intent_tier`, `acs_score`, `velocity_index` signal tags — monospace font, styled like code.

Below the table: "All rules open-source on GitHub. Signal subscription required to run."

**Design note:** This slide should feel like a GitHub repo's README feature table. Dense, scannable, credible. The signal field names in monospace amber make it clear this is technical documentation, not a marketing asset.

---

### Slide 5 — Rule Deep-Dive: Intent Tier Multiplier

**Headline:** "Rule 1: the simplest rule. Also the one that lifts ROAS 33% across seven campaigns."

**Visual:**
Split layout — 60% left, 40% right.

**LEFT — Code panel (syntax-highlighted Python):**
The `IntentTierMultiplierRule.compute_multiplier()` method — exactly as implemented, annotated with callout arrows:
- Arrow pointing to `INTENT_MULTIPLIERS` dict: "Configurable via JSON — no code change"
- Arrow pointing to `raw_intent * confidence`: "Confidence-adjusted — low-confidence signals bid less aggressively"
- Arrow pointing to `min(adjusted, max_multiplier)`: "Hard cap — never overbid beyond configured max"

**RIGHT — Performance panel:**
Three stacked metrics cards (dark grey background, green numbers):
- "Campaigns run: 7"
- "Avg ROAS lift: +33.8%"
- "Avg bid multiplier applied: 2.14x"

Below the metrics cards: a horizontal bar showing ROAS lift by intent tier (automotive vertical):
- Transactional impressions: +71% ROAS vs baseline (long green bar)
- Commercial: +34% (medium green bar)
- Informational: +2% (near-zero grey bar — these are bid at baseline)

**Design note:** Show the actual code without truncation. This audience will read it. The gap between transactional (+71%) and informational (+2%) ROAS in the bar chart makes the case for intent-tiered bidding in one visual.

---

### Slide 6 — Rule Deep-Dive: Composite Intent Score

**Headline:** "Rule 5: three signals, one multiplier. The most powerful rule in the library."

**Visual:**
Two-part layout.

**TOP — The calculation, visualised as a weighted formula diagram:**
Three input nodes in amber (styled as signal badges):
- `intent_score = 0.91` (confidence-adjusted from "commercial")
- `acs_norm = 0.743` (ACS 74.3 → 0.743)
- `vel_norm = 0.71` (velocity_index 1.42 → rising)

Three weighted arrows flowing into a central composite node, labelled with their weights:
- `× 0.50 weight`
- `× 0.30 weight`
- `× 0.20 weight`

Central node output: `composite = 0.816`

Output arrow flowing to multiplier box: `multiplier = 0.6 + (4.5 - 0.6) × 0.816 = 3.78x`

**BOTTOM — ROAS curve chart:**
X-axis: composite score buckets (0.0–0.2, 0.2–0.4, 0.4–0.6, 0.6–0.8, 0.8–1.0)
Y-axis: observed ROAS from pilot campaigns
A rising curve: ROAS climbs steeply from score bucket 0.6–0.8 upward, validating that composite score is predictive of actual return.

Annotation on the rightmost bucket: "Top composite-score impressions: 5.9x ROAS avg"

**Design note:** The formula diagram should feel like a data flow diagram, not a maths slide. The ROAS curve is the payoff visual — it proves that the composite score actually predicts performance, not just that the formula makes intuitive sense.

---

### Slide 7 — One-Click Deploy

**Headline:** "From rule selection to live campaign in under 24 hours."

**Visual:**
A full-width dashboard mockup — four-step flow shown as a horizontal wizard UI, styled like a GitHub PR workflow:

**Step 1 — Select Rule:**
Rule catalogue list panel. "Composite Intent Score Bid" selected (blue highlight, checkmark). Rule description and expected ROAS lift shown alongside.

**Step 2 — Configure Parameters:**
JSON editor panel — the config file for the selected rule. Fields editable inline. Pre-populated with vertical-specific defaults (automotive). Validation indicators (green tick next to each valid field). A tooltip on `weight_intent`: "Recommended: 0.50 for automotive. Increase for pure performance campaigns."

**Step 3 — Select DSP Account:**
Linked accounts panel. Two connected accounts shown: "TTD — Automotive Retargeting (Line Item #A4821)" and "DV360 — Brand Awareness Q2". User has selected the TTD account.

**Step 4 — Review + Deploy:**
Generated script preview (first 12 lines, syntax highlighted). Green "Deploy to TTD" button. Below: "Script will be active within 24 hours of campaign refresh. Performance tracking auto-enabled."

**Design note:** The four-step flow should feel like a product UI that already exists, not a wireframe. Use real-looking form elements, realistic line item IDs, and a preview of the actual generated JavaScript. The contrast with Slide 2 (12-week from-scratch build) should be obvious.

---

### Slide 8 — Performance Tracking

**Headline:** "Every rule. Every campaign. ROAS vs baseline — tracked automatically."

**Visual:**
A full-width performance report table — styled like a database query result (monospace headers, tabular rows). Three campaigns shown:

| Rule | Vertical | DSP | Period | Impressions | Spend | ROAS | Baseline ROAS | Lift |
|------|----------|-----|--------|------------|-------|------|--------------|------|
| Composite Intent Score | Automotive | TTD | Mar–Apr 2026 | 4.2M | £21,400 | 5.83x | 3.97x | `+46.9%` |
| Intent Tier Multiplier | Finance | DV360 | Feb–Mar 2026 | 2.8M | £14,200 | 5.11x | 3.88x | `+31.7%` |
| ACS-Weighted Bidding | Travel | TTD | Jan–Feb 2026 | 1.9M | £9,800 | 4.47x | 3.76x | `+18.9%` |

Lift column highlighted in green for all positive values.

Below the table, two KPI cards side by side:
- "Average ROAS lift across all rules: **+32.5%**" (large green number)
- "Campaigns with positive lift: **11 / 12**" (large green number)

**Design note:** The table should look like it came directly from a database query, not from a PowerPoint template. The lift column in green is the punchline. The "11 of 12" stat builds trust — it acknowledges that one campaign didn't lift, which is more credible than claiming 100%.

---

### Slide 9 — Open Core Model

**Headline:** "The rules are free. The signal is the product."

**Visual:**
Two-panel layout.

**LEFT — GitHub repo structure panel:**
A file tree view, styled exactly like GitHub's repo file browser (dark mode):
```
adgent-bid-library/
├── adgent_bid_library/
│   ├── base.py                    ← Abstract BidRule class
│   └── rules/
│       ├── intent_tier.py         ← Rule 1: open source
│       ├── acs_weighted.py        ← Rule 2: open source
│       └── composite.py           ← Rule 5: open source
├── configs/
│   ├── rule1_automotive.json
│   ├── rule2_finance.json
│   └── rule5_composite.json
├── tests/
│   └── test_bid_rules.py          ← 90%+ coverage
└── README.md
```
GitHub badge visible: `★ 847 stars` (aspirational). Green `pytest: passing` CI badge.

**RIGHT — Explanation panel:**
Three clear statements, each with an icon:

- `[code icon]` "Inspect the rule logic. Fork it. Contribute new rules. The algorithm is fully visible."
- `[signal icon]` "Running the rules against live campaigns requires an Adgent signal subscription. The signal data cannot be replicated."
- `[lock icon]` "This is the same model as Prebid.js — open infrastructure, commercial signal layer. The community builds trust. The signal builds the moat."

Below: a small quote block — "We open-source the rules because the rules aren't the hard part. Eighteen months of AI citation data is the hard part."

**Design note:** The GitHub file tree should look exactly like the real GitHub UI — this signals authenticity to a developer audience. The three-statement panel should be clean and confident, not defensive. The Prebid.js comparison is the key frame — this audience knows what Prebid.js is and what it achieved.

---

### Slide 10 — Pricing

**Headline:** "Signal subscription required to run. Everything else is open source."

**Visual:**
Two pricing cards side by side — dark mode, border-radius, monospace price display.

**Card 1 — Library + Signal Feed — £299/mo:**
- Full rule catalogue (6 rules + future additions)
- Adgent Signal API (required to run any rule at bid time)
- TTD + DV360 script generation
- Dashboard one-click deploy to linked DSP account
- `rule_performance_log` — automated ROAS tracking
- Community GitHub access

Card 1 styling: electric blue border, "Most Popular" badge.

**Card 2 — Library + Vertical Playbook — £799/mo:**
Everything in Card 1, plus:
- Pre-configured recommended rule parameters per vertical (automotive, finance, travel)
- Quarterly rule performance report across all your campaigns
- Priority support (4-hour SLA on signal API issues)
- Early access to new rules (Rule 6: Defensive Bidding)

Card 2 styling: amber border, "Performance Teams" badge.

Below both cards, in small grey text: "Enterprise pricing available. Custom rule development and white-label script output on request."

At the bottom of the slide, a single line in larger white text: "The GitHub repo is free. This is the signal subscription."

**Design note:** Two cards only — don't introduce a free tier on this slide (this is a paid conversion slide for an already-warm technical audience). The price should feel like software tooling, not media spend — £299/mo is a development tools budget line, not a media budget line. That framing matters.

---

### Slide 11 — The Ask

**Headline:** "Download Rule 1 from GitHub. Test it on a live campaign this week."

**Visual:**
Three-panel horizontal layout on a clean dark background.

**Panel 1 — Get the Rule (blue border):**
A terminal-style code block:
```bash
git clone https://github.com/adgent-ai/bid-automation-library
cd bid-automation-library
pip install -r requirements.txt

# Generate your TTD script
python generate_script.py \
  --rule intent_tier \
  --config configs/rule1_automotive.json \
  --output rule1_ttd.js
```
Below: "Rule 1 is fully functional from the repo. No account required to inspect or generate scripts."

**Panel 2 — Run It Live (amber border):**
- Free 30-day Adgent signal subscription
- Activate the Signal API with your generated script
- First real-data campaign live in under 24 hours

Below: "Signal subscription required to call the Adgent Signal API at bid time."

**Panel 3 — See the Lift (green border):**
- `rule_performance_log` auto-tracks ROAS vs baseline from day one
- Performance report delivered after first 14 days
- If ROAS doesn't lift by at least 15% in 30 days: full refund

Below in green: "+33.8% average ROAS lift. Automotive. 7 campaigns."

**Final line (centred, large, white):**
"The signal is live. The rules are tested. The only question is which campaigns you're going to run them on first."

**CTA button (electric blue, prominent):**
`→ github.com/adgent-ai/bid-automation-library`

**Design note:** The terminal code block in Panel 1 is the anchor of this slide. A technical buyer who sees a real, runnable `git clone` command trusts the product immediately. The three-panel structure maps to: try → activate → validate. End on the ROAS number and the refund guarantee — in that order. Confidence, then safety net.

---

## Design System Guidance for Claude Design

**Colours (hex):**
- Slide background: `#111827`
- Code block background: `#1F2937`
- Table row (alternate): `#1F2937` / `#111827`
- Primary text: `#F9FAFB`
- Secondary text: `#9CA3AF`
- Accent / technical: `#3B82F6` (electric blue)
- Performance / positive: `#10B981` (green)
- Signal inputs: `#F59E0B` (amber)
- Neutral / baseline: `#374151` (dark grey)
- Warning / problem: `#EF4444` (red)

**Code syntax highlighting:**
- Keywords (`const`, `function`, `return`): `#C084FC`
- Strings: `#34D399`
- Numbers: `#F59E0B`
- Comments: `#6B7280`
- Function names: `#60A5FA`
- Default identifiers: `#F9FAFB`

**Typography:**
- Slide headlines: `JetBrains Mono Bold`, 44–56px, `#F9FAFB` — monospace headline is the style signature of this deck
- Sub-headlines: `Inter SemiBold`, 22–26px, `#D1D5DB`
- Body copy: `Inter Regular`, 15–17px, `#9CA3AF`
- Code blocks: `JetBrains Mono Regular`, 13px, with syntax highlighting
- Large data callouts: `Inter Black`, 64–96px, `#10B981` (green for lift) or `#3B82F6` (blue for signal)
- Table headers: `Inter SemiBold`, 12px, uppercase, letter-spacing 0.08em, `#6B7280`
- Badge labels: `JetBrains Mono Medium`, 11px, uppercase

**UI component styling:**
- Cards: `#1F2937` background, `1px solid #374151` border, `8px` border-radius
- Active/selected cards: `1px solid #3B82F6` border, subtle blue glow (`box-shadow: 0 0 12px rgba(59,130,246,0.3)`)
- Badges (`LIVE`, `BETA`, `COMING`): pill shape, `4px` border-radius, monospace font
  - `LIVE`: `#064E3B` background, `#10B981` text
  - `BETA`: `#78350F` background, `#F59E0B` text
  - `COMING`: `#1F2937` background, `#6B7280` text
- Buttons: solid `#3B82F6` background, white text, `6px` border-radius, `Inter SemiBold`
- Terminal blocks: `#030712` background, `#10B981` prompt text, `#F9FAFB` command text

**Slide layout:**
- 16:9 aspect ratio
- 48px minimum margin on all sides
- Headlines: left-aligned, top quarter of slide
- Primary visual: occupies 55–65% of slide area
- Annotation callouts: electric blue `#3B82F6` lines with dot anchors; text in white on `#1E3A5F` background pill
- Maximum 3 bullet points per slide; strongly prefer 0–1
- Icons: Phosphor Icons, outline style, `#3B82F6`, 24px
- No stock photography. No abstract gradients. No people imagery.
- Visual language: code panels, data tables, terminal windows, flow diagrams, bar/line charts with annotated data points.
