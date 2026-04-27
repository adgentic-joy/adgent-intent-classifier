# Publisher AI Supply Bundle — Positioning & Business Strategy

> **For:** Co-founder / Business Strategy
> **Idea:** Create a named premium programmatic marketplace — like Mediavine but for AI-intent verified inventory — that bundles publisher inventory with verified AI citation signals and sells it to advertisers at 2–5x open market CPMs through PubMatic Deal IDs.

---

## One-Line Pitch

"The first premium programmatic supply network where every impression is verified as AI-cited inventory with purchase intent — commanding 2–5x open market CPMs through the PubMatic ecosystem."

---

## The Problem

Premium programmatic inventory is chronically undervalued, and the most undervalued category is AI-cited publisher content.

- **Open programmatic markets are commodity.** Advertisers bid on inventory they can't differentiate. Publishers have no way to signal "this page has high AI-intent traffic that is genuinely different from my other inventory."
- **Intent-based audience products exist, but not on the supply side.** Audigent, Permutive, and LiveRamp let advertisers activate audience data. But no one verifies publisher supply as AI-intent certified. The premium signal doesn't exist in the bid stream today.
- **Publishers with high AI traffic can't monetise the quality premium.** An automotive publisher who knows 34% of their `/best-electric-cars` page traffic is ChatGPT-driven has no mechanism to charge more for it. Their SSP doesn't know, their buyers don't know, and their deal packaging doesn't reflect it.
- **The buy side is ready.** Automotive advertisers, travel brands, and financial services are all actively asking: "How do I find audiences actively researching in AI?" No supply-side solution exists. This is a demand that has no supply today.

---

## Our Solution: The Adgent AI Intent Supply Network

A premium programmatic marketplace with three layers:

### Layer 1: Publisher Verification
- Publishers join by installing the Attribution Dashboard (Idea 3) — our prerequisite product
- We verify: AI traffic %, intent tier distribution, category, ACS average
- Qualifying publishers get an **Adgent Verified** badge and are enrolled in the Network
- **Qualifying criteria:** >15% of traffic AI-driven, >100K monthly AI sessions, ACS average >40

### Layer 2: Intent-Tagged Inventory
- For each publisher, we create PubMatic Deal IDs by vertical × intent tier
- Intent signals are passed in OpenRTB bid requests as custom extensions
- Advertisers buying these Deal IDs know exactly what they're getting: AI-cited pages, intent-classified, freshness-verified
- **Deal ID taxonomy:**
  - `ADGENT-AUTO-UK-COMMERCIAL-001` (UK Automotive, Commercial Intent)
  - `ADGENT-AUTO-UK-TRANS-001` (UK Automotive, Transactional Intent)
  - `ADGENT-FINANCE-UK-COMMERCIAL-001` (UK Personal Finance, Commercial)
  - `ADGENT-TRAVEL-UK-TRANS-001` (UK Travel, Transactional)
  - (6 verticals × 3 intent tiers = 18 initial deal packages)

### Layer 3: Dynamic Floor Management
- Floor prices dynamically managed by the Floor Price API (Idea 2)
- AI-intent inventory floors: 2–4x standard floors
- Advertiser demand + verified intent + dynamic floors = CPM premium captured

---

## Why This Is The Biggest Revenue Opportunity

The Supply Bundle is the hardest to build (requires BD, publisher relationships, SSP integration) but also the highest revenue ceiling.

**Economics:**
- A publisher running $50K/month through standard PubMatic inventory
- 15% of that is AI-cited = $7,500/month AI inventory
- Current CPM: $2.50 → with Adgent Network deal: $6.50 CPM
- Incremental publisher revenue: +$4.00 CPM × 3M AI impressions = +$12,000/month per publisher
- At 50 publishers: $600K/month incremental industry revenue
- Adgent take-rate (15%): **$90,000/month = $1.08M ARR from publisher economics alone**

**Plus advertiser-side value:**
- Advertisers pay $0.50–$1.50 CPM for audience data on top of media cost
- AI-intent signal replaces that cost
- Advertisers who today spend $1M on automotive intent audiences will shift spend to our Network

---

## Target Customer

### Publisher Side
**Ad Ops Director / Head of Revenue** at mid-to-large publishers.

- Currently running PubMatic Open Market at $2.00–$4.00 CPM average
- Wants to increase yield without increasing traffic
- Decision driver: demonstrated CPM lift with minimal operational overhead
- Will pilot if another trusted publisher has validated it

### Advertiser Side
**Programmatic Trading Desk** at agencies or brands (automotive, finance, travel, tech).

- Currently buying intent segments from data providers ($0.50–$2.00 CPM data cost)
- Looking for verified AI-intent inventory as an alternative to third-party cookies
- Decision driver: better ROAS; premium segments at fair CPM without data fees
- Likely early adopters: car manufacturers, insurance comparison sites, travel booking platforms

### Key Distribution Partner: PubMatic
- Already in our orbit (mentioned in product docs)
- PubMatic has 1,800+ publisher relationships globally
- Distributing the Adgent Network through PubMatic = 1 contract reaching hundreds of publishers
- Value for PubMatic: premium inventory differentiation on their SSP; higher CPMs = higher take-rate revenue

---

## Why Now

