# AEO Content Briefs — Technical Implementation

> **For:** Data Scientist / AI Engineer
> **Goal:** Build a pipeline that takes a target topic as input and produces a structured AEO Brief: headings, entities, questions, format guidance, and draft gap analysis — all derived from reverse-engineering what LLMs actually cite.

---

## System Overview

```
INPUT: topic string + optional draft URL/text
              │
              ▼
┌─────────────────────────────────────────────────────────────────┐
│  STEP 1: QUERY EXPANSION                                        │
│  Topic → 15–25 related queries using:                           │
│    a) Citation graph (existing queries for this topic cluster)  │
│    b) Google Trends related queries                             │
│    c) Google People Also Ask (PAA)                              │
│    d) Ontology graph (semantic neighbours)                      │
└──────────────────────┬──────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│  STEP 2: CITATION RETRIEVAL                                     │
│  For each query → fetch top 10 cited URLs from citation graph   │
│  De-duplicate → union of top ~50 unique cited URLs              │
└──────────────────────┬──────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│  STEP 3: CITED PAGE ANALYSIS                                    │
│  Scrape + analyse top 20 cited pages:                           │
│    - Heading structure (H1, H2, H3)                             │
│    - Word count, reading level                                  │
│    - Named entity extraction (brands, products, prices, orgs)   │
│    - FAQ/Q&A pattern detection                                  │
│    - Data density (prices, dates, statistics)                   │
│    - Freshness signals                                          │
└──────────────────────┬──────────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│  STEP 4: BRIEF SYNTHESIS                                        │
│  Aggregate patterns → structured brief:                         │
│    - Recommended H2 headings (frequency-weighted)               │
│    - Must-mention entities (>60% co-occurrence)                 │
│    - Questions to answer (PAA + query pool)                     │
│    - Format & length guidance                                   │
│    - Intent alignment recommendation                            │
└──────────────────────┬──────────────────────────────────────────┘
                       │
              (if draft provided)
                       ▼
┌─────────────────────────────────────────────────────────────────┐
│  STEP 5: DRAFT GAP ANALYSIS (optional)                          │
│  Compare draft text against brief requirements                  │
│  Output: coverage %, missing entities, missing questions        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Step 1: Query Expansion

```python
# brief/query_expansion.py

import spacy
from gensim.models import Word2Vec  # reuse from intent_pipeline.py

nlp = spacy.load("en_core_web_sm")

def expand_topic_to_queries(topic: str, geo: str = "GB") -> list[str]:
    """
    Given a topic string, generate a diverse set of related queries
    that represent how users would ask an AI about this topic.
    """
    queries = set()
    
    # Source 1: Existing citation graph queries for this topic cluster
    graph_queries = fetch_existing_queries_for_topic(topic, limit=10)
    queries.update(graph_queries)
    
    # Source 2: Google Trends related queries
    trends_queries = fetch_google_trends_related(topic, geo=geo, limit=10)
    queries.update(trends_queries)
    
    # Source 3: Google People Also Ask (via SerpAPI or similar)
    paa_questions = fetch_people_also_ask(topic, limit=8)
    queries.update(paa_questions)
    
    # Source 4: Intent-layer expansion
    # Generate one formulation per intent tier
    intent_expansions = generate_intent_variations(topic)
    queries.update(intent_expansions)
    
    return list(queries)[:25]  # Cap at 25 to control cost


def generate_intent_variations(topic: str) -> list[str]:
    """
    Programmatically create one query per intent tier for the topic.
    No LLM call — rule-based templates.
    """
    return [
        f"what is {topic}",                        # informational
        f"best {topic} UK 2026",                   # commercial
        f"best {topic} to buy",                    # commercial
        f"{topic} review and comparison",          # commercial
        f"{topic} deals and prices",               # transactional
        f"buy {topic} uk",                         # transactional
        f"{topic} pros and cons",                  # commercial
        f"how to choose {topic}",                  # informational/commercial
    ]


