# AEO Platform Product Ideas

## Introduction

Evertune AI Retargeting enables brands to place ads on URLs that AI engines cite in their responses, even when the brand itself was not mentioned. As large language models and AI-powered search engines increasingly mediate the consumer purchase journey, the URLs they recommend become high-value advertising real estate. A brand that is absent from an AI-generated answer still has the opportunity to reach that user by retargeting the cited page.

This document outlines 12 product ideas for an **AI Engine Optimization (AEO)** platform built on top of Evertune's core data asset: a growing corpus of AI-cited URLs paired with the user queries that triggered them, the full AI-generated responses, brand mentions extracted from those responses, and the domains involved. The current dataset contains approximately 200 rows focused on the sports and footwear category. Each idea also leverages the IAB Tech Lab Content Taxonomy, which provides 864 standardized Purchase Intent categories that serve as a shared language between advertisers, publishers, and ad platforms.

The ideas are ordered roughly from foundational data enrichment layers through analytical dashboards to higher-order strategic tools.

---

## 1. Real-Time Purchase Intent Tagger

**Problem**
AI-cited URLs arrive as raw links with no structured metadata about what the user intends to buy. Without purchase intent labels, advertisers cannot match their campaigns to the right pages at scale.

**How It Works**
A classification pipeline ingests each AI-cited URL along with its associated user query and the surrounding AI response text. A fine-tuned transformer model (or a zero-shot classifier seeded with IAB taxonomy descriptions) assigns the top-K Purchase Intent categories from the 864-category IAB taxonomy to each URL, producing a ranked list of intents with confidence scores. The tagger runs in near real-time as new URL-query pairs enter the system, ensuring the catalog stays current.

**Business Value**
Advertisers gain an instantly queryable inventory of AI-cited pages organized by standardized purchase intent, enabling precise campaign targeting without manual URL review. Evertune can charge a premium for taxonomy-enriched inventory over raw URL lists.

**Difficulty**
Medium

**Data Requirements**
- AI-cited URLs with associated user queries and AI response text
- IAB Content Taxonomy (864 Purchase Intent categories with descriptions)
- Optional: page content fetched from the cited URLs for improved classification accuracy

---

## 2. Brand Visibility Scorecard

**Problem**
Brands have no systematic way to measure how often or how prominently they appear in AI-generated responses across a product category. Without this baseline, they cannot assess their AI-era brand health or justify investment in AEO.

**How It Works**
The system scans every AI response in the corpus for mentions of a target brand and its known aliases, product lines, and sub-brands. It computes a set of visibility metrics per category: mention frequency (how often the brand appears), mention position (whether it appears first, in the middle, or last in a list), mention sentiment (positive, neutral, or negative framing), and share of voice relative to competing brands. These metrics are aggregated into a single Brand Visibility Score on a 0-100 scale and presented in a dashboard with category and time filters.

**Business Value**
Brand managers and CMOs get an objective, data-driven view of their presence in AI recommendations, analogous to traditional share-of-voice reporting but for the AI channel. This scorecard becomes a natural entry point for selling Evertune retargeting services: low scores create urgency to act.

**Difficulty**
Medium

**Data Requirements**
- AI response text with extracted brand mentions
- Brand name registry (canonical names, aliases, product lines)
- Category labels for each query-response pair
- Timestamps for trend analysis

---

## 3. Competitive Gap Detector

**Problem**
Brands miss revenue when AI engines answer relevant purchase queries without mentioning them. These "blind spots" represent the highest-value retargeting opportunities, but identifying them manually across thousands of queries is impractical.

**How It Works**
The system maintains a brand-to-category affinity map (e.g., Nike is relevant to "running shoes," "basketball sneakers," "athletic apparel"). For each query-response pair, it checks whether the query falls within a brand's relevant categories and whether the brand is absent from the AI response. Absent-but-relevant pairs are flagged as competitive gaps. Each gap is scored by estimated query volume, the strength of the brand-category affinity, and the number of competing brands that were mentioned instead, producing a prioritized list of retargeting opportunities.

