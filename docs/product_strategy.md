# AEO Product Strategy — Building an Ad Targeting Platform on AI Citations

## Executive Summary

When a user asks ChatGPT "What are the best basketball shoes for flat feet?", the AI cites specific URLs — product reviews, comparison articles, brand pages. **The user is about to buy.** They have expressed high-intent purchase interest, the AI has narrowed their consideration set, and they're clicking through to the cited pages.

This is the most valuable moment in the advertising funnel, and nobody is capturing it.

**AI Engine Optimization (AEO)** is the platform that fills this gap. We classify every AI-cited URL by purchase intent using the IAB taxonomy, identify which brands are being recommended (and which are being left out), and enable precise retargeting — showing the right ad on the right page at the right moment.

This document outlines **25 products across 7 product lines** that can be built from this data, along with a revenue model, go-to-market strategy, and the technical moats that make this defensible.

---

## 1. The AEO Value Chain

Understanding the data flow reveals where each product creates value:

```
User Query              AI Engine               Cited URLs              Ad Opportunity
─────────────         ─────────────          ─────────────           ─────────────
"best basketball      ChatGPT/Claude/         runrepeat.com/          Show Nike ad on
 shoes for flat       Gemini generates        best-basketball-        runrepeat.com to
 feet under $150"     a response citing       shoes-flat-feet         user who asked about
                      5-8 URLs                                        basketball shoes
         │                    │                       │                       │
         ▼                    ▼                       ▼                       ▼
   QUERY INTENT        BRAND MENTIONS          URL CLASSIFICATION      RETARGETING
   What do they        Who did AI              What purchase           Which ad to show,
   want to buy?        recommend?              intent does this        to whom, where,
   Budget/premium?     Who was left out?       URL map to?             at what bid?
```

**Each step in this chain is a product opportunity:**

| Stage | Data Created | Product Category |
|-------|-------------|-----------------|
| Query Intent | Structured intent signals (category, price tier, brand preference) | Core Data Products |
| Brand Mentions | Brand visibility, gaps, competitive position | Intelligence Products |
| URL Classification | IAB Purchase Intent labels, confidence scores | Core Data Products |
| Audience Building | Segments based on intent + brand + behavior | Audience Products |
| Ad Activation | Targeting rules, bid strategies, creative recommendations | Activation Products |

---

## 2. Core Data Products

These products create the foundational data layer. They are the "picks and shovels" — every downstream product depends on them.

### Product 2.1: Purchase Intent Classifier

**The Core Engine**

| Attribute | Detail |
|-----------|--------|
| **What** | Classifies any URL + AI response pair into top 3-4 IAB Purchase Intent categories with confidence scores |
| **How** | 3-tier embedding ensemble (TF-IDF → MiniLM → Gemini Embeddings) + FAISS nearest-neighbor search + weighted voting across 6 rankers |
| **Input** | (user_query, ai_response, url) |
| **Output** | `[{intent: "Sporting Goods > Basketball Equipment", score: 0.92, reason: "...", tier_consensus: 3/3}]` |
| **Who buys** | Every other product in this platform uses this as infrastructure |

**Why 3-tier ensemble matters:**
- TF-IDF alone would match "best basketball shoes" to "Basketball Equipment" — but would miss that "shoes for flat feet" implies "Orthopedic/Comfort Footwear" as a secondary intent
- MiniLM captures the semantic relationship between "flat feet" and "orthopedic support" even without keyword overlap
- Gemini Embeddings understand that "$150" in the context of basketball shoes implies "mid-range" pricing intent
- The ensemble combines all three perspectives — if all 3 tiers agree on "Basketball Equipment", confidence is very high; if only Gemini picks up "Orthopedic Footwear", it's a nuanced secondary intent worth surfacing

**The incremental quality story for sales:**
> "Our free tier uses TF-IDF and gets you 70% accuracy. Our Pro tier adds semantic understanding and gets to 85%. Our Enterprise tier adds contextual AI embeddings and hits 95%+. Here's a live comparison on your data."

---

### Product 2.2: AI Citation Graph

**A Network of AI-Recommended URLs**