def fetch_existing_queries_for_topic(topic: str, limit: int = 10) -> list[str]:
    """
    Find existing queries in our citation database that match this topic
    using TF-IDF similarity (reuse CompositeIntentScorer).
    """
    topic_tokens = set(topic.lower().split())
    
    all_queries = db.query(
        "SELECT DISTINCT query_text FROM citation_events "
        "WHERE created_at > NOW() - INTERVAL '90 days'"
    ).scalars()
    
    # Simple token overlap scoring (upgrade to sentence-transformers for production)
    scored = []
    for q in all_queries:
        q_tokens = set(q.lower().split())
        overlap = len(topic_tokens & q_tokens) / max(len(topic_tokens), 1)
        if overlap > 0.3:
            scored.append((overlap, q))
    
    scored.sort(reverse=True)
    return [q for _, q in scored[:limit]]
```

---

## Step 2: Citation Retrieval

```python
# brief/citation_retrieval.py

def get_top_cited_urls_for_queries(queries: list[str], limit_per_query: int = 10) -> list[str]:
    """
    For a list of queries, fetch the top cited URLs from our citation graph.
    Returns deduplicated list sorted by citation frequency.
    """
    url_citation_counts = {}
    
    for query in queries:
        # Semantic search over our query corpus using sentence-transformers
        matching_queries = find_similar_queries_in_db(query, top_k=3)
        
        for matched_query_id in matching_queries:
            cited_urls = db.query(
                "SELECT url, position FROM citation_events "
                "WHERE query_id = %s ORDER BY position ASC LIMIT %s",
                matched_query_id, limit_per_query
            ).all()
            
            for row in cited_urls:
                # Weight by position (1st citation = 1.0, 5th = 0.2)
                weight = 1.0 / row.position
                url_citation_counts[row.url] = url_citation_counts.get(row.url, 0) + weight
    
    # Sort by weighted citation count, return top 30
    sorted_urls = sorted(url_citation_counts.items(), key=lambda x: x[1], reverse=True)
    return [url for url, _ in sorted_urls[:30]]


def find_similar_queries_in_db(query: str, top_k: int = 3) -> list[str]:
    """
    Find the k most semantically similar queries in our citation database.
    Uses precomputed sentence-transformer embeddings stored in the DB.
    """
    from sentence_transformers import SentenceTransformer
    import numpy as np
    
    model = SentenceTransformer('all-MiniLM-L6-v2')
    query_embedding = model.encode([query])[0]
    
    # Fetch all query embeddings (in production: use FAISS index for speed)
    all_embeddings = db.query(
        "SELECT query_id, embedding FROM query_embeddings LIMIT 50000"
    ).all()
    
    similarities = []
    for row in all_embeddings:
        emb = np.frombuffer(row.embedding, dtype=np.float32)
        sim = np.dot(query_embedding, emb) / (np.linalg.norm(query_embedding) * np.linalg.norm(emb))
        similarities.append((sim, row.query_id))
    
    similarities.sort(reverse=True)
    return [qid for _, qid in similarities[:top_k]]
```

---

## Step 3: Cited Page Analysis

```python
# brief/page_analyzer.py

import requests
import spacy
from bs4 import BeautifulSoup
import re

nlp = spacy.load("en_core_web_lg")  # use lg for better NER

def analyze_cited_pages(urls: list[str]) -> list[dict]:
    """
    Scrape and analyse the top cited pages to extract structural patterns.
    Returns list of page analysis dicts.
    """
    analyses = []
    
    for url in urls[:20]:  # Analyse top 20 (cost + speed constraint)
        try:
            analysis = analyze_single_page(url)
            if analysis:
                analyses.append(analysis)
        except Exception as e:
            continue  # Skip failed scrapes silently
    
    return analyses


