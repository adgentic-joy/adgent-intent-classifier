# M6 — AI-Intent Audience Incremental Reach: Marketer Positioning

> **For:** Co-founder / Business Strategy
> **Product:** A pre-campaign audience planning tool that quantifies exactly how much net-new reach Adgent's AI-intent segments add beyond a media buyer's existing DMP/CDP segments — before any spend commitment. Adgent proves it is additive, not a replacement.

---

## One-Line Pitch

"See exactly how many new in-market buyers Adgent's AI-intent audiences reach beyond your existing DMP segments — before you spend a pound."

---

## The Problem

Every new audience product makes the same claim: incremental reach. Media buyers have heard it before and are sceptical.

Audience strategy leads and DMP/CDP managers face a specific objection when evaluating any new data product: does this segment actually reach *different* users than the ones I am already targeting, or does it just relabel the same pool of cookies I already have access to through Permutive, LiveRamp, or Audigent?

This scepticism is rational. In practice:

- **Most third-party intent segments heavily overlap with existing behavioural DMP audiences.** Users who are in-market for a car are likely to have visited automotive content, which means they already appear in the buyer's Permutive or LiveRamp automotive segment. A new segment claiming "automotive intent" may capture the same users at a different point in the same journey.
- **The "incremental reach" claim is generic and unverifiable.** A vendor saying "our segment adds 30% incremental reach" is a claim, not a proof. It uses a different buyer's results, a different vertical, a different CDP baseline. It means nothing to the buyer standing in front of it with their own existing audience infrastructure.
- **Without an overlap analysis against the buyer's actual existing segments, no test budget will be approved.** Media buyers cannot justify adding a new data cost without evidence that they are reaching users they could not reach before. The absence of this evidence is the single biggest barrier to first-campaign conversion for any new audience data product.

Adgent's AI-intent segments are structurally different from DMP behavioural audiences — they are built from AI session signals that predate any web browsing, which means they are genuinely likely to be incremental. But "genuinely likely" is not enough. Buyers need proof, not argument.

---

## Our Solution

**Adgent Incremental Reach Analysis** — a pre-campaign overlap analysis that quantifies, for a specific buyer's specific existing segments, exactly what Adgent's AI-intent segment adds.

This is not a generic industry benchmark. It is a personalised analysis run against the buyer's own segments, in a privacy-safe clean room, with no raw user IDs shared. The output is a one-page Incremental Reach Report showing:

1. **Overlap rate:** The percentage of Adgent's AI-intent segment that already exists in the buyer's DMP/CDP segments. A low overlap rate (e.g., 25%) is proof of incremental reach; a high overlap rate (e.g., 75%) is equally valuable information — it means the buyer's existing coverage is strong and Adgent should be evaluated as a quality enrichment layer rather than a reach extension.
2. **Incremental users:** The absolute number of users reached by Adgent's AI-intent segment who are NOT present in the buyer's existing segments. This is the number that matters for budget justification: not a percentage, but a headcount.
3. **Incremental quality:** Of the incremental users (those in Adgent-only), what percentage are classified as transactional or commercial intent? An incremental pool of 300K users is compelling; an incremental pool of 300K users of whom 72% are in transactional or commercial intent state is a business case.
4. **Expected incremental conversions:** Based on Adgent's pilot ROAS data by intent tier, a modelled estimate of the conversion lift attributable to adding the Adgent segment. Expressed as: incremental transactional-intent users × historical conversion rate for that intent tier × average order value in the vertical.

---

## The Incremental Reach Report

The Incremental Reach Report is a one-page deliverable, structured as follows:

| Metric | Example Output |
|--------|---------------|
| Buyer's existing automotive segment | 1,200,000 users |
| Adgent AI-intent automotive segment | 340,000 users |
| Overlap (in both segments) | 85,000 users (25% of Adgent segment) |
| Incremental users (Adgent-only) | 255,000 users |
| Incremental as % of Adgent segment | 75% net-new |
| Incremental transactional intent | 71,400 users (28% of incremental) |
| Incremental commercial intent | 112,200 users (44% of incremental) |
| Expected incremental conversions | ~2,285 additional conversions (3.2% CVR on transactional tier) |
| Estimated incremental revenue | £775,000 (at £340 average order value) |

This report is available before any spend commitment. The analysis takes 48 hours from the buyer submitting their existing segment IDs.

---

## Identity Resolution Partners

The overlap analysis is privacy-safe by design. Matching is performed inside a clean room environment where neither party's raw user IDs leave their own perimeter.