| Attribute | Detail |
|-----------|--------|
| **What** | A knowledge graph mapping which URLs get cited together, by which AI engines, for which queries |
| **How** | Process millions of AI responses, extract cited URLs, build a co-citation graph. Nodes = URLs, edges = co-cited in same response, weighted by frequency |
| **Key insight** | URLs that are frequently co-cited share an audience. If runrepeat.com and solereview.com are always cited together for shoe reviews, they share readership |
| **Who buys** | Brands wanting to understand the "AI recommendation ecosystem" for their category |

**Strategic value:**
- **Lookalike targeting**: If Nike advertises on URL-A and URL-A is always co-cited with URL-B, URL-B is likely a high-value target too
- **Network effects**: As we index more AI responses, the graph becomes more valuable — this is a data moat
- **Authority scoring**: URLs cited more often by AI engines are "AI-authoritative" — they're the new PageRank for the AI era

**Example insight:**
> "For 'best running shoes 2024' queries, Wirecutter, RunRepeat, and Runners World form a tight cluster — they're cited together 78% of the time. If you're on Wirecutter but not RunRepeat, you're missing 40% of the AI-driven audience."

---

### Product 2.3: Brand Mention Index

**Real-Time Brand Visibility Across AI Responses**

| Attribute | Detail |
|-----------|--------|
| **What** | Tracks every brand mention across AI responses — how often, in what position (1st recommendation vs 5th), with what sentiment, and for which query categories |
| **How** | NER + pattern matching on AI response text, enriched with purchase intent and query context |
| **Key metrics** | Mention frequency, average position, share-of-voice per category, sentiment, recommendation strength ("highly recommend" vs "also consider") |
| **Who buys** | Brand marketers, CMOs, competitive intelligence teams |

**Data from our 200-row sample already shows:**
- Nike: 139 mentions across 200 responses (69.5% share-of-voice)
- Adidas: 132 mentions (66%)
- Under Armour: 61 mentions (30.5%)
- Puma: 44 mentions (22%)

**The product pitch:**
> "Your brand appears in 30% of AI responses about athletic shoes. Your top competitor appears in 66%. Here are the exact queries where they're recommended and you're not — and here's what we can do about it."

---

### Product 2.4: Query Intent Taxonomy Mapper

**Structured Intent from Unstructured Queries**

| Attribute | Detail |
|-----------|--------|
| **What** | Maps raw user queries to a structured taxonomy of purchase intent signals: category, sub-category, price tier, brand preference, urgency, specificity |
| **How** | Combine keyword extraction, price sensitivity detection, brand extraction, and embedding-based taxonomy matching |
| **Output** | `{category: "Basketball Shoes", price_tier: "mid-range", brand_preference: ["Nike", "Adidas"], urgency: "active_research", specificity: "high"}` |
| **Who buys** | Search/SEO teams, product managers building recommendation systems |

**Why this is different from search intent:**
Traditional search intent is binary: navigational, informational, transactional. AEO intent is **multi-dimensional** — the same query reveals category interest, price sensitivity, brand awareness, and purchase timeline simultaneously. AI responses amplify this because they're explicitly answering purchase-oriented questions.

---

### Product 2.5: AI Response Corpus

**The Largest Structured Dataset of AI Purchase Recommendations**

| Attribute | Detail |
|-----------|--------|
| **What** | A continuously updated corpus of AI responses to purchase-intent queries, structured by vertical, category, brand, and intent |
| **How** | Programmatic querying of AI engines across product categories, structured extraction, deduplication, and classification |
| **Scale** | Start with sports/footwear (our 200-row seed), expand to electronics, home goods, beauty, automotive, etc. |
| **Who buys** | Data teams at agencies, brands doing market research, academic researchers |

**Monetization angle:** This is a **data product** that can be licensed separately. Think of it as "the Bloomberg terminal for AI recommendations."

---

## 3. Audience Products

These products transform classified intent data into targetable audience segments for programmatic advertising.

### Product 3.1: Intent Audience Segments

**IAB-Aligned Cohorts for Programmatic Buying**

| Attribute | Detail |
|-----------|--------|
| **What** | Pre-built audience segments based on IAB Purchase Intent categories, refreshed daily from AI citation data |
| **How** | Cluster users by the purchase intents of the URLs they visit (via AI citations). Users who visited 3+ "Basketball Equipment" URLs in 7 days → "Active Basketball Shopper" segment |
| **Output** | Segments available in DSPs (The Trade Desk, DV360) via standard audience taxonomy IDs |
| **Who buys** | Media buyers at agencies, brand performance marketing teams |

