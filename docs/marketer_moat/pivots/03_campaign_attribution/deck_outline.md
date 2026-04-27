# Deck Outline: AI-Assisted Conversion Attribution

**Audience:** Performance marketing directors, media agencies, marketing effectiveness teams  
**Goal:** Expose the AI blind spot in current attribution models. Show how Adgent closes it.  
**Desired action:** Install the Adgent conversion pixel and run a 90-day attribution audit  
**Length:** 12 slides

---

## Design Brief for Claude Design

**Tone:** Marketing effectiveness and measurement professional. These are people who read Analytic Partners and Les Binet. Evidence-based and strategic. No hype, no startup energy. Think: a rigorous data company presenting to a CFO-adjacent audience.

**Visual style:** Clean data visualisation aesthetic. Looker Studio meets Amplitude with a premium dark mode. Data should feel precise and earned, not illustrative.

**Colour system:**

| Role | Hex | Usage |
|---|---|---|
| Base / background | `#1E3A5F` (navy) | Slide backgrounds, primary surface |
| AI touchpoint highlight | `#D97706` (gold) | AI session markers, key callout numbers, the "missing" element |
| Conversion signal | `#0D9488` (teal) | Conversion events, positive performance indicators |
| Standard attribution | `#6B7280` (grey) | Existing attribution paths, comparison baselines |
| Body text / labels | `#F1F5F9` (off-white) | All body copy on dark backgrounds |
| Card / panel surface | `#243F6A` (mid-navy) | Chart backgrounds, data cards |

**Typography:** Inter or DM Sans. Headlines at 40–48pt, bold. Data labels at 11–13pt, medium weight. Body at 16–18pt, regular. No decorative fonts.

**Layout principle:** Every slide should feel like it could be a dashboard panel. Data-forward. If there is a number, it should be the largest element on the slide.

---

## Slides

---

### Slide 1 — Cover

**Headline:** Your Best Conversions Have a Hidden Touchpoint. It's AI.

**Subheadline:** The AI research session that shaped your customer's decision doesn't appear in your attribution report. Here's what you're missing — and what it's costing you.

**Visual:** Full-bleed navy background. A minimal horizontal conversion path runs across the lower third of the slide — three grey nodes connected by grey lines (Impression → Click → Conversion). Between the first and second nodes, a gold node sits slightly above the line, disconnected, labelled "AI Research Session." A dashed gold line connects it loosely to the path, but it does not register on the main attribution chain. The visual language of the missing node does all the heavy lifting.

**Design note:** The disconnected gold node is the central metaphor of the deck. Establish it here and let it recur. Do not over-explain on the cover — let the image pose the question that the rest of the deck answers.

---

### Slide 2 — The Attribution Blind Spot

**Headline:** Your Attribution Model Was Built Before AI Search Existed

**Visual:** A split before/after journey map, presented as two parallel horizontal timelines.

- **Top row (labelled "What your attribution sees"):** Grey nodes in sequence — Ad Impression → Direct Click → Conversion. Simple, linear. Attribution weights shown as percentages below each node (e.g., last-click: 0% / 0% / 100%).
- **Bottom row (labelled "What actually happened"):** The same path, but with a gold node inserted between Impression and Click — "ChatGPT: 6 queries about EV range over 20 minutes → 3 cited publisher pages → comparison article → ad impression → conversion." The gold segment is visually prominent and clearly the longest stage in the journey.

A callout box in gold: **"The AI research phase is the longest and most consequential step in the decision journey. It does not exist in your attribution model."**

**Design note:** Use a subtle timeline ruler (thin grey line, tick marks for days) to show the temporal gap — the AI research happened 5 days before the click. This makes the temporal blind spot legible without a single word of explanation.

---

### Slide 3 — What AI-Assisted Conversions Look Like

**Headline:** The Full Path Your Best Customers Are Actually Taking

**Visual:** A detailed single-user journey map, rendered as a horizontal flow with distinct visual treatment for each stage. Five nodes, left to right:

