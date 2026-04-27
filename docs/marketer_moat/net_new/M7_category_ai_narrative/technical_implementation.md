# M7 — Category AI Narrative Monitor: Technical Implementation

> **For:** Data Scientist / NLP Engineer / Backend Engineer
> **Goal:** Build the end-to-end pipeline that extracts narrative frames from the AI response corpus, scores frame dominance, detects narrative shifts, maps publisher influence per frame, and synthesises a quarterly strategic report. This is a pure NLP and analytics product — no DSP integration, no segment distribution. The output is structured narrative intelligence.

---

## System Overview

```
┌──────────────────────────────────────────────────────────────────────┐
│  AI RESPONSE CORPUS (ClickHouse: ai_responses)                       │
│                                                                       │
│  Sampled AI engine responses per vertical, per quarter               │
│  Fields: query_id, response_text, engine, vertical, date, intent_tier│
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│  NARRATIVE FRAME EXTRACTION                                           │
│                                                                       │
│  BERTopic clustering on response text → topic clusters               │
│  GPT-4 / claude-3-sonnet frame labelling → human-readable frame names│
│  Output: frame_id → frame_name, per vertical                         │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│  CLAIM EXTRACTION                                                     │
│                                                                       │
│  spaCy dependency parsing → subject + assertion + object triples     │
│  Claim deduplication (cosine similarity threshold)                   │
│  Output: claims table keyed by frame_id                              │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│  FRAME DOMINANCE SCORING                                              │
│                                                                       │
│  score = commercial_pct × 0.6 + total_pct × 0.4                     │
│  Per frame, per vertical, per quarter                                 │
│  Written to: narrative_frames table                                   │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│  NARRATIVE SHIFT DETECTION                                            │
│                                                                       │
│  QoQ dominance score delta comparison                                │
│  Shift threshold: >10% delta, sustained 4+ consecutive weeks         │
│  Semantic drift: sentence-transformer centroid embeddings per quarter │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│  PUBLISHER INFLUENCE MAPPING                                          │
│                                                                       │
│  citation_events JOIN frame-tagged responses                         │
│  Top 5 publisher URLs per narrative frame                            │
│  Written to: publisher_frame_influence table                          │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│  REPORT SYNTHESIS                                                     │
│                                                                       │
│  NarrativeReport class → structured quarterly report                 │
│  LLM-generated executive summary + frame landscape table             │
│  QoQ shift analysis + publisher influence map + strategic brief      │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Data Schema

### Input: `ai_responses` table (ClickHouse)

```sql
CREATE TABLE adgent.ai_responses
(
    query_id        UUID            DEFAULT generateUUIDv4(),
    response_text   String,
    query_text      String,
    engine          LowCardinality(String),   -- chatgpt, gemini, perplexity, copilot
    vertical        LowCardinality(String),   -- automotive, finance, travel, ...
    intent_tier     LowCardinality(String),   -- transactional, commercial, informational
    response_date   Date,
    collected_at    DateTime        DEFAULT now()
)
ENGINE = MergeTree()
PARTITION BY toYYYYMM(response_date)
ORDER BY (vertical, engine, response_date, query_id)
SETTINGS index_granularity = 8192;
```

### Output: `narrative_frames` table (ClickHouse)

```sql
CREATE TABLE adgent.narrative_frames
(
    frame_id        String,                   -- e.g., "ev_tco_advantage_2026q1"
    frame_name      String,                   -- e.g., "Total Cost of Ownership Advantage"
    frame_description String,
    vertical        LowCardinality(String),
    quarter         String,                   -- e.g., "2026Q1"
    dominance_score Float32,
    total_pct       Float32,                  -- % of all responses in vertical containing this frame
    commercial_pct  Float32,                  -- % of commercial-intent responses containing this frame
    trend_direction LowCardinality(String),   -- rising, stable, declining
    centroid_embedding Array(Float32),        -- sentence-transformer embedding of frame centroid
    created_at      DateTime        DEFAULT now()
)
ENGINE = ReplacingMergeTree(created_at)
ORDER BY (vertical, quarter, frame_id)
SETTINGS index_granularity = 8192;
```

### Output: `claims` table (ClickHouse)

```sql
CREATE TABLE adgent.claims
(
    claim_id        UUID            DEFAULT generateUUIDv4(),
    claim_text      String,
    frame_id        String,
    vertical        LowCardinality(String),
    quarter         String,
    citation_count  UInt32,
    response_count  UInt32,                   -- number of AI responses containing this claim
    first_seen      Date,
    last_seen       Date,
    created_at      DateTime        DEFAULT now()
)
ENGINE = ReplacingMergeTree(created_at)
ORDER BY (vertical, quarter, frame_id, claim_id)
SETTINGS index_granularity = 8192;
```

### Output: `publisher_frame_influence` table (ClickHouse)

```sql
CREATE TABLE adgent.publisher_frame_influence
(
    frame_id            String,
    publisher_url       String,
    publisher_domain    LowCardinality(String),
    vertical            LowCardinality(String),
    quarter             String,
    citation_count      UInt32,
    frame_response_count UInt32,
    influence_score     Float32,              -- citation_count / frame_response_count
    rank                UInt8,                -- 1–5 rank within frame
    created_at          DateTime    DEFAULT now()
)
ENGINE = ReplacingMergeTree(created_at)
ORDER BY (vertical, quarter, frame_id, rank)
SETTINGS index_granularity = 8192;
```

---

## Narrative Frame Extraction

BERTopic clusters the AI response corpus into thematic frames. The topic model is fitted per vertical and per quarter so that frames are granular to a single category's narrative landscape rather than cross-contaminated across verticals. GPT-4 or claude-3-sonnet then labels each cluster with a human-readable frame name and a one-sentence description.

```python
# narrative/frame_extractor.py

import logging
from dataclasses import dataclass, field
from typing import Optional
import numpy as np
from bertopic import BERTopic
from sentence_transformers import SentenceTransformer
from anthropic import Anthropic
from clickhouse_driver import Client

logger = logging.getLogger(__name__)

