# Deck Outline: Advertiser Deal Discovery Dashboard

**Tool:** Claude Design
**Audience:** Programmatic traders, campaign managers, programmatic directors at agencies and in-house trading desks
**Goal:** Demonstrate that the best programmatic deals are inaccessible due to process friction, then present a self-serve alternative
**Desired action:** Trader activates one Adgent Deal ID in a live campaign within 10 minutes of seeing the deck
**Length:** 11 slides

---

## Design Direction

**Tone:** Speed and simplicity. These buyers are busy — they want to click, activate, and run. No sales friction, no jargon. Think Shopify's "get started" energy applied to programmatic infrastructure. Every slide should feel like the next step is obvious and takes one click.

**Style:** Clean SaaS product demo aesthetic. Light mode with premium data accents. Reference: Spotify Advertising Dashboard for the data density and whitespace balance; PubMatic's buyer UI for the deal card grid pattern; The Trade Desk's reporting view for the chart style.

**Accent palette:**
- Deep teal `#0D9488` — activation states, CTA buttons, active filters, deal badges
- Gold `#D97706` — premium deal badges, Pro tier indicators, highlight callouts
- Blue-grey `#374151` — interface chrome, data labels, body copy, secondary UI elements
- White `#FFFFFF` — card backgrounds, slide backgrounds
- Light grey `#F9FAFB` — surface backgrounds, inactive filter pills

**Typography direction:** Inter or equivalent geometric sans-serif. Headers at 32–40px bold. Data values at 24–28px semi-bold in teal. Body copy at 16px regular in blue-grey. Deal IDs in monospace (JetBrains Mono or similar) at 13px.

---

## Slides

---

### Slide 1 — Cover

**Headline:**
Premium AI-Intent Deals. Self-Serve. No Salesperson Required.

**Sub-headline:**
18 Deal IDs. 6 UK verticals. One click to activate into TTD or DV360.

**Visual:**
Full-bleed screenshot mockup of the Deal Discovery Dashboard browse interface. The UI fills 70% of the slide from the right edge, slightly angled as a 3D perspective tilt (5 degrees) to give it depth without obscuring content. Show a 3-column grid of deal cards:

- Card 1 (top left, highlighted in teal border): `ADGENT-AUTO-UK-TRANS` — Automotive / Transactional / £6.00 floor / Fill rate: 84% / Avg clear: £7.20 / 210k imp/wk. An "Activate" button in teal is visible at the card bottom.
- Card 2: `ADGENT-FIN-UK-COMM` — Finance / Commercial / £5.00 floor / Fill rate: 79% / Avg clear: £5.80.
- Card 3 (top right, with gold "Pro" badge): `ADGENT-FIN-UK-TRANS` — Finance / Transactional / £7.00 floor. Pro badge in gold top-right corner of card.

Left of the UI mockup: the headline stack in large bold type on white, with the Adgent wordmark in teal above it. A single teal "Browse deals" CTA button beneath the sub-headline.

**Design note:** The UI mockup should look genuinely functional — pixel-quality product screenshot aesthetic, not an illustration. The card grid demonstrates the self-serve discovery concept without needing to be read in detail. First impression: this is a product, not a pitch.

---

### Slide 2 — The Problem: Premium Deals Are Hard to Buy

**Headline:**
Premium Deals Should Outperform Open Market. Most Traders Never Test Them.

**Visual:**
Two-column layout side by side, separated by a thin vertical rule.

**Left column — "Buying a PMP Deal Today" (label at top in blue-grey, small caps):**
A vertical step-by-step process list, each step on its own row with a numbered circle:
1. Hear about deal from publisher rep (Day 1)
2. Introduce to investment team (Day 3)
3. Request formal proposal (Day 5)
4. Legal review of data terms (Day 5–19)
5. Manual Deal ID entry into DSP (Day 20)
6. Wait for fill data to accumulate (Day 20–41)

Each step has a small clock icon showing cumulative days elapsed. Final row: **"Total: 3–6 weeks before your first data point."** Rendered in red `#DC2626` with a warning icon. The entire left column has a faint warm grey background to signal "old way."

**Right column — "Buying on Open Market" (label at top):**
Single step:
1. Enter targeting parameters → Go (Day 1, instant)

One row. One number. No friction. The right column background is clean white. Below the single step, a note in muted blue-grey: "Traders default to open market not because it performs better — because it's faster to test."

