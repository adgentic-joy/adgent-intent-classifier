# Implementation Guide — Keyword Intent Pipeline

## Status Log (handoff for Claude Code)

```
Last working state : intent_pipeline.py runs end-to-end on CSV input
Python version     : 3.11+
Key libraries      : pandas, numpy, scikit-learn, networkx, gensim
LLM dependency     : NONE (intentional — see architecture.md)
Next steps         : listed at bottom of this file
```

---

## What the pipeline does in one sentence

Given a CSV of `(url, domain, query, ai_response, brand_mentions, category)` rows
produced by an AI citation tracker, it classifies each row's **keyword intent**
(informational / commercial / transactional / navigational), builds a **keyword
ontology graph**, runs **network analysis**, and outputs **Pubmatic-ready audience
segments** with bid priority per domain.

---

## File structure

```
intent_pipeline.py       # main pipeline — all logic lives here
load_csv_snippet.py      # drop-in CSV loader (replaces RAW_DATA hardcoding)
```

### CSV input contract

| Column          | Type   | Required | Notes                                      |
|-----------------|--------|----------|--------------------------------------------|
| `url`           | string | yes      | full URL of cited page                     |
| `domain`        | string | yes      | e.g. `12xtravel.com`                       |
| `query`         | string | yes      | the user search query sent to the AI       |
| `ai_response`   | string | yes      | full text of AI response (truncated to 2k) |
| `brand_mentions`| string | no       | comma-separated brand names cited by AI    |
| `category`      | string | no       | IAB-style category e.g. `Travel`           |

---

## Component walkthrough

### Component 1 — `LexiconIntentClassifier` (Tier 1)

**File location:** `intent_pipeline.py`, class `LexiconIntentClassifier`

**What it does:**
Regex-based classifier using `INTENT_LEXICON` — a dictionary of patterns split
into `prefixes`, `suffixes`, and `response_signals` for each of the four intent
classes.

**Scoring logic:**
- Query text is scanned against all prefix/suffix patterns → weight 1.0 per hit
- AI response text is scanned against `response_signals` → weight 0.6 per hit
- Query contributes 70% of combined score, AI response 30%
- Each brand mention adds `+0.08` to commercial score
- Each transactional CTA detected in AI response adds `+0.15` to transactional

**Output:**
```python
{
    "dominant_intent": "commercial",
    "scores": {"informational": 0.11, "commercial": 0.66, ...},
    "confidence": 0.66,
    "method": "lexicon"
}
```

**When it fires first:** Always — handles ~50% of high-confidence cases for free.
The ML classifier result is blended in regardless, but if confidence > 0.85
from lexicon alone, you could short-circuit here in production.

---

### Component 2 — `MLIntentClassifier` (Tier 2)

**File location:** `intent_pipeline.py`, class `MLIntentClassifier`

**What it does:**
TF-IDF vectoriser (unigram + bigram + trigram, max 5000 features, sublinear TF)
feeding a multinomial Logistic Regression classifier.

**Training data:**
Currently 29 hand-written examples in `TRAINING_DATA`. This is intentionally
minimal — enough to prove the pattern. **Production target: 300-500 labeled rows.**
Strategy for getting there: call an LLM once in batch to label 1000 historical
queries, then retrain. After that, no more LLM calls.

**Known issue — current CV accuracy: 0.41**
This is expected at 29 examples with 3-fold CV. The composite scorer compensates
by blending with the lexicon. With 300+ examples CV accuracy should reach 0.85+.

**Upgrade path (drop-in, no other changes needed):**
```python
# Replace TfidfVectorizer with sentence-transformers embeddings
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')
X = model.encode(texts)   # numpy array, plug straight into LogisticRegression
```
This gives +8-10% accuracy. Runs on CPU, still free at inference.

---

### Component 3 — `CompositeIntentScorer`

**File location:** `intent_pipeline.py`, class `CompositeIntentScorer`

**What it does:**
Merges Tier 1 and Tier 2 scores with fixed weights, re-normalises to
probabilities, then applies Pubmatic segment lookup.

**Merge weights:**
```
lexicon score  × 0.40
ml score       × 0.40
(response/brand signals already baked into lexicon score via boosts)
```

**Segment lookup:**
`PUBMATIC_SEGMENT_MAP` is a dict keyed on `(category, dominant_intent)`.
Currently only `Travel` category is populated. Extend like this:
```python
PUBMATIC_SEGMENT_MAP = {
    ("Travel", "commercial"):    ["travel-comparison-commercial", ...],
    ("Finance", "transactional"): ["finance-purchase-ready", ...],
    ("Tech", "commercial"):       ["software-comparison", ...],
    # add more verticals here
}
```

---

### Component 4 — `build_word2vec_model`

**File location:** `intent_pipeline.py`, function `build_word2vec_model`

**What it does:**
Trains a gensim `Word2Vec` model (skip-gram, vector_size=50, window=5) on the
corpus of queries + AI responses. This learns that "luxury" and "premium" are
semantically close, that "tips" and "guide" cluster together, etc.

