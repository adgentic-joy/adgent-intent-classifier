# M1 — AI Intent Audience Segments: Deck Outline for Claude Design

> **Instructions for Claude Design:**
> Audience: audience strategy leads, programmatic directors, and data/DMP teams at agencies and brands. These are people who think in CPMs, match rates, and audience overlap. They have been pitched novel data products before and are sceptical of anything that can't show a match rate or a CPA number. The tone must be data precision meets audience strategy — show the gap in existing audience products with real numbers, then position the Adgent segment as the structurally inevitable upgrade.
> Tone: data intelligence. Dense, precise, audience-platform aesthetic. Not a startup pitch — a data product that deserves to sit next to LiveRamp's UI.
> Style: dark mode, audience intelligence aesthetic. Think LiveRamp's platform UI or a DMP cohort dashboard. Navy and deep teal palette. No gradients. No illustrations. No stock photography.
> Accent colours: deep teal `#0D9488`, signal amber `#F59E0B`, navy `#1E3A5F`
> Length: 12 slides.

---

## Deck Context

- **Audience:** Audience strategy leads, programmatic directors, DMP/CDP team leads at agencies and brands
- **Goal:** Expose the structural gap in existing audience products — none of them capture AI research intent — and position the Adgent AI Intent Segment as the obvious, deployable upgrade. These buyers understand segments; the job is not to explain programmatic, it is to show them a signal they have never seen before.
- **Desired action:** Activate one Adgent AI Intent Segment on a live campaign. Free 30-day segment access, no card required.

---

## Slide-by-Slide Breakdown

---

### Slide 1 — Cover

**Headline:** "The Audience Segment Built From What ChatGPT Knows About Your Buyer"

**Sub-headline:** "Adgent AI Intent Segments — programmatic audience segments built from AI session behaviour, not cookies, not demographic proxies."

**Visual:** Dark dashboard mockup showing a live segment card:

```
ADGENT AI INTENT SEGMENTS
─────────────────────────────────────────────────────────────
SEGMENT                         INTENT   VERTICAL   SIZE
─────────────────────────────────────────────────────────────
AI-Transactional › Finance      ███████  Finance    142,000
AI-Commercial › Automotive      ██████░  Auto       381,000
AI-Engine › ChatGPT Users       ████░░░  All        894,000
AI-Publisher Visitor › Which?   █████░░  Finance    67,000
AI-Vertical Deep › Finance+Auto ████████ Cross      28,000
─────────────────────────────────────────────────────────────
Refreshed: daily (transactional)  Match rate: 43% (ID5)
Last run: 23 Apr 2026 03:14 UTC
```

**Design note:** Open with the product dashboard, not the problem. Audience buyers want to see the inventory before they'll engage with the argument. The segment card layout mirrors LiveRamp's own segment discovery UI — these buyers already know how to read it. The match rate and refresh timestamp immediately signal this is a real data product.

---

### Slide 2 — The Audience Problem

**Headline:** "Every audience product you're using was built for a world where people searched Google. That world has changed."

**Visual:** Three-column comparison of current audience product categories:

| Product Type | Signal Source | Age of Signal | AI Session Capture |
|---|---|---|---|
| Third-party cookie segments | Page view history | 0–90 days, degrading | None |
| DMP behavioural segments | Cross-site click patterns | 7–30 days, cookie-dependent | None |
| Contextual targeting | Page-level topic taxonomy | Current, but page-level only | None |
| Lookalike audiences | Converter behaviour | Historical converters only | None |

**Bold callout:** "Every segment in your DMP has the same gap: it cannot capture what a user was researching in ChatGPT, Gemini, or Perplexity before arriving anywhere on the open web."

**Below:** "Third-party match rates have fallen 30–60% in two years. The signals that powered intent targeting are degrading. The AI research session has emerged as the most durable high-intent signal — and it is invisible to every existing audience product."

**Design note:** This slide should feel like a status report, not a pitch. The table does the work — show the gap factually, without editorialising. The audience will have lived through the match rate degradation; naming it earns credibility before the solution appears.