**Below the two columns:**
A callout box in teal `#0D9488` at 10% opacity, with a teal left border: "PMPs average 34% higher viewability and 22% lower CPA than open market for the same URLs. The problem isn't quality. It's access."

**Design note:** The visual asymmetry between 6-step and 1-step is the entire argument of this slide. Let the contrast speak. Do not add additional copy. The callout anchors why this matters commercially.

---

### Slide 3 — The Adgent Deal Network

**Headline:**
18 AI-Intent Verified Deal IDs. Across 6 UK Verticals. All PubMatic-Distributed.

**Visual:**
Full-width table styled as a product UI data table (not a PowerPoint table). Light header row in `#F9FAFB` with blue-grey column labels. Alternating white / very-light-grey rows. Teal monospace font for Deal ID column.

Show all 18 deals across 6 columns: Deal ID / Vertical / Intent Tier / CPM Floor / Compatible DSPs / Status

| Deal ID | Vertical | Intent Tier | Floor | DSPs | Status |
|---|---|---|---|---|---|
| ADGENT-AUTO-UK-TRANS | Automotive | Transactional | £6.00 | TTD, DV360 | Live |
| ADGENT-AUTO-UK-COMM | Automotive | Commercial | £4.50 | TTD, DV360 | Live |
| ADGENT-AUTO-UK-INFO | Automotive | Informational | £2.50 | TTD, DV360 | Live |
| ADGENT-FIN-UK-TRANS | Finance | Transactional | £7.00 | TTD, DV360 | Live |
| ADGENT-FIN-UK-COMM | Finance | Commercial | £5.00 | TTD, DV360 | Live |
| ADGENT-FIN-UK-INFO | Finance | Informational | £3.00 | TTD, DV360 | Live |
| ADGENT-TRAV-UK-TRANS | Travel | Transactional | £5.50 | TTD, DV360 | Live |
| ADGENT-TRAV-UK-COMM | Travel | Commercial | £4.00 | TTD, DV360 | Live |
| ADGENT-TRAV-UK-INFO | Travel | Informational | £2.00 | TTD, DV360 | Live |
| ADGENT-HLTH-UK-TRANS | Health | Transactional | £6.50 | TTD, DV360 | Live |
| ADGENT-HLTH-UK-COMM | Health | Commercial | £4.50 | TTD, DV360 | Live |
| ADGENT-HLTH-UK-INFO | Health | Informational | £2.50 | TTD, DV360 | Live |
| ADGENT-TECH-UK-TRANS | Technology | Transactional | £5.00 | TTD, DV360 | Live |
| ADGENT-TECH-UK-COMM | Technology | Commercial | £3.50 | TTD, DV360 | Live |
| ADGENT-TECH-UK-INFO | Technology | Informational | £2.00 | TTD, DV360 | Live |
| ADGENT-HOME-UK-TRANS | Home & Property | Transactional | £6.00 | TTD, DV360 | Live |
| ADGENT-HOME-UK-COMM | Home & Property | Commercial | £4.00 | TTD, DV360 | Live |
| ADGENT-HOME-UK-INFO | Home & Property | Informational | £2.50 | TTD, DV360 | Live |

Status column: "Live" rendered as a small green dot + "Live" text, styled like a status badge.

**Design note:** The table should feel like a product screenshot, not a slide table. Use subtle row hover states if rendered in an interactive format. The goal is to make this feel like something you can already interact with — because you will be able to, by slide 7.

---

### Slide 4 — What Makes These Deals Different

**Headline:**
Not Editorial Quality. Intent Quality.

**Sub-headline:**
Every impression in an Adgent deal comes from a session where the user arrived via ChatGPT, Gemini, or Perplexity.

**Visual:**
Three-panel horizontal explainer, icon + label + one-line description per panel, separated by thin vertical rules:

**Panel 1 — The Signal:**
Icon: chat bubble with a small magnifying glass inside (representing AI-generated query)
Label: "AI-Cited Referral"
Description: "User asks ChatGPT or Perplexity a research question. The AI cites a publisher article in its answer. The user clicks through."

**Panel 2 — The Classification:**
Icon: a classification badge / tag icon
Label: "Adgent Intent Tier"
Description: "Adgent's model classifies the referring query as Transactional, Commercial, or Informational based on the query structure and the citing context."

**Panel 3 — The Deal:**
Icon: a handshake / deal icon in teal
Label: "Verified Deal Impression"
Description: "Only sessions matching that intent tier are included in the Deal ID. Every impression is verified. No editorial-only proxies."

Below the three panels, a contrast callout in a bordered box:

| | Mediavine / Editorial Quality | Adgent / Intent Quality |
|---|---|---|
| Signal | Domain brand safety, viewability score | AI-citation referral + query intent classification |
| What you're buying | Adjacency to quality content | Adjacency to a high-intent user moment |
| CPM rationale | Publisher reputation | User purchase readiness |

**Design note:** This slide must land in under 10 seconds for a trader who is skimming. The three-panel explainer does the work. The contrast table gives the data-oriented trader a hook. Keep the teal accent on "Adgent / Intent Quality" column header to signal which side is Adgent.

---

### Slide 5 — The Dashboard: Browse Deals

**Headline:**
Browse 18 Deals. Filter by Vertical, Intent, and Floor. No Login Required.

**Visual:**
Full product UI mockup of the browse interface. This is the hero product screenshot of the deck — it should be the most polished asset.

**Left sidebar (filter rail, 220px wide):**
- Section: "Vertical" with 6 checkboxes (Automotive checked, Finance checked, Travel unchecked, Health unchecked, Technology unchecked, Home & Property unchecked)
- Section: "Intent Tier" with 3 checkboxes (Transactional checked, Commercial checked, Informational unchecked)
- Section: "CPM Floor Range" with a dual-handle slider showing £4.00–£8.00 range selected
- Section: "Min. Fill Rate" with a single slider at 70%
- A teal "Apply filters" button at the bottom of the sidebar

**Main content area:**
Header bar: "Showing 4 of 18 deals" in blue-grey. Sort dropdown: "Sort: Fill Rate (high to low)." 

Three deal cards visible (2×2 grid with one card partially cropped at right to signal scrollability):

**Card 1 — ADGENT-AUTO-UK-TRANS (highlighted / selected state, teal border):**
- Vertical pill: "Automotive" in blue-grey
- Intent pill: "Transactional" in teal
- CPM Floor: £6.00 (large, teal)
- Avg Clearing Price: £7.20
- Fill Rate: 84% (shown as a small horizontal progress bar, teal fill)
- Weekly Impressions: 210,000
- [Activate] button in teal

**Card 2 — ADGENT-FIN-UK-TRANS:**
- Vertical: Finance / Transactional / £7.00 floor
- Avg Clearing: £8.10 / Fill: 77% / 185,000 imp/wk
- Gold "Pro" badge top-right (named publishers visible in Pro)

**Card 3 — ADGENT-FIN-UK-COMM:**
- Vertical: Finance / Commercial / £5.00 floor
- Avg Clearing: £5.80 / Fill: 81% / 240,000 imp/wk

**Design note:** This is the slide that makes traders want to try the product. Every element of the UI should be production-quality. Use actual data values, not "lorem ipsum" placeholders. The filter rail must look usable — real checkbox affordances, real slider handles. The "Activate" button should be the brightest element on the card.

---

### Slide 6 — The Dashboard: Deal Detail

**Headline:**
Full Performance Transparency Before You Commit a Single Pound.

**Visual:**
Single deal detail page mockup for `ADGENT-AUTO-UK-TRANS`. Two-column layout:

**Left column (deal metadata + publisher composition):**
- Deal ID in teal monospace: `ADGENT-AUTO-UK-TRANS`
- Vertical: Automotive | Intent Tier: Transactional | Floor: £6.00
- A horizontal publisher composition bar showing anonymised breakdown:
  - "Publisher A — 38%" (dark teal bar segment)
  - "Publisher B — 29%" (medium teal)
  - "Publisher C — 18%" (light teal)
  - "Other (4 publishers) — 15%" (grey)
  - Below bar: grey lock icon + "Unlock named publishers with Pro — £299/mo"
- Intent tier breakdown donut chart:
  - 64% Transactional (teal)
  - 24% Commercial (gold)
  - 12% Informational (blue-grey)
  - Note: "Sessions classified by Adgent's AI-citation model"

**Right column (performance charts):**
- Line chart: "Average Clearing Price — Last 30 Days" — a gently upward-trending line in teal from £6.80 to £7.20, with daily data points. Y-axis: £6.00–£8.00. Clean, minimal axis labels.
- Bar chart below: "Fill Rate — Last 8 Weeks" — horizontal bars in teal, ranging from 79% to 86%, consistent upward trend. Labels on bars.
- Single stat row at bottom: Weekly impressions: **210,000** | Est. ROAS index vs open market: **+28%** (in teal with up-arrow)