ch = Client(host="localhost", database="adgent")
anthropic_client = Anthropic()

# Sentence transformer used for both BERTopic embeddings and centroid tracking
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
embedding_model = SentenceTransformer(EMBEDDING_MODEL)


@dataclass
class ExtractedFrame:
    topic_id: int
    representative_docs: list[str]
    top_words: list[str]
    doc_count: int
    frame_name: str = ""
    frame_description: str = ""
    centroid_embedding: list[float] = field(default_factory=list)


def load_response_corpus(vertical: str, quarter: str) -> list[str]:
    """
    Load AI response text for a given vertical and quarter from ClickHouse.
    Quarter format: '2026Q1' maps to response_date between 2026-01-01 and 2026-03-31.
    Returns a flat list of response_text strings — one per AI response record.
    """
    year = int(quarter[:4])
    q = int(quarter[5])
    quarter_start_month = (q - 1) * 3 + 1
    quarter_end_month = q * 3

    rows = ch.execute(
        """
        SELECT response_text
        FROM ai_responses
        WHERE vertical = %(vertical)s
          AND toMonth(response_date) BETWEEN %(start_month)s AND %(end_month)s
          AND toYear(response_date) = %(year)s
          AND length(response_text) > 100
        """,
        {
            "vertical": vertical,
            "start_month": quarter_start_month,
            "end_month": quarter_end_month,
            "year": year,
        },
    )

    docs = [row[0] for row in rows]
    logger.info(f"Loaded {len(docs)} responses for {vertical} / {quarter}")
    return docs


def fit_frame_model(docs: list[str], nr_topics: int = 10) -> tuple[BERTopic, list[int]]:
    """
    Fit a BERTopic model on the AI response corpus for a vertical.
    nr_topics controls the number of frames extracted. Set to 'auto' for
    automatic topic count detection (use on large corpora; slower).
    Returns the fitted BERTopic model and the per-document topic assignments.
    """
    topic_model = BERTopic(
        embedding_model=embedding_model,
        nr_topics=nr_topics,
        min_topic_size=15,          # minimum responses per frame — prevents micro-clusters
        calculate_probabilities=False,
        verbose=False,
    )
    topics, _ = topic_model.fit_transform(docs)
    n_frames = len(set(topics)) - (1 if -1 in topics else 0)  # -1 is outlier bucket
    logger.info(f"BERTopic extracted {n_frames} frames from {len(docs)} documents")
    return topic_model, topics


def extract_frames(
    topic_model: BERTopic,
    docs: list[str],
    topics: list[int],
) -> list[ExtractedFrame]:
    """
    Extract structured frame data from a fitted BERTopic model.
    Skips topic_id -1 (outlier bucket — documents that don't fit any frame).
    Computes the centroid embedding for each frame from its member documents.
    """
    topic_info = topic_model.get_topic_info()
    frames = []

    for _, row in topic_info.iterrows():
        topic_id = row["Topic"]
        if topic_id == -1:
            continue  # skip outlier bucket

        # Representative docs: BERTopic's most central documents for the topic
        rep_docs = topic_model.get_representative_docs(topic_id)

        # Top words: the c-TF-IDF terms most distinctive of this topic
        top_words = [word for word, _ in topic_model.get_topic(topic_id)[:8]]

        # Centroid embedding: mean of embeddings of all docs in this topic
        member_docs = [docs[i] for i, t in enumerate(topics) if t == topic_id]
        if member_docs:
            embeddings = embedding_model.encode(member_docs, show_progress_bar=False)
            centroid = embeddings.mean(axis=0).tolist()
        else:
            centroid = []

        frames.append(
            ExtractedFrame(
                topic_id=topic_id,
                representative_docs=rep_docs[:3],
                top_words=top_words,
                doc_count=row["Count"],
                centroid_embedding=centroid,
            )
        )

    return frames


def label_frames_with_llm(
    frames: list[ExtractedFrame],
    vertical: str,
) -> list[ExtractedFrame]:
    """
    Use Claude to label each extracted frame with a human-readable name and
    a one-sentence strategic description. Each frame is labelled independently
    to avoid cross-contamination in the prompt context.
    """
    for frame in frames:
        prompt = f"""You are a brand strategy analyst. You are analysing the narrative frames that AI engines use when answering consumer questions about the {vertical} category.

The following cluster of AI response excerpts represents one recurring narrative frame. Based on the content below, provide:
1. A short, strategic frame name (3–6 words, e.g. "Total Cost of Ownership Advantage")
2. A one-sentence description of what this frame means for buyer psychology in the {vertical} category

Top keywords in this cluster: {', '.join(frame.top_words)}

Representative excerpts:
{chr(10).join(f'- "{doc[:300]}"' for doc in frame.representative_docs)}

Respond in JSON format:
{{"frame_name": "...", "frame_description": "..."}}"""

        message = anthropic_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}],
        )

        import json
        try:
            content = message.content[0].text.strip()
            parsed = json.loads(content)
            frame.frame_name = parsed.get("frame_name", f"Frame {frame.topic_id}")
            frame.frame_description = parsed.get("frame_description", "")
        except (json.JSONDecodeError, KeyError) as e:
            logger.warning(f"LLM labelling failed for topic {frame.topic_id}: {e}")
            frame.frame_name = f"Frame {frame.topic_id}: {', '.join(frame.top_words[:3])}"

    return frames


def run_frame_extraction(vertical: str, quarter: str) -> list[ExtractedFrame]:
    """
    Full frame extraction pipeline for a vertical and quarter:
    load corpus → fit BERTopic → extract frame data → LLM labelling.
    """
    docs = load_response_corpus(vertical, quarter)
    if len(docs) < 50:
        logger.warning(f"Corpus too small for {vertical}/{quarter}: {len(docs)} docs. Minimum 50.")
        return []

    topic_model, topics = fit_frame_model(docs)
    frames = extract_frames(topic_model, docs, topics)
    frames = label_frames_with_llm(frames, vertical)

    logger.info(f"Frame extraction complete: {len(frames)} frames for {vertical}/{quarter}")
    return frames
