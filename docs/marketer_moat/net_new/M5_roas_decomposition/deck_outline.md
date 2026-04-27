# M5 — AI-Intent ROAS Decomposition: Deck Outline for Claude Design

> **Instructions for Claude Design:**
> This is a sales deck for heads of performance marketing, marketing analytics leads, and agency analytics directors. These are rigorous, data-literate professionals. They read marketing effectiveness literature. They will spot hand-waving immediately and dismiss it.
> Tone: analytical authority. Data-first. Every claim must feel like it could have a footnote.
> Style: premium analytics/consulting aesthetic. McKinsey deck meets Looker Studio. Dark mode with gold accents.
> Length: 12 slides. One argument per slide.
> Accent colours: deep navy #1E3A5F (authority), gold #D97706 (AI signal premium), teal #0D9488 (data accuracy), red #EF4444 (wasted spend).

---

## Deck Context

- **Audience:** Head of Performance Marketing, Marketing Analytics Lead, Agency Analytics Director
- **Goal:** Show that blended ROAS systematically misleads budget decisions, and that intent-decomposed ROAS changes what you do with the budget — demonstrably, quantifiably
- **Desired action:** Run a 90-day AI Impact Audit on their highest-spending campaign. Connect one campaign. Install one pixel. Get the first decomposition in 14 days.

---

## Slide-by-Slide Breakdown

---

### Slide 1 — Cover

**Headline:** "Your ROAS Is an Average. Averages Lie."

**Sub-headline:** "Adgent AI-Intent ROAS Decomposition — break campaign performance down by AI intent signal and see which impression type is actually driving your return."

**Visual:** A single bold bar chart, horizontal, showing a 2.5x blended ROAS bar in grey — then exploded into four stacked segments in the intent tier colour palette: non-AI (red, 0.8x), informational AI (grey-teal, 1.1x), commercial AI (teal, 3.4x), transactional AI (gold, 6.2x). The bars are not stacked — they sit side by side, the blended bar dwarfed by the transactional bar on the right. A red line cuts across the chart at 1.0x (the break-even ROAS). The gap between the blended number and the transactional bar is annotated in gold: "7x range hidden inside your 2.5x ROAS."