def analyze_single_page(url: str) -> dict:
    """
    Extract structural and content signals from a single page.
    """
    headers = {'User-Agent': 'Adgent-AEO-Analyzer/1.0 (research@adgent.ai)'}
    response = requests.get(url, headers=headers, timeout=10)
    
    if response.status_code != 200:
        return None
    
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Extract main content (skip nav, footer, ads)
    # Common content containers
    content = (
        soup.find('article') or 
        soup.find('main') or 
        soup.find(class_=re.compile(r'content|article|post|body', re.I)) or
        soup.body
    )
    
    if not content:
        return None
    
    text = content.get_text(separator=' ', strip=True)
    
    # Heading structure
    headings = {
        'h1': [h.get_text(strip=True) for h in content.find_all('h1')],
        'h2': [h.get_text(strip=True) for h in content.find_all('h2')],
        'h3': [h.get_text(strip=True) for h in content.find_all('h3')],
    }
    
    # Word count
    word_count = len(text.split())
    
    # FAQ detection: look for <dt>/<dd>, Q: A: patterns, or FAQ schema
    has_faq = bool(
        content.find('dt') or 
        content.find(class_=re.compile(r'faq|question|accordion', re.I)) or
        re.search(r'\bQ[:\.]', text) or
        soup.find('script', type='application/ld+json', string=re.compile(r'FAQPage'))
    )
    
    # Named entity extraction
    doc = nlp(text[:5000])  # Process first 5000 chars for speed
    entities = {
        'brands': [ent.text for ent in doc.ents if ent.label_ == 'ORG'],
        'products': [ent.text for ent in doc.ents if ent.label_ == 'PRODUCT'],
        'money': [ent.text for ent in doc.ents if ent.label_ == 'MONEY'],
        'dates': [ent.text for ent in doc.ents if ent.label_ == 'DATE'],
    }
    
    # Number of comparison indicators
    comparison_signals = len(re.findall(
        r'\bvs\.?\b|\bversus\b|\bcompared? to\b|\bbetter than\b|\bworse than\b',
        text, re.I
    ))
    
    # Price mentions (specific signals of commercial intent)
    price_mentions = len(re.findall(r'[£$€]\s*[\d,]+', text))
    
    # Freshness signals
    freshness_year = re.search(r'\b(2025|2026)\b', text)
    has_updated_marker = bool(re.search(r'updated|last updated|reviewed', text, re.I))
    
    return {
        'url': url,
        'word_count': word_count,
        'headings': headings,
        'h2_count': len(headings['h2']),
        'h3_count': len(headings['h3']),
        'has_faq': has_faq,
        'entities': entities,
        'brand_count': len(set(entities['brands'])),
        'comparison_signals': comparison_signals,
        'price_mentions': price_mentions,
        'has_recent_year': bool(freshness_year),
        'has_updated_marker': has_updated_marker,
        'reading_level': compute_flesch_kincaid(text),
    }


def compute_flesch_kincaid(text: str) -> float:
    """Simple Flesch-Kincaid reading ease score."""
    sentences = re.split(r'[.!?]+', text)
    words = text.split()
    syllables = sum(count_syllables(w) for w in words)
    
    if len(sentences) == 0 or len(words) == 0:
        return 0
    
    avg_sentence_length = len(words) / len(sentences)
    avg_syllables_per_word = syllables / len(words)
    
    return 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_syllables_per_word)
```

---

## Step 4: Brief Synthesis

```python
# brief/synthesizer.py

from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from collections import Counter
import numpy as np