**The 864 IAB Purchase Intent categories become 864 potential audience segments.** In practice, we'd build ~100-200 high-volume segments with enough scale for programmatic buying.

**Why this is better than existing intent segments:**
- Traditional segments use search keywords or browsing behavior
- Our segments are based on **AI recommendation behavior** — these users are at the bottom of the funnel, actively comparing products with AI assistance
- The "AI-recommended" signal is more recent and more specific than generic browsing data

---

### Product 3.2: Brand Intender Audiences

**Users Who Showed Interest in Specific Brands via AI**

| Attribute | Detail |
|-----------|--------|
| **What** | Audience segments of users who interacted with AI responses mentioning specific brands |
| **How** | Cross-reference Brand Mention Index with URL visit data. User who visited a page where AI recommended Nike → "Nike Intender" |
| **Who buys** | Nike's agency (target their own intenders for retention), Under Armour's agency (conquest Nike intenders) |

**Critical distinction:** These are **AI-sourced** intenders. They didn't just search for "Nike shoes" — they asked an AI for a recommendation and the AI specifically mentioned Nike. This is a stronger intent signal than a generic search.

**Segment taxonomy:**
- `Brand Intender > Nike > Basketball Shoes > Mid-Range` — Users who saw Nike recommended for mid-range basketball shoes
- `Brand Intender > Adidas > Running Shoes > Premium` — Users who saw Adidas recommended for premium running shoes
- `Brand Intender > Multi-Brand > {category}` — Users who saw multiple brands recommended (in active comparison mode)

---

### Product 3.3: Competitive Conquest Audiences

**Users in Your Competitor's Brand Gap**

| Attribute | Detail |
|-----------|--------|
| **What** | Audience segments built from "brand gaps" — queries where a competitor was mentioned but your brand wasn't, even though your products are relevant |
| **How** | Gap Detector identifies queries where Brand-A is missing. Users who visited URLs for those queries become a conquest audience for Brand-A |
| **Example** | AI recommends Nike and Adidas for "best trail running shoes" but never mentions Salomon. Users visiting those cited URLs → "Salomon Conquest" segment |
| **Who buys** | Brands that know they're being underrepresented in AI responses and want to reach those users through ads |

**This is the killer product.** Every brand has blind spots in AI recommendations. We turn those blind spots into targeting opportunities.

**Pricing leverage:** Conquest audiences command 2-4x premium CPMs because they represent users who are actively shopping in your category but haven't considered your brand yet — the most valuable users for acquisition.

---

### Product 3.4: Price Tier Audiences

**Budget / Mid-Range / Premium Shoppers**

| Attribute | Detail |
|-----------|--------|
| **What** | Audience segments based on detected price sensitivity in AI queries |
| **How** | Price sensitivity detection (keywords like "budget", "under $100", "premium", "best value") combined with intent classification |
| **Segments** | `Budget Shoppers > Basketball Shoes`, `Premium Shoppers > Running Shoes`, `Value Seekers > Athletic Wear` |
| **Who buys** | Brands with clear price positioning (Walmart vs Nordstrom, Nike vs Champion) |

**Why this matters for ad creative:**
A "budget basketball shoe shopper" should see a completely different ad than a "premium basketball shoe shopper." Price tier segments enable creative personalization at the campaign level.

---

### Product 3.5: Cross-Category Audiences

**Users with Multi-Category Purchase Intent**

| Attribute | Detail |
|-----------|--------|
| **What** | Segments of users who show purchase intent across multiple categories — the most valuable users |
| **How** | Track users across multiple AI interactions. Someone who asked about basketball shoes AND gym equipment AND athletic wear is likely a "New Fitness Enthusiast" |
| **Segments** | `Fitness Enthusiast` (shoes + equipment + wear), `Team Sports Parent` (multiple sport equipment), `Outdoor Adventurer` (hiking + camping + trail running) |
| **Who buys** | Retailers (cross-sell), lifestyle brands (holistic targeting), category leaders (TAM expansion) |

---

## 4. Intelligence Products

These products turn data into insights. They're sold as dashboards and reports, primarily to brand strategy and marketing teams.

### Product 4.1: Brand Visibility Scorecard

**Share-of-Voice in the AI Recommendation Economy**