```

---

## Claim Extraction

Factual claims are extracted from AI responses using spaCy dependency parsing. A claim is defined as a subject–assertion–object triple where the assertion is a verb or verb phrase with a factual, declarative character. The extracted claims are deduplicated using cosine similarity (claims within a 0.92 threshold are merged) and stored in the claims table keyed by frame_id.

```python
# narrative/claim_extractor.py

import logging
import hashlib
from dataclasses import dataclass
from typing import Optional
import spacy
import numpy as np
from sentence_transformers import SentenceTransformer
from clickhouse_driver import Client

logger = logging.getLogger(__name__)

# Load English model with dependency parser and NER
nlp = spacy.load("en_core_web_lg")
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
ch = Client(host="localhost", database="adgent")

# Similarity threshold for claim deduplication
DEDUP_THRESHOLD = 0.92

# Dependency patterns that indicate a factual claim
FACTUAL_DEP_PATTERNS = {
    "nsubj",   # nominal subject
    "nsubjpass",  # passive nominal subject
    "csubj",   # clausal subject
}

# Verbs that signal factual assertion rather than hedging
ASSERTION_VERBS = {
    "is", "are", "was", "were", "has", "have", "show", "shows",
    "indicate", "indicates", "cost", "costs", "save", "saves",
    "reduce", "reduces", "provide", "provides", "offer", "offers",
    "require", "requires", "take", "takes", "last", "lasts",
    "average", "averages", "equal", "equals",
}


@dataclass
class ExtractedClaim:
    claim_text: str
    subject: str
    verb: str
    obj: str
    source_sentence: str
    claim_hash: str


def extract_claims_from_response(response_text: str) -> list[ExtractedClaim]:
    """
    Extract factual claims from a single AI response using spaCy dependency parsing.
    Focuses on subject-verb-object triples where the verb signals factual assertion.
    Returns a list of ExtractedClaim objects.
    """
    doc = nlp(response_text)
    claims = []

    for sent in doc.sents:
        # Find the root verb of each sentence
        root = None
        for token in sent:
            if token.dep_ == "ROOT" and token.pos_ in {"VERB", "AUX"}:
                root = token
                break

        if root is None:
            continue

        # Check if the root verb signals factual assertion
        if root.lemma_.lower() not in ASSERTION_VERBS:
            continue

        # Find subject
        subject_tokens = [
            t for t in root.children
            if t.dep_ in FACTUAL_DEP_PATTERNS
        ]
        if not subject_tokens:
            continue

        subject = " ".join(t.text for t in subject_tokens[0].subtree
                           if not t.is_punct).strip()

        # Find object (direct object, attribute, or prepositional complement)
        obj_tokens = [
            t for t in root.children
            if t.dep_ in {"dobj", "attr", "pobj", "acomp", "xcomp"}
        ]

        if not obj_tokens:
            continue

        obj = " ".join(t.text for t in obj_tokens[0].subtree
                       if not t.is_punct).strip()

        # Build claim text — the full sentence is cleaner than reconstructing from tokens
        claim_text = sent.text.strip()

        # Skip very short or very long claims
        if len(claim_text) < 20 or len(claim_text) > 300:
            continue

        # Hash for deduplication
        claim_hash = hashlib.sha256(claim_text.lower().encode()).hexdigest()[:16]

        claims.append(
            ExtractedClaim(
                claim_text=claim_text,
                subject=subject,
                verb=root.lemma_,
                obj=obj,
                source_sentence=sent.text.strip(),
                claim_hash=claim_hash,
            )
        )

    return claims


def deduplicate_claims(claims: list[ExtractedClaim]) -> list[ExtractedClaim]:
    """
    Remove near-duplicate claims using sentence embedding cosine similarity.
    Claims with similarity > DEDUP_THRESHOLD are merged, keeping the most common
    surface form. This handles cases where the same factual claim is stated in
    slightly different words across multiple AI responses.
    """
    if not claims:
        return []

    claim_texts = [c.claim_text for c in claims]
    embeddings = embedding_model.encode(claim_texts, show_progress_bar=False)

    # Greedy deduplication: mark as duplicate if cosine similarity > threshold
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    normalised = embeddings / np.maximum(norms, 1e-10)
    similarity_matrix = normalised @ normalised.T

    kept = []
    merged = set()

    for i, claim in enumerate(claims):
        if i in merged:
            continue
        kept.append(claim)
        for j in range(i + 1, len(claims)):
            if similarity_matrix[i, j] > DEDUP_THRESHOLD:
                merged.add(j)

    logger.debug(f"Deduplication: {len(claims)} claims → {len(kept)} unique claims")
    return kept


def extract_claims_for_vertical(
    vertical: str,
    quarter: str,
    frame_assignments: dict[str, str],  # query_id → frame_id
) -> list[dict]:
    """
    Run claim extraction across all AI responses for a vertical and quarter.
    Assigns each claim to a frame_id using the frame_assignments dict.
    Returns a list of claim dicts ready for ClickHouse insertion.
    Returns up to 200 deduplicated claims, ranked by response_count.
    """
    rows = ch.execute(
        """
        SELECT query_id, response_text
        FROM ai_responses
        WHERE vertical = %(vertical)s
          AND toQuarter(response_date) = %(q)s
          AND toYear(response_date) = %(year)s
          AND length(response_text) > 100
        """,
        {
            "vertical": vertical,
            "q": int(quarter[5]),
            "year": int(quarter[:4]),
        },
    )

    all_claims: list[ExtractedClaim] = []
    claim_to_frame: dict[str, str] = {}
    claim_counts: dict[str, int] = {}

    for query_id, response_text in rows:
        frame_id = frame_assignments.get(str(query_id), "unknown")
        response_claims = extract_claims_from_response(response_text)

        for claim in response_claims:
            claim_to_frame[claim.claim_hash] = frame_id
            claim_counts[claim.claim_hash] = claim_counts.get(claim.claim_hash, 0) + 1
            all_claims.append(claim)

    # Deduplicate across all claims
    unique_claims = deduplicate_claims(all_claims)

    # Build output records
    output = []
    for claim in unique_claims:
        output.append({
            "claim_text": claim.claim_text,
            "frame_id": claim_to_frame.get(claim.claim_hash, "unknown"),
            "vertical": vertical,
            "quarter": quarter,
            "citation_count": 0,      # populated later by publisher influence mapping
            "response_count": claim_counts.get(claim.claim_hash, 1),
        })

    # Sort by response_count descending; return top 200
    output.sort(key=lambda x: x["response_count"], reverse=True)
    logger.info(f"Claim extraction: {len(output)} unique claims for {vertical}/{quarter}")
    return output[:200]