**Design note:** The anonymised publisher bar is deliberate — it creates a Pro upsell moment without being aggressive about it. The lock icon and one-line Pro prompt is sufficient. Do not let the upsell compete with the performance data, which is the primary reason a trader reads this slide.

---

### Slide 7 — One-Click Activation

**Headline:**
Three Steps. Zero Procurement. Live in 24 Hours.

**Visual:**
A linear activation flow diagram, three steps connected by right-pointing arrows. Each step is a card, rendered in the dashboard's card style:

**Step 1 — Select Deal:**
Card showing `ADGENT-AUTO-UK-TRANS` with a teal checkmark in the top-right corner (selected state). Below: "Automotive / Transactional / £6.00 floor"

Arrow (teal, right-pointing) →

**Step 2 — Choose DSP + Campaign:**
A modal-style form card:
- DSP selector (two large pill-button options side by side): [The Trade Desk] [DV360] — TTD selected (teal outline)
- Input field: "Campaign ID" with a placeholder value: "camp_5582910"
- Input field: "Line Item ID" with placeholder: "li_9928374"
- Small text below inputs: "We'll push this Deal ID directly to your TTD Deal ID library."

Arrow →

**Step 3 — Confirm:**
A success-state card in very light teal background:
- Large teal checkmark icon (40px)
- "Deal activated." in bold
- "ADGENT-AUTO-UK-TRANS is now live in your TTD campaign."
- "You'll see fill data here within 24 hours."
- Small link: "View reporting →"

Below the three-step flow, a contrast row:

| | Adgent Deal Discovery | Traditional PMP |
|---|---|---|
| Steps to activate | 3 | 6+ |
| Time to live | 24 hours | 3–6 weeks |
| Sales call required | No | Yes |
| Legal review | No | Yes |

**Design note:** The three-step flow should read left-to-right in under 5 seconds. The contrast table is the closing argument — it quantifies what "no friction" actually means. Keep the contrast table small and unobtrusive; the flow diagram is the hero.

---

### Slide 8 — Reporting: What You Can See

**Headline:**
Deal Performance Reporting. Updated Daily. No Analyst Required.

**Visual:**
A reporting dashboard mockup showing a single deal's post-activation performance. The layout mimics a real DSP reporting view.

**Top metric row (4 large stat cards):**
- Clearing Price (7-day avg): **£7.40** — teal value, upward trend arrow, "+£0.20 vs last week"
- Fill Rate (7-day avg): **82%** — teal value
- Impressions this week: **198,000**
- Est. ROAS vs Open Market: **+31%** — gold value with gold upward arrow

**Main chart — Clearing Price Over Time (30 days):**
Line chart in teal. X-axis: dates (last 30 days). Y-axis: £6.00–£9.00. A second overlaid line in dashed blue-grey labelled "Open Market benchmark (same URLs)" sits below the Adgent line for the entire period. The gap between lines widens slightly over the 30 days. Annotation callout at day 21: "Post-optimisation: bid rules adjusted"

**Below main chart — two smaller charts side by side:**
Left: Fill Rate trend (8 weeks, bar chart in teal)
Right: Weekly Impression Volume (bar chart in blue-grey, showing steady growth from ~150k to ~200k)

**Bottom row:**
A table showing top 3 performing publisher slots within the deal (anonymised: Publisher A, Publisher B, Publisher C), with clearing price, fill rate, and impression share per publisher. Gold lock icon + "Unlock publisher names — upgrade to Pro" at the bottom of the table.

**Design note:** The ROAS comparison line is the most important visual. If traders can see that Adgent deals outperform open market on the same URLs, that is the only retention mechanic that matters. Make the two lines clearly labelled and the gap visually obvious without exaggerating it.

---

### Slide 9 — Pilot Results

**Headline:**
Three Traders. Same URLs. Adgent Deal IDs vs Open Market.

**Sub-headline:**
All three activated Adgent deals mid-flight against campaigns already running on open market inventory.

**Visual:**
Three trader result cards arranged horizontally. Each card has a faint border, white background, and a trading desk / brand label at the top (anonymised as "Agency A", "In-House Brand B", "Agency C"):

**Card 1 — Agency A (Automotive campaign, ADGENT-AUTO-UK-TRANS):**
- Vertical: Automotive | Flight: 4 weeks
- Adgent CPM: £7.20 | Open Market CPM (same URLs): £5.40
- CPM lift: **+33%** (teal badge)
- Estimated ROAS improvement: **+28%**
- Trader note (italicised): "Activated before lunch, had fill data by next morning. First deal I've actually tested in 6 months."