| Attribute | Detail |
|-----------|--------|
| **What** | A dashboard showing how visible a brand is across AI responses for their category — the "SEO ranking" equivalent for AI engines |
| **Key metrics** | Overall visibility score (0-100), category-level breakdown, trend over time, comparison vs competitors, position analysis (1st mention vs 5th) |
| **How** | Aggregate Brand Mention Index data into per-brand scorecards, benchmarked against category averages |
| **Who buys** | CMOs, brand managers, PR teams |

**Dashboard sections:**
1. **Overall Score**: "Nike — 78/100 for Athletic Footwear" (based on mention frequency, position, sentiment)
2. **Category Heatmap**: Strong in basketball (92), weak in trail running (34), moderate in casual (56)
3. **Trend Line**: "Your visibility dropped 12% in the last 30 days for running shoes — Hoka is gaining"
4. **Competitor Comparison**: Side-by-side with top 3 competitors
5. **AI Engine Breakdown**: "You're #1 on ChatGPT, #3 on Claude, not mentioned by Gemini"

**This is the report that gets presented in board meetings.** It's the metric that defines whether a brand is "winning" in the AI era.

---

### Product 4.2: Competitive Gap Detector

**Where You're Missing from AI Recommendations**

| Attribute | Detail |
|-----------|--------|
| **What** | Identifies specific queries and URL citations where a brand should appear but doesn't — the "white space" in AI recommendations |
| **How** | Cross-reference brand's product catalog with AI queries in their category. If the brand sells basketball shoes but is never mentioned in "best basketball shoes" queries → that's a gap |
| **Output** | List of queries, estimated monthly volume, which competitors ARE being mentioned, suggested action |
| **Who buys** | SEO/AEO teams, content strategists, product marketing |

**Example report for Under Armour:**
```
CRITICAL GAPS (competitors mentioned, you're not):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. "best basketball shoes for guards"     Nike ✓  Adidas ✓  UA ✗
   Est. volume: 12,000 queries/month
   Action: UA Curry line is highly relevant — content gap

2. "affordable running shoes for beginners"  Nike ✓  ASICS ✓  UA ✗
   Est. volume: 28,000 queries/month
   Action: UA Charged Assert is competitive — needs AI visibility

3. "best gym shoes for weightlifting"     Nike ✓  Reebok ✓  UA ✗
   Est. volume: 8,500 queries/month
   Action: UA TriBase Reign is designed for this — missing from AI training
```

**This directly drives AEO strategy.** The gap report tells you exactly what content to create, what products to promote, and where to invest in AI visibility.

---

### Product 4.3: AI Recommendation Strength Index

**How Enthusiastically Does AI Recommend You?**

| Attribute | Detail |
|-----------|--------|
| **What** | Measures not just IF you're mentioned, but HOW you're mentioned — "highly recommend" vs "also consider" vs "avoid" |
| **How** | Sentiment analysis + recommendation language detection on AI response text. Score each mention: strong positive (0.8-1.0), positive (0.6-0.8), neutral (0.4-0.6), weak (0.2-0.4), negative (0.0-0.2) |
| **Key insight** | Being mentioned is not enough. Nike being "the top choice" vs Nike being "also available" are completely different signals |
| **Who buys** | Brand managers, reputation management teams |

**Strength indicators (detected from AI response language):**
- **Strong**: "We highly recommend", "the best option is", "our top pick"
- **Moderate**: "A good choice is", "you should consider", "popular options include"
- **Weak**: "Also available", "some people prefer", "an alternative is"
- **Negative**: "While popular, we wouldn't recommend", "there are better options than"

---

### Product 4.4: Trend Radar

**Emerging Purchase Intent Signals Over Time**

| Attribute | Detail |
|-----------|--------|
| **What** | Identifies trending and declining purchase intents by tracking query volume and AI citation patterns over time |
| **How** | Time-series analysis on classified intents. Detect spikes (new product launches), sustained growth (emerging categories), and declines |
| **Output** | Weekly trend report: "Basketball shoes intent ↑23% (NBA season starting), trail running ↓8% (seasonal)" |
| **Who buys** | Category managers, merchandising teams, trend analysts |

**Examples of actionable trends:**
- "Pickleball equipment" intent up 340% over 6 months → emerging category opportunity
- "Budget running shoes" queries spiking → economic sensitivity increasing in category
- Nike mentions declining for "best shoes for nurses" → specific product gap opening
- "Sustainable athletic wear" growing 15% month-over-month → eco-positioning opportunity

