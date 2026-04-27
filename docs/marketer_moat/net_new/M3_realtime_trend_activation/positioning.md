# Real-Time AI Trend Activation — Marketer Positioning

> **For:** Co-founder / Business Strategy
> **Product:** Adgent Trend Activation — a programmatic campaign activation tool that detects when a topic is spiking in AI engine queries and automatically adjusts bid strategy, budget allocation, and creative rotation to capture the intent surge in real-time.

---

## One-Line Pitch

"When AI query volume for your category surges, your campaign activates automatically — before the search trend data even shows it."

---

## The Problem

Advertisers react to trends too slowly.

The current signal chain for trend-reactive advertising is broken by design:

1. A news event occurs — an interest rate announcement, a product recall, a weather event — and consumers start querying AI engines immediately
2. Those AI queries translate into elevated search intent within hours
3. Google Trends registers the spike 48–72 hours later
4. A media planner or performance manager notices the trend, updates the campaign brief
5. Creative and trafficking teams update the campaign
6. The updated campaign goes live — typically 96+ hours after the initial AI query spike

**By the time your campaign responds, the intent window is partly closed.**

The structural problem is that Google Trends, keyword planner data, and most programmatic decisioning tools are backward-looking by design. They report what happened — they do not signal what is happening right now.

AI engine queries are a leading indicator of purchase intent that has not yet been recognised by any campaign management platform. The user behaviour sequence is consistently:

1. User hears about an event or feels an urgent need
2. User queries ChatGPT, Gemini, or Perplexity to understand their options
3. User begins active search and publisher research
4. User converts — or does not, depending on which advertisers were visible during steps 2 and 3

Advertisers who are positioned at step 3 capture the intent. Advertisers who only respond at step 4 — after Google Trends confirms the trend — are buying intent at peak price, after the early-mover advantage is gone.

**The cost is structural and recurring.** Every news event, every category-relevant regulatory change, every seasonal trigger produces an AI query spike that precedes the search trend by 48–72 hours. No existing campaign tool closes this gap.

---

## Our Solution

**Adgent Trend Activation** is a signal layer that monitors AI query velocity for configured verticals and topics, then triggers campaign actions automatically when query volume crosses configured thresholds.

The product has two components:

**1. AI Query Velocity Monitor**
A real-time Kafka stream that ingests query volume data across configured topics and verticals. A sliding-window velocity calculator tracks 1-hour, 6-hour, and 24-hour query rates. When velocity exceeds 2x the rolling baseline, a trend event is triggered.

**2. Campaign Action Dispatcher**
Once a trend event fires, Adgent automatically executes a configurable cascade of campaign actions via DSP APIs:

- **Bid multiplier increase** — automatically raise bids by a configured percentage (default: 2.5x) when query velocity spikes above the 2x baseline threshold
- **Budget reallocation** — shift budget from low-velocity intent categories to the surging category in real-time, up to a configured daily maximum
- **Creative swap** — trigger a high-intent creative variant for the duration of the surge period, reverting automatically when velocity returns to baseline
- **Publisher targeting update** — add high-cited publisher URLs to the campaign whitelist when those URLs appear prominently in AI engine citations during the surge
- **Alerts** — real-time Slack and email notification to the campaign manager with velocity stats, threshold status, and actions taken

The advertiser configures topics, thresholds, maximum bid multipliers, and which actions are permitted. Human-in-the-loop mode is available: alerts fire, but no campaign actions execute without manual approval.

---

## Activation Triggers

| Trigger | Default Threshold | Campaign Action |
|---------|------------------|----------------|
| Query velocity spike | > 2x 24h baseline, sustained 30 mins | Raise bid multiplier to 2.5x |
| Category surge | Top 3 topics all spiking simultaneously | Reallocate budget from baseline categories |
| Publisher citation surge | A publisher URL appears in > 30% of surge queries | Add URL to campaign whitelist |
| Trend receding | Velocity drops below 1.1x baseline | Begin 4-hour gradual bid multiplier decay back to 1.0x |
| CTR drop | CTR falls > 30% during surge activation | Roll back bid adjustment, alert campaign manager |

All thresholds are configurable per advertiser and per vertical. Maximum bid multiplier is capped at 5x regardless of configuration.

---

## Example: UK Interest Rate Announcement

**Vertical:** Personal Finance (UK)
**Event:** Bank of England announces base rate decision

