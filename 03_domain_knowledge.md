# Domain Knowledge — Keyword Intent & AI Citation Signals

## Status Log (handoff for Claude Code)

```
This file contains: business context, intent taxonomy, signal definitions,
                    and the philosophy behind why this pipeline exists.
                    Read this before modifying classification logic.
No code here.       Refer to 01_implementation.md for code, 02_architecture.md
                    for library decisions.
```

---

## The core problem this solves

Traditional programmatic advertising uses **IAB taxonomy** to classify URLs —
it asks "what is this page about?" and returns a category like
`Travel > Hotels & Accommodation`.

This is a **broadcast-era system** designed for ad inventory labeling. It tells
you the topic of a page, not the *behavioural state* of the person reading it.

**Keyword intent inverts the question:**
Instead of "what is this page about?", ask "why did this person visit this page?"

A URL classified as `Travel > Hotels` under IAB could be visited by:
- Someone in early research mode ("what hotels exist in Bali?") → informational
- Someone comparing options ("best boutique hotels Bali 2025") → commercial
- Someone ready to book ("book Bali hotel tonight cheap") → transactional

These three people should receive completely different ads, at different bid
prices, with different creative. IAB taxonomy cannot distinguish them.
Keyword intent can.

---

## The AI citation signal — what makes this dataset unique

This pipeline does not classify organic search data. It classifies **AI citation
data** — URLs that a conversational AI (ChatGPT, Perplexity, Claude) cited in
response to a user query.

This creates a richer signal than traditional keyword data because you have
access to **three intent sources simultaneously**:

```
Source 1: The user's query
          "affordable luxury travel ideas for couples"
          → tells you intent at time of search

Source 2: The AI's response text
          "Check live deals now. Book 4-5 nights in a premium resort..."
          → tells you what the AI judged the user needed
          → CTA language, comparison framing, brand mentions all signal intent

Source 3: The brands the AI cited
          "Globetrotter Hacks, Wowcher, Luxury Holidays Direct..."
          → number of brands = depth of commercial intent
          → specific brand names identify vertical and audience segment
```

Traditional keyword tools (SEMrush, Ahrefs) only have Source 1. This pipeline
uses all three, which is why the composite score is more reliable than any
single-source classifier.

---

## The four intent classes — SEMrush taxonomy

Source: https://www.semrush.com/blog/keyword-intent/

### 1. Informational
**User goal:** learn something, understand a topic, get advice.

**Signal words in queries:**
`how to`, `what is`, `what are`, `why is`, `tips for`, `guide to`,
`explained`, `definition`, `examples`, `tutorial`, `advice on`

**Signal words in AI responses:**
`here's how`, `steps`, `process`, `things to know`, `key points`

**Example from our dataset:**
- Query: "tips for traveling stress-free with kids"
- Domain: caxton.io
- AI response: only tips content, no brands, no CTAs

**Ad strategy:** awareness-stage creative — inspirational, educational, brand
recall. Low bid priority. These users are not buying today.

**Pubmatic segments:** `family-travel-content`, `travel-inspiration`,
`awareness-travel`

---

### 2. Navigational
**User goal:** reach a specific website or page they already know about.

**Signal words:** `login`, `official site`, `homepage`, `[brand name] app`,
`[brand name] contact`, `near me`

**Rarely appears in AI citation data** — navigational queries return direct
links, not editorial citations. If it appears, the AI cited a brand's own
documentation or support page.

**Ad strategy:** brand protection / loyalty offers. Medium bid priority.

---

### 3. Commercial
**User goal:** research before making a purchase. Comparing options, reading
reviews, seeking recommendations. **Not yet ready to buy.**

**Signal words in queries:**
`best`, `top`, `compare`, `vs`, `versus`, `review`, `reviews`, `affordable`,
`cheap`, `budget`, `premium`, `luxury`, `recommended`, `alternatives`,
`pros and cons`, `worth it`, `rated`

**Signal words in AI responses:**
`we recommend`, `best option`, `top pick`, `compared`, `our verdict`,
`rating`, comparison tables, multiple brand mentions

**The commercial/informational boundary:**
"how to choose travel insurance" → informational (learning the process)
"best travel insurance plans" → commercial (comparing products)
The word "best" is the distinguishing signal.

**Example from our dataset:**
- Query: "best apps for planning and organizing trips"
- AI response cited 9 brand names in comparison format
- 9 brand mentions = high commercial depth signal

**Ad strategy:** comparison creative — feature grids, brand vs brand,
"why choose us" messaging. Medium-High bid priority.

**Pubmatic segments:** `travel-comparison-commercial`, `pre-purchase-travel`,
`deal-researcher`

---

### 4. Transactional
**User goal:** complete an action. Buy, book, subscribe, download. **Ready now.**

**Signal words in queries:**
`buy`, `book`, `purchase`, `order`, `subscribe`, `get`, `download`, `sign up`,
`deal`, `discount`, `coupon`, `price`, `pricing`, `free trial`, `install`

**Signal words in AI responses (strongest signal in this dataset):**
`check live deals now`, `book now`, `buy now`, `get started`, `sign up`,
`free trial`, `order now`, `subscribe`, `claim`, `unlock`

**The AI CTA is a particularly strong signal:**
When the AI says "I can check live deals right now for London departures" it
is responding to a user who it judged to be in a transactional state. The AI's
own assessment of user intent is embedded in its response language.

**Example from our dataset:**
- Query: "affordable luxury travel ideas for couples"
- AI response: "Check live deals right now. Book 4-5 nights in a premium resort."
- Composite score shifted from commercial toward transactional because of CTA