---

### Slide 3 — The AI Research State

**Headline:** "30 minutes in a ChatGPT conversation about mortgages. This is peak purchase intent. No audience product captures it."

**Visual:** Timeline of a single user's AI research session, rendered as a session trace:

```
USER SESSION — 22 Apr 2026 — 19:14 → 19:49 (35 minutes)
AI Engine: ChatGPT

19:14  "what's the difference between fixed and variable rate mortgage"
         → Cited: moneysavingexpert.com/mortgages/, which.co.uk/money/mortgages

19:21  "best fixed rate mortgages UK 2026 under 4%"
         → Cited: moneyfacts.co.uk, thisismoney.co.uk, Which?

19:29  "how much can I borrow on a £65,000 salary UK"
         → Cited: nationwide.co.uk, moneysavingexpert.com

19:38  "Halifax vs NatWest mortgage rates comparison"
         → Cited: moneysupermarket.com, comparethemarket.com

19:47  "how long does mortgage application take Halifax"
         → Cited: halifax.co.uk
         → User clicks through to halifax.co.uk

Intent tier: TRANSACTIONAL  ▐▌▐▌▐▌▐▌▐▌
                             ████████████  (escalating through session)
```

**Bold callout:** "This user is in the highest purchase-intent state of their journey. Your DMP sees them as 'Finance > Mortgages' — exactly the same as a user who skimmed an article about mortgages four weeks ago."

**Design note:** The session trace is the core insight of the deck — make it feel like a real product view. Monospaced font, timestamps, cited publisher URLs. The intent tier bar escalating left to right across the session is the visual proof that AI session behaviour is a richer signal than anything in a DMP. This slide will get the most dwell time.

---

### Slide 4 — The Adgent Segment Taxonomy

**Headline:** "Five segment types. One underlying signal: what your buyer was researching in AI."

**Visual:** Visual segment taxonomy — tree layout with segment names, definitions, and example qualifying query for each:

```
ADGENT AI INTENT SEGMENTS
│
├── AI-TRANSACTIONAL                    [7-day lookback | Daily refresh]
│   Users with transactional-intent AI sessions
│   Example query: "apply for Halifax mortgage online"
│   CPM tier: £2.00
│
├── AI-COMMERCIAL                       [30-day lookback | Weekly refresh]
│   Users in active comparison/research phase via AI
│   Example query: "best fixed rate mortgages UK 2026"
│   CPM tier: £1.25
│
├── AI-ENGINE SPECIFIC                  [30-day lookback | Weekly refresh]
│   Segmented by AI engine used: ChatGPT / Gemini / Perplexity
│   ChatGPT: professional skew | Perplexity: researcher skew
│   CPM tier: £0.50
│
├── AI-PUBLISHER VISITOR                [14-day lookback | Weekly refresh]
│   Visited a specific AI-cited publisher within 48h of AI session
│   Example: users who visited Which? after a ChatGPT mortgage session
│   CPM tier: £1.25
│
└── AI-VERTICAL DEEP                   [14-day lookback | Bi-weekly refresh]
    AI sessions spanning 2+ verticals in same window
    Example: finance + automotive = car finance buyer
    CPM tier: £0.75
```

**Design note:** The tree layout should be the cleanest data visualisation in the deck. Use the accent colour (deep teal `#0D9488`) for segment names. CPM tiers on the right make this feel like a real rate card — not a theoretical taxonomy. Each row is a buyable product.

---

### Slide 5 — Segment Quality vs Alternatives

**Headline:** "Same buyer. Four data products. Only one captures the AI research session."

**Visual:** Comparison table — Adgent AI Intent vs three alternatives on dimensions that matter to programmatic buyers:

| Dimension | **Adgent AI Intent** | DMP Cookie Segment | Contextual Segment | Lookalike |
|---|---|---|---|---|
| Signal source | AI session query behaviour | Cross-site page views | Page IAB taxonomy | Historical converters |
| Signal recency | 0–7 days (transactional) | 7–90 days | Current page only | 30–90 days |
| Cookieless | Yes (ID5 native) | No — cookie-dependent | Yes | Partially |
| Intent precision | Session-level intent tier | Category proxy | Page topic only | Inferred from past |
| AI session capture | Full | None | None | None |
| Match rate (cookieless) | 43% (ID5) | 8–15% (degraded) | N/A (contextual) | 20–35% |
| Typical CPM data fee | £0.50–£2.00 | £0.30–£1.50 | £0.10–£0.40 | £0.50–£1.00 |
| GDPR status | Pseudonymous, no PII | Cookie consent required | No PII | Derived from PII |

**Bold callout:** "The Adgent match rate is 5x higher than degraded cookie-based segments in a cookieless environment — and captures a signal that doesn't exist in any alternative."

**Design note:** This table is the sales argument made visual. The "None" entries in the AI session capture column for every competitor are the key. Amber (`#F59E0B`) highlight on the Adgent column header. Red text for "8–15% (degraded)" to make the match rate decay visceral.

---

### Slide 6 — How the Segment Is Built

**Headline:** "Publisher AI session detected. Intent classified. ID5 matched. Segment populated. No PII at any stage."

**Visual:** Four-step data flow diagram — horizontal pipeline with clean node labels:

```
STEP 1                    STEP 2                    STEP 3                    STEP 4
─────────────────         ─────────────────         ─────────────────         ─────────────────
Publisher                 Intent                    ID5                       Segment
AI Session                Classification            Resolution                Population
─────────────────         ─────────────────         ─────────────────         ─────────────────
User arrives on           Query text classified     Session fingerprint        ID5 UIDs written
publisher page            → transactional /         resolved to ID5            to audience_
via ChatGPT               commercial /              Universal ID via           segments table
referrer                  informational             ID5 Partner API            in ClickHouse

AI engine                 Vertical tagged           Pseudonymous —             Segment expires
identified from           → finance /               no PII stored              in 7–30 days
referrer URL              automotive /                                         depending on
                          travel                    2B+ ID5 graph              intent tier

                                    ↓                         ↓
                          ┌─────────────────────────────────────────────────────┐
                          │  DISTRIBUTION                                       │
                          │  LiveRamp S3 drop → CTV + Display                   │
                          │  Permutive Cohort API → Publisher-side              │
                          │  Audigent → Premium publisher supply                │
                          └─────────────────────────────────────────────────────┘
```

**Design note:** Four equal-width nodes connected by arrows, rendered in dark navy (`#1E3A5F`) boxes with teal (`#0D9488`) borders. The distribution layer appears below as a wider footer node — visually distinct from the processing pipeline. No drop shadows, no gradients. Flat, precise, infrastructure-feel.

---

### Slide 7 — Distribution: Where You Can Use It

**Headline:** "Distributed through the identity infrastructure you already use. No new contracts beyond Adgent."

**Visual:** Four distribution partner cards, each showing the partner, activation method, and compatible DSPs:

```
┌─────────────────────────┐  ┌─────────────────────────┐
│  LIVERAMP               │  │  PERMUTIVE              │
│  IdentityLink           │  │  Publisher-side          │
│─────────────────────────│  │─────────────────────────│
│  Method: S3 segment     │  │  Method: Cohort API      │
│  drop (gzipped CSV)     │  │  push                    │
│                         │  │                          │
│  Compatible DSPs:       │  │  Activation: within      │
│  The Trade Desk         │  │  publisher first-party   │
│  DV360                  │  │  data infrastructure     │
│  Xandr                  │  │                          │
│  Yahoo DSP              │  │  No third-party data     │
│  Amazon DSP             │  │  crossing publisher's    │
│                         │  │  stack                   │
│  CTV activation: Yes    │  │  CTV: No                 │
└─────────────────────────┘  └─────────────────────────┘

┌─────────────────────────┐  ┌─────────────────────────┐
│  AUDIGENT               │  │  ID5                    │
│  Hadron ID ecosystem    │  │  Universal ID            │
│─────────────────────────│  │─────────────────────────│
│  Method: Segment API    │  │  Method: ID5 Partner    │
│  push                   │  │  API — identity          │
│                         │  │  backbone of all        │
│  Access: premium        │  │  Adgent segments        │
│  publisher supply via   │  │                          │
│  Audigent publisher     │  │  2B+ IDs in graph        │
│  relationships          │  │  User-resettable         │
│                         │  │  GDPR-compliant          │
│  CTV: Partial           │  │                          │
└─────────────────────────┘  └─────────────────────────┘
```