**Business Value**
Advertisers discover exactly where they are losing mindshare to competitors in AI-generated recommendations and can immediately act on those gaps by placing retargeting ads on the cited URLs. This turns Evertune's data into a direct pipeline for ad spend.

**Difficulty**
Medium

**Data Requirements**
- AI-cited URLs, user queries, and AI response text with brand mentions
- Brand-to-category affinity mapping (can be bootstrapped from existing mention data)
- Competitor brand lists per category
- Optional: query volume estimates from search or AI engine analytics

---

## 4. Audience Segment Builder

**Problem**
Advertisers think in terms of audience segments (e.g., "trail running enthusiasts" or "budget sneaker shoppers"), not individual URLs. Translating a catalog of AI-cited URLs into coherent, targetable audience segments requires clustering logic that does not exist today.

**How It Works**
Starting from the Purchase Intent tags assigned by the Real-Time Purchase Intent Tagger (Idea 1), the system applies hierarchical clustering to group URLs that share similar intent profiles into audience segments. Each segment is defined by its dominant IAB Purchase Intent categories, a human-readable label, estimated audience size (based on URL count and traffic proxies), and a list of constituent URLs. Advertisers can browse pre-built segments or create custom segments by combining intent filters, brand-mention criteria, and domain allowlists.

**Business Value**
Media buyers can activate campaigns against well-defined audience segments with a single click, dramatically reducing the time from insight to ad placement. Segment-based pricing also enables Evertune to move from per-URL billing to higher-margin segment-based packaging.

**Difficulty**
Medium

**Data Requirements**
- IAB Purchase Intent tags per URL (output of Idea 1)
- URL-level metadata (domain, category, brand mentions)
- Optional: estimated traffic or page authority per URL for segment sizing

---

## 5. Price Sensitivity Classifier

**Problem**
An advertiser selling premium running shoes and one selling budget sneakers should not target the same URLs. Yet current systems treat all "running shoe" queries identically, wasting ad spend on mismatched audiences.

**How It Works**
The classifier analyzes the language in both the user query and the AI response to infer a price tier: budget, mid-range, or premium. It uses signal words and phrases (e.g., "affordable," "under $50," "best value" for budget; "top-of-the-line," "professional grade," "carbon plate" for premium), as well as the specific products and brands mentioned in the response (since brand positioning is a strong proxy for price tier). A lightweight text classifier trained on labeled examples from the existing dataset produces a price sensitivity label and confidence score for each query-URL pair.

**Business Value**
Advertisers can align their retargeting to the right price tier, improving conversion rates and ROAS. Premium brands avoid appearing next to budget content, and value brands avoid wasting impressions on aspirational-only audiences.

**Difficulty**
Easy

**Data Requirements**
- User queries and AI response text
- Brand mentions (used as price-tier proxies via a brand-to-tier lookup)
- A modest set of manually labeled examples for classifier training (50-100 rows)
- Optional: product price data for validation

---

## 6. Topic Model Dashboard

**Problem**
The IAB taxonomy is comprehensive but static. It cannot surface emerging micro-themes, niche interests, or unexpected topic intersections that appear organically in AI responses, leaving valuable audience insights on the table.

**How It Works**
The system runs BERTopic (or an LDA alternative for lighter-weight deployment) over the full corpus of AI response text. BERTopic generates sentence embeddings, reduces their dimensionality, clusters them, and extracts representative keywords per cluster to define topics. These topics are presented in an interactive dashboard where users can explore topic distributions, drill into representative responses, compare discovered topics against IAB categories to find gaps, and track topic prevalence over time. Topics that do not map to any IAB category are flagged as "emerging themes."

**Business Value**
Product and strategy teams at both Evertune and its advertiser clients gain early visibility into consumer interests that the standard taxonomy misses, enabling first-mover advantage in targeting new niches (e.g., "barefoot running for office workers" or "sustainable materials in basketball shoes").

**Difficulty**
Medium

**Data Requirements**
- AI response text corpus (minimum ~200 documents; improves significantly with scale)
- IAB taxonomy category list for gap analysis
- Timestamps per response for trend tracking
- Optional: user query text for corroborating topic assignments