```

---

## Frame Dominance Scoring

For each extracted frame, dominance is scored on two dimensions: the share of all AI responses in the vertical that contain the frame (total prevalence), and the share of specifically commercial-intent responses that contain it (commercial prevalence). The commercial dimension is weighted higher because frames that dominate commercial-intent conversations are the ones that matter most to brand strategy — these are the frames buyers encounter when they are actively considering a purchase.

**Scoring formula:**

```
dominance_score = commercial_pct × 0.6 + total_pct × 0.4
```

```python
# narrative/frame_scorer.py

import logging
from dataclasses import dataclass
from clickhouse_driver import Client

logger = logging.getLogger(__name__)
ch = Client(host="localhost", database="adgent")


@dataclass
class FrameDominanceScore:
    frame_id: str
    frame_name: str
    vertical: str
    quarter: str
    total_responses: int
    frame_responses: int
    commercial_responses: int
    frame_commercial_responses: int
    total_pct: float
    commercial_pct: float
    dominance_score: float
    trend_direction: str        # rising | stable | declining


def compute_frame_dominance(
    vertical: str,
    quarter: str,
    frame_assignments: dict[str, str],  # query_id → frame_id
    frame_names: dict[str, str],        # frame_id → frame_name
) -> list[FrameDominanceScore]:
    """
    Compute dominance scores for all frames in a vertical/quarter.
    frame_assignments maps each AI response's query_id to its assigned frame_id
    (derived from the BERTopic topic assignments from frame extraction).
    """
    year = int(quarter[:4])
    q_num = int(quarter[5])

    # Total responses for the vertical/quarter
    total_result = ch.execute(
        """
        SELECT count() as total, countIf(intent_tier = 'commercial') as commercial_total
        FROM ai_responses
        WHERE vertical = %(vertical)s
          AND toQuarter(response_date) = %(q)s
          AND toYear(response_date) = %(year)s
        """,
        {"vertical": vertical, "q": q_num, "year": year},
    )
    total_responses, commercial_total = total_result[0]

    if total_responses == 0:
        logger.warning(f"No responses found for {vertical}/{quarter}")
        return []

    # Count per frame using frame_assignments
    frame_counts: dict[str, int] = {}
    frame_commercial_counts: dict[str, int] = {}

    rows = ch.execute(
        """
        SELECT query_id, intent_tier
        FROM ai_responses
        WHERE vertical = %(vertical)s
          AND toQuarter(response_date) = %(q)s
          AND toYear(response_date) = %(year)s
        """,
        {"vertical": vertical, "q": q_num, "year": year},
    )

    for query_id, intent_tier in rows:
        frame_id = frame_assignments.get(str(query_id))
        if frame_id is None:
            continue
        frame_counts[frame_id] = frame_counts.get(frame_id, 0) + 1
        if intent_tier == "commercial":
            frame_commercial_counts[frame_id] = frame_commercial_counts.get(frame_id, 0) + 1

    scores = []
    for frame_id, frame_response_count in frame_counts.items():
        frame_commercial = frame_commercial_counts.get(frame_id, 0)

        total_pct = frame_response_count / total_responses if total_responses > 0 else 0.0
        commercial_pct = (
            frame_commercial / commercial_total
            if commercial_total > 0
            else 0.0
        )
        dominance_score = commercial_pct * 0.6 + total_pct * 0.4

        # Trend direction: compare to previous quarter (if available)
        trend = _get_trend_direction(frame_id, vertical, quarter, dominance_score)

        scores.append(
            FrameDominanceScore(
                frame_id=frame_id,
                frame_name=frame_names.get(frame_id, frame_id),
                vertical=vertical,
                quarter=quarter,
                total_responses=total_responses,
                frame_responses=frame_response_count,
                commercial_responses=commercial_total,
                frame_commercial_responses=frame_commercial,
                total_pct=round(total_pct, 4),
                commercial_pct=round(commercial_pct, 4),
                dominance_score=round(dominance_score, 4),
                trend_direction=trend,
            )
        )

    scores.sort(key=lambda s: s.dominance_score, reverse=True)
    return scores


def _get_trend_direction(
    frame_id: str,
    vertical: str,
    current_quarter: str,
    current_score: float,
    threshold: float = 0.03,
) -> str:
    """
    Compare current dominance score to the previous quarter's score.
    Returns 'rising', 'declining', or 'stable' based on a ±3% threshold.
    Returns 'stable' if no prior quarter data is available.
    """
    result = ch.execute(
        """
        SELECT dominance_score
        FROM narrative_frames
        WHERE frame_id = %(frame_id)s
          AND vertical = %(vertical)s
          AND quarter != %(current_quarter)s
        ORDER BY quarter DESC
        LIMIT 1
        """,
        {
            "frame_id": frame_id,
            "vertical": vertical,
            "current_quarter": current_quarter,
        },
    )

    if not result:
        return "stable"

    prior_score = result[0][0]
    delta = current_score - prior_score

    if delta > threshold:
        return "rising"
    elif delta < -threshold:
        return "declining"
    return "stable"
```

---

## Narrative Shift Detection

A Narrative Shift Event is declared when a frame's dominance score changes by more than 10 percentage points between quarters, and the shift is sustained across 4 or more consecutive weekly measurements. Single-week spikes (from a news event, for example) are not classified as shifts — only sustained directional changes in the category narrative qualify.

```python
# narrative/shift_detector.py