**Role in the pipeline:**
Word2Vec is **not** the classifier. It is the **edge-weight generator** for the
ontology graph. Two keywords get an edge in the graph if their word2vec cosine
similarity exceeds `similarity_threshold` (currently 0.2).

**Production upgrade:**
Replace with pre-trained FastText (also gensim) for out-of-vocabulary word
handling — critical when brand names appear as keywords.
```python
from gensim.models import FastText
model = FastText(sentences=tokenized, vector_size=100, window=5, min_count=1)
```

---

### Component 5 — `build_ontology_graph`

**File location:** `intent_pipeline.py`, function `build_ontology_graph`

**What it does:**
Builds a `networkx.DiGraph` where:
- **Nodes** = individual keywords extracted from queries, labelled with their
  row's composite intent class and source domain
- **Edges** = drawn between any two keywords whose word2vec similarity ≥ threshold
- **Edge direction** = follows intent order: informational → navigational →
  commercial → transactional (models the user journey)
- **Edge attributes** = `weight` (similarity score), `transition_type`
  (`same_intent` or `cross_intent`)

**Current keyword extraction:**
Simple regex: `re.findall(r'\b[a-z]{4,}\b', query.lower())`
This is deliberately naive. **TODO: replace with spacy NER / noun-chunk
extraction for production quality.**

---

### Component 6 — `analyze_graph`

**File location:** `intent_pipeline.py`, function `analyze_graph`

**What it does:**
Runs four network analysis algorithms on the ontology graph:

| Algorithm                  | Library call                              | Business output                        |
|----------------------------|-------------------------------------------|----------------------------------------|
| PageRank                   | `nx.pagerank(G, alpha=0.85)`              | Most influential keyword entry points  |
| Betweenness centrality     | `nx.betweenness_centrality(undirected)`   | Bridge keywords between intent stages  |
| Greedy modularity communities | `nx.community.greedy_modularity_communities` | Natural topic clusters            |
| Shortest path (directed)   | `nx.shortest_path(G, src, tgt)`           | Intent drift paths (info → transact.)  |

**Key business output — bridge keywords:**
High betweenness = keyword that sits between informational and commercial
clusters. From sample run: "couples", "affordable", "apps" were the top bridges.
These are the highest-value bidding targets — they capture audiences mid-journey.

---

## Current output schema

Each record in the final output:
```python
{
    "domain":            "12xtravel.com",
    "url":               "https://12xtravel.com/...",
    "query":             "affordable luxury travel ideas for couples",
    "composite_intent":  "commercial",
    "intent_scores":     {"informational": 0.11, "navigational": 0.04,
                          "commercial": 0.66, "transactional": 0.19},
    "confidence":        0.66,
    "n_brands_cited":    5,
    "brands_cited":      ["Wowcher", "Globetrotter Hacks", ...],
    "pubmatic_segments": ["travel-comparison-commercial", "deal-researcher",
                          "brand-comparison-high", "high-value-consumer"],
    "bid_priority":      "Medium-High",
    "creative_strategy": "Comparison: features, reviews, brand vs brand",
}
```

---

## Next steps for Claude Code

**Priority 1 — improve keyword extraction (Component 5)**
Replace regex tokenisation with spacy noun-chunk extraction:
```python
import spacy
nlp = spacy.load("en_core_web_sm")
doc = nlp(query)
keywords = [chunk.root.lemma_ for chunk in doc.noun_chunks]
```

**Priority 2 — expand training data (Component 2)**
Add a `generate_training_data(queries, llm_client)` function that calls an LLM
once in batch to label raw queries. Write labeled output to
`training_data_labeled.csv` so it never needs to be called again.

**Priority 3 — add more verticals to segment map (Component 3)**
Finance, Tech, Health verticals each need their own `PUBMATIC_SEGMENT_MAP`
entries and their own lexicon patterns (e.g. "buy now pay later" is transactional
in Finance, "symptoms of" is informational in Health).

**Priority 4 — node2vec integration**
Install `node2vec` library and add a `embed_domains_via_node2vec(G)` function
that learns domain-level embeddings from the co-citation graph. Lets you cluster
domains by behavioral similarity, not just text similarity.
```python
from node2vec import Node2Vec
node2vec = Node2Vec(G, dimensions=64, walk_length=30, num_walks=200)
model = node2vec.fit(window=10, min_count=1)
domain_vector = model.wv["12xtravel.com"]
```

**Priority 5 — confidence thresholding**
Add a `low_confidence_fallback` path: if `composite_intent` confidence < 0.55,
flag the record and optionally route it to an LLM classifier rather than
discarding it or mislabelling it.

**Priority 6 — persist the graph**
Add `nx.write_gpickle(G, "ontology_graph.pkl")` after build so the graph
accumulates across pipeline runs rather than being rebuilt from scratch each time.