- **08:00** — Rate announcement published. Consumer uncertainty spikes.
- **08:15** — AI query volume for "best fixed rate mortgage UK" begins climbing in Adgent's Kafka stream.
- **10:22** — Query velocity crosses 2x 24-hour baseline and sustains for 30 minutes. Trend event fires.
- **10:24** — Adgent Trend Activation automatically raises bids on the finance publisher whitelist by 2.5x via The Trade Desk API. Budget cap set at 3x daily average for this event.
- **10:24** — Slack alert fires to campaign manager: "Trend detected: 'fixed rate mortgage' queries up 2.3x. Bid multiplier raised to 2.5x on finance whitelist. Current velocity: 847 queries/hour vs 368 baseline."
- **12:00** — Campaign manager reviews alert, confirms no manual intervention needed.
- **17:00** — Query velocity begins declining. Adgent initiates 4-hour bid decay back to 1.0x baseline.
- **End of day** — Budget consumed at 3x daily rate. ROAS for the day: 4.2x vs 2.1x daily average.

**Google Trends shows the "fixed rate mortgage" spike at 10am on day 3.** Adgent detected it within 2 hours of onset. A competitor who relies on Google Trends responds 48 hours later, at peak CPM.

---

## Target Customer

### Primary: Performance Marketing Director — Reactive-Category Brands

- Financial services brands (banking, mortgage, insurance, investments)
- Travel brands (airlines, OTAs, hotels) where weather events, news, and price changes drive search surges
- Automotive brands where product launches, regulatory announcements, or competitor news cause immediate intent spikes
- Has a DSP seat on TTD or DV360; controls campaign bid strategy directly
- Evaluated on ROAS, CPA, and efficient budget deployment
- Currently tracks Google Trends manually or via a scheduled report — knows they are behind the curve but has no tool to close the gap

### Secondary: Programmatic Director at a Reactive-Category Media Agency

- Manages news-reactive categories on behalf of brand clients
- Responsible for demonstrating campaign responsiveness during key events
- Currently relies on manual monitoring and reactive brief updates — 24–48 hours behind in practice
- Needs a tool that can act on behalf of the team when a trend breaks outside working hours

---

## Why Now

- **AI query volume is material and growing.** ChatGPT, Gemini, and Perplexity collectively handle hundreds of millions of queries per day. Category-specific query spikes are now large enough to be statistically significant signals — not noise.
- **AI queries precede search queries by a measurable interval.** Adgent's data shows that AI query spikes in finance and travel verticals consistently precede Google Search volume increases by 36–72 hours. This lag is structural, not accidental — users query AI to understand options before they query search to execute.
- **DSP APIs now support programmatic bid adjustment at this speed.** The Trade Desk and DV360 both expose campaign management APIs that allow bid multiplier changes with sub-minute propagation. The infrastructure for real-time campaign response exists. The signal layer does not — until now.
- **Google Trends' 48-hour lag is a known, unresolved problem.** Performance teams know they are behind the trend curve. No existing tool closes the gap between AI query spike and campaign response because no existing tool monitors AI query velocity.
- **Cookieless signal in a signal-scarce environment.** Adgent's trend signal is derived from query velocity patterns — no cookies, no user identification, no consent complexity. It is a category-level signal that is both privacy-safe and operationally immediate.

---

## Revenue Model

| Tier | Price | What's Included |
|------|-------|----------------|
| **Trend Alerts** | £999/month per vertical | Real-time Slack/email alerts when velocity thresholds are crossed. Alert-only — no automated campaign actions. Ideal for campaign managers who want the signal without automation. |
| **Trend Activation** | £2,499/month for up to 3 verticals | Full automation: velocity monitoring, threshold detection, DSP campaign API integration (TTD + DV360), automated bid adjustment, budget reallocation, creative swap triggers, publisher whitelist updates, and alert system. |

**Revenue potential at scale:**
- 20 Trend Alerts customers: £19,980/month
- 15 Trend Activation customers (3 verticals each): £37,485/month
- Combined ARR at these levels: **£691,380**

A single finance brand with a reactive campaign will generate sufficient ROAS improvement in one rate-announcement event to justify 12 months of subscription cost.

---

## Competitive Landscape

| Solution | What it does | Why it misses this |
|----------|-------------|-------------------|
| Google Trends | Tracks search volume trends with 48-72h lag | Backward-looking; reports what has already happened; no AI query data; no campaign integration |
| Google Performance Max | Automated bidding on Google inventory | Optimises on historical conversion data; cannot respond to AI query spikes in real-time; no external query velocity signal |
| TTD Smart Bidding / DV360 Smart Bidding | Algorithmic bid optimisation | Trained on historical conversion data; no awareness of real-time AI query velocity changes |
| Social listening tools (Brandwatch, Sprinklr) | Monitor brand mentions and hashtag velocity | Social signal, not AI query signal; not integrated with campaign APIs; no bid automation |
| News-reactive DSP features (e.g., index exchange news contextual) | Contextual adjacency to trending news content | Reactive to content; not to intent queries; no AI query velocity layer |
| Manual Google Trends monitoring | Campaign managers check Trends manually | 48-72h lag; manual process; no DSP integration; no after-hours response |