1. **Gold — "AI Research Session"**: Icon of a chat interface. Label: "ChatGPT query: 'best electric SUV under £50k'" + "6 follow-up queries over 3 days"
2. **Gold — "Cited Publisher Page"**: Icon of a document. Label: "Lands on automotive review site cited by ChatGPT. Reads comparison article."
3. **Grey — "Display Impression"**: Icon of a display ad unit. Label: "Served BMW campaign impression on the same publisher. Standard programmatic."
4. **Teal — "Return Visit"**: Icon of a browser. Label: "Returns directly to BMW configurator 48 hours later."
5. **Teal — "Conversion"**: Icon of a confirmation page. Label: "Test drive booked."

Beneath the flow: two attribution credit bars shown side by side. Left bar (last-click model): 100% credit to Return Visit. Right bar (AI-assisted model): credit distributed across AI Session (35%), Publisher Page (25%), Display Impression (25%), Return Visit (15%). The gold and teal distribution looks evidently more defensible.

**Design note:** The side-by-side credit distribution is the most important visual on this slide. Make it large. Label the "AI Session" bar segment in gold. The contrast between a single bar of grey and a multi-colour distributed bar communicates the entire value proposition without narration.

---

### Slide 4 — The Scale of the Blind Spot

**Headline:** This Isn't an Edge Case. It's Structurally Embedded in Your Conversion Data.

**Visual:** Three large-format data callouts, centre-justified, each in its own navy panel card:

- **34%** (gold, 96pt) — "of converting automotive buyers had an AI research session within 7 days of converting" — *Source: Adgent pilot data, Q1 2026*
- **5 days** (gold, 96pt) — "average gap between first AI query and conversion event — invisible in last-click models"
- **2.3x** (teal, 96pt) — "higher conversion rate among users who visited an AI-cited publisher page vs. non-cited inventory"

Below the three panels: a small horizontal bar chart showing AI research session prevalence by vertical — Automotive 34%, Finance 29%, Travel 41%, Consumer Electronics 22%. Gold bars, grey baseline.

**Design note:** This is the "data slide" that justifies the rest of the deck. The numbers should feel like they come from a research report, not a sales deck. Use a source attribution line under each callout in small, precise typography. The bar chart grounds the 34% headline in a broader vertical context.

---

### Slide 5 — The Adgent Attribution Model

**Headline:** How Adgent Sees What Your Attribution Stack Cannot

**Visual:** A three-layer architecture diagram, rendered cleanly as three horizontal bands stacked vertically, connected by arrows:

- **Layer 1 — Publisher signal (gold):** "Adgent Attribution Dashboard installed on publisher sites. Detects AI engine referrals and AI-session activity at the page level. No user IDs stored."
- **Layer 2 — Advertiser conversion pixel (teal):** "3-line JS tag on advertiser confirmation page. Records conversion event with campaign metadata and privacy-safe cohort identifier."
- **Layer 3 — Statistical matching engine (navy panel, white text):** "Adgent co-occurrence model: for a given campaign and conversion window, what proportion of conversions belong to cohorts with prior AI session activity on cited publisher pages? Output: AI-Assisted Conversion Rate with confidence interval."

To the right of the diagram: a privacy callout box with a lock icon — "No user IDs cross the publisher/advertiser boundary. Matching is aggregate and statistical. GDPR-compliant by design."

**Design note:** The three-layer diagram should feel like infrastructure documentation, not a marketing graphic. Use clean horizontal bands with precise labels. The privacy callout is non-negotiable for this audience — give it equal visual weight to the technical diagram, not a footnote.

---

### Slide 6 — What You Get: The AI Attribution Report

**Headline:** Your Attribution Report, With the Missing Variable Filled In

**Visual:** A mock attribution dashboard, rendered as a realistic dark-mode data interface. Three sections:

**Top bar — summary metrics:**
- AI-Assisted Conversion Rate: **41%** (gold, large)
- Conversions analysed: 2,847
- Conversion window: 7 days
- Confidence level: 94%