**Ad strategy:** performance creative — deals, offers, direct booking CTAs,
urgency messaging. High bid priority. Highest CPM.

**Pubmatic segments:** `travel-booking-ready`, `holiday-deal-seeker`,
`high-intent-travel`

---

## Intent is a spectrum, not a binary

A query does not belong to exactly one intent class. It has a probability
distribution across all four. This is why the pipeline outputs scores, not
just a label:

```python
# "how to choose the right travel insurance plan"
{
  "informational": 0.307,   # "how to" prefix pulls toward informational
  "commercial":    0.532,   # "choose" + "plan" + Saga brand mention push commercial
  "transactional": 0.119,
  "navigational":  0.042,
}
```

This query is predominantly commercial (research before buying insurance) but
with meaningful informational signal (the user is still learning the framework).
The right ad is comparison-focused, not a hard "buy now" CTA.

---

## The AI response as an intent amplifier

This is the novel insight that separates this pipeline from standard SEO keyword
classification tools.

Standard tools classify the query text only. This pipeline also classifies the
AI response — and the AI response is a *derived* intent signal: the model has
already interpreted what the user wanted and responded accordingly.

**Three ways the AI response amplifies intent:**

**1. Response framing reveals intent interpretation:**
AI responds with tips → AI judged query as informational
AI responds with comparisons + brand names → AI judged query as commercial
AI includes booking/deal CTAs → AI judged query as transactional

**2. Brand citation depth signals commercial stage:**
0 brands cited → informational
1-2 brands → early commercial (brand-aware stage)
3+ brands → deep commercial (active comparison stage)
Named in a "buy here" context → transactional

**3. CTA language is a direct transactional signal:**
The AI only adds "book now" / "check live deals" language when it has determined
the user is ready to act. This is more reliable than the query alone because
the AI has access to conversation context that a single query string doesn't
capture.

---

## Why IAB taxonomy was rejected for this use case

IAB taxonomy would label all four URLs in our sample dataset as `Travel`.
That is not useful for ad targeting.

| URL               | IAB label     | Keyword intent | Bid priority |
|-------------------|---------------|----------------|--------------|
| 12xtravel.com     | Travel        | Commercial/Trans | High       |
| amymorgan.co      | Travel        | Commercial     | Medium-High  |
| bagpackersoul.com | Travel        | Commercial     | Medium-High  |
| caxton.io         | Travel        | Informational  | Low          |

caxton.io would receive the same bid as 12xtravel.com under IAB targeting.
Under keyword intent, caxton.io gets a Low bid because its audience hasn't
started their purchase journey yet — sending a "book now" ad to that audience
wastes budget.

The bid differential between High and Low priority in Pubmatic can be 3-5×.
Accurate intent classification directly reduces wasted CPM spend.

---

## The ontology graph — why it extends beyond flat classification

Flat classification answers: "what intent is this query?"
The ontology graph answers: "how do intents connect, and which keywords bridge them?"

**Business questions the graph answers that flat classification cannot:**

**Q: Which keywords should I bid on to capture audiences in transition?**
Answer: bridge keywords (high betweenness centrality) — these sit between
informational and commercial clusters, meaning the users searching them are
mid-journey. In our sample: "couples", "affordable", "apps" were the top bridges.

**Q: Which URLs cover the full purchase funnel?**
Answer: URLs that appear in both informational and commercial clusters of the
graph. These are high-value lookalike seeds because they attract audiences at
multiple intent stages.

**Q: What is the natural user journey for this topic cluster?**
Answer: intent drift paths (directed shortest paths from informational to
transactional nodes). In our sample: `tips → affordable → luxury` (2 hops).
This tells you the content sequence a user follows before buying.

**Q: Are these two domains interchangeable for targeting?**
Answer: compare their graph neighbourhood embeddings (node2vec). If their
vectors are close, their audiences behave similarly despite different content.

---

## Confidence thresholds and fallback logic

Not yet implemented in code but agreed as the next priority:

| Confidence range | Action                                          |
|------------------|-------------------------------------------------|
| ≥ 0.75           | Assign dominant intent with high confidence     |
| 0.55 – 0.75      | Assign dominant intent, flag for monitoring     |
| 0.40 – 0.55      | Mixed intent — consider dual-segment targeting  |
| < 0.40           | Route to manual review or LLM fallback          |

**Mixed intent handling:**
A query scoring `{informational: 0.42, commercial: 0.45}` is genuinely mixed —
the audience is transitioning. Rather than forcing a label, tag the domain with
both segments: `["travel-inspiration", "travel-comparison-commercial"]` and let
Pubmatic's frequency capping handle the creative selection.

---

## Glossary (for onboarding new team members)

| Term                      | Definition                                                  |
|---------------------------|-------------------------------------------------------------|
| Keyword intent            | The underlying purpose/goal behind a search query           |
| AI citation URL           | A URL that an AI cited as a source in its response          |
| Citation signal           | Data extracted from the AI response that implies user intent |
| Bridge keyword            | A keyword with high betweenness centrality — sits between intent clusters |
| Intent drift path         | A directed graph path from informational → transactional nodes |
| Composite intent score    | Weighted merge of lexicon + ML + response signals           |
| Pubmatic segment          | Audience segment tag passed to Pubmatic for bid targeting    |
| Bid priority              | High / Medium-High / Low — drives CPM floor in Pubmatic     |
| Community (graph)         | A cluster of keywords detected by modularity algorithms      |
| Word2Vec edge weight      | Cosine similarity between two keyword vectors (0.0 – 1.0)   |
| node2vec                  | Learns node embeddings from graph topology (not text)        |
| Cross-intent edge         | Graph edge connecting nodes of different intent classes      |