import logging
from dataclasses import dataclass
from typing import Optional
from clickhouse_driver import Client

logger = logging.getLogger(__name__)
ch = Client(host="localhost", database="adgent")

# Shift threshold: >10% dominance score change
SHIFT_THRESHOLD = 0.10

# Minimum consecutive weeks the shift must be sustained
SUSTAIN_WEEKS = 4


@dataclass
class NarrativeShiftEvent:
    frame_id: str
    frame_name: str
    vertical: str
    from_quarter: str
    to_quarter: str
    prior_dominance: float
    current_dominance: float
    delta: float
    direction: str              # rising | declining
    sustained_weeks: int
    is_confirmed_shift: bool    # True only if sustained_weeks >= SUSTAIN_WEEKS


def detect_narrative_shifts(
    vertical: str,
    current_quarter: str,
) -> list[NarrativeShiftEvent]:
    """
    Compare all frame dominance scores for current_quarter against the
    previous quarter for the same vertical. Flag frames where the delta
    exceeds SHIFT_THRESHOLD. Then check weekly sustain using weekly
    frame dominance data (if available).
    Returns a list of NarrativeShiftEvent objects sorted by |delta| descending.
    """
    # Determine previous quarter
    year = int(current_quarter[:4])
    q = int(current_quarter[5])
    if q == 1:
        prev_quarter = f"{year - 1}Q4"
    else:
        prev_quarter = f"{year}Q{q - 1}"

    # Get current and previous quarter frame scores
    current_scores = _get_quarter_scores(vertical, current_quarter)
    prior_scores = _get_quarter_scores(vertical, prev_quarter)

    if not prior_scores:
        logger.info(f"No prior quarter data for {vertical}/{prev_quarter} — skipping shift detection")
        return []

    shifts = []

    for frame_id, current_score in current_scores.items():
        prior_score = prior_scores.get(frame_id)
        if prior_score is None:
            continue  # new frame this quarter — not a shift, it's emergence

        delta = current_score["dominance_score"] - prior_score["dominance_score"]

        if abs(delta) < SHIFT_THRESHOLD:
            continue  # below threshold — not a shift

        # Check weekly sustain
        sustained_weeks = _check_weekly_sustain(
            frame_id=frame_id,
            vertical=vertical,
            quarter=current_quarter,
            expected_direction="rising" if delta > 0 else "declining",
        )

        shifts.append(
            NarrativeShiftEvent(
                frame_id=frame_id,
                frame_name=current_score["frame_name"],
                vertical=vertical,
                from_quarter=prev_quarter,
                to_quarter=current_quarter,
                prior_dominance=round(prior_score["dominance_score"], 4),
                current_dominance=round(current_score["dominance_score"], 4),
                delta=round(delta, 4),
                direction="rising" if delta > 0 else "declining",
                sustained_weeks=sustained_weeks,
                is_confirmed_shift=sustained_weeks >= SUSTAIN_WEEKS,
            )
        )

    shifts.sort(key=lambda s: abs(s.delta), reverse=True)

    confirmed = sum(1 for s in shifts if s.is_confirmed_shift)
    logger.info(
        f"Shift detection for {vertical}/{current_quarter}: "
        f"{len(shifts)} candidate shifts, {confirmed} confirmed"
    )
    return shifts


def _get_quarter_scores(vertical: str, quarter: str) -> dict[str, dict]:
    """Fetch all frame dominance scores for a vertical/quarter from ClickHouse."""
    rows = ch.execute(
        """
        SELECT frame_id, frame_name, dominance_score
        FROM narrative_frames
        WHERE vertical = %(vertical)s AND quarter = %(quarter)s
        """,
        {"vertical": vertical, "quarter": quarter},
    )
    return {
        row[0]: {"frame_name": row[1], "dominance_score": row[2]}
        for row in rows
    }


def _check_weekly_sustain(
    frame_id: str,
    vertical: str,
    quarter: str,
    expected_direction: str,
    min_weeks: int = SUSTAIN_WEEKS,
) -> int:
    """
    Check how many consecutive weeks within the quarter the frame moved
    in the expected direction. Uses weekly dominance snapshots if available.
    Falls back to returning 0 if weekly data is not present.
    """
    rows = ch.execute(
        """
        SELECT
            toISOWeek(response_date) AS iso_week,
            toYear(response_date) AS yr,
            countIf(frame_tag = %(frame_id)s) AS frame_count,
            count() AS total_count
        FROM ai_responses
        WHERE vertical = %(vertical)s
          AND quarter_label = %(quarter)s
        GROUP BY iso_week, yr
        ORDER BY yr ASC, iso_week ASC
        """,
        {"frame_id": frame_id, "vertical": vertical, "quarter": quarter},
    )

    if not rows:
        return 0

    weekly_scores = []
    for _, _, frame_count, total_count in rows:
        if total_count > 0:
            weekly_scores.append(frame_count / total_count)

    if len(weekly_scores) < 2:
        return 0

    # Count consecutive weeks where the score was above / below the quarter's mean
    mean_score = sum(weekly_scores) / len(weekly_scores)
    consecutive = 0
    max_consecutive = 0

    for score in weekly_scores:
        if expected_direction == "rising" and score >= mean_score:
            consecutive += 1
            max_consecutive = max(max_consecutive, consecutive)
        elif expected_direction == "declining" and score <= mean_score:
            consecutive += 1
            max_consecutive = max(max_consecutive, consecutive)
        else:
            consecutive = 0

    return max_consecutive
```

---

## Publisher Influence Mapping

For each narrative frame, the publisher influence map identifies the top 5 publisher URLs whose content is most frequently cited in AI responses containing that frame. This is derived by joining the `citation_events` table (which records which publisher URLs were cited in which AI responses) to the frame-tagged response set.

```python
# narrative/publisher_influence.py

import logging
from dataclasses import dataclass
from clickhouse_driver import Client

logger = logging.getLogger(__name__)
ch = Client(host="localhost", database="adgent")


@dataclass
class PublisherInfluence:
    frame_id: str
    frame_name: str
    publisher_url: str
    publisher_domain: str
    citation_count: int
    frame_response_count: int
    influence_score: float
    rank: int