**No existing tool monitors AI engine query velocity and automatically triggers DSP campaign actions in response. Adgent Trend Activation is the first product in this category.**

---

## Moat

**1. AI query velocity as a proprietary leading signal.**
Google Trends, keyword planner, and all DSP bidding algorithms are trained on search and conversion data that lags the AI query by 48–72 hours. Adgent's query velocity data is derived from real-time AI engine query monitoring — a signal source that no programmatic advertising tool currently ingests. This gap cannot be closed by DSPs internally without a sustained data collection programme across all major AI engines.

**2. Detection window advantage compounds over time.**
Early detection within 2 hours of a query spike — vs. 48–72 hours for Google Trends — creates a structural cost advantage for Adgent customers. As advertisers demonstrate this advantage in case studies, competitive pressure from other brands who detect the pattern will create urgency for others to subscribe. The advantage narrows for the second and third advertisers in a category who activate the same signal — but that is a reason for them to subscribe, not a reason not to.

**3. Calibrated vertical models.**
Trend threshold models for each vertical are calibrated on months of historical velocity data. The baseline query rates, the appropriate multiplier thresholds, and the velocity decay curves differ significantly across finance, travel, and automotive. An entrant would need 6–12 months of vertical-specific data to replicate calibration quality.

**4. DSP API integration is sticky once activated.**
A trading desk that configures Adgent's automated bid adjustments via the TTD or DV360 API has completed an integration that delivers recurring value passively. Switching cost is high. Churn risk after successful pilot is low.

---

## Go-to-Market

### Phase 1 — Trend Alert pilots with 2–3 reactive-category advertisers (Months 1–3)
- Direct outreach to performance marketing directors at UK finance and travel brands
- Offer 30-day Trend Alert free trial: configure one vertical, receive alerts for all detected spikes
- Objective: demonstrate that AI query spikes precede Google Trends data by a measurable interval — use the pilot's own vertical data as proof
- Target: identify at least one event during the trial period where Adgent detected a spike 48+ hours before Google Trends registered it

### Phase 2 — Convert alert customers to Trend Activation (Months 3–5)
- Alert customers who witnessed a missed opportunity during their trial convert to the full Activation tier
- Implement TTD or DV360 API integration with the pilot customer
- Run the first automated activation event end-to-end; document the timeline and ROAS outcome as a case study

### Phase 3 — Agency distribution (Months 4–8)
- Brief programmatic directors at agencies managing finance, travel, and automotive clients
- Frame as a tool for demonstrating campaign sophistication to clients during news-reactive periods
- Bundle with M2 (AI Visibility) for agencies who want both the trend signal and the publisher intelligence layer

### Phase 4 — Vertical expansion (Months 6–12)
- Add healthcare (drug approval announcements), retail (product launches), and political events (regulatory announcements)
- Each new vertical requires threshold calibration from historical data — 60-day lead time per vertical
- Revenue target: 10 Activation customers across 3 verticals each = £25,000/month by end of month 12

---

## 90-Day Build Sprint

| Days | Milestone |
|------|-----------|
| 1–10 | Query velocity monitoring: Kafka consumer for AI query stream; Redis sliding window counters (1h, 6h, 24h) per vertical/topic |
| 11–20 | Threshold detection engine: TrendMonitor class with configurable velocity_multiplier_trigger and sustained_minutes; alert event schema |
| 21–30 | Alert system: Slack webhook integration; email alert via SendGrid; alert template with velocity stats and threshold context |
| 31–40 | TTD Campaign API integration: bid multiplier adjustment via TTD Advertiser API; sandbox testing with test campaign |
| 41–50 | DV360 Campaign API integration: insertion order budget modifier via DV360 API; audience bid modifier for surge periods |
| 51–60 | Campaign action dispatcher: routing logic to correct DSP based on advertiser config; action log schema; rollback trigger on CTR drop |
| 61–70 | Trend config YAML system: per-advertiser configuration for verticals, topics, thresholds, campaign IDs, max multipliers, alert channels |
| 71–80 | Velocity decay function: gradual bid multiplier reduction over 4 hours when trend recedes; safeguard stack (max 5x cap, daily budget protection, human-in-the-loop mode) |
| 81–90 | Pilot onboarding with 2 reactive-category advertisers; monitoring dashboard; ROAS measurement methodology; case study template |