---

## 5. Activation Products

These products turn insights into action. They connect directly to ad platforms and drive revenue.

### Product 5.1: Retargeting Priority Ranker

**Which URLs to Target First for Maximum ROI**

| Attribute | Detail |
|-----------|--------|
| **What** | Ranks all classified URLs by expected advertising ROI, combining intent strength, audience size, competition level, and ad inventory availability |
| **How** | Multi-factor scoring: intent_score × audience_overlap × (1/competition_density) × inventory_availability |
| **Output** | Ordered list: "Target URL #1: runrepeat.com/best-basketball-shoes — intent match: 0.94, est. audience: 45K/month, competition: low, recommended bid: $2.40 CPM" |
| **Who buys** | Performance marketing teams, agency trading desks |

**Why this isn't just "sort by intent score":**
A URL with 0.99 intent match but only 100 monthly visitors is less valuable than a URL with 0.85 intent match and 50,000 visitors. The ranker balances precision vs reach vs cost.

**Scoring model:**
```
priority_score =
    intent_relevance (0-1)      ← from Purchase Intent Classifier
  × brand_gap_bonus (1.0-1.5)   ← higher if brand is absent from this URL
  × audience_size (log-scaled)   ← estimated monthly visitors
  × (1 / competitive_density)   ← fewer competing ads = better
  × inventory_score (0-1)       ← is programmatic inventory available?
```

---

### Product 5.2: Dynamic Creative Optimizer

**Auto-Generate Ad Creative That Matches Purchase Intent**

| Attribute | Detail |
|-----------|--------|
| **What** | Given a classified URL and its purchase intents, generate ad creative recommendations — headline, body, CTA, imagery direction |
| **How** | LLM-powered creative generation conditioned on: intent categories, price tier, brand positioning, competitor context |
| **Example** | URL classified as "Basketball Equipment > Mid-Range" + brand gap for Under Armour → "UA Curry 11: Designed for Guards. Starting at $130. [Shop Now]" |
| **Who buys** | Creative teams at agencies, brand performance marketers |

**Creative templates by intent type:**
- **High-intent + brand gap**: "Discover [Brand] [Product]. The [category] experts recommend. [CTA]"
- **High-intent + brand present**: "[Brand] — recommended by AI for [category]. See why. [CTA]"
- **Price-sensitive**: "[Brand] [Product] — starting at $[price]. Best value in [category]. [CTA]"
- **Comparison shopper**: "[Brand] vs [Competitor] — see how we compare on [key feature]. [CTA]"

---

### Product 5.3: Bid Strategy Engine

**Intent-Weighted Bidding Recommendations**

| Attribute | Detail |
|-----------|--------|
| **What** | Recommends bid amounts for programmatic campaigns based on purchase intent strength, audience value, and competitive dynamics |
| **How** | Historical performance modeling + intent classification. Higher intent → higher bid, brand gap → bid premium, competitive URL → strategic bid |
| **Output** | Per-URL bid recommendations integrated into DSP campaigns |
| **Who buys** | Trading desk analysts, programmatic managers |

**Bid factors:**
| Factor | Impact on Bid | Rationale |
|--------|--------------|-----------|
| Intent score > 0.9 | +40% | Very high purchase intent |
| Brand gap detected | +25% | Conquest opportunity |
| Price tier match | +15% | User's budget matches product |
| Multi-tier consensus | +10% | All embedding tiers agree = high confidence |
| AI recommendation strength = "strong" | +20% | AI enthusiastically recommends this category |

---

### Product 5.4: Campaign Planner

**End-to-End Campaign Builder from Intent Data**

| Attribute | Detail |
|-----------|--------|
| **What** | Given a brand, budget, and objective → auto-generate a complete AEO campaign: target URLs, audiences, bid strategy, creative briefs, expected outcomes |
| **How** | Orchestrates all upstream products: Classifier (URLs) + Audiences (targeting) + Bid Engine (pricing) + Creative Optimizer (ads) |
| **Who buys** | Agency account teams, brand marketing directors |