| Partner | Role | Use Case |
|---------|------|----------|
| **ID5** | Cookieless match via ID5 Universal ID | Primary clean room for cookieless overlap computation. Both Adgent and the buyer submit their segments as ID5 IDs; the clean room returns aggregate overlap statistics only. No raw IDs cross the boundary. |
| **LiveRamp IdentityLink** | CTV + display overlap for buyers on LiveRamp | For buyers whose existing segments are built in LiveRamp's identity graph, the overlap analysis runs via LiveRamp's Data Collaboration Platform. Supports CTV + display identity matching across devices. |
| **Permutive** | Publisher-side first-party data | For buyers working with Permutive-powered publisher segments, Adgent can check segment overlap using Permutive's Cohort API, enabling direct publisher first-party comparisons. |
| **Audigent** | Premium publisher curation | For buyers using Audigent's Hadron ID-based curated audiences, Adgent can cross-reference against Audigent's segment taxonomy to quantify overlap. |

**No Zeotap. Adgent has no special relationship with Zeotap.** The identity infrastructure is ID5, LiveRamp, Permutive, and Audigent.

---

## How It Works

1. **Buyer shares their existing segment IDs.** These are their DMP segment IDs from Permutive, LiveRamp audience IDs, or similar — anonymised via ID5 or submitted to a LiveRamp clean room. No raw user-level data is shared with Adgent.
2. **Adgent submits its AI-intent segment to the same clean room.** Adgent's segment is expressed as ID5 Universal IDs or LiveRamp RampIDs, depending on which clean room is being used.
3. **The clean room computes the overlap.** The clean room returns only aggregate statistics: overlap count, Adgent-only count, buyer-only count, and total union. No individual-level data leaves the clean room.
4. **Adgent processes the statistics into the Incremental Reach Report.** Using the aggregate overlap data plus Adgent's internal segment quality metadata (intent tier distribution per segment), the report is generated and delivered within 48 hours.
5. **The buyer reviews the report before committing any budget.** If the incremental reach is sufficient, they proceed to campaign activation. If it is not, Adgent tells them honestly and does not push.

---

## Target Customer

### Primary: Audience Strategy Lead / DMP Manager at a Brand or Agency
- Owns the audience architecture for a programmatic campaign or client roster
- Has existing DMP/CDP segments through Permutive, LiveRamp, or Audigent
- Responsible for justifying new data costs to finance and planning leadership
- Will not test a new data product without an incremental reach proof point
- Decision-making role: can approve a pilot spend once the business case is demonstrated

### Secondary: In-House Programmatic Director
- Runs in-house programmatic trading for a brand (automotive, finance, travel, consumer electronics)
- Controls the DMP/CDP relationships and data budget
- Evaluates new audience products on reach, quality, and measurable ROAS lift
- Values the privacy-safe clean room methodology as a procurement requirement

### Tertiary: Media Agency Planning Team
- Responsible for audience strategy recommendations across a client portfolio
- The Incremental Reach Report becomes a client-ready deliverable: "here is what Adgent adds on top of what you already have"
- Champions a new data capability to the client when it is backed by client-specific proof

**Priority verticals for initial incremental reach analyses:**
1. Automotive (largest AI query volume; deepest Adgent citation graph; clearly incremental vs DMP behavioural segments)
2. Personal Finance (mortgages, insurance, investment; buyers with the highest data budgets)
3. Travel (strong seasonal intent cycles; clear transactional signals; well-understood DMP baseline for comparison)

---

## Why Now

- **The scepticism about "incremental reach" is peaking.** The programmatic industry has been burned repeatedly by data vendors who claim incremental reach without providing verifiable proof. Media buyers are more demanding than ever. A personalised overlap analysis sidesteps this scepticism entirely by substituting proof for claim.
- **AI is a genuinely new signal source.** Adgent's AI-intent segments are built from user behaviour in AI engines before any web session begins. This signal does not exist in any DMP's event taxonomy. The structural distinctiveness of the signal means the incremental reach analysis is likely to show genuinely high net-new reach — making the analysis a strong conversion tool rather than a risk.
- **Clean room infrastructure is now mature.** ID5 and LiveRamp have built privacy-safe clean room environments that make this kind of overlap analysis possible without requiring buyers to share raw user data. The privacy architecture that once made this type of analysis impractical is now production-ready.
- **Third-party cookie degradation is forcing buyers to re-evaluate their audience stack.** Buyers who relied on cookie-based DMP segments are looking for alternative signals. The moment they are re-evaluating their audience stack is precisely when Adgent can demonstrate that AI-intent signals reach users their existing stack cannot capture.

---

## Revenue Model

| Component | Revenue Mechanism |
|-----------|------------------|
| **Incremental Reach Report** | Free. This is a sales tool. The cost of producing the analysis is a customer acquisition cost, not a product cost. |
| **Campaign activation (CPM data fee)** | When the buyer activates the Adgent segment in their DSP after reviewing the report, Adgent charges a CPM data fee: £2.00 CPM (transactional tier), £1.25 CPM (commercial tier), £0.50 CPM (informational tier). |
| **Media take-rate** | If Adgent activates via a managed service or PMP deal, a 10–15% take-rate on media spend. |