- **Privacy sandbox is forcing programmatic to re-invent itself.** Cookie-based audience targeting is degrading. Advertisers are actively seeking contextual and intent-based alternatives.
- **Publishers are looking for yield diversification.** Premium programmatic deals (PMP, Preferred, Programmatic Guaranteed) are growing as direct sales decline.
- **The intent-verified supply category doesn't exist.** Audigent/Permutive are audience-based (buy-side). Mediavine/Raptive are premium CPM networks (but no intent verification). Our combination is new.
- **Our existing infrastructure makes this faster to build than it looks.** Attribution Dashboard gives us publisher-side data. Floor Price API gives us real-time signal injection. ACS gives us verification. The supply bundle is the commercial packaging layer on top of infrastructure we're already building.

---

## Revenue Model

| Revenue Stream | How It Works | Target |
|---------------|-------------|--------|
| **Take-rate on deal media spend** | 15% of all media cleared through Adgent Deal IDs | Primary; scales with publisher volume |
| **Publisher onboarding fee** | £2,500 setup fee (covers verification + Deal ID creation) | £125K ARR at 50 publishers |
| **Exclusive Deal Package** | £10K/quarter for "first look" exclusive deal in a vertical | Premium; sold to 1-2 advertisers per vertical |
| **Attribution reports** | £2K/month for post-campaign "AI intent attribution" reports | Upsell for larger advertiser clients |

**Year 1 targets:**
- 10 publisher partners (pilot)
- 3 advertiser partners
- £500K in media cleared through Deal IDs
- Adgent revenue: £75K (15% take-rate) + £25K onboarding = £100K ARR Year 1

**Year 2 trajectory:**
- 50 publishers, 20 advertisers, £5M media cleared → £750K ARR
- Ecosystem network effects kick in: more publishers → better vertical coverage → more advertisers

---

## Competitive Landscape

| Network | What it does | Gap |
|---------|-------------|-----|
| Mediavine / Raptive | Premium publisher networks; high CPM via exclusive deals | No AI-intent signal; editorial quality, not AI citation verified |
| PubMatic Open Market | Open programmatic exchange | No intent verification; commodity CPMs |
| Audigent / Permutive | Publisher-side audience data | Audience signals, not supply-side intent verification |
| Xandr (Microsoft) | Premium marketplace deals | No AI intent signal |
| Magnite DV+ | Premium SSP for premium publishers | No AI citation data |

**What's unique about Adgent:**
- The only network where every impression has a verified AI citation chain: query → intent → page → session
- Not just "premium publisher" (Mediavine) or "intent audience" (Audigent) — it's both: premium supply + intent signal in a single Deal ID
- Built on PubMatic infrastructure (no new SSP to build)

---

## Our Moat

1. **Publisher verification is non-trivial**: our verification requires Attribution Dashboard data + ACS + citation graph matching — three proprietary data layers competitors don't have
2. **Deal ID creation with PubMatic is a process barrier**: once Deal IDs are established and advertisers are buying, switching to a competing network means re-negotiating deal structures on both sides
3. **Intent signal in the bid stream is proprietary**: the AI intent signal passed in OpenRTB extensions is unique — no one else has it
4. **Data flywheel**: as more advertisers buy our deal IDs, we accumulate bid outcome data → better multiplier calibration → better yield → more publishers want to join → more advertisers want access

---

## Go-to-Market

### Phase 1 — Anchor Pilot (Months 1–4)
- Identify 3 anchor publishers in UK Automotive: top-tier AI-cited sites with existing PubMatic relationships
- Create first 2 Deal IDs: `ADGENT-AUTO-UK-COMMERCIAL-001` and `ADGENT-AUTO-UK-TRANS-001`
- Identify 2 automotive advertiser buyers (car manufacturer + insurance comparison site)
- Run 30-day pilot; measure CPM lift and fill rate impact
- Build case study

### Phase 2 — Expand Supply (Months 4–8)
- Onboard 10 total publishers across Automotive and Finance verticals
- Create 6 Deal IDs (2 verticals × 3 intent tiers)
- Formalise PubMatic partnership agreement (revenue share, co-marketing)
- Present case study at programmatic industry event (DMEXCO, Programmatic I/O)

### Phase 3 — Advertiser Demand Side (Months 6–12)
- Direct sales to agency trading desks: GroupM, Publicis, IPG, Dentsu
- Pitch as "the premium intent alternative to third-party audience data"
- Target: 10 advertiser clients across 3 verticals
- Create advertiser-facing deal documentation and case studies

### Phase 4 — Scale (Months 12–18)
- 50 publishers, 6 verticals, 18 Deal IDs
- Self-serve publisher onboarding portal
- Advertiser self-serve deal activation via PubMatic UI

---

## Risks & Mitigations

| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| PubMatic deal takes too long / falls through | Medium | Build on Index Exchange or Magnite as alternative; PubMatic is preferred but not exclusive |
| Publishers want exclusive deals (lock-out risk) | Low-Medium | Never grant exclusivity; network value requires multiple publishers per vertical |
| Fill rate is too low at premium floors | Medium | Dynamic floor management with fill rate floor (if fill <30%, reduce multiplier automatically) |
| Advertiser CPM expectations are too low | Medium | Lead with case study CPM data; offer 30-day pilot at lower CPM to prove ROI |
| Large SSP replicates the concept | Medium (18mo+) | Citation graph + verification infrastructure is multi-year moat; partners lock in deal structures |

---

## 90-Day Build Sprint

| Days | Milestone |
|------|-----------|
| 1–20 | Identify 3 anchor publishers; begin onboarding (Attribution Dashboard + ACS) |
| 21–40 | Create first 2 PubMatic Deal IDs; write bid request signal specification |
| 41–60 | Identify 2 automotive advertisers; create deal documentation |
| 61–75 | Go live with first pilot deal; monitor CPM, fill rate, revenue |
| 76–90 | A/B test: deal impressions vs open market for same publisher → prove CPM lift |