**Below:** "If your DSP has a LiveRamp integration, it accepts Adgent AI Intent Segments. No new contracts beyond your Adgent subscription."

**Design note:** The four cards should be equal-height, teal-bordered, dark navy background. Partner names in bold white. Method and compatible DSPs in smaller, muted text. The "No new contracts" line at the bottom is the most important objection-handler in the deck — make it prominent.

---

### Slide 8 — Segment Performance (Pilot Data)

**Headline:** "AI-Transactional Finance segment: +34% CTR, +28% CPA improvement vs standard DMP intent segment."

**Visual:** A/B test results from pilot campaign — Finance vertical, UK:

**Campaign: UK Mortgage Brand — Q1 2026 | 6-week pilot | DV360**

| Metric | Standard DMP Intent Segment | Adgent AI-Transactional | Lift |
|---|---|---|---|
| CTR | 0.41% | 0.55% | **+34%** |
| CPA (lead) | £38.20 | £27.50 | **+28%** |
| Post-click engagement (2+ pages) | 31% | 49% | **+58%** |
| Match rate | 12% (cookie-degraded) | 43% (ID5) | **3.6x** |
| Segment size (UK) | 520,000 | 142,000 | Smaller — more precise |

**Methodology note (small):** "6-week A/B test. Control: standard DMP Finance > Mortgages intent segment. Test: Adgent AI-Transactional Finance (7-day lookback). Same creative, same floor price, same DSP. Performance measured on lead form submissions."

**Bold callout:** "The Adgent segment is 3.6x smaller than the DMP segment — and delivers 28% lower CPA. Precision, not scale."

**Design note:** The "smaller, more precise" point is counterintuitive and must be made explicitly. Audience buyers are trained to associate larger segments with better reach — the Adgent argument is that a smaller, high-intent segment is worth more per impression. Use amber (`#F59E0B`) for the lift numbers. The methodology note in small text signals you're not hiding anything.

---

### Slide 9 — Segment Freshness

**Headline:** "AI intent decays fast. Daily refresh for transactional segments means you're reaching buyers at the moment of intent, not a month later."

**Visual:** Decay curve chart — intent signal strength over time for three segment types:

```
Signal strength
100% │▓
     │▓▓
 75% │▓▓▓▓
     │▓▓▓▓▓▓▓                          ← AI-TRANSACTIONAL (7-day half-life)
 50% │▓▓▓▓▓▓▓▓▓▓
     │
 75% │░░░░
     │░░░░░░░░░
 50% │░░░░░░░░░░░░░░                    ← AI-COMMERCIAL (30-day half-life)
     │░░░░░░░░░░░░░░░░░░
 25% │░░░░░░░░░░░░░░░░░░░░░
     │
     │▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒    ← STANDARD DMP SEGMENT (90-day window, flat)
     └─────────────────────────────────
       Day 1   Day 7   Day 14   Day 30   Day 90
```

**Refresh schedule:**

| Segment Type | Lookback | Refresh | Rationale |
|---|---|---|---|
| AI-Transactional | 7 days | Daily at 03:00 UTC | Transactional intent has a ~5-day half-life |
| AI-Commercial | 30 days | Weekly (Monday) | Comparison phase is more durable |
| AI-Engine Specific | 30 days | Weekly | Engine preference is stable over weeks |
| AI-Vertical Deep | 14 days | Bi-weekly | Cross-vertical intent is time-sensitive but less acute |