def synthesize_brief(
    topic: str,
    page_analyses: list[dict],
    queries: list[str],
    paa_questions: list[str],
    intent_distribution: dict
) -> dict:
    """
    Aggregate page analysis patterns into a structured AEO Brief.
    """
    
    # 1. Recommended H2 headings (cluster similar headings, pick representatives)
    all_h2s = [h for page in page_analyses for h in page['headings']['h2']]
    recommended_headings = cluster_headings(all_h2s, n_clusters=8)
    
    # 2. Must-mention entities (appear in >60% of top cited pages)
    all_brands = Counter(
        brand 
        for page in page_analyses 
        for brand in page['entities']['brands']
    )
    total_pages = len(page_analyses)
    must_mention_entities = [
        brand for brand, count in all_brands.most_common(20)
        if count / total_pages >= 0.4  # lower threshold since scraping is imperfect
    ]
    
    # 3. Questions to answer (PAA + query pool, semantically deduplicated)
    questions_to_answer = deduplicate_questions(
        paa_questions + [q for q in queries if q.strip().endswith('?')]
    )[:12]
    
    # 4. Format guidance (aggregate stats from page analyses)
    word_counts = [p['word_count'] for p in page_analyses if p['word_count'] > 100]
    faq_prevalence = sum(1 for p in page_analyses if p['has_faq']) / len(page_analyses)
    brand_counts = [p['brand_count'] for p in page_analyses]
    
    format_guidance = {
        'word_count_min': int(np.percentile(word_counts, 25)),
        'word_count_max': int(np.percentile(word_counts, 75)),
        'word_count_median': int(np.median(word_counts)),
        'include_faq': faq_prevalence > 0.5,
        'faq_prevalence_pct': round(faq_prevalence * 100),
        'min_brands_to_compare': int(np.percentile(brand_counts, 25)),
        'avg_comparison_signals': round(
            np.mean([p['comparison_signals'] for p in page_analyses]), 1
        ),
    }
    
    # 5. Freshness requirements
    recent_year_pct = sum(1 for p in page_analyses if p['has_recent_year']) / len(page_analyses)
    freshness = {
        'requires_recent_data': recent_year_pct > 0.6,
        'recent_year_in_pct_of_cited_pages': round(recent_year_pct * 100),
        'recommendation': '2025 or 2026 data required' if recent_year_pct > 0.6 else 'freshness less critical for this topic',
    }
    
    # 6. Intent alignment
    dominant_intent = max(intent_distribution, key=intent_distribution.get)
    intent_advice = {
        'transactional': 'Lead with CTAs, pricing info, and direct purchase links. Include "book now" or "get started" language.',
        'commercial': 'Structure as a comparison guide. Include a comparison table. Cover at least 5 brands side-by-side.',
        'informational': 'Structure as a comprehensive guide. Use step-by-step format. FAQs are essential.',
        'navigational': 'Focus on a single brand or product. Include official specs, pricing, and direct links.',
    }
    
    return {
        'topic': topic,
        'generated_at': datetime.utcnow().isoformat(),
        'based_on_pages': len(page_analyses),
        'recommended_headings': recommended_headings,
        'must_mention_entities': must_mention_entities[:15],
        'questions_to_answer': questions_to_answer,
        'format_guidance': format_guidance,
        'freshness': freshness,
        'intent_alignment': {
            'dominant_intent': dominant_intent,
            'distribution': intent_distribution,
            'structural_advice': intent_advice.get(dominant_intent, ''),
        },
    }


def cluster_headings(headings: list[str], n_clusters: int = 8) -> list[str]:
    """
    Cluster semantically similar headings and return one representative per cluster.
    Uses TF-IDF + KMeans. For production: upgrade to sentence-transformers.
    """
    if len(headings) < n_clusters:
        return list(set(headings))
    
    vectorizer = TfidfVectorizer(max_features=200, stop_words='english')
    X = vectorizer.fit_transform(headings)
    
    kmeans = KMeans(n_clusters=min(n_clusters, len(headings)), random_state=42, n_init=10)
    labels = kmeans.fit_predict(X)
    
    # For each cluster: pick the heading closest to the centroid
    cluster_representatives = []
    for cluster_id in range(kmeans.n_clusters):
        cluster_indices = [i for i, l in enumerate(labels) if l == cluster_id]
        cluster_vectors = X[cluster_indices]
        centroid = kmeans.cluster_centers_[cluster_id]
        
        # Find heading closest to centroid
        distances = np.array([
            np.linalg.norm(cluster_vectors[i].toarray() - centroid)
            for i in range(len(cluster_indices))
        ])
        best_idx = cluster_indices[distances.argmin()]
        cluster_representatives.append(headings[best_idx])
    
    return cluster_representatives
```

---

## Step 5: Draft Gap Analysis

```python
# brief/gap_analyzer.py