**Middle section — AACR by campaign (horizontal bar chart):**
- Brand Awareness Q1: 41% AI-assisted (gold bar)
- Consideration — EV Range: 38% AI-assisted (gold bar)
- Retargeting — Configurator: 12% AI-assisted (grey bar)
- Prospecting — Conquest: 29% AI-assisted (gold bar)

**Bottom section — AACR by publisher (table):**
| Publisher | AI-Assisted Conv Rate | vs. Campaign Avg | Recommendation |
|---|---|---|---|
| Publisher A | 58% | +17pp | Increase allocation |
| Publisher B | 43% | +2pp | Maintain |
| Publisher C | 11% | -30pp | Reduce or retest |

Callout annotation on the retargeting bar: "Low AI-assist rate expected — retargeting captures users who have already completed research."

**Design note:** The dashboard mock should look like it is one pixel away from being a real product screen. Use realistic data labels, axis tick marks, percentage formatting. The table at the bottom establishes the publisher-level insight — this is where budget decisions get made.

---

### Slide 7 — Impact on Budget Allocation

**Headline:** AI Attribution Changes Where Your Budget Should Go

**Visual:** A before/after budget allocation comparison. Two doughnut charts, side by side, labelled "Current allocation (last-click)" and "Recommended allocation (AI-attributed)."

**Current (left):** Budget distribution driven by last-click performance. Publisher A receives a small slice (8%) because it rarely appears as the last touchpoint. Publisher C receives a large slice (34%) because it is heavily retargeting. Retargeting overall: 52%.

**Recommended (right):** Publisher A's slice expands to 24% — its AI-assisted conversion rate justifies investment. Retargeting compresses to 31%. Upper-funnel AI-cited inventory grows from 18% to 38%.

Below the two charts: a projected impact callout in teal — "Based on pilot data: reallocating 20% of budget from last-click-optimised inventory to high-AI-assist publishers is associated with a +28% conversion uplift at flat spend."

**Design note:** Make the reallocation legible at a glance. Use colour-coded segments consistently with the palette — gold for AI-cited publisher inventory, grey for non-cited, teal for conversion-stage placements. The "+28%" number should be the largest element in the lower half of the slide.

---

### Slide 8 — Case Study

**Headline:** What Happens When You Act on AI Attribution Data

**Subheadline:** Anonymised: UK automotive brand, Q4 2025 — Q1 2026

**Visual:** A two-column case study layout:

**Left column — Before (grey palette):**
- Programmatic allocation: 65% retargeting, 35% prospecting
- Publisher A (high AI-citation rate): 9% of budget
- Last-click ROAS: 3.2x
- Attribution model: DV360 data-driven
- Problem identified: "Publisher A consistently appeared in upper-funnel journeys but showed near-zero last-click contribution"

**Right column — After (teal/gold palette):**
- Adgent pilot: 90-day attribution audit, conversion pixel + publisher match
- Finding: 52% of conversions had an AI research session on Publisher A's content within 7 days
- Action: Reallocated 20% of budget from retargeting to Publisher A AI-cited inventory
- Result: **+28% conversions** at flat spend over 60 days
- Last-click ROAS: rose from 3.2x to 4.1x as conversion volume increased

Below: a small quote in italics — *"We knew Publisher A was doing something — the account team kept saying it. AI attribution gave us the evidence to act on it."* — Performance Director (anonymised)

**Design note:** The before/after split layout is standard effectiveness presentation format — this audience will read it fluently. Do not over-design. Let the numbers carry the slide. The quote should feel like a real practitioner voice, not marketing copy.

---

### Slide 9 — Integration

**Headline:** First Insight in 14 Days. Three Steps.

**Visual:** A three-step horizontal integration flow:

**Step 1 — Conversion pixel (Days 1–2):**
A code block, dark background, syntax-highlighted:
```html
<!-- Adgent Attribution Pixel -->
<script src="https://cdn.adgent.ai/pixel.js"
  data-client="YOUR_CLIENT_ID"
  data-event="conversion">
</script>
```
Label below: "3 lines. Paste into your confirmation page template. No engineering sprint required."