**Design note:** No bullets. No body copy. Just the headline, sub-headline, logo, and the chart. The chart is the argument. Make the transactional bar gold and tall — it should feel like something being revealed. Dark navy background (#1E3A5F). Gold type for the headline.

---

### Slide 2 — The Averaging Problem

**Headline:** "A 2.5x blended ROAS conceals a 7x range."

**Visual:** Full-slide chart split into two columns. LEFT: a single bar labelled "Blended ROAS" in mid-grey, height representing 2.5x. The label reads "What your dashboard shows." RIGHT: four bars, side by side, colour-coded by intent tier:
- Non-AI: 0.9x — red (#EF4444), below the break-even line
- Informational AI: 1.8x — neutral grey
- Commercial AI: 3.4x — teal (#0D9488)
- Transactional AI: 6.2x — gold (#D97706), the tallest bar by far

A dashed horizontal line at 1.0x is labelled "Break-even." A second dashed line at 2.5x is labelled "Blended average." The red bar dips below break-even with an annotation: "This impression type loses money."

Below the chart, a single line in white: "Your campaign shows 2.5x. But 13% of your budget is generating 0.9x — and 13% is generating 6.2x. The average tells you nothing actionable."

**Design note:** The visual contrast between the single blended bar and the four decomposed bars is the entire emotional argument of this slide. Give the left column slightly more breathing room — the smallness of a single bar makes the right side feel like a revelation. Use a very faint horizontal grid in #1E3A5F darkened.

---

### Slide 3 — What Blended ROAS Hides

**Headline:** "Three budget decisions that looked right. Weren't."

**Visual:** Three side-by-side scenario cards, each in a dark panel with a subtle red border (#EF4444 at 30% opacity). Each card shows:

**Card 1 — "We renewed the campaign."**
Blended ROAS: 2.5x. Decision: full budget renewal. What decomposition shows: 40% of budget in informational AI at 1.1x ROAS. Optimal: shift that 40% to commercial and transactional. Missed conversion value: £240,000/quarter.

**Card 2 — "We cut the publisher network."**
A publisher network showed below-average ROAS. Blended: 1.9x (below target). Decision: cut. What decomposition shows: the transactional AI impressions within that network had 5.8x ROAS. The informational impressions dragged the average. Net: cut the wrong thing.

**Card 3 — "We increased reach with non-AI inventory."**
Impression volume was up 30%. Blended ROAS held at 2.5x. CPAs looked stable. What decomposition shows: the new non-AI inventory ran at 0.8x ROAS. The stable blended ROAS masked dilution of the AI-intent impression pool. Actual ROAS on existing inventory: down 18%.

Below all three cards, a line in white: "All three decisions were defensible with blended ROAS data. All three were wrong once decomposed."

**Design note:** This is the urgency slide. The red panel borders create unease. Each card should feel like a specific, real scenario — not generic. Use a monospaced number style for the ROAS figures. The final line should be set large, centred, and in gold — it is the turn in the deck's argument.

---

### Slide 4 — The AI Intent Dimension

**Headline:** "Four intent tiers. Each one predicts ROAS differently."

**Visual:** A 2×2 grid of intent tier cards, arranged from bottom-left (lowest ROAS) to top-right (highest). Each card contains: the tier name, a one-sentence plain-language definition, a characteristic example query, and the typical ROAS range.

**Bottom-left — Non-AI Impressions**
"Standard programmatic inventory — no AI session signal present."
Example: user arrived via Google search or direct navigation.
Typical ROAS: 0.7x – 1.2x. Card colour: dark red-grey.

**Bottom-right — Informational AI**
"User asked an AI engine an exploratory question. Not yet in buying mode."
Example: "How does a home equity loan work?"
Typical ROAS: 1.3x – 2.0x. Card colour: dark teal at low saturation.

**Top-left — Commercial AI**
"User is actively comparing options in an AI engine. Decision is imminent."
Example: "Best fixed-rate mortgage under 4% — UK 2026"
Typical ROAS: 2.8x – 4.2x. Card colour: teal (#0D9488).

**Top-right — Transactional AI**
"User asked the AI engine a decision-ready question. They are at the purchase moment."
Example: "Apply for a 5-year fixed mortgage — Nationwide vs Barclays"
Typical ROAS: 5.0x – 7.5x. Card colour: gold (#D97706).

A diagonal arrow from bottom-left to top-right, labelled "AI intent strength → ROAS."

**Design note:** The diagonal arrow is the conceptual anchor of this slide. Do not over-explain — the example queries do the work. CMO audience: the plain-language definitions matter more than the technical framing. Keep body text sparse.

---

### Slide 5 — The Adgent Measurement Approach

**Headline:** "One data connection. Three data sources. No user IDs shared."

**Visual:** A left-to-right data flow diagram, three steps connected by arrows:

**Step 1 — DSP Impression Logs**
Box labelled "DSP" (TTD / DV360 logos). "Daily impression log export. Contains: publisher domain, bid price, timestamp, campaign ID."
Arrow →

**Step 2 — Adgent Intent Signal**
Box labelled "Adgent" in gold border. "For each impression URL, look up the AI intent tier active at impression time. Source: session-level publisher AI citation data."
Arrow →

**Step 3 — Conversion Pixel**
Box labelled "Pixel." "Lightweight JS pixel on conversion page. Records conversion value. No cookies. No user IDs. Session cohort matching only."

Below the flow: a single sentence in teal (#0D9488): "Privacy architecture: probabilistic cohort matching. Publisher session data and advertiser conversion data never cross. No individual user data is shared. GDPR Article 5(1)(c) compliant."

**Design note:** The privacy statement should feel like reassurance, not a disclaimer. Set it in teal — the data accuracy colour — not red. The diagram should be clean and horizontal. No ornamentation. Three boxes, two arrows, one sentence of privacy copy.

---

### Slide 6 — Sample Decomposition

**Headline:** "UK Automotive campaign, Q4 2025. Budget efficiency: 62%."

**Visual:** Full-slide decomposition output table — styled as a clean dark analytics table (not a slide table — think Looker or Metabase):

| Intent Tier | Impressions | Media Spend | Conversions | Conv. Value | ROAS | Spend % |
|-------------|------------|------------|------------|------------|------|---------|
| Transactional AI | 412,000 | £34,200 | 1,240 | £211,280 | **6.2x** | 13% |
| Commercial AI | 980,000 | £87,400 | 2,880 | £290,880 | **3.4x** | 34% |
| Informational AI | 1,840,000 | £104,000 | 1,920 | £110,400 | **1.1x** | 40% |
| Non-AI | 680,000 | £34,000 | 320 | £27,200 | **0.8x** | 13% |
| **Blended** | **3,912,000** | **£259,600** | **6,360** | **£639,760** | **2.5x** | 100% |

ROAS values colour-coded: 6.2x and 3.4x in gold, 2.5x in white, 1.1x in grey, 0.8x in red.

Below the table, a large Budget Efficiency Score callout: "**62 / 100**" in gold, with the label: "38% of this campaign's ROAS potential is unrealised. At current spend levels, optimal reallocation would add £404,000 in quarterly conversion value."

**Design note:** This is the "show the data" slide. Make the table feel like a real analytics output — not a presentation graphic. Monospaced numbers. Right-align numeric columns. The BES callout below should be bold and simple — big gold number, plain-language explanation in white.

---

### Slide 7 — The Budget Reallocation

**Headline:** "Same spend. Reallocated by intent tier. +34% ROAS."

**Visual:** Two grouped bar charts side by side, labelled "Current Allocation" (left) and "Optimal Allocation" (right). Bars represent £ spend per intent tier, colour-coded. Difference arrows between the two charts show:

- Transactional AI: +£45,800 ↑ (gold arrow up)
- Commercial AI: +£34,100 ↑ (teal arrow up)
- Informational AI: −£51,300 ↓ (red arrow down)
- Non-AI: −£28,600 ↓ (red arrow down)

Below the charts, two headline metrics in large type:

**Current ROAS: 2.5x**
**Post-reallocation ROAS: 3.4x**

A horizontal progress bar between them with the delta labelled "+34% ROAS at the same total spend of £259,600."

Footnote in small text: "Reallocation constrained by available transactional and commercial AI inventory. 5% minimum floor maintained per tier for brand coverage."

**Design note:** The arrows between the two charts do most of the work. Red arrows down (wasted spend being cut) and gold/teal arrows up (efficient spend being increased). Make the +34% ROAS delta prominent — it is the number a Head of Performance Marketing can take to their CMO. Use consistent intent tier colours from slide 4 throughout.

---

### Slide 8 — The AI Impact Report

**Headline:** "A quarterly report your board will read."

**Visual:** A mock-up of the AI Impact Report PDF, shown as a tilted document preview on a dark background. The document cover is visible — "Adgent AI Impact Report — Q4 2025" in navy and gold — and behind it, three further pages fan out, showing:
- Page 2: ROAS by intent tier bar chart (the table from slide 6, rendered as a chart)
- Page 3: 12-week ROAS trend by intent tier (four coloured lines, labelled, showing trend over the quarter)
- Page 4: Budget reallocation recommendation — "Action: shift £51,300 from informational AI to transactional AI. Projected ROAS: 3.4x."

To the right of the document preview, four section labels with icons:
- "Executive Summary" — AI-assisted conversion rate, blended ROAS, BES score
- "ROAS by Intent Tier" — full decomposition table
- "12-Week Trend" — intent tier ROAS trajectory
- "Recommended Reallocation" — specific budget moves and projected impact

**Design note:** The document preview is the hero of this slide. It should look premium — like something you'd open at a board meeting. The fanning pages behind the cover create depth. Keep the section labels on the right tight and minimal — they support the visual, they don't compete with it.

---

### Slide 9 — Comparison to MMM

**Headline:** "This is not MMM. It answers a different question."

**Visual:** A 2×2 comparison table, clean and minimal:

| | **Marketing Mix Modelling (MMM)** | **Adgent ROAS Decomposition** |
|---|---|---|
| **Unit of analysis** | Channel (TV, digital, OOH) | Impression type (intent tier) |
| **Question answered** | How much does each media channel contribute to revenue? | Within digital, which impression quality drives return? |
| **Time granularity** | Weekly / monthly aggregates | Daily; impression-level enrichment |
| **AI intent signal** | None | Session-level AI intent tier |
| **Output** | Media budget allocation by channel | Budget allocation by intent tier within channel |

Below the table, two lines:

"MMM tells you how much to invest in digital vs TV. Adgent tells you, within your digital budget, which impression types are working."

"They are not alternatives. They are complementary. MMM operates at channel level. Adgent operates within channels."

**Design note:** This slide is for the analytically sophisticated audience who will immediately ask "how does this relate to our MMM?" The table answers it cleanly. No diagrams needed. The two-line explanation below the table should be set clearly — possibly in two distinct colours (gold for the first line as the distinction, white for the complementarity point).

---

### Slide 10 — Case Study

**Headline:** "Same campaign, 25% reallocation, 36% ROAS improvement."

**Visual:** A before/after split slide. Left panel (labelled "Before — Q3 2025") and right panel (labelled "After — Q4 2025 Post-Reallocation").

**Before panel (dark red-grey border):**
- Campaign: UK Automotive OEM (anonymised)
- Blended ROAS: 2.5x
- Budget allocation: 87% non-AI and informational AI impressions, 13% transactional/commercial AI
- Measurement: blended ROAS only — no intent decomposition
- Action taken: no reallocation — budget held flat based on "healthy" 2.5x ROAS

**After panel (gold border):**
- Adgent ROAS Decomposition installed mid-Q4
- Finding: transactional AI impressions at 6.2x ROAS were inventory-constrained at 13% of budget
- Reallocation: shifted 25% of budget from informational AI and non-AI to transactional + commercial AI
- Result: blended ROAS improved from 2.5x to 3.4x at identical total spend
- Additional conversion value generated: +£220,000 in the quarter

Below both panels: "The budget didn't change. The allocation changed. The difference was intent signal."

**Design note:** Real case study visual weight should feel like evidence, not marketing. Use a table or metric grid inside each panel rather than bullets. The "The budget didn't change." line should be isolated, large, and in white — it is the core claim.

---

### Slide 11 — Pricing

**Headline:** "Two tiers. First decomposition in 14 days."

**Visual:** Two side-by-side pricing cards on a dark background:

**Card 1 — Quarterly AI Impact Report** (white border)
**£1,500 / month**
- Quarterly AI Impact Report PDF
- ROAS decomposition by all four intent tiers
- Budget efficiency score
- Recommended reallocation
- One campaign, one advertiser
- *First report in 14 days*

**Card 2 — Real-Time ROAS Dashboard** (gold border, "Most comprehensive" label)
**£3,500 / month**
- Everything in Quarterly Report, plus:
- Daily-refresh dashboard — all campaigns, all intent tiers
- 12-week trend for each tier
- Budget reallocation calculator (live)
- API access for reporting integrations
- Includes quarterly AI Impact Report

Below both cards, a single line: "Both tiers include setup: DSP impression log connection, conversion pixel, intent signal join. Zero ongoing engineering effort from your team."

**Design note:** The gold border on Card 2 signals the recommended tier without being heavy-handed. The "First report in 14 days" callout in Card 1 reduces the perceived time-to-value. Keep the card copy sparse — these are performance marketers, they will read it.

---

### Slide 12 — The Ask

**Headline:** "Start a 90-day AI Impact Audit."

**Sub-headline:** "Connect your highest-spending campaign. Install the pixel. Get your first intent-decomposed ROAS in 14 days."

**Visual:** A three-step horizontal timeline:

**Day 1–3 — Connect**
"Share DSP impression log access (TTD or DV360). Takes 30 minutes. We handle the ingestion."

**Day 4–7 — Install**
"Add the Adgent conversion pixel to your campaign's confirmation page. One line of code."

**Day 8–14 — First Decomposition**
"Your first ROAS decomposition delivered — by tier, with confidence intervals, and your Budget Efficiency Score."

Below the timeline, a single large call to action: "Request an AI Impact Audit → joy@adgent.ai"

And a final line, set large and left-aligned in gold: "Blended ROAS is a comfortable number. It is not an accurate one."

**Design note:** The CTA is the end of a logical argument, not a sales close. This audience has been shown data, methodology, and a case study. The ask should feel like a natural next step — not a pitch. The final gold line is the rhetorical landing of the deck. No bullet points, no feature lists. Just the action and the provocation.

---

## Design System Guidance for Claude Design

**Colour Palette:**
- Primary background: #0B1929 (deep dark navy — darker than #1E3A5F for slide backgrounds)
- Secondary background / panel: #1E3A5F (authority navy — used for cards, table headers)
- Primary text: #FFFFFF
- Secondary text / labels: #94A3B8 (slate grey)
- Accent 1 — AI intent premium: #D97706 (gold — used for transactional tier, key metrics, CTAs)
- Accent 2 — data accuracy: #0D9488 (teal — used for commercial tier, positive metrics, privacy copy)
- Accent 3 — wasted spend / risk: #EF4444 (red — used for non-AI tier, below-break-even, urgency signals)
- Neutral data: #475569 (dark slate — used for informational tier, secondary bars)
- Grid lines: #1E3A5F at 40% opacity

**Typography:**
- Headlines: Inter Bold or IBM Plex Sans Bold, 44–60px, white
- Sub-headlines: Inter Medium, 22–28px, #94A3B8
- Body / explanation: Inter Regular, 15–17px, #CBD5E1
- Data callouts / KPI numbers: Inter Black or Tabular Figures, 72–96px, #D97706 (gold) or white
- Table text: Inter Regular, 13–14px; table headers Inter SemiBold 13px
- Footnotes / methodology: Inter Regular, 11px, #64748B

**Chart and Table Style:**
- Dark background (#0B1929) with very faint horizontal grid lines (#1E3A5F)
- Bar charts: filled bars in intent tier colours with 4px rounded corners
- Data labels directly on bars (not in legend)
- Tables: alternating row shading (#0B1929 / #152236); right-aligned numeric columns; header row in #1E3A5F
- Confidence interval bars: thin teal lines capping ROAS bars where shown
- No 3D effects, no gradients except subtle glow on the gold transactional bar

**Slide Layout:**
- Slide dimensions: 16:9 (1920×1080px or 1280×720px for deck export)
- Safe margin: 80px all sides
- Headline: top-left aligned, max 2 lines
- Visual: takes 60–75% of the slide area
- Maximum 3 bullets per slide; prefer 0–1 bullets and let the visual carry the argument
- Logo: bottom-right corner, small, white version, always present
- Slide number: bottom-left, small, #64748B
- Intent tier colour key: shown once on slide 2, referenced via consistent colour use thereafter — no repeated legend

**Specific Visual Conventions:**
- ROAS figures: always formatted as "X.Xx" (one decimal, lowercase x) — never "X.X ROAS" or "Xx return"
- Budget Efficiency Score: shown as "NN / 100" with the number large in gold and the denominator smaller
- Opportunity metrics (what's being left on table): always in red — not as alarming red but as a signal colour
- Positive deltas (reallocation improvements): teal or gold
- Intent tier colours are immutable across all slides: transactional = gold, commercial = teal, informational = slate, non-AI = red

**Tone Calibration:**
- No exclamation marks
- No superlatives ("revolutionary", "game-changing", "first ever")
- Data claims must look verifiable — include "n=X conversions" or "trailing 12 weeks" where possible
- The word "AI" is used precisely — always in the context of AI citation intent, not AI as a general buzzword
- When describing privacy architecture, use "no user IDs shared" rather than "privacy-first" (specific > category)