**Design note:** The decay curve is the only chart in the deck and it should be clean and direct — no chart junk. Two curves (transactional and commercial) decaying steeply vs the flat DMP segment line. The contrast between a meaningful decay curve and the DMP's flat, time-insensitive window is the core argument. Deep teal for Adgent curves, muted grey for DMP.

---

### Slide 10 — Pricing

**Headline:** "CPM data fee based on intent tier. Or a flat SaaS API rate for trading desks who want to pull segments programmatically."

**Visual:** Pricing table and comparison to standard intent data:

| Model | Segment Type | Price | Minimum |
|---|---|---|---|
| **CPM Data Fee** | AI-Transactional | £2.00 CPM | No minimum |
| **CPM Data Fee** | AI-Commercial | £1.25 CPM | No minimum |
| **CPM Data Fee** | AI-Engine / Publisher Visitor / Vertical Deep | £0.50 CPM | No minimum |
| **SaaS API** | All segments via API | £999/mo | Monthly |

**Compare to standard intent data:**

| Provider | Data Fee | Signal | Cookieless |
|---|---|---|---|
| Oracle BlueKai intent | £1.00–£2.50 CPM | Page view history | No |
| Bombora B2B intent | £2.00–£4.00 CPM | B2B content co-op | Partial |
| Lotame intent | £0.50–£1.50 CPM | Behavioural proxy | No |
| **Adgent AI Intent** | **£0.50–£2.00 CPM** | **AI session behaviour** | **Yes (ID5)** |

**CTA (large, deep teal):** "30-day free access to one AI Intent Segment — no card required → adgent.ai/segments/trial"

**Design note:** The comparison table neutralises the instinct to compare cost in isolation. Adgent is price-competitive with Oracle and Bombora — and is the only product in the table that is both cookieless and captures AI session intent. The free trial CTA removes the purchase barrier entirely; buyers can validate match rate and segment size before committing.

---

### Slide 11 — Privacy Architecture

**Headline:** "Cookieless. No PII. GDPR-compliant by design. ID5 user-resettable IDs."

**Visual:** Three-pillar privacy architecture overview:

**Pillar 1: No PII at any stage**
```
Session detected on publisher page
        ↓
SHA-256 fingerprint (IP + UA + date)
        ↓
ID5 Universal ID (pseudonymous)
        ↓
Segment membership (cohort only)

At no point: name, email, raw IP, device ID, or any personal data.
```

**Pillar 2: ID5 user-resettable IDs**
```
User submits GDPR Article 17 deletion request
        ↓
ID5 resets Universal ID
        ↓
Segment membership expires on next refresh cycle (max 24 hours)
        ↓
No residual linkage — fingerprint → UID mapping cleared from cache
```

**Pillar 3: Cohort suppression threshold**
```
Segment with < 1,000 qualifying ID5 UIDs
        ↓
Segment is suppressed — not distributed
        ↓
Prevents potential re-identification from small cohorts
```

**Compliance status:**

| Regulation | Status | Notes |
|---|---|---|
| GDPR (UK & EU) | Compliant | Legitimate interests basis; no personal data processed |
| IAB TCF 2.2 | Compatible | ID5 is TCF-registered; Adgent operates downstream of consent |
| ePrivacy Directive | Compliant | No cookie set; publisher JS tag collects no personal data |

**Design note:** Privacy slide is for the cautious DMP lead or legal reviewer who needs to be unblocked before a trial can proceed. Flowcharts over bullet points — show the architecture, don't just assert compliance. The cohort suppression threshold is a detail that signals operational maturity.

---

### Slide 12 — The Ask

**Headline:** "Activate one Adgent AI Intent Segment on a live campaign. Free 30-day access."

**Visual:** Two-path CTA panel:

**PATH A: Audience Strategy Lead / Programmatic Director**

"Choose one segment. Activate on a live campaign via LiveRamp or your existing DSP. We'll provide the segment file, ID5 match rate report, and 30-day performance comparison vs your current audience."

→ Free. No card. No procurement needed for trial.
→ adgent.ai/segments/trial