**Unit economics:** The Incremental Reach Report costs approximately £200–400 in engineering time to produce (clean room API costs + analyst time). The expected revenue from a buyer who activates after seeing the report is £3,000–£25,000 per campaign flight. The conversion rate from report to campaign activation is the primary business metric for this product.

---

## Competitive Landscape

| Competitor | Incremental Reach Proof? | Clean Room Methodology? | AI Intent Signal? |
|-----------|--------------------------|------------------------|------------------|
| **Oracle Audiences** | Generic benchmark claims only | No clean room | None |
| **Bombora B2B Intent** | Generic overlap estimates | No clean room | None |
| **Lotame** | No formal overlap analysis | No clean room | None |
| **LiveRamp Data Marketplace** | Marketplace-level stats only | LiveRamp clean room available but not productised as a pre-campaign tool | None |
| **Audigent** | Audigent-specific reach estimates | No clean room | None |
| **Adgent** | **Personalised clean room analysis against buyer's own segments** | **ID5 + LiveRamp clean room** | **Full AI session-level signal** |

No existing audience data vendor offers a free, personalised, clean-room-verified incremental reach analysis before any spend commitment. This is the gap Adgent fills.

---

## Moat

The incremental reach analysis creates a **personalised business case** for each buyer that is almost impossible for a competitor to replicate without going through the same process.

- A generic "we add X% incremental reach" claim is weak. A buyer dismisses it in ten seconds because it was generated against someone else's baseline.
- "We add 255,000 unique transactional and commercial-intent automotive buyers that your Permutive segment doesn't cover, of whom 71,400 are in transactional intent state, and we estimate £775,000 in incremental revenue on a £240,000 activation spend" is a precise, personalised argument. It is hard to ignore.
- The overlap analysis also builds switching cost into the sales motion: once a buyer has received a personalised Incremental Reach Report, they have invested in understanding Adgent's segment relative to their own stack. That investment makes the conversion more likely and makes a competitor's pitch harder to land without running the same exercise.
- The data from completed analyses compounds Adgent's understanding of how AI-intent segments compare to DMP baselines across verticals and buyer types — giving Adgent proprietary benchmark data that improves the accuracy of future analyses and the quality of the pitch to each new buyer.

---

## Go-to-Market

### Phase 1 — Pilot with Five Agency Buyers (Weeks 1–6)
- Identify five audience strategy leads at programmatic agencies or in-house teams with existing DMP/CDP segments in automotive, finance, or travel
- Run a free incremental reach analysis for each, using the ID5 clean room
- Deliver a personalised Incremental Reach Report within 48 hours of segment submission
- Measure conversion rate from report delivery to campaign activation

### Phase 2 — Report Automation and Self-Serve (Weeks 7–12)
- Automate the report generation pipeline (segment submission → clean room API → report generation → PDF delivery)
- Build a self-serve submission flow: buyer enters their segment IDs and identity partner via a form; receives the report by email within 48 hours
- Scale to 20 buyers per month without additional analyst time

### Phase 3 — Marketplace Distribution (Months 4–9)
- List Adgent segments in LiveRamp Data Marketplace with an in-marketplace "Request Incremental Reach Analysis" CTA
- Buyers who discover Adgent in the marketplace can trigger a free overlap analysis against their own LiveRamp audiences without ever speaking to a salesperson

---

## 90-Day Build Sprint

| Days | Milestone |
|------|-----------|
| 1–7 | ID5 Clean Room integration: establish Adgent as an ID5 Data Partner; implement ID5 Partner API for segment submission and aggregate overlap retrieval |
| 8–14 | Overlap analysis engine: Python module that processes clean room aggregate outputs (overlap_count, adgent_only_count, buyer_only_count) into percentage metrics |
| 15–21 | Incremental quality calculation: pull intent tier distribution from Adgent's segment metadata to classify the adgent_only population by transactional / commercial / informational |
| 22–28 | Conversion model: implement expected incremental conversions calculation using historical CVR by intent tier and AOV by vertical |
| 29–42 | Report generator: `IncrementalReachReport` dataclass and `generate_report()` function; PDF report template; end-to-end pipeline test |
| 43–55 | LiveRamp Data Collaboration Platform integration: second clean room option for buyers on LiveRamp identity backbone |
| 56–65 | Permutive Cohort API integration: overlap check for publisher-side first-party segments |
| 66–75 | Pilot with 5 agency buyers: run free analyses, deliver reports, measure conversion to campaign activation |
| 76–90 | Self-serve submission flow: web form for segment ID submission, automated 48-hour report delivery pipeline, convert from analyst-led to automated |
