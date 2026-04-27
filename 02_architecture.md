# Technical Architecture — Keyword Intent Pipeline

## Status Log (handoff for Claude Code)

```
Architecture decisions : finalised
LLM in production      : NO — deliberately avoided (see rationale below)
Primary data store     : CSV in, CSV/dict out (stateless per run)
Graph persistence      : not yet implemented — see next steps
Deployment target      : batch job (not real-time API)
```

---

## System overview

```
CSV input
  │
  ▼
┌─────────────────────────────────────────────────────┐
│  CLASSIFICATION LAYER                               │
│                                                     │
│  Tier 1: LexiconIntentClassifier  (regex, <1ms)    │
│  Tier 2: TF-IDF + LogReg          (ml, ~0.1ms)     │
│  Merger: CompositeIntentScorer    (weighted blend)  │
└─────────────────────────────────────────────────────┘
  │                         │
  ▼                         ▼
intent scores          keyword tokens
  │                         │
  │                         ▼
  │              ┌──────────────────────┐
  │              │  GRAPH LAYER         │
  │              │                      │
  │              │  Word2Vec (gensim)   │
  │              │  → edge weights      │
  │              │                      │
  │              │  NetworkX DiGraph    │
  │              │  → ontology graph    │
  │              │                      │
  │              │  Network analysis    │
  │              │  → centrality,       │
  │              │    communities,      │
  │              │    drift paths       │
  │              └──────────────────────┘
  │                         │
  ▼                         ▼
┌─────────────────────────────────────────────────────┐
│  OUTPUT LAYER                                       │
│                                                     │
│  Pubmatic segment tags per domain                   │
│  Bid priority (High / Medium-High / Low)            │
│  Creative strategy recommendation                   │
│  Graph insights (bridge keywords, communities)      │
└─────────────────────────────────────────────────────┘
```

---

## Why no LLM in production

This is the most important architectural decision and it needs to be documented
clearly.

**The temptation:** LLMs (GPT-4, Claude) can classify intent with ~95% accuracy
zero-shot. We used Claude to analyse the sample data visually and it worked well.

**The problem:** At scale this is untenable.
- Cost: ~$0.002/query × 10M queries/month = $20,000/month
- Latency: 500ms-2s per call vs <1ms for local classifiers
- Dependency: external API outage halts your pipeline
- Privacy: sending raw AI response text to a third-party API

**The solution we chose:**
Use the LLM exactly **once** to generate labeled training data (500-1000 rows).
Then train a local classifier. LLM becomes a labeler, not a runtime dependency.

```
LLM (one-time, offline)
  │
  └─→ generates 500 labeled rows
            │
            └─→ trains TF-IDF + LogReg   ← this runs in production
```

**Accuracy tradeoff:**
| Method             | Accuracy  | Cost/query  | Latency  |
|--------------------|-----------|-------------|----------|
| LLM (GPT-4)        | ~95%      | $0.002      | ~800ms   |
| sentence-transformers + LogReg | ~88% | ~$0.000001 | ~5ms |
| TF-IDF + LogReg    | ~82%      | ~$0.0000001 | ~0.1ms   |
| Lexicon only       | ~70%      | $0          | <0.01ms  |

For intent classification at this confidence level, 82-88% is commercially
sufficient — the downstream bid decision (High/Medium/Low) has a wide enough
margin that a few misclassifications don't meaningfully affect CPM outcomes.

---

## Library choices and rationale

### `pandas` — data layer
Standard. CSV in, DataFrame manipulation, dict output.
No alternative considered.

### `scikit-learn` — ML classifier
**Why:** mature, stable, no GPU needed, Pipeline abstraction makes it easy to
swap TfidfVectorizer for sentence-transformer embeddings later with zero other
changes.

**Specific choices:**
- `TfidfVectorizer(ngram_range=(1,3), sublinear_tf=True)` — trigrams catch
  modifier phrases like "best value" and "how to choose" as single features.
  Sublinear TF reduces the dominance of high-frequency words.
- `LogisticRegression(C=1.0)` — fast, interpretable, outputs calibrated
  probabilities (unlike SVM). C=1.0 is a neutral regularisation starting point;
  tune upward if training data grows beyond 1000 rows.

**When to upgrade:**
If accuracy plateaus below 85% after expanding training data, the bottleneck is
TF-IDF's inability to capture semantic meaning. Drop in `sentence-transformers`
(`all-MiniLM-L6-v2`) as the vectoriser. Same LogReg on top. No other changes.

### `gensim` (Word2Vec) — semantic similarity
**Why:** needed for ontology graph edge weights. Word2Vec gives a cosine
similarity score between any two keywords in the vocabulary, which determines
whether an edge exists between them in the graph.

**What it is NOT doing:**
Word2Vec is not classifying intent. It is measuring semantic proximity between
keyword tokens so the graph has meaningful edge weights rather than binary
co-occurrence counts.

**word2vec vs node2vec — critical distinction:**

| Library      | Input              | Learns                          | Used for                         |
|--------------|--------------------|---------------------------------|----------------------------------|
| Word2Vec     | raw text corpus    | word meaning from context       | keyword similarity → graph edges |
| node2vec     | graph structure    | node position in graph topology | domain/URL clustering by behavior|

word2vec runs on text → produces graph.
node2vec runs on the graph word2vec produced → produces domain embeddings.
They are sequential, not alternatives.

**Configuration:**
- `sg=1` (skip-gram): better than CBOW for rare words/brand names
- `vector_size=50`: sufficient for a small domain-specific corpus; increase to
  100-200 when corpus grows beyond 10k documents