def compute_publisher_influence(
    vertical: str,
    quarter: str,
    frame_id: str,
    frame_response_count: int,
    top_n: int = 5,
) -> list[PublisherInfluence]:
    """
    For a single narrative frame, find the top_n publisher URLs most associated
    with AI responses tagged to that frame. Influence score = citations from this
    publisher in frame responses / total frame responses.

    Requires: citation_events table with columns (query_id, publisher_url,
    publisher_domain, cited_at) and a frame_response_tags view or table mapping
    query_id → frame_id.

    Returns a ranked list of PublisherInfluence records.
    """
    rows = ch.execute(
        """
        SELECT
            ce.publisher_url,
            ce.publisher_domain,
            count() AS citation_count
        FROM citation_events ce
        INNER JOIN (
            SELECT query_id
            FROM ai_responses
            WHERE vertical  = %(vertical)s
              AND toQuarter(response_date) = %(q)s
              AND toYear(response_date)    = %(year)s
              AND frame_id = %(frame_id)s
        ) fr ON ce.query_id = fr.query_id
        WHERE ce.cited_at BETWEEN %(start_date)s AND %(end_date)s
        GROUP BY ce.publisher_url, ce.publisher_domain
        ORDER BY citation_count DESC
        LIMIT %(top_n)s
        """,
        {
            "vertical": vertical,
            "q": int(quarter[5]),
            "year": int(quarter[:4]),
            "frame_id": frame_id,
            "start_date": f"{quarter[:4]}-{(int(quarter[5]) - 1) * 3 + 1:02d}-01",
            "end_date": f"{quarter[:4]}-{int(quarter[5]) * 3:02d}-30",
            "top_n": top_n,
        },
    )

    results = []
    for rank, (publisher_url, publisher_domain, citation_count) in enumerate(rows, start=1):
        influence_score = (
            citation_count / frame_response_count
            if frame_response_count > 0
            else 0.0
        )
        results.append(
            PublisherInfluence(
                frame_id=frame_id,
                frame_name="",          # populated by caller from frame metadata
                publisher_url=publisher_url,
                publisher_domain=publisher_domain,
                citation_count=citation_count,
                frame_response_count=frame_response_count,
                influence_score=round(influence_score, 4),
                rank=rank,
            )
        )

    logger.debug(
        f"Publisher influence [{frame_id}]: "
        f"{len(results)} publishers found, top: {results[0].publisher_domain if results else 'none'}"
    )
    return results


def build_full_influence_map(
    vertical: str,
    quarter: str,
    frame_dominance_scores: list,   # list of FrameDominanceScore from frame_scorer
) -> dict[str, list[PublisherInfluence]]:
    """
    Build a publisher influence map for all frames in a vertical/quarter.
    Returns a dict: frame_id → list of PublisherInfluence records.
    """
    influence_map = {}

    for frame_score in frame_dominance_scores:
        publishers = compute_publisher_influence(
            vertical=vertical,
            quarter=quarter,
            frame_id=frame_score.frame_id,
            frame_response_count=frame_score.frame_responses,
        )
        influence_map[frame_score.frame_id] = publishers

    logger.info(
        f"Influence map built for {vertical}/{quarter}: "
        f"{len(influence_map)} frames mapped"
    )
    return influence_map
```

---

## Semantic Drift Tracking

To detect subtle evolution in a frame's meaning — not just its prevalence — we track the centroid embedding of each frame quarter-over-quarter using sentence-transformers. A large cosine distance between quarters indicates that the frame's content has evolved even if its dominance score has remained stable.

```python
# narrative/semantic_drift.py

import logging
import numpy as np
from dataclasses import dataclass
from clickhouse_driver import Client

logger = logging.getLogger(__name__)
ch = Client(host="localhost", database="adgent")


@dataclass
class SemanticDriftResult:
    frame_id: str
    frame_name: str
    vertical: str
    from_quarter: str
    to_quarter: str
    cosine_distance: float
    drift_level: str    # low | moderate | high