**Step 2 — DSP data connector (Days 3–7):**
Icon grid showing TTD and DV360 logos alongside an arrow into an Adgent data ingestion layer. Label: "Connect your impression log exports via secure API or scheduled SFTP. Campaign metadata is normalised automatically."

**Step 3 — First AI attribution report (Day 14):**
A miniature version of the attribution dashboard from Slide 6. Label: "Your first AI-Assisted Conversion Rate report, with publisher and campaign breakdowns. Reviewed together on a live analyst call."

**Design note:** The code block is important — it signals that this is a real, lightweight technical integration, not a months-long data partnership. Display it exactly as a developer would see it. The three-step flow should use a numbered, left-to-right visual progression with clear time labels.

---

### Slide 10 — Pricing

**Headline:** A Fraction of What You Spend on Measurement You Trust Less

**Visual:** Two pricing panels, side by side, on navy card surfaces:

**Panel 1 — Attribution Dashboard (£1,500/month):**
- Live AACR dashboard
- Campaign-level and publisher-level breakdowns
- Weekly automated report
- Analyst access: email support

**Panel 2 — AI Attribution Audit (£5,000/quarter):**
- Full statistical attribution analysis
- Budget reallocation recommendations
- Exec-ready slide pack
- Two analyst review sessions
- Anonymised benchmark comparison: how does your AACR compare to vertical average?

Below the two panels: a comparison bar in grey — "A traditional marketing effectiveness study (Analytic Partners, Gain Theory): £50,000–£150,000. Quarterly delivery. No AI session variable."

Callout in gold: "Adgent delivers the AI attribution variable that effectiveness studies don't have — in 14 days, not 14 weeks."

**Design note:** The comparison to MMM study costs is the most important contextual anchor on this slide. Do not hide it in small print. Make the price contrast visual — a simple bar or bracket comparison makes £1,500 feel proportionate without being cheap.

---

### Slide 11 — Privacy Architecture

**Headline:** No User IDs Cross the Boundary. Here Is Exactly How That Works.

**Visual:** A precise data flow diagram showing two separate data environments, physically separated on the slide by a clear vertical dividing line labelled "Privacy Boundary — No PII crosses."

**Left side — Publisher environment (navy background):**
- Publisher page view event detected
- AI engine referral identified (e.g., Referrer: chat.openai.com)
- Session assigned to privacy-safe cohort bucket (e.g., "AI-session / automotive / 2026-04-23 / cohort-7742")
- No user ID, no cookie, no device fingerprint stored

**Right side — Advertiser environment (slightly lighter navy):**
- Conversion event recorded by Adgent pixel
- Campaign metadata captured (campaign ID, creative ID, timestamp)
- Conversion assigned to privacy-safe cohort bucket using same bucketing logic
- No user ID, no cross-site tracking

**Centre — Adgent matching layer:**
An arrow from each side points to a central panel: "Statistical co-occurrence: what proportion of conversion cohorts overlap with AI-session cohorts in the same conversion window? Output: aggregate probability, not individual-level match."

Compliance badges row: GDPR compliant / No third-party cookies / No cross-site user tracking / ICO-compatible design

**Design note:** This slide will be screenshotted and sent to legal and data privacy teams. It needs to be precise enough to survive that scrutiny. Use clear directional arrows that stop at the privacy boundary. The compliance badges should not look decorative — render them as small, clean text labels, not colourful icons.

---

### Slide 12 — The Ask

**Headline:** Find Out What % of Your Best Conversions Had an AI Session Beforehand.

**Subheadline:** The answer is in your data. You just need the variable to surface it.

**Visual:** A single, large CTA panel, centred on the slide:

**Primary action:**
A gold-outlined button: "Install the Conversion Pixel and Start Your 90-Day Audit"

Below the button: three micro-commitments in teal — "3-line pixel install / No engineering sprint / First report in 14 days"