---

**PATH B: DMP / CDP Team**

"Pull segments via the Adgent SaaS API. Test ID5 match rates against your own graph. We'll provide a 30-day sandbox key and full API documentation."

→ Free 30-day API key.
→ adgent.ai/segments/api-trial

---

**What happens after trial:**
- You receive a match rate report and segment size confirmation before any spend is committed
- CPM data fees only accrue when the segment is activated in a live campaign
- No minimum spend. Cancel anytime.

**Closing line (large, deep teal `#0D9488`):**
"Every campaign you run without an AI intent segment is optimised against signals that don't capture where your buyer went before they converted."

**Design note:** Two clearly differentiated CTAs for two distinct personas who may both be in the room. The audience strategy lead wants segment access now; the DMP team wants API access. Both paths are free. The closing line is a soft loss-frame — not aggressive, but it plants the urgency. The teal closing line should be the last thing visible on screen when the deck is closed.

---

## Design System Guidance for Claude Design

**Colour palette:**
- Background: `#0B1929` (deep navy — intelligence, data precision)
- Primary text: `#E2E8F0` (off-white — readable, not harsh)
- Primary accent: `#0D9488` (deep teal — Adgent brand, segment cards, CTA buttons, key callouts)
- Signal amber: `#F59E0B` (performance lifts, intent tier labels, alert values)
- Navy mid: `#1E3A5F` (card backgrounds, table row alternation, node boxes in diagrams)
- Positive lift: `#10B981` (CPA improvement, CTR improvement, positive metrics)
- Degraded/negative: `#EF4444` (DMP match rate decay, "None" cells in comparison tables)
- Dividers / table borders: `#1E3A5F`
- Muted text: `#94A3B8` (methodology notes, small print, non-key table values)

**Typography:**
- Headlines: Space Grotesk Bold — data-authority, clean, technical
- Sub-headlines and callout labels: Inter SemiBold
- Data tables / segment IDs / API paths / code snippets: IBM Plex Mono — terminal precision
- Body / descriptions: Inter Regular 15px
- Large lift numbers (CTR %, CPA £): Space Grotesk Bold 48px+ in amber `#F59E0B`

**Visual style:**
- LiveRamp platform UI / DMP dashboard aesthetic — tables that look like real product interfaces, not slide mockups
- All tables should render as if they are live data — monospaced columns, row dividers, column headers in caps
- No gradients. No drop shadows. No illustrations. No stock photography.
- Diagrams (Slide 6 pipeline, Slide 9 decay curve): flat, minimal, infrastructure-feel
- Session trace on Slide 3 must be monospaced — this is the deck's hero visual
- Segment cards (Slides 1, 4) rendered as real product UI elements: dark navy background, teal border, monospaced data

**Key visual moments:**
- Slide 1: Segment dashboard card — open with product, not problem. Buyers who understand DMP UIs will immediately know what they're looking at.
- Slide 3: The session trace — the hero visual. This is the "aha moment" of the deck. Give it full bleed, minimum three full queries visible, intent tier bar escalating visibly.
- Slide 5: The comparison table — "AI session capture: None / None / None / None / Full" column is the punchline. Red for "None", teal for "Full".
- Slide 9: Decay curve — the only chart. Keep it stark: two declining curves vs one flat line.
- Slide 12: The closing line in teal — last thing visible. Urgency without hype.

**What differentiates this deck from the URL targeting deck:**
- The URL targeting deck leads with the product (traders want the tool). This deck leads with the signal gap (audience strategists need to understand the new category before they'll buy in).
- Performance proof (Slide 8) comes after the taxonomy and architecture, not before — these buyers need to understand the signal before they trust the number.
- The session trace (Slide 3) is unique to this deck — it is the core education moment, not a feature comparison.
- Privacy (Slide 11) is a full slide here because DMP/CDP buyers face legal review before any third-party segment can be onboarded.
- Two separate trial CTAs (Slide 12) because audience leads and DMP teams are different buyers with different trial needs — both must leave with a next step.