def cosine_distance(vec_a: list[float], vec_b: list[float]) -> float:
    """Compute cosine distance (1 - cosine similarity) between two embedding vectors."""
    a = np.array(vec_a)
    b = np.array(vec_b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 1.0  # maximally distant if either vector is zero
    return float(1.0 - np.dot(a, b) / (norm_a * norm_b))


def classify_drift(distance: float) -> str:
    """
    Classify semantic drift magnitude:
    - < 0.10 → low: frame meaning is stable
    - 0.10–0.25 → moderate: frame has evolved noticeably
    - > 0.25 → high: frame has substantially changed meaning
    """
    if distance < 0.10:
        return "low"
    elif distance < 0.25:
        return "moderate"
    return "high"


def compute_semantic_drift(
    vertical: str,
    current_quarter: str,
) -> list[SemanticDriftResult]:
    """
    For each frame in the current quarter, compare its centroid embedding to
    the centroid from the previous quarter. Returns a list of SemanticDriftResult
    objects for frames present in both quarters, sorted by cosine_distance descending.
    """
    year = int(current_quarter[:4])
    q = int(current_quarter[5])
    prev_quarter = f"{year - 1}Q4" if q == 1 else f"{year}Q{q - 1}"

    # Fetch centroid embeddings for current and previous quarter
    current_embeddings = _fetch_embeddings(vertical, current_quarter)
    prior_embeddings = _fetch_embeddings(vertical, prev_quarter)

    if not prior_embeddings:
        logger.info(f"No prior embeddings for {vertical}/{prev_quarter}")
        return []

    results = []
    for frame_id, current_data in current_embeddings.items():
        prior_data = prior_embeddings.get(frame_id)
        if prior_data is None:
            continue  # frame is new this quarter; no drift to measure

        if not current_data["embedding"] or not prior_data["embedding"]:
            continue

        dist = cosine_distance(current_data["embedding"], prior_data["embedding"])
        results.append(
            SemanticDriftResult(
                frame_id=frame_id,
                frame_name=current_data["frame_name"],
                vertical=vertical,
                from_quarter=prev_quarter,
                to_quarter=current_quarter,
                cosine_distance=round(dist, 4),
                drift_level=classify_drift(dist),
            )
        )

    results.sort(key=lambda r: r.cosine_distance, reverse=True)
    logger.info(
        f"Semantic drift computed for {vertical}/{current_quarter}: "
        f"{len(results)} frames, "
        f"{sum(1 for r in results if r.drift_level == 'high')} high-drift"
    )
    return results


def _fetch_embeddings(vertical: str, quarter: str) -> dict[str, dict]:
    """Fetch centroid embeddings and frame names from narrative_frames."""
    rows = ch.execute(
        """
        SELECT frame_id, frame_name, centroid_embedding
        FROM narrative_frames
        WHERE vertical = %(vertical)s AND quarter = %(quarter)s
        """,
        {"vertical": vertical, "quarter": quarter},
    )
    return {
        row[0]: {"frame_name": row[1], "embedding": list(row[2])}
        for row in rows
    }
```

---

## Report Synthesis

The `NarrativeReport` class takes all analytical outputs — frame dominance scores, claim database, shift events, publisher influence map, and semantic drift results — and synthesises a structured quarterly report. The executive summary is generated by Claude.

```python
# narrative/report_synthesiser.py

import logging
from dataclasses import dataclass, field
from datetime import date
from anthropic import Anthropic
from narrative.frame_scorer import FrameDominanceScore
from narrative.shift_detector import NarrativeShiftEvent
from narrative.publisher_influence import PublisherInfluence
from narrative.semantic_drift import SemanticDriftResult

logger = logging.getLogger(__name__)
anthropic_client = Anthropic()


@dataclass
class NarrativeReport:
    vertical: str
    quarter: str
    generated_date: date

    # Analytical inputs
    frame_scores: list[FrameDominanceScore] = field(default_factory=list)
    top_claims: list[dict] = field(default_factory=list)
    shift_events: list[NarrativeShiftEvent] = field(default_factory=list)
    influence_map: dict[str, list[PublisherInfluence]] = field(default_factory=dict)
    semantic_drift: list[SemanticDriftResult] = field(default_factory=list)

    # Generated outputs
    executive_summary: str = ""
    strategic_implications: str = ""


def generate_executive_summary(report: NarrativeReport) -> str:
    """
    Generate a 3-paragraph executive summary for the quarterly narrative report
    using Claude. The summary is written for a CMO audience — strategic, not technical.
    """
    top_frames = report.frame_scores[:3]
    confirmed_shifts = [s for s in report.shift_events if s.is_confirmed_shift]

    frame_summary = "\n".join(
        f"- {f.frame_name}: dominance score {f.dominance_score:.1%}, "
        f"trend {f.trend_direction}"
        for f in top_frames
    )

    shift_summary = (
        "\n".join(
            f"- {s.frame_name}: {s.direction} by {abs(s.delta):.1%} "
            f"({s.from_quarter} → {s.to_quarter})"
            for s in confirmed_shifts[:3]
        )
        if confirmed_shifts
        else "No confirmed narrative shift events this quarter."
    )

    prompt = f"""You are writing the executive summary of a quarterly Category AI Narrative Report for a senior marketing audience (CMOs, brand strategy directors). The report covers how AI engines frame the {report.vertical} category in consumer conversations.

Write exactly 3 paragraphs:
1. What the dominant AI narrative frames for the {report.vertical} category are this quarter, and what this means for buyers entering the category through AI
2. What has shifted quarter-over-quarter and what that implies for brand messaging
3. The top strategic implication for brands in this category

Tone: authoritative, strategic, concise. No jargon. Maximum 250 words total.

Data to draw from:

TOP FRAMES THIS QUARTER:
{frame_summary}

NARRATIVE SHIFTS:
{shift_summary}

Do not mention the data format or refer to "this report". Write as if presenting findings to a board."""

    message = anthropic_client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}],
    )

    return message.content[0].text.strip()


def render_frame_landscape_table(frame_scores: list[FrameDominanceScore]) -> str:
    """Render the frame landscape as a Markdown table for report output."""
    lines = [
        "| Frame | Dominance Score | Commercial Pct | Total Pct | Trend |",
        "|-------|----------------|---------------|-----------|-------|",
    ]
    for fs in frame_scores:
        lines.append(
            f"| {fs.frame_name} "
            f"| {fs.dominance_score:.1%} "
            f"| {fs.commercial_pct:.1%} "
            f"| {fs.total_pct:.1%} "
            f"| {fs.trend_direction} |"
        )
    return "\n".join(lines)


def render_publisher_influence_section(
    influence_map: dict[str, list[PublisherInfluence]],
    frame_names: dict[str, str],
    top_frames: int = 3,
) -> str:
    """Render the publisher influence map as Markdown for report output."""
    sections = []
    for frame_id, publishers in list(influence_map.items())[:top_frames]:
        frame_name = frame_names.get(frame_id, frame_id)
        section_lines = [f"**{frame_name}**"]
        for p in publishers:
            section_lines.append(
                f"{p.rank}. `{p.publisher_domain}` — "
                f"{p.citation_count} citations "
                f"(influence score: {p.influence_score:.1%})"
            )
        sections.append("\n".join(section_lines))
    return "\n\n".join(sections)


def build_report(
    vertical: str,
    quarter: str,
    frame_scores: list[FrameDominanceScore],
    top_claims: list[dict],
    shift_events: list[NarrativeShiftEvent],
    influence_map: dict[str, list[PublisherInfluence]],
    semantic_drift: list[SemanticDriftResult],
) -> NarrativeReport:
    """
    Assemble a complete NarrativeReport from analytical outputs.
    Generates the LLM executive summary. Returns the populated report object.
    """
    report = NarrativeReport(
        vertical=vertical,
        quarter=quarter,
        generated_date=date.today(),
        frame_scores=frame_scores,
        top_claims=top_claims,
        shift_events=shift_events,
        influence_map=influence_map,
        semantic_drift=semantic_drift,
    )

    logger.info(f"Generating executive summary for {vertical}/{quarter}")
    report.executive_summary = generate_executive_summary(report)

    logger.info(f"NarrativeReport built: {vertical}/{quarter}, {len(frame_scores)} frames")
    return report