---

## 7. AI Recommendation Strength Analyzer

**Problem**
Not all brand mentions in AI responses carry equal weight. There is a large difference between "Nike is the undisputed leader in marathon shoes" and "Nike also makes running shoes." Advertisers need to know the strength of each recommendation to calibrate their competitive response.

**How It Works**
The analyzer extracts every brand mention from each AI response and classifies it along two dimensions: recommendation strength (strong endorsement, moderate suggestion, neutral mention, passing reference, or negative mention) and contextual role (primary recommendation, alternative option, comparison anchor, or disclaimered mention). Classification is performed by a prompted LLM that receives the response text and a structured rubric, outputting a strength score on a 1-10 scale with a justification string. Scores are aggregated per brand per category to produce leaderboard-style rankings.

**Business Value**
Brands can distinguish between categories where they are genuinely recommended by AI engines and categories where they receive token mentions, focusing retargeting spend on the gaps that matter most. Evertune can use strength scores to price ad placements dynamically: URLs where the advertiser's competitor received a strong endorsement are more valuable for retargeting.

**Difficulty**
Hard

**Data Requirements**
- AI response text with extracted brand mentions and their positions
- A rubric or labeled training set defining strength levels (can be created via LLM-assisted annotation)
- Category labels per response for aggregation
- Optional: user satisfaction or click-through signals for score validation

---

## 8. Similar URL Finder

**Problem**
When an advertiser identifies a high-performing AI-cited URL, they want to find more pages like it to scale their campaign. Manually browsing the URL catalog is slow and misses non-obvious similarities.

**How It Works**
Each URL in the catalog is represented as a dense vector embedding computed from the concatenation of its associated query text, AI response excerpt, IAB intent tags, and domain metadata. When an advertiser selects a seed URL, the system performs an approximate nearest-neighbor search (using FAISS or a similar vector index) to retrieve the N most similar URLs ranked by cosine similarity. Results can be filtered by domain, intent category, or brand-mention status, and the system explains the similarity (e.g., "shares 3 of 5 top intent categories; similar query language around trail running gear").

**Business Value**
Advertisers can rapidly expand their targeting footprint from a single proven URL to dozens or hundreds of similar pages, accelerating campaign scaling while maintaining audience relevance. This feature increases the volume of URLs monetized per advertiser engagement.

**Difficulty**
Medium

**Data Requirements**
- URL embeddings derived from query text, response text, and intent tags
- A vector index over the full URL catalog
- URL metadata (domain, category, brand mentions) for filtering
- Optional: advertiser performance data to weight similarity toward high-converting attributes

---

## 9. Query Intent Taxonomy Mapper

**Problem**
There is often a meaningful gap between what a user asked (query intent) and what the AI response page contains (page content). A user searching "best shoes for flat feet" has a medical-comfort intent, but the cited URL might be a general running shoe review. Conflating these two layers of intent leads to imprecise targeting.

**How It Works**
The mapper runs two parallel classification passes. The first pass classifies the raw user query against the IAB taxonomy to determine searcher intent (what the user wants). The second pass classifies the AI response text and cited URL content to determine page-level intent (what the content is about). The system then produces a dual-intent profile for each record, highlighting alignment (query and page intents match) and divergence (query intent differs from page intent). Divergence cases are surfaced as opportunities: the user wanted something specific, and an advertiser who serves that specific need can retarget the cited page.

**Business Value**
Advertisers gain a more nuanced targeting signal by understanding not just what the page discusses but what the user was actually seeking. This dual-layer approach reduces wasted impressions and surfaces retargeting opportunities that single-layer intent tagging would miss entirely.

**Difficulty**
Hard

**Data Requirements**
- Raw user queries (pre-AI-response)
- AI response text
- IAB taxonomy with category descriptions for both classification passes
- Optional: fetched content from cited URLs for richer page-intent classification

---

## 10. AI Citation Network Analyzer

**Problem**
Domains cited by AI engines do not appear in isolation. Certain domains are consistently co-cited, forming implicit authority clusters. Advertisers and publishers have no visibility into these co-citation patterns, missing opportunities to understand the AI's source ecosystem.