**Card 2 — In-House Brand B (Finance campaign, ADGENT-FIN-UK-TRANS):**
- Vertical: Finance | Flight: 3 weeks
- Adgent CPM: £8.10 | Open Market CPM: £6.20
- CPM lift: **+31%** (teal badge)
- Estimated ROAS improvement: **+24%**
- Trader note: "The intent tier data was what sold it internally. We could explain to the client why this CPM was justified."

**Card 3 — Agency C (Travel campaign, ADGENT-TRAV-UK-TRANS):**
- Vertical: Travel | Flight: 4 weeks
- Adgent CPM: £6.80 | Open Market CPM: £4.90
- CPM lift: **+39%** (teal badge)
- Estimated ROAS improvement: **+35%**
- Trader note: "We're now running Adgent deals on all UK travel campaigns by default."

Below the three cards, a single aggregate stat bar in teal:
**Across all 3 pilots: average CPM lift +34% | average ROAS improvement +29% | 0 sales calls required**

**Design note:** Trader quotes are the social proof that lands with trader audiences — not aggregate statistics, not analyst endorsements. Peer testimony from someone with the same job title carries more weight than any brand claim. Keep quotes short, first-person, and operationally specific ("before lunch", "by next morning" signals speed better than any diagram).

---

### Slide 10 — Pricing

**Headline:**
Activate for Free. Upgrade When You Need to See the Names.

**Visual:**
Two pricing tier cards side by side, with generous whitespace between them. The "Free" card is slightly larger to emphasise the low-friction entry point.

**Card 1 — Free (no border highlight, clean white):**
Header: "Free" in large type, blue-grey
Sub-header: "No monthly fee. Pay only on media cleared."
Feature list (check icons in teal):
- Full deal catalogue browse and filter
- Performance data (fill rate, clearing price, volume)
- One-click activation to TTD and DV360
- Deal performance reporting
- Anonymised publisher composition
- Unlimited deal activations

Footer: "15% take-rate on media cleared through Adgent deals — no minimum spend."

CTA button (teal, full-width): "Browse deals now"

**Card 2 — Pro (gold top border accent, subtle warm background):**
Header: "Pro" in large type + gold "PRO" badge
Sub-header: "£299/month · £2,690/year (save 25%)"
Feature list (check icons in gold):
- Everything in Free
- Named publisher transparency (see which publishers are in each deal)
- Priority deal access (new deal IDs available 48 hours before free tier)
- Publisher-level performance breakdown in reporting
- Deal packaging requests (request a custom deal for your vertical)
- Dedicated account manager (>£100k/month Adgent spend)

Footer: "Annual billing saves £898. Pro available now — 14-day free trial."

CTA button (gold outline): "Start Pro trial"

**Below both cards:**
One line in small blue-grey text: "Enterprise pricing available for agency groups. Contact us."

**Design note:** The Free card must feel genuinely useful — not a crippled trial. The anonymised publisher data and full reporting are real value at zero cost. Pro is positioned as a transparency upgrade for traders who have already seen results, not as the entry point. Never let the Pro card overshadow the Free CTA.

---

### Slide 11 — The Ask

**Headline:**
Browse the Deal Catalogue. Activate One Deal. See Results in 24 Hours.

**Visual:**
Split layout. Left side: large, clean, centred call to action. Right side: a screenshot of the browse UI showing 3 deal cards, the same mockup as Slide 5 — but with a single deal card highlighted in teal as if about to be activated.

**Left side (full vertical height, white background):**
1. Adgent wordmark in teal at top-left (small)
2. Large headline (40px bold blue-grey): "Your first Adgent deal is one click away."
3. Step list (3 steps, teal numbered circles):
   - Browse the catalogue — no login required
   - Filter to your vertical and intent tier
   - Click Activate — live in your DSP within 24 hours
4. Primary CTA button (large, full-width, teal `#0D9488`, white text, 16px semibold): "Browse the deal catalogue →"
   - URL below button in small monospace blue-grey: `deals.adgent.ai`
5. Secondary CTA (text link below button): "Book a 15-min walkthrough instead →"
6. At bottom-left, small text: "No signup required to browse. Activation requires TTD or DV360 credentials."

**Right side:**
The deal catalogue UI mockup at 85% opacity, slightly soft-focused, with the single ADGENT-AUTO-UK-TRANS card in sharp focus — teal border, Activate button glowing. The effect: everything recedes except the action you're about to take.