def analyze_draft_against_brief(draft_text: str, brief: dict) -> dict:
    """
    Compare a draft article against the generated brief.
    Returns coverage scores and specific gaps.
    """
    draft_lower = draft_text.lower()
    doc = nlp(draft_text[:8000])
    
    # 1. Entity coverage
    draft_entities = set(ent.text.lower() for ent in doc.ents)
    required_entities = [e.lower() for e in brief['must_mention_entities']]
    
    covered_entities = [e for e in required_entities if e in draft_lower]
    missing_entities = [e for e in required_entities if e not in draft_lower]
    
    # 2. Question coverage
    questions = brief['questions_to_answer']
    question_coverage = []
    for question in questions:
        # Check if draft addresses this question (simple keyword overlap)
        q_keywords = set(question.lower().split()) - STOP_WORDS
        overlap = sum(1 for kw in q_keywords if kw in draft_lower)
        covered = overlap / max(len(q_keywords), 1) > 0.5
        question_coverage.append({'question': question, 'covered': covered})
    
    covered_questions = [q for q in question_coverage if q['covered']]
    missing_questions = [q for q in question_coverage if not q['covered']]
    
    # 3. Format compliance
    draft_word_count = len(draft_text.split())
    min_wc = brief['format_guidance']['word_count_min']
    max_wc = brief['format_guidance']['word_count_max']
    
    has_faq = bool(re.search(r'\bQ[:\.]|\bFAQ\b|\bFrequently Asked\b', draft_text, re.I))
    
    format_gaps = []
    if draft_word_count < min_wc:
        format_gaps.append(f"Draft is {draft_word_count} words; recommended minimum is {min_wc}")
    if brief['format_guidance']['include_faq'] and not has_faq:
        format_gaps.append(f"{brief['format_guidance']['faq_prevalence_pct']}% of top cited pages include an FAQ section")
    
    # 4. Freshness check
    has_recent = bool(re.search(r'\b(2025|2026)\b', draft_text))
    if brief['freshness']['requires_recent_data'] and not has_recent:
        format_gaps.append("Draft doesn't reference 2025/2026 data; top cited pages do")
    
    # 5. Overall coverage score
    entity_score = len(covered_entities) / max(len(required_entities), 1)
    question_score = len(covered_questions) / max(len(questions), 1)
    format_score = 1.0 - (len(format_gaps) / 3)  # penalise per gap
    
    overall_coverage = round((entity_score * 0.4 + question_score * 0.4 + format_score * 0.2) * 100)
    
    return {
        'overall_coverage_pct': overall_coverage,
        'entity_coverage': {
            'covered': covered_entities,
            'missing': missing_entities,
            'score_pct': round(entity_score * 100),
        },
        'question_coverage': {
            'covered': [q['question'] for q in covered_questions],
            'missing': [q['question'] for q in missing_questions],
            'score_pct': round(question_score * 100),
        },
        'format_gaps': format_gaps,
        'word_count': {
            'draft': draft_word_count,
            'recommended_range': f"{min_wc}–{max_wc}",
            'status': 'ok' if min_wc <= draft_word_count <= max_wc else 'needs_adjustment',
        },
    }
```

---

## API

```python
# api/briefs.py (FastAPI)

@app.post("/v1/brief")
async def generate_brief(request: BriefRequest):
    """
    BriefRequest:
    - topic: str (required)
    - draft_url: str (optional)
    - draft_text: str (optional)
    - geo: str (default "GB")
    - intent_target: str (optional — force a specific intent tier)
    """
    
    # Step 1: Expand topic to queries
    queries = expand_topic_to_queries(request.topic, geo=request.geo)
    paa = fetch_people_also_ask(request.topic)
    
    # Step 2: Get cited URLs
    cited_urls = get_top_cited_urls_for_queries(queries)
    
    # Step 3: Analyse pages (async scraping, 10-second timeout per page)
    page_analyses = await analyze_cited_pages_async(cited_urls[:20])
    
    # Step 4: Get intent distribution for this topic
    intent_dist = get_intent_distribution_for_topic(request.topic)
    
    # Step 5: Synthesize brief
    brief = synthesize_brief(request.topic, page_analyses, queries, paa, intent_dist)
    
    # Step 6: Optional gap analysis
    if request.draft_url or request.draft_text:
        draft_text = request.draft_text or await fetch_draft_text(request.draft_url)
        brief['gap_analysis'] = analyze_draft_against_brief(draft_text, brief)
    
    # Persist brief for feedback tracking
    brief_id = save_brief(brief, request.publisher_id)
    brief['brief_id'] = brief_id
    
    return brief