**How It Works**
The system builds a co-citation graph where each node is a domain and each edge represents co-occurrence in the same AI response, weighted by frequency. Standard network analysis algorithms are applied: community detection (Louvain or similar) identifies clusters of domains that the AI treats as interchangeable sources; centrality metrics (PageRank, betweenness) identify the most authoritative or bridging domains; and domain-pair affinity scores reveal which domains are most tightly linked. The graph is presented in an interactive network visualization with filters for category, intent, and brand.

**Business Value**
Advertisers learn which domains form the AI's "trusted source set" for their category, informing both retargeting strategy (target the cluster, not just one domain) and content/SEO strategy (get cited alongside authoritative domains). Evertune can use cluster data to offer domain-bundle ad packages at premium rates.

**Difficulty**
Hard

**Data Requirements**
- AI responses with all cited URLs and their domains extracted
- Query-level grouping (which URLs appeared together in the same response)
- Domain metadata (category, authority score if available)
- Sufficient response volume to produce statistically meaningful co-citation frequencies (200+ responses recommended as a starting point)

---

## 11. Retargeting Priority Ranker

**Problem**
With hundreds or thousands of AI-cited URLs available for retargeting, advertisers need a principled way to decide which URLs deserve their budget first. Without a composite ranking, they default to gut instinct or alphabetical browsing.

**How It Works**
The ranker computes a composite Retargeting Priority Score for each URL by combining three weighted signals: (1) purchase intent strength, derived from the confidence scores of the IAB intent tagger, reflecting how commercially valuable the user's intent is; (2) brand absence score, indicating whether the advertiser's brand was missing from the AI response (higher score when absent from a relevant category); and (3) traffic estimate, a proxy for how many users are likely to see the page, derived from domain authority metrics or third-party traffic estimators. The three signals are normalized to a common scale and combined via a configurable weighted sum. Advertisers can adjust the weights to match their strategy (e.g., prioritize high-traffic pages vs. prioritize competitive gaps).

**Business Value**
Media buyers receive a ready-to-activate, rank-ordered list of URLs that maximizes the expected return on their retargeting spend. This reduces decision-making overhead from hours to minutes and directly increases the efficiency of ad budgets allocated through Evertune.

**Difficulty**
Easy

**Data Requirements**
- IAB Purchase Intent scores per URL (output of Idea 1)
- Brand mention/absence flags per URL and per advertiser
- Traffic or authority estimates per URL or domain (from third-party providers or internal proxies)
- Advertiser-specific category relevance mappings

---

## 12. Temporal Trend Detector

**Problem**
Purchase intents in AI recommendations are not static. Seasonal shifts, product launches, cultural moments, and algorithm updates all cause certain intents to rise or fall. Brands that react to these trends late lose ground to faster competitors.

**How It Works**
The system computes the distribution of IAB Purchase Intent categories across the URL corpus at regular intervals (daily, weekly, or monthly depending on data volume). A time-series analysis module tracks each category's share over time, applies smoothing to reduce noise, and flags statistically significant increases or decreases using change-point detection algorithms. Detected trends are classified as seasonal (recurring patterns), emerging (new upward trajectory), or declining (sustained downward movement). An alert system notifies relevant advertisers when a trend in their category crosses a configurable threshold.

**Business Value**
Advertisers and Evertune's own strategy team gain an early-warning system for shifts in AI-driven consumer interest, enabling proactive campaign adjustments rather than reactive ones. First movers on an emerging trend capture disproportionate value from lower competition and higher relevance.

**Difficulty**
Hard

**Data Requirements**
- IAB Purchase Intent tags per URL with timestamps (output of Idea 1 collected over time)
- A minimum of several weeks of historical data for meaningful trend detection (the current 200-row dataset provides a baseline; trend detection improves substantially with months of longitudinal data)
- Optional: external signals (product launch calendars, seasonal event schedules) for trend contextualization
- Optional: AI engine update logs to distinguish algorithmic shifts from genuine demand shifts