**Design note:** This is a direct-response slide, not a "thank you" slide. There is no "questions?" prompt. The last thing a trader sees is the URL and a button. Remove all decorative elements. The only accent colours on this slide are teal (action) and the gold "Pro" badge visible in the background catalogue. Nothing competes with the primary CTA.

---

## Design System Guidance

### Component Library

**Deal Card:**
- Dimensions: 280px × 200px
- Border radius: 8px
- Border: 1px solid `#E5E7EB` (default), 2px solid `#0D9488` (selected/highlighted)
- Shadow: `0 1px 3px rgba(0,0,0,0.08)` default, `0 4px 12px rgba(13,148,136,0.15)` selected
- Internal padding: 16px
- Vertical pill (intent tier): 4px border-radius, `#0D9488` background, white text, 11px semibold
- CPM floor value: 28px bold, `#0D9488`
- Fill rate bar: 4px height, `#0D9488` fill, `#E5E7EB` track, 2px border-radius
- Activate button: full-width, 8px border-radius, `#0D9488` background, white text, 14px semibold, 40px height

**Filter Rail:**
- Width: 220px
- Background: `#F9FAFB`
- Section headers: 11px semibold, `#374151`, all-caps, letter-spacing 0.08em
- Checkboxes: 16px, teal checked state
- Sliders: teal handle and fill, `#E5E7EB` track

**Data Charts:**
- Line charts: 2px stroke, `#0D9488`, dots at data points 4px radius
- Benchmark lines: 1px dashed stroke, `#9CA3AF`
- Bar charts: `#0D9488` primary, `#D1FAE5` light for secondary
- Axis labels: 11px, `#6B7280`
- Grid lines: 1px, `#F3F4F6`

**Status Badges:**
- Live: 6px green dot (`#10B981`) + "Live" text in `#374151`
- Pro: gold `#D97706` background, white text, 10px semibold, 4px border-radius, all-caps
- Intent tier pills: Transactional → teal, Commercial → gold `#D97706`, Informational → blue-grey `#374151`, all with white text

**CTA Buttons:**
- Primary: `#0D9488` background, white text, 8px border-radius, 44px height, 16px semibold
- Secondary (Pro): 2px solid `#D97706` border, `#D97706` text, transparent background
- Hover states: 10% brightness increase on primary, `#D97706` background fill on Pro

### Typography Scale

| Role | Font | Size | Weight | Colour |
|---|---|---|---|---|
| Slide headline | Inter | 40px | 700 | `#111827` |
| Section header | Inter | 24px | 600 | `#111827` |
| Body copy | Inter | 16px | 400 | `#374151` |
| Data value (large) | Inter | 28px | 700 | `#0D9488` |
| Data label | Inter | 12px | 500 | `#6B7280` |
| Deal ID | JetBrains Mono | 13px | 500 | `#0D9488` |
| URL / code | JetBrains Mono | 14px | 400 | `#374151` |
| Pill / badge | Inter | 11px | 600 | White |

### Spacing System

- Base unit: 4px
- Card internal padding: 16px (4 × base)
- Section gap: 32px (8 × base)
- Column gutter: 24px (6 × base)
- Slide margin: 48px (12 × base) on all sides

### Layout Grid

- Slide dimensions: 1920 × 1080px (16:9)
- Content area: 1824px wide (48px margin each side)
- 12-column grid, 24px gutters
- Filter rail: 3 columns (220px)
- Main content: 9 columns (full-width minus rail minus gutter)
- Two-column layouts: 5 columns | 1 column gap | 6 columns

### Motion (for interactive / animated versions)

- Card hover: `transform: translateY(-2px)` + shadow elevation increase, 150ms ease-out
- Filter application: deal card grid re-sorts with 200ms fade + position transition
- Activate button: 100ms press scale to 97%, 150ms spring return
- Step flow animation (Slide 7): cards appear sequentially with 200ms delay between each, slide-in from left
- Chart draw-on: line charts animate from left to right over 800ms on slide entry

### Accessibility Notes

- All teal-on-white text meets WCAG AA (contrast ratio 4.8:1 at 16px)
- All gold-on-white text at 14px+ meets WCAG AA (contrast ratio 3.1:1 — use sparingly at small sizes, prefer gold on white for badges only)
- Fill rate bars include numerical percentage labels — do not rely on bar length alone
- All chart data includes a numerical annotation at final data point
- Deal card "Activate" buttons include deal ID in the accessible label: "Activate ADGENT-AUTO-UK-TRANS"