**Campaign planner workflow:**
1. **Input**: "Nike basketball shoes, $50K budget, Q4 2024, goal: reach AI-driven shoppers"
2. **URL Selection**: 85 high-intent URLs where basketball shoe shoppers land from AI citations
3. **Audience**: "Basketball Equipment Intenders" + "Nike Brand Intenders" + "Adidas Conquest" segments
4. **Creative**: 5 ad variations matched to intent tiers (high-intent, comparison, budget, premium, brand gap)
5. **Bid Strategy**: $1.80-$3.20 CPM range, intent-weighted
6. **Forecast**: "Estimated reach: 2.1M impressions, 340K unique users, $23.81 effective CPM, projected ROAS: 4.2x"

---

## 6. Publisher Products

These products serve the other side of the marketplace — publishers who receive traffic from AI citations and want to monetize it.

### Product 6.1: AI Traffic Monetization Dashboard

**For Publishers: Understand and Monetize Your AI-Driven Traffic**

| Attribute | Detail |
|-----------|--------|
| **What** | Dashboard showing publishers how much of their traffic comes from AI citations, which pages are most cited, and how to increase ad revenue from AI-driven visitors |
| **How** | Reverse lookup: publisher's URLs in our Citation Graph → traffic estimates, intent classification, brand demand signals |
| **Who buys** | Publisher ad ops teams, content strategy teams |

**Key metrics for publishers:**
- "34% of your traffic to /best-basketball-shoes comes from AI citations"
- "This page is classified as 'Basketball Equipment + Footwear' intent — premium ad inventory"
- "3 brands are actively bidding on pages with this intent classification"
- "Recommended floor price for AI-traffic inventory: $4.50 CPM (vs your current $2.10)"

---

### Product 6.2: Content Optimization Recommender

**Help Publishers Get Cited More by AI Engines**

| Attribute | Detail |
|-----------|--------|
| **What** | Analyze what makes pages get cited by AI and recommend content improvements to increase citation frequency |
| **How** | Compare highly-cited vs rarely-cited pages in same category. Identify structural, content, and semantic patterns that AI engines prefer |
| **Who buys** | SEO teams at publishers, content editors |

**Recommendation types:**
- **Structural**: "AI-cited pages in your category average 2,500 words with clear H2 headings for each product"
- **Content**: "Top-cited pages include specific price comparisons — your page doesn't mention pricing"
- **Coverage**: "AI often cites pages that cover at least 5 brands. Your page only covers 3"
- **Freshness**: "Recently updated pages (< 30 days) get cited 3x more often"

---

### Product 6.3: Intent-Tagged Inventory

**Pre-Classified Ad Inventory for Programmatic**

| Attribute | Detail |
|-----------|--------|
| **What** | Publishers can tag their ad inventory with IAB Purchase Intent classifications derived from our system, making it more valuable in programmatic auctions |
| **How** | Publisher integrates our API → each page gets real-time intent classification → intent signals passed in bid requests |
| **Who buys** | Publisher yield optimization teams |

**Impact**: Intent-tagged inventory commands 2-3x higher CPMs than untagged inventory because buyers can match their audience targets precisely.

---

## 7. Advanced AI Products

These are future-looking products that extend the platform into deeper AI analysis.

### Product 7.1: Conversational Intent Tracker

**Multi-Turn Query Intent Evolution**

| Attribute | Detail |
|-----------|--------|
| **What** | Tracks how purchase intent evolves across a multi-turn AI conversation (e.g., "best shoes" → "best basketball shoes" → "best basketball shoes under $150" → "Nike vs Adidas basketball shoes") |
| **How** | Session-level intent classification showing intent refinement over time |
| **Key insight** | The user doesn't go from zero to purchase in one query. Understanding the intent journey reveals where to intercept with ads |
| **Who buys** | UX researchers, conversion optimization teams |

**Intent funnel example:**
```
Turn 1: "best athletic shoes"          → Intent: Broad Footwear (low specificity)
Turn 2: "best basketball shoes 2024"   → Intent: Basketball Equipment (medium)
Turn 3: "Nike vs Adidas basketball"    → Intent: Brand Comparison (high)
Turn 4: "Nike KD 16 review"            → Intent: Specific Product (very high)
         └── This is the retargeting moment
```

---

### Product 7.2: Predictive Purchase Scorer

**Likelihood of Purchase from Intent Signals**