```

---

## Example Brief Output

```json
{
  "topic": "best electric cars UK 2026",
  "brief_id": "brief_abc123",
  "generated_at": "2026-04-16T10:00:00Z",
  "based_on_pages": 18,
  
  "recommended_headings": [
    "Best Electric Cars in the UK 2026: Our Top Picks",
    "Range and Battery Performance Comparison",
    "Running Costs and Charging at Home",
    "Government Grants and Incentives Available",
    "Best EVs by Budget (Under £30k, £30k–£50k, £50k+)",
    "Which Electric Car is Best for Long Motorway Journeys?",
    "Frequently Asked Questions About Buying an EV in 2026"
  ],
  
  "must_mention_entities": [
    "Tesla Model 3", "Volkswagen ID.4", "Nissan Leaf",
    "Hyundai IONIQ 6", "OZEV Grant", "£35,000",
    "Zapmap", "Pod Point", "National Grid ESO"
  ],
  
  "questions_to_answer": [
    "Which electric car has the longest range in 2026?",
    "Is the UK government EV grant still available?",
    "What is the cheapest electric car in the UK right now?",
    "How long does it take to charge an electric car at home?",
    "Are electric cars cheaper to run than petrol cars?",
    "What's the best electric car for motorway driving?",
    "Which EV brand has the best reliability record?"
  ],
  
  "format_guidance": {
    "word_count_min": 1800,
    "word_count_max": 2900,
    "word_count_median": 2350,
    "include_faq": true,
    "faq_prevalence_pct": 72,
    "min_brands_to_compare": 5,
    "avg_comparison_signals": 8.3
  },
  
  "freshness": {
    "requires_recent_data": true,
    "recent_year_in_pct_of_cited_pages": 89,
    "recommendation": "2025 or 2026 pricing data required"
  },
  
  "intent_alignment": {
    "dominant_intent": "commercial",
    "distribution": {"commercial": 0.62, "transactional": 0.24, "informational": 0.14},
    "structural_advice": "Structure as a comparison guide. Include a comparison table. Cover at least 5 brands side-by-side."
  }
}
```

---

## Infrastructure

| Component | Technology | Notes |
|-----------|-----------|-------|
| API server | FastAPI | Async scraping with httpx |
| NLP | spaCy en_core_web_lg | For NER in page analysis |
| Clustering | scikit-learn KMeans | Heading clustering |
| Embeddings | sentence-transformers | Query similarity search |
| Vector index | FAISS | Fast query nearest-neighbour |
| Brief storage | PostgreSQL | Persist briefs + feedback |
| Scraping | httpx + BeautifulSoup4 | Async scraping |

---

## Implementation Phases

### Phase 1 — Page Analyser (Weeks 1–3)
- [ ] Web scraper with content extraction (article tag priority)
- [ ] Heading extractor, word count, FAQ detector
- [ ] spaCy NER pipeline for entity extraction
- [ ] Test on 100 manually-checked pages from automotive citation graph

### Phase 2 — Brief Generator (Weeks 4–5)
- [ ] Heading clustering (TF-IDF + KMeans)
- [ ] Entity frequency aggregation
- [ ] Format guidance computation
- [ ] Intent distribution lookup from citation graph

### Phase 3 — API + UI (Weeks 6–7)
- [ ] FastAPI endpoint `/v1/brief`
- [ ] Simple web UI: topic input → brief display (Markdown export)
- [ ] Brief persistence + brief_id generation

### Phase 4 — Gap Analysis (Weeks 8–9)
- [ ] Draft text input processing
- [ ] Entity + question coverage scoring
- [ ] Gap report output format (JSON + human-readable)

### Phase 5 — Quality & Scale (Weeks 10–12)
- [ ] Upgrade heading clustering to sentence-transformers embeddings
- [ ] Upgrade query similarity to FAISS-indexed embeddings
- [ ] Add brief quality feedback loop (did this page's ACS improve after following brief?)
- [ ] WordPress plugin scaffold (calls `/v1/brief` and displays in sidebar)