def export_report_to_markdown(report: NarrativeReport) -> str:
    """
    Export the full quarterly narrative report as a Markdown string.
    This is the deliverable format for Tier 1 quarterly report clients.
    """
    frame_names = {fs.frame_id: fs.frame_name for fs in report.frame_scores}
    confirmed_shifts = [s for s in report.shift_events if s.is_confirmed_shift]

    sections = [
        f"# Category AI Narrative Report — {report.vertical.title()} | {report.quarter}",
        f"*Generated: {report.generated_date.isoformat()} | Adgent Intelligence*",
        "",
        "---",
        "",
        "## Executive Summary",
        "",
        report.executive_summary,
        "",
        "---",
        "",
        "## AI Narrative Frame Landscape",
        "",
        render_frame_landscape_table(report.frame_scores),
        "",
        "---",
        "",
        "## Top Claims AI Makes About This Category",
        "",
    ]

    for i, claim in enumerate(report.top_claims[:10], start=1):
        sections.append(
            f"{i}. \"{claim['claim_text']}\" "
            f"*(appears in {claim['response_count']} responses)*"
        )

    sections += [
        "",
        "---",
        "",
        "## Narrative Shifts This Quarter",
        "",
    ]

    if confirmed_shifts:
        for shift in confirmed_shifts:
            sections.append(
                f"- **{shift.frame_name}** — {shift.direction} by "
                f"{abs(shift.delta):.1%} vs {shift.from_quarter}. "
                f"Sustained {shift.sustained_weeks} consecutive weeks."
            )
    else:
        sections.append("No confirmed narrative shift events detected this quarter.")

    sections += [
        "",
        "---",
        "",
        "## Publisher Influence Map",
        "",
        "*The publisher pages most associated with each dominant AI narrative frame.*",
        "",
        render_publisher_influence_section(report.influence_map, frame_names),
        "",
        "---",
        "",
        "## Strategic Implications",
        "",
        report.strategic_implications or "_Strategic implications brief to be added by analyst._",
        "",
        "---",
        "",
        "*Adgent Category AI Narrative Monitor. Data derived from AI engine response corpus, "
        f"Q{report.quarter[5]} {report.quarter[:4]}. "
        "Frame extraction: BERTopic + Claude. "
        "Publisher influence: Adgent citation event corpus.*",
    ]

    return "\n".join(sections)
```

---

## Infrastructure Summary

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Response corpus storage | ClickHouse | Columnar; fast aggregations over millions of AI response records; partition by month |
| Frame extraction | BERTopic | State-of-the-art topic modelling with transformer-quality embeddings; handles large corpora efficiently |
| LLM labelling | Claude (claude-3-5-sonnet) | Nuanced, strategic frame naming that matches CMO-level language; JSON-mode output |
| Claim extraction | spaCy (en_core_web_lg) | Fast, accurate dependency parsing; production-stable; no API cost per response |
| Sentence embeddings | sentence-transformers (all-MiniLM-L6-v2) | Compact, fast, accurate for semantic similarity; runs on CPU in prod |
| Embedding storage | ClickHouse Array(Float32) | Stored with frame records; no separate vector DB needed at current scale |
| Publisher influence | ClickHouse JOIN (citation_events) | Leverages existing Adgent citation graph; no additional data collection |
| Report API | FastAPI | Quarterly report trigger endpoint; JSON output for dashboard; Markdown output for document delivery |
| Scheduling | Cron → Airflow at scale | Quarterly frame extraction run is a single long-running job; monthly drift monitoring is lighter |

---

## Implementation Phases

### Phase 1 — Frame Extraction and Claims Database (Weeks 1–4)
- [ ] Build `load_response_corpus()` against ClickHouse `ai_responses` table; validate corpus size for finance and automotive verticals
- [ ] Fit BERTopic on finance vertical corpus; manually review and validate extracted frames (target: 6–10 coherent frames)
- [ ] Implement LLM labelling via Claude; validate output quality against human review
- [ ] Implement `claim_extractor()` with spaCy; build initial claims database for finance vertical; review top 20 claims against actual AI response text for accuracy
- [ ] Write frames and claims to ClickHouse schema; confirm DDL is correct

### Phase 2 — Dominance Scoring and Shift Detection (Weeks 5–7)
- [ ] Implement `compute_frame_dominance()` with commercial weighting formula; compute Q1 2026 baseline scores for finance vertical
- [ ] Implement `detect_narrative_shifts()` with 10% threshold and 4-week sustain logic; run retroactively on available corpus
- [ ] Implement `compute_semantic_drift()` with centroid embeddings; validate cosine distance interpretation against frame content
- [ ] Build publisher influence map for finance vertical using citation_events JOIN; review top publishers per frame for plausibility

### Phase 3 — Report Synthesis and Automotive Vertical (Weeks 8–10)
- [ ] Implement `NarrativeReport` class and `export_report_to_markdown()`; generate first complete quarterly report for finance vertical
- [ ] Generate executive summary via Claude; review against domain expert for strategic accuracy
- [ ] Extend full pipeline to automotive vertical; run frame extraction, claim extraction, scoring, and publisher influence
- [ ] Produce automotive quarterly report; deliver to internal review

### Phase 4 — Dashboard API and Pilot Client Delivery (Weeks 11–12)
- [ ] Build FastAPI endpoint: `POST /reports/generate` (triggers full pipeline), `GET /reports/{vertical}/{quarter}` (returns JSON report data)
- [ ] Build frame dominance trend API: `GET /frames/{vertical}/trend` (returns time-series dominance scores for dashboard visualisation)
- [ ] Deliver polished quarterly reports to 2 pilot clients (finance and automotive); collect structured feedback
- [ ] Instrument pipeline run times and LLM API costs in Grafana; set monthly budget alert at £200 LLM cost per vertical