| Attribute | Detail |
|-----------|--------|
| **What** | Predicts probability of actual purchase based on the combination of intent signals: query specificity, price mention, brand mention, recommendation strength |
| **How** | ML model trained on: intent classification + query features + response features → purchase probability |
| **Output** | Per-URL or per-user purchase likelihood score (0-1) |
| **Who buys** | Performance marketers optimizing for conversions, attribution platforms |

**Feature set:**
- Intent confidence score (from classifier)
- Query specificity (generic "best shoes" = 0.2 vs specific "Nike KD 16 size 11" = 0.95)
- Price sensitivity detected (yes/no + tier)
- Brand specificity (no brand = 0.3, one brand = 0.7, specific model = 0.9)
- AI recommendation strength (strong/moderate/weak)
- Number of cited URLs visited (more = higher intent)

---

### Product 7.3: AI Engine Simulator

**Predict Which URLs Will Be Cited for New Queries**

| Attribute | Detail |
|-----------|--------|
| **What** | Given a new query, predict which URLs are likely to be cited by AI engines — before the user even asks |
| **How** | Train on historical query-citation pairs. For a new query, use the embedding ensemble to find most similar past queries, then predict citation URLs based on the Citation Graph |
| **Who buys** | AEO strategy teams, publishers wanting to be cited, brands planning content |

**Use case**: A brand wants to launch a new product and wants to know: "If someone asks AI about the best trail running shoes in 2025, which URLs will be cited, and will we be among them?" The simulator answers this before the product even launches.

---

### Product 7.4: Cross-Engine Comparison

**How Different AI Engines Recommend Differently**

| Attribute | Detail |
|-----------|--------|
| **What** | Compare how ChatGPT, Claude, Gemini, and other AI engines respond to the same purchase-intent queries — different URLs cited, different brands mentioned, different recommendation patterns |
| **How** | Same query submitted to multiple AI engines, responses classified and compared |
| **Who buys** | Multi-engine AEO strategists, brand teams managing cross-platform presence |

**Why this matters**: Each AI engine has different training data, different citation preferences, and different brand biases. A brand might be #1 on ChatGPT but invisible on Claude. This product reveals those differences and suggests engine-specific optimization strategies.

**Example insight:**
```
Query: "best running shoes for marathon training"

ChatGPT recommends: Nike Vaporfly (1st), ASICS Gel-Nimbus (2nd), Hoka Mach (3rd)
Claude recommends:   ASICS Gel-Nimbus (1st), Brooks Ghost (2nd), Nike Vaporfly (3rd)
Gemini recommends:   Nike Vaporfly (1st), Adidas Adizero (2nd), Saucony Endorphin (3rd)

Key finding: Nike leads on ChatGPT + Gemini but ranks 3rd on Claude.
Brooks appears ONLY on Claude. Saucony appears ONLY on Gemini.
Opportunity: Under Armour appears on NONE — critical gap across all engines.
```

---

## 8. Revenue Model

### Tiered Pricing

| Tier | Price | Included | Target Customer |
|------|-------|----------|----------------|
| **Free** | $0/mo | Purchase Intent API (100 calls/day), basic intent classification, sample data | Developers, small brands testing the platform |
| **Starter** | $499/mo | 10,000 API calls/day, Brand Visibility Scorecard (1 brand), basic audience segments | Small/mid brands starting with AEO |
| **Pro** | $2,499/mo | 100,000 API calls/day, full Intelligence suite, 10 audience segments, Gap Detector, Trend Radar | Mid-market brands, agencies managing 5-10 brands |
| **Enterprise** | $9,999+/mo | Unlimited API, full Activation suite, Campaign Planner, custom audiences, dedicated support, custom integrations | Large brands, holding companies, major agencies |

### Revenue Streams

| Stream | Source | Est. Margin |
|--------|--------|------------|
| **SaaS subscriptions** | Monthly intelligence + audience access | 85% |
| **Data licensing** | AI Response Corpus + Citation Graph access | 90% |
| **Audience CPM fees** | Per-impression fee when AEO audiences are used in campaigns | 70% |
| **Managed services** | Campaign planning + execution for enterprise clients | 50% |
| **Publisher revenue share** | % of incremental yield from intent-tagged inventory | 60% |

### Unit Economics Target