- `min_count=1`: keep all tokens including brand names and rare terms

### `networkx` — graph construction and analysis
**Why:** pure Python, no installation complexity, covers all algorithms needed
(PageRank, betweenness centrality, community detection, shortest paths).

**Graph type used:** `DiGraph` (directed) — direction encodes the intent journey
(informational → commercial → transactional). Undirected version is used for
centrality calculations that don't respect direction.

**Algorithms used and why each was chosen:**

| Algorithm                    | Why this one                                                  |
|------------------------------|---------------------------------------------------------------|
| PageRank                     | Identifies influential entry-point keywords — where users begin their journey |
| Betweenness centrality       | Finds bridge keywords that span intent clusters — highest advertising value |
| Greedy modularity communities| Unsupervised cluster detection without needing to define k upfront |
| Shortest path (Dijkstra)     | Models the minimum-hop user journey from info to transactional intent |

**Scalability note:**
NetworkX is single-threaded and holds the full graph in memory. For a graph with
>100k keyword nodes, switch to `igraph` (C backend, 10-50× faster) or `graph-tool`.
For graphs that don't fit in RAM, use `Neo4j` with the GDS (Graph Data Science)
plugin which has native implementations of all four algorithms above.

### What `node2vec` would add (not yet implemented)

node2vec learns vector representations of nodes based on their structural role
in the graph, using random walks. The business use case here:

```
Current: classify keywords by text content
node2vec: classify domains by their graph neighbourhood

Result: "12xtravel.com and wowcher.co.uk are structurally equivalent
         in the keyword co-citation graph" → assign same Pubmatic segment
```

Install: `pip install node2vec`

```python
from node2vec import Node2Vec

node2vec_model = Node2Vec(
    G,
    dimensions=64,
    walk_length=30,
    num_walks=200,
    workers=4
)
model = node2vec_model.fit(window=10, min_count=1)

# Get embedding for a domain/keyword node
vector = model.wv["12xtravel.com"]

# Find structurally similar domains
similar_domains = model.wv.most_similar("12xtravel.com", topn=5)
```

---

## Data flow — detailed

```
CSV row
  {url, domain, query, ai_response, brand_mentions, category}
        │
        ├─── query text ──────────────────────────────────────────────┐
        │                                                             │
        │    LEXICON CLASSIFIER                                       │
        │    regex scan on query (weight 0.70)                        │
        │    regex scan on ai_response (weight 0.30)                  │
        │    brand count boost (+0.08 per brand → commercial)         │
        │    CTA detection boost (+0.15 → transactional)              │
        │    → raw_lexicon_scores {info, nav, comm, trans}            │
        │                                                             │
        │    ML CLASSIFIER                                            │
        │    TF-IDF(query) → LogReg → probabilities                   │
        │    → raw_ml_scores {info, nav, comm, trans}                 │
        │                                                             │
        │    COMPOSITE MERGE                                          │
        │    merged = lexicon×0.4 + ml×0.4   (re-normalised)         │
        │    dominant = argmax(merged)                                │
        │    → {composite_intent, intent_scores, confidence}          │
        │                                                             │
        └─── keyword tokens ──────────────────────────────────────────┘
                                         │
                              WORD2VEC model
                              cosine_sim(kw1, kw2) ≥ threshold
                                         │
                              NETWORKX DiGraph
                              nodes = keywords + intent label
                              edges = similarity score, direction
                                         │
                              NETWORK ANALYSIS
                              pagerank, betweenness, communities,
                              shortest paths
                                         │
                    ┌────────────────────┼──────────────────────┐
                    ▼                    ▼                       ▼
             Pubmatic segments    Bridge keywords        Drift paths
             per domain           (high-value bids)     (user journeys)
```

---

## Extending to new verticals

The pipeline is category-aware through `PUBMATIC_SEGMENT_MAP`. To add Finance:

**Step 1 — add lexicon patterns**
```python
INTENT_LEXICON["transactional"]["prefixes"] += [
    r"\bopen\s+account\b", r"\bapply\s+now\b", r"\bget\s+quote\b"
]
```

**Step 2 — add segment map entries**
```python
PUBMATIC_SEGMENT_MAP.update({
    ("Finance", "informational"):   ["finance-education", "money-tips"],
    ("Finance", "commercial"):      ["finance-comparison", "rate-researcher"],
    ("Finance", "transactional"):   ["finance-purchase-ready", "high-intent-finance"],
})
```

**Step 3 — add training examples**
Add 50-100 finance-domain queries to `TRAINING_DATA` with correct labels.
The TF-IDF model is domain-agnostic so it generalises, but finance-specific
modifier phrases ("APR", "fixed rate", "ISA allowance") need to appear in
training data to be learned.

---

## Production deployment checklist

- [ ] Expand training data to 300+ rows (use LLM batch labeler once)
- [ ] Swap TfidfVectorizer → sentence-transformers for +8% accuracy
- [ ] Replace regex keyword extraction → spacy noun chunks
- [ ] Add confidence threshold: if confidence < 0.55 → flag for review
- [ ] Persist word2vec model to disk (avoid retraining on each run)
- [ ] Persist NetworkX graph to disk (accumulate across runs)
- [ ] Add node2vec for domain-level clustering
- [ ] Parameterise `similarity_threshold` (currently hardcoded 0.2)
- [ ] Add logging (Python `logging` module, not print statements)
- [ ] Write unit tests for `LexiconIntentClassifier` edge cases