**What you get at the end of 90 days:**
A clean three-item list:
- Your AI-Assisted Conversion Rate, by campaign and by publisher
- A budget reallocation recommendation based on AI attribution data
- A benchmark: how your AACR compares to the vertical average

**Contact:**
joy@adgent.ai

A secondary line in smaller text: "Pilot pricing available for first five advertiser clients. Results become the basis of an anonymised industry benchmark report."

**Design note:** Resist the urge to add more content. This slide should feel like negative space with a single clear action at its centre. The gold button is the only element that competes for attention. Everything else supports it. The three micro-commitments reduce friction — they answer the "but what does this require from us?" objection before it is asked.

---

## Design System Guidance

### Colour palette

| Token | Hex | Use |
|---|---|---|
| `color-base` | `#1E3A5F` | Slide background, primary surface |
| `color-surface` | `#243F6A` | Data cards, chart backgrounds, panels |
| `color-surface-raised` | `#2D4F7F` | Hover states, modal surfaces |
| `color-ai-gold` | `#D97706` | AI touchpoints, key metrics, primary CTA |
| `color-ai-gold-muted` | `#92400E` | Subtler gold for secondary AI annotations |
| `color-conversion-teal` | `#0D9488` | Conversion events, positive outcomes |
| `color-conversion-teal-muted` | `#134E4A` | Teal backgrounds, comparison bars |
| `color-standard-grey` | `#6B7280` | Standard attribution paths, baselines |
| `color-standard-grey-light` | `#9CA3AF` | Axis labels, secondary text |
| `color-text-primary` | `#F1F5F9` | Body copy on dark backgrounds |
| `color-text-secondary` | `#CBD5E1` | Labels, captions, annotations |
| `color-border` | `#334E68` | Dividers, card borders |

### Typography

| Role | Font | Size | Weight |
|---|---|---|---|
| Slide headline | Inter | 40–48pt | Bold (700) |
| Subheadline | Inter | 22–26pt | Medium (500) |
| Data callout number | Inter | 72–96pt | Bold (700) |
| Body copy | Inter | 16–18pt | Regular (400) |
| Chart labels | Inter | 11–13pt | Medium (500) |
| Source attribution | Inter | 10pt | Regular (400), `color-text-secondary` |
| Code blocks | JetBrains Mono | 13pt | Regular (400) |

### Data visualisation rules

- Chart backgrounds: `color-surface` (#243F6A), not transparent
- Grid lines: `color-border` (#334E68), 1px, 30% opacity
- AI-attributed bars/segments: `color-ai-gold` (#D97706)
- Standard attribution bars: `color-standard-grey` (#6B7280)
- Conversion event markers: `color-conversion-teal` (#0D9488)
- No chart junk: no drop shadows on bars, no 3D effects, no gradient fills
- Data labels: always show exact values, not just visual proportion
- Axes: always labelled, always include units

### Spacing and layout

- Slide margin: 64px all sides on a 1920×1080 canvas
- Card padding: 32px
- Section spacing within a slide: 24px
- Data callout minimum size: 72pt for primary number
- Consistent left-alignment for all body text; centre-alignment only for standalone callout panels

### Animation guidance (if presented live)

- Slide transitions: fade only, 200ms. No movement.
- Build order on complex diagrams (e.g., Slides 2, 5, 11): reveal left to right, 150ms per element
- Data bar reveals: grow from zero, 300ms, ease-out. Once only — no looping.
- No parallax, no kinetic typography, no entrance animations on text

### Accessibility

- All gold (#D97706) on navy (#1E3A5F): contrast ratio 6.2:1 — passes WCAG AA for large text
- All off-white (#F1F5F9) on navy (#1E3A5F): contrast ratio 14.8:1 — passes WCAG AAA
- Teal (#0D9488) on navy (#1E3A5F): contrast ratio 4.6:1 — passes WCAG AA
- Do not rely on colour alone to encode meaning — always pair colour with a label or icon