| Metric | Year 1 | Year 2 | Year 3 |
|--------|--------|--------|--------|
| Customers | 50 | 200 | 800 |
| ARPU/month | $1,500 | $2,200 | $3,000 |
| ARR | $900K | $5.3M | $28.8M |
| Gross margin | 75% | 80% | 85% |
| CAC | $5,000 | $4,000 | $3,000 |
| LTV/CAC | 3.6x | 6.6x | 12x |

---

## 9. Go-to-Market Strategy

### Phase 1: Data Products (Months 1-6)
**"Prove the data is valuable"**

- Launch Purchase Intent Classifier API + Brand Visibility Scorecard
- Target: 20-30 early adopter brands in sports/footwear vertical (our seed data)
- Pricing: Free tier to build adoption, $499 Starter for basic insights
- Channel: Direct outreach to brand digital marketing teams
- Success metric: 30 paying customers, 85%+ classification accuracy validated by customers

### Phase 2: Audience Products (Months 6-12)
**"Turn data into dollars"**

- Launch Intent Audience Segments and Brand Intender Audiences in DSPs
- Target: Agency trading desks managing sports/lifestyle brands
- Pricing: CPM-based for audiences, $2,499 Pro tier for intelligence
- Channel: DSP partnerships (The Trade Desk, DV360), agency presentations
- Success metric: 100 brands using audiences, $2M+ ARR

### Phase 3: Activation Platform (Months 12-18)
**"Own the AEO workflow"**

- Launch full Campaign Planner, Bid Strategy Engine, Creative Optimizer
- Target: Enterprise brands and agency holding companies
- Pricing: $9,999+ Enterprise tier
- Channel: Enterprise sales team, industry conference presence
- Success metric: 10 Enterprise customers, $10M+ ARR

### Vertical Expansion
Start with sports/footwear (our seed data), then expand:
1. **Electronics** (high intent, high ad spend)
2. **Home & Garden** (large category, growing AI usage)
3. **Beauty & Personal Care** (strong brand loyalty, comparison shopping)
4. **Automotive** (highest CPMs, longest purchase cycle)
5. **Travel** (high volume, complex intent)

---

## 10. Technical Moats

What makes this defensible over time:

### Moat 1: Multi-Tier Embedding Quality
The 3-tier approach isn't just a demo trick — it creates a quality moat:
- Competitors using only one embedding approach will always be less accurate
- The ensemble weights are tuned on real classification feedback → improves over time
- Adding a 4th tier (e.g., domain-specific fine-tuned embeddings) extends the lead

### Moat 2: Proprietary AI Citation Graph
- Every AI response we process adds nodes and edges to the Citation Graph
- The graph gets more valuable with scale — network effects
- Historical data can't be replicated by a competitor who starts later
- The co-citation patterns reveal latent audience relationships no one else has

### Moat 3: Real-Time Taxonomy Mapping
- The IAB taxonomy is our "feature space" — we own the mapping from raw text to structured categories
- As we process more data, our taxonomy mapping gets more accurate (feedback loops)
- We can extend the taxonomy with AI-specific categories that IAB doesn't cover yet

### Moat 4: Cross-Engine Intelligence
- Processing responses from multiple AI engines gives us comparative insights no single-engine approach can match
- Brands will pay for the cross-engine view because optimizing for one engine isn't enough
- We become the "neutral scorekeeper" across AI engines

### Moat 5: Flywheel Effect
```
More brands use platform → More campaign data → Better classification →
Better audiences → Better campaign ROI → More brands use platform
```

---

## Appendix: Data Foundation

Our current seed dataset (200 AI-cited URLs in sports/footwear) already demonstrates:

| Signal | Available Now | Product It Powers |
|--------|--------------|-------------------|
| 200 AI-cited URLs with responses | Yes | Purchase Intent Classifier |
| 864 IAB Purchase Intent categories | Yes | Intent Audience Segments |
| 350+ unique brands detected | Yes | Brand Mention Index |
| 70 unique domains | Yes | AI Citation Graph (seed) |
| 60 unique queries | Yes | Query Intent Taxonomy Mapper |
| Price sensitivity signals | Yes | Price Tier Audiences |
| Brand co-occurrence patterns | Yes | Competitive Conquest Audiences |
| AI recommendation language | Yes | Recommendation Strength Index |

**Every product in this document can be prototyped with our existing data.** Scale requires continuous data collection, but the value story is demonstrable today.
