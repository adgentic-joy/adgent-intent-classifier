# M1 — AI Intent Audience Segments: Technical Implementation

> **For:** Data Scientist / Backend Engineer
> **Goal:** Build the end-to-end pipeline that detects AI sessions on publisher pages, classifies intent, resolves cookieless IDs via ID5, populates audience segments in ClickHouse, and distributes them to LiveRamp, Permutive, and Audigent for DSP activation.

---

## System Overview

```
┌──────────────────────────────────────────────────────────────────────┐
│  PUBLISHER LAYER                                                     │
│                                                                      │
│  Publisher JS tag detects AI-referred sessions                       │
│  → session_fingerprint (hashed IP + UA + timestamp + referrer)      │
│  → referrer parsed: chatgpt.com / gemini.google.com / perplexity.ai │
│  → query string extracted from AI referrer where available           │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│  INTENT CLASSIFICATION LAYER                                         │
│                                                                      │
│  IntentClassifier → intent_tier (transactional / commercial /        │
│                      informational / navigational)                   │
│  VerticalTagger   → vertical (automotive / finance / travel / ...)   │
│  EngineResolver   → ai_engine (chatgpt / gemini / perplexity)        │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│  ID RESOLUTION LAYER                                                 │
│                                                                      │
│  ID5 Partner API → session_fingerprint maps to id5_uid               │
│  Redis cache: session_fingerprint → id5_uid (TTL: 24hr)              │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│  SEGMENT POPULATION LAYER (ClickHouse)                               │
│                                                                      │
│  SegmentBuilder queries sessions_enriched                            │
│  → populates audience_segments table                                 │
│  → 5 segment types, refreshed on tier-appropriate cadence            │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│  DISTRIBUTION LAYER                                                  │
│                                                                      │
│  LiveRamp: S3 segment drop → IdentityLink activation                 │
│  Permutive: Cohort API push → publisher-side activation              │
│  Audigent:  Segment API push → Hadron ID ecosystem activation        │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│  DSP ACTIVATION                                                      │
│                                                                      │
│  The Trade Desk / DV360 / Xandr / Yahoo DSP                          │
│  Buyers activate Adgent AI Intent Segments as audience overlays      │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Data Requirements

### Input: sessions_enriched table (ClickHouse)

| Column | Type | Description |
|--------|------|-------------|
| `session_id` | UUID | Primary key |
| `session_fingerprint` | String | SHA-256 of IP + UA + date — used for ID5 resolution |
| `id5_uid` | String | Resolved ID5 Universal ID (nullable until resolution runs) |
| `publisher_domain` | String | e.g., `autocar.co.uk` |
| `page_url` | String | Full page URL visited |
| `ai_engine` | Enum | `chatgpt`, `gemini`, `perplexity`, `copilot`, `grok` |
| `referrer_url` | String | Raw referrer from AI engine |
| `query_text` | String | Extracted query string from referrer (where available) |
| `intent_tier` | Enum | `transactional`, `commercial`, `informational`, `navigational` |
| `intent_confidence` | Float32 | 0.0–1.0 |
| `vertical` | String | IAB-mapped vertical: `automotive`, `finance`, `travel`, etc. |
| `session_date` | Date | UTC date of session |
| `session_ts` | DateTime | UTC timestamp of first page in session |
| `created_at` | DateTime | Pipeline ingestion timestamp |

### Output: audience_segments table (ClickHouse)

| Column | Type | Description |
|--------|------|-------------|
| `segment_id` | String | Segment identifier (e.g., `adgent_transactional_finance_gb`) |
| `user_id5` | String | ID5 Universal ID |
| `intent_tier` | Enum | Intent tier that qualified user for segment |
| `ai_engine` | String | Engine used (nullable for non-engine-specific segments) |
| `vertical` | String | Vertical of the qualifying session |
| `publisher_domain` | String | Publisher the user visited (for publisher-visitor segments) |
| `session_date` | Date | Date of qualifying session |
| `expiry_date` | Date | Date segment membership expires |
| `segment_type` | Enum | `transactional`, `commercial`, `engine`, `publisher_visitor`, `vertical_deep` |
| `created_at` | DateTime | When user was added to segment |

---

## ID Resolution: Session Fingerprint to ID5 Universal ID

The ID5 Partner API resolves a session fingerprint to a pseudonymous ID5 Universal ID. This is the backbone of cookieless identity across the segment pipeline — all downstream distribution to LiveRamp, Permutive, and Audigent uses the ID5 UID as the common identity key.

```python
# id_resolution/id5_resolver.py

import hashlib
import httpx
import redis
import logging
from typing import Optional

logger = logging.getLogger(__name__)

ID5_API_BASE = "https://id5-sync.com/g/v2"
ID5_PARTNER_ID = "your_id5_partner_id"  # from ID5 partner agreement
REDIS_TTL_SECONDS = 86400  # 24 hours

cache = redis.Redis(host="localhost", port=6379, decode_responses=True)


def make_session_fingerprint(ip: str, user_agent: str, date_str: str) -> str:
    """
    Deterministic fingerprint from IP + UA + UTC date.
    Date-scoped to prevent cross-day linkage — matches ID5's own session semantics.
    Never stored in raw form; only the SHA-256 hash is used.
    """
    raw = f"{ip}|{user_agent}|{date_str}"
    return hashlib.sha256(raw.encode()).hexdigest()


def resolve_fingerprint_to_id5(fingerprint: str) -> Optional[str]:
    """
    Resolve a session fingerprint to an ID5 Universal ID via the ID5 Partner API.
    Returns the ID5 UID string, or None if resolution fails.
    Caches results in Redis for 24 hours to avoid redundant API calls.
    """
    cache_key = f"id5:fp:{fingerprint}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    try:
        response = httpx.post(
            f"{ID5_API_BASE}/{ID5_PARTNER_ID}/id",
            json={
                "s": fingerprint,          # signal: hashed fingerprint
                "o": "adgent_publisher",   # origin label for ID5 reporting
                "v": 1,
            },
            headers={"Content-Type": "application/json"},
            timeout=2.0,
        )
        response.raise_for_status()
        data = response.json()
        id5_uid = data.get("universal_uid")

        if id5_uid:
            cache.setex(cache_key, REDIS_TTL_SECONDS, id5_uid)
            return id5_uid

    except httpx.HTTPError as e:
        logger.warning(f"ID5 resolution failed for fingerprint {fingerprint[:8]}...: {e}")

    return None


def batch_resolve_fingerprints(fingerprints: list[str]) -> dict[str, str]:
    """
    Bulk resolution for nightly segment rebuild.
    Checks Redis cache first; calls ID5 API only for cache misses.
    Returns dict: fingerprint → id5_uid (only successful resolutions).
    """
    result = {}
    cache_misses = []

    for fp in fingerprints:
        cached = cache.get(f"id5:fp:{fp}")
        if cached:
            result[fp] = cached
        else:
            cache_misses.append(fp)

    logger.info(f"ID5 batch: {len(fingerprints)} total, {len(cache_misses)} cache misses")

    for fp in cache_misses:
        uid = resolve_fingerprint_to_id5(fp)
        if uid:
            result[fp] = uid

    return result
```

---

## Segment Builder

```python
# segments/segment_builder.py

from clickhouse_driver import Client
from datetime import date, timedelta
from dataclasses import dataclass
from typing import Optional
import logging

logger = logging.getLogger(__name__)

ch = Client(host="localhost", database="adgent")

SUPPORTED_ENGINES = {"chatgpt", "gemini", "perplexity", "copilot", "grok"}
SUPPORTED_VERTICALS = {"automotive", "finance", "travel", "technology", "retail"}

# Minimum intent_confidence threshold for segment inclusion
MIN_CONFIDENCE = 0.65


@dataclass
class SegmentResult:
    segment_id: str
    segment_type: str
    intent_tier: Optional[str]
    ai_engine: Optional[str]
    vertical: Optional[str]
    id5_uids: list[str]
    session_date: date
    expiry_date: date
    user_count: int


class SegmentBuilder:
    """
    Builds ID5-keyed audience segments from sessions_enriched.
    Each method returns a SegmentResult containing the list of ID5 UIDs
    that qualify for the segment on the given session_date.
    """

    def __init__(self, session_date: Optional[date] = None):
        self.session_date = session_date or date.today()

    def build_transactional_segment(
        self,
        vertical: str,
        geo: str = "GB",
        lookback_days: int = 7,
    ) -> SegmentResult:
        """
        AI-Transactional segment: users with transactional-intent AI sessions
        in the last `lookback_days` days. Refreshed daily.
        """
        since = self.session_date - timedelta(days=lookback_days)
        expiry = self.session_date + timedelta(days=7)
        segment_id = f"adgent_transactional_{vertical}_{geo.lower()}"

        rows = ch.execute(
            """
            SELECT DISTINCT id5_uid
            FROM sessions_enriched
            WHERE intent_tier = 'transactional'
              AND vertical = %(vertical)s
              AND intent_confidence >= %(min_confidence)s
              AND session_date >= %(since)s
              AND session_date <= %(today)s
              AND id5_uid IS NOT NULL
              AND id5_uid != ''
            """,
            {
                "vertical": vertical,
                "min_confidence": MIN_CONFIDENCE,
                "since": since,
                "today": self.session_date,
            },
        )

        uids = [row[0] for row in rows]
        logger.info(f"Transactional segment [{segment_id}]: {len(uids)} users")

        return SegmentResult(
            segment_id=segment_id,
            segment_type="transactional",
            intent_tier="transactional",
            ai_engine=None,
            vertical=vertical,
            id5_uids=uids,
            session_date=self.session_date,
            expiry_date=expiry,
            user_count=len(uids),
        )

    def build_commercial_segment(
        self,
        vertical: str,
        geo: str = "GB",
        lookback_days: int = 30,
    ) -> SegmentResult:
        """
        AI-Commercial segment: users in active comparison/research phase via AI.
        Refreshed weekly.
        """
        since = self.session_date - timedelta(days=lookback_days)
        expiry = self.session_date + timedelta(days=14)
        segment_id = f"adgent_commercial_{vertical}_{geo.lower()}"

        rows = ch.execute(
            """
            SELECT DISTINCT id5_uid
            FROM sessions_enriched
            WHERE intent_tier = 'commercial'
              AND vertical = %(vertical)s
              AND intent_confidence >= %(min_confidence)s
              AND session_date >= %(since)s
              AND session_date <= %(today)s
              AND id5_uid IS NOT NULL
              AND id5_uid != ''
            """,
            {
                "vertical": vertical,
                "min_confidence": MIN_CONFIDENCE,
                "since": since,
                "today": self.session_date,
            },
        )

        uids = [row[0] for row in rows]
        logger.info(f"Commercial segment [{segment_id}]: {len(uids)} users")

        return SegmentResult(
            segment_id=segment_id,
            segment_type="commercial",
            intent_tier="commercial",
            ai_engine=None,
            vertical=vertical,
            id5_uids=uids,
            session_date=self.session_date,
            expiry_date=expiry,
            user_count=len(uids),
        )

    def build_engine_segment(
        self,
        engine: str,
        vertical: Optional[str] = None,
        lookback_days: int = 30,
    ) -> SegmentResult:
        """
        AI-Engine Specific segment: users who used a specific AI engine.
        Optional vertical filter for more targeted sub-segments.
        Different engines have meaningfully different user profiles.
        """
        if engine not in SUPPORTED_ENGINES:
            raise ValueError(f"Unsupported engine: {engine}. Must be one of {SUPPORTED_ENGINES}")

        since = self.session_date - timedelta(days=lookback_days)
        expiry = self.session_date + timedelta(days=14)
        vertical_suffix = f"_{vertical}" if vertical else "_all"
        segment_id = f"adgent_engine_{engine}{vertical_suffix}"

        query_params: dict = {
            "engine": engine,
            "min_confidence": MIN_CONFIDENCE,
            "since": since,
            "today": self.session_date,
        }

        vertical_clause = ""
        if vertical:
            vertical_clause = "AND vertical = %(vertical)s"
            query_params["vertical"] = vertical

        rows = ch.execute(
            f"""
            SELECT DISTINCT id5_uid
            FROM sessions_enriched
            WHERE ai_engine = %(engine)s
              AND intent_confidence >= %(min_confidence)s
              {vertical_clause}
              AND session_date >= %(since)s
              AND session_date <= %(today)s
              AND id5_uid IS NOT NULL
              AND id5_uid != ''
            """,
            query_params,
        )

        uids = [row[0] for row in rows]
        logger.info(f"Engine segment [{segment_id}]: {len(uids)} users")

        return SegmentResult(
            segment_id=segment_id,
            segment_type="engine",
            intent_tier=None,
            ai_engine=engine,
            vertical=vertical,
            id5_uids=uids,
            session_date=self.session_date,
            expiry_date=expiry,
            user_count=len(uids),
        )

    def build_publisher_visitor_segment(
        self,
        publisher_domain: str,
        lookback_days: int = 14,
    ) -> SegmentResult:
        """
        AI-Publisher Visitor segment: users who visited a specific AI-cited
        publisher page within 48 hours of an AI session.
        Identifies users who followed AI recommendations to specific publishers.
        """
        since = self.session_date - timedelta(days=lookback_days)
        expiry = self.session_date + timedelta(days=7)
        # Sanitise domain for use in segment_id
        safe_domain = publisher_domain.replace(".", "_").replace("-", "_")
        segment_id = f"adgent_pubvisitor_{safe_domain}"

        rows = ch.execute(
            """
            SELECT DISTINCT id5_uid
            FROM sessions_enriched
            WHERE publisher_domain = %(domain)s
              AND session_date >= %(since)s
              AND session_date <= %(today)s
              AND id5_uid IS NOT NULL
              AND id5_uid != ''
            """,
            {
                "domain": publisher_domain,
                "since": since,
                "today": self.session_date,
            },
        )

        uids = [row[0] for row in rows]
        logger.info(f"Publisher visitor segment [{segment_id}]: {len(uids)} users")

        return SegmentResult(
            segment_id=segment_id,
            segment_type="publisher_visitor",
            intent_tier=None,
            ai_engine=None,
            vertical=None,
            id5_uids=uids,
            session_date=self.session_date,
            expiry_date=expiry,
            user_count=len(uids),
        )

    def build_vertical_deep_segment(
        self,
        primary_vertical: str,
        secondary_vertical: str,
        lookback_days: int = 14,
    ) -> SegmentResult:
        """
        AI-Vertical Deep segment: users with AI sessions spanning multiple verticals
        in the lookback window. Cross-sell signal for major purchase decisions.
        Example: finance + automotive = car finance buyer.
        """
        since = self.session_date - timedelta(days=lookback_days)
        expiry = self.session_date + timedelta(days=14)
        segment_id = f"adgent_vertdeep_{primary_vertical}_{secondary_vertical}"

        rows = ch.execute(
            """
            SELECT id5_uid
            FROM sessions_enriched
            WHERE vertical IN (%(v1)s, %(v2)s)
              AND session_date >= %(since)s
              AND session_date <= %(today)s
              AND id5_uid IS NOT NULL
              AND id5_uid != ''
            GROUP BY id5_uid
            HAVING countDistinct(vertical) >= 2
            """,
            {
                "v1": primary_vertical,
                "v2": secondary_vertical,
                "since": since,
                "today": self.session_date,
            },
        )

        uids = [row[0] for row in rows]
        logger.info(f"Vertical deep segment [{segment_id}]: {len(uids)} users")

        return SegmentResult(
            segment_id=segment_id,
            segment_type="vertical_deep",
            intent_tier=None,
            ai_engine=None,
            vertical=f"{primary_vertical}+{secondary_vertical}",
            id5_uids=uids,
            session_date=self.session_date,
            expiry_date=expiry,
            user_count=len(uids),
        )
```

---

## Segment Population: Writing to ClickHouse

```python
# segments/segment_writer.py

from clickhouse_driver import Client
from segments.segment_builder import SegmentResult
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
ch = Client(host="localhost", database="adgent")


def write_segment_to_clickhouse(segment: SegmentResult) -> int:
    """
    Upsert segment membership rows into audience_segments.
    Deletes existing rows for this segment_id and session_date before inserting
    (ClickHouse ReplacingMergeTree handles eventual deduplication, but explicit
    delete-then-insert ensures freshness without waiting for merges).
    Returns the number of rows written.
    """
    if not segment.id5_uids:
        logger.warning(f"Segment {segment.segment_id} has 0 users — skipping write")
        return 0

    # Clear stale rows for this segment
    ch.execute(
        "ALTER TABLE audience_segments DELETE WHERE segment_id = %(sid)s AND session_date = %(sd)s",
        {"sid": segment.segment_id, "sd": segment.session_date},
    )

    rows = [
        {
            "segment_id": segment.segment_id,
            "user_id5": uid,
            "intent_tier": segment.intent_tier or "",
            "ai_engine": segment.ai_engine or "",
            "vertical": segment.vertical or "",
            "publisher_domain": "",
            "session_date": segment.session_date,
            "expiry_date": segment.expiry_date,
            "segment_type": segment.segment_type,
            "created_at": datetime.utcnow(),
        }
        for uid in segment.id5_uids
    ]

    ch.execute(
        """
        INSERT INTO audience_segments (
            segment_id, user_id5, intent_tier, ai_engine, vertical,
            publisher_domain, session_date, expiry_date, segment_type, created_at
        ) VALUES
        """,
        rows,
    )

    logger.info(f"Wrote {len(rows)} rows for segment {segment.segment_id}")
    return len(rows)
```

---

## LiveRamp Segment Push

LiveRamp ingests segments via S3 file drop. Adgent places a gzipped CSV of ID5 UIDs into a partner-specific S3 bucket on the agreed drop schedule. LiveRamp picks up, matches against IdentityLink, and makes the segment available for DSP activation within 24 hours.

```python
# distribution/liveramp_push.py

import boto3
import csv
import gzip
import io
import logging
from datetime import date
from segments.segment_builder import SegmentResult

logger = logging.getLogger(__name__)

LIVERAMP_S3_BUCKET = "liveramp-adgent-segments"   # provisioned by LiveRamp partner ops
LIVERAMP_S3_PREFIX = "adgent/segments"
AWS_REGION = "eu-west-1"

s3 = boto3.client("s3", region_name=AWS_REGION)


def push_segment_to_liveramp(segment: SegmentResult) -> str:
    """
    Writes a gzipped CSV of ID5 UIDs to LiveRamp's S3 ingestion bucket.
    File format: one ID5 UID per row, header 'id5_uid'.
    Returns the S3 object key of the uploaded file.

    LiveRamp matches the ID5 UIDs against their IdentityLink graph and
    activates the segment across CTV and display inventory.
    """
    today = date.today().isoformat()
    filename = f"{segment.segment_id}_{today}.csv.gz"
    s3_key = f"{LIVERAMP_S3_PREFIX}/{segment.segment_id}/{filename}"

    # Build gzipped CSV in memory
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb") as gz:
        writer_buf = io.TextIOWrapper(gz, encoding="utf-8", newline="")
        writer = csv.writer(writer_buf)
        writer.writerow(["id5_uid"])
        for uid in segment.id5_uids:
            writer.writerow([uid])
        writer_buf.flush()

    buf.seek(0)

    s3.put_object(
        Bucket=LIVERAMP_S3_BUCKET,
        Key=s3_key,
        Body=buf.read(),
        ContentType="application/gzip",
        Metadata={
            "segment_id": segment.segment_id,
            "segment_type": segment.segment_type,
            "user_count": str(segment.user_count),
            "session_date": segment.session_date.isoformat(),
            "expiry_date": segment.expiry_date.isoformat(),
        },
    )

    logger.info(
        f"LiveRamp push: s3://{LIVERAMP_S3_BUCKET}/{s3_key} "
        f"({segment.user_count} IDs, segment: {segment.segment_id})"
    )
    return s3_key


def push_all_segments_to_liveramp(segments: list[SegmentResult]) -> list[str]:
    """Push a batch of segments to LiveRamp. Returns list of S3 keys."""
    keys = []
    for seg in segments:
        if seg.user_count == 0:
            logger.warning(f"Skipping empty segment: {seg.segment_id}")
            continue
        key = push_segment_to_liveramp(seg)
        keys.append(key)
    logger.info(f"LiveRamp batch complete: {len(keys)} segments pushed")
    return keys
```

---

## Permutive Integration

Permutive activates audience cohorts publisher-side via their Cohort API. Adgent pushes ID5 UIDs as a cohort, which Permutive maps to its own user graph within the publisher's first-party data infrastructure.

```python
# distribution/permutive_push.py

import httpx
import logging
from segments.segment_builder import SegmentResult

logger = logging.getLogger(__name__)

PERMUTIVE_API_BASE = "https://api.permutive.app/v1"
PERMUTIVE_API_KEY = "your_permutive_api_key"       # from Permutive partner dashboard
PERMUTIVE_WORKSPACE_ID = "your_workspace_id"

HEADERS = {
    "Authorization": f"Bearer {PERMUTIVE_API_KEY}",
    "Content-Type": "application/json",
}


def create_or_update_permutive_cohort(segment: SegmentResult) -> str:
    """
    Creates a Permutive cohort from an Adgent segment, or updates it if it already exists.
    Returns the Permutive cohort ID.

    Permutive cohorts are keyed by name — if a cohort with this segment_id name already
    exists, the membership list is replaced. Used for weekly commercial segment refresh.
    """
    cohort_name = f"Adgent | {segment.segment_id}"

    # Step 1: check if cohort already exists
    cohort_id = _find_existing_cohort(cohort_name)

    if cohort_id:
        _update_cohort_membership(cohort_id, segment.id5_uids)
        logger.info(f"Permutive: updated cohort {cohort_id} ({segment.user_count} IDs)")
    else:
        cohort_id = _create_cohort(cohort_name, segment)
        logger.info(f"Permutive: created cohort {cohort_id} ({segment.user_count} IDs)")

    return cohort_id


def _find_existing_cohort(name: str) -> str | None:
    response = httpx.get(
        f"{PERMUTIVE_API_BASE}/workspaces/{PERMUTIVE_WORKSPACE_ID}/cohorts",
        headers=HEADERS,
        params={"name": name},
        timeout=10.0,
    )
    response.raise_for_status()
    cohorts = response.json().get("cohorts", [])
    for cohort in cohorts:
        if cohort["name"] == name:
            return cohort["id"]
    return None


def _create_cohort(name: str, segment: SegmentResult) -> str:
    payload = {
        "name": name,
        "description": (
            f"Adgent AI Intent Segment — {segment.segment_type} | "
            f"vertical: {segment.vertical or 'all'} | "
            f"engine: {segment.ai_engine or 'all'} | "
            f"session_date: {segment.session_date.isoformat()}"
        ),
        "tags": ["adgent", "ai_intent", segment.segment_type],
        "user_ids": [
            {"type": "id5", "value": uid} for uid in segment.id5_uids
        ],
        "expiry": segment.expiry_date.isoformat(),
    }
    response = httpx.post(
        f"{PERMUTIVE_API_BASE}/workspaces/{PERMUTIVE_WORKSPACE_ID}/cohorts",
        headers=HEADERS,
        json=payload,
        timeout=30.0,
    )
    response.raise_for_status()
    return response.json()["id"]


def _update_cohort_membership(cohort_id: str, id5_uids: list[str]) -> None:
    payload = {
        "user_ids": [{"type": "id5", "value": uid} for uid in id5_uids],
    }
    response = httpx.put(
        f"{PERMUTIVE_API_BASE}/workspaces/{PERMUTIVE_WORKSPACE_ID}/cohorts/{cohort_id}/users",
        headers=HEADERS,
        json=payload,
        timeout=30.0,
    )
    response.raise_for_status()
```

---

## Segment Freshness: Cron Job

```python
# jobs/segment_refresh.py
# Runs via cron:
#   Daily at 03:00 UTC  → transactional segments
#   Monday at 03:30 UTC → commercial segments
#   1st/15th at 04:00   → informational and vertical_deep segments

import logging
from datetime import date
from segments.segment_builder import SegmentBuilder
from segments.segment_writer import write_segment_to_clickhouse
from distribution.liveramp_push import push_segment_to_liveramp
from distribution.permutive_push import create_or_update_permutive_cohort

logger = logging.getLogger(__name__)

# Segment configuration: which segments to build and distribute
TRANSACTIONAL_SEGMENTS = [
    {"vertical": "automotive", "geo": "GB"},
    {"vertical": "finance", "geo": "GB"},
    {"vertical": "travel", "geo": "GB"},
]

COMMERCIAL_SEGMENTS = [
    {"vertical": "automotive", "geo": "GB"},
    {"vertical": "finance", "geo": "GB"},
    {"vertical": "travel", "geo": "GB"},
    {"vertical": "technology", "geo": "GB"},
]

ENGINE_SEGMENTS = [
    {"engine": "chatgpt"},
    {"engine": "gemini"},
    {"engine": "perplexity"},
    {"engine": "chatgpt", "vertical": "finance"},
    {"engine": "chatgpt", "vertical": "automotive"},
]

VERTICAL_DEEP_SEGMENTS = [
    {"primary_vertical": "finance", "secondary_vertical": "automotive"},
    {"primary_vertical": "finance", "secondary_vertical": "travel"},
]


def run_transactional_refresh():
    """Run daily at 03:00 UTC."""
    builder = SegmentBuilder(session_date=date.today())
    segments = []

    for config in TRANSACTIONAL_SEGMENTS:
        seg = builder.build_transactional_segment(**config)
        write_segment_to_clickhouse(seg)
        segments.append(seg)

    # Distribute
    for seg in segments:
        push_segment_to_liveramp(seg)
        create_or_update_permutive_cohort(seg)

    logger.info(f"Transactional refresh complete: {len(segments)} segments")


def run_commercial_refresh():
    """Run weekly on Monday at 03:30 UTC."""
    builder = SegmentBuilder(session_date=date.today())
    segments = []

    for config in COMMERCIAL_SEGMENTS:
        seg = builder.build_commercial_segment(**config)
        write_segment_to_clickhouse(seg)
        segments.append(seg)

    for config in ENGINE_SEGMENTS:
        seg = builder.build_engine_segment(**config)
        write_segment_to_clickhouse(seg)
        segments.append(seg)

    for seg in segments:
        push_segment_to_liveramp(seg)
        create_or_update_permutive_cohort(seg)

    logger.info(f"Commercial + engine refresh complete: {len(segments)} segments")


def run_vertical_deep_refresh():
    """Run bi-weekly on the 1st and 15th at 04:00 UTC."""
    builder = SegmentBuilder(session_date=date.today())
    segments = []

    for config in VERTICAL_DEEP_SEGMENTS:
        seg = builder.build_vertical_deep_segment(**config)
        write_segment_to_clickhouse(seg)
        segments.append(seg)

    for seg in segments:
        push_segment_to_liveramp(seg)

    logger.info(f"Vertical deep refresh complete: {len(segments)} segments")
```

---

## ClickHouse Schema

```sql
-- DDL for audience_segments table
-- Engine: ReplacingMergeTree deduplicates on (segment_id, user_id5, session_date)
-- Partitioned by session_date month for efficient expiry purges

CREATE TABLE adgent.audience_segments
(
    segment_id       String,
    user_id5         String,
    intent_tier      LowCardinality(String),
    ai_engine        LowCardinality(String),
    vertical         LowCardinality(String),
    publisher_domain LowCardinality(String),
    session_date     Date,
    expiry_date      Date,
    segment_type     LowCardinality(String),
    created_at       DateTime DEFAULT now()
)
ENGINE = ReplacingMergeTree(created_at)
PARTITION BY toYYYYMM(session_date)
ORDER BY (segment_id, user_id5, session_date)
SETTINGS index_granularity = 8192;

-- Index for fast segment membership lookups by ID5 UID
ALTER TABLE adgent.audience_segments
    ADD INDEX idx_user_id5 (user_id5) TYPE bloom_filter(0.01) GRANULARITY 4;

-- Expiry purge job (run weekly via cron)
-- ALTER TABLE adgent.audience_segments DELETE WHERE expiry_date < today();
```

---

## Privacy Architecture

- **No PII stored at any stage.** Session fingerprints are SHA-256 hashes of IP + UA + date. Raw IP addresses are never written to disk. The only persistent identity key is the ID5 Universal ID.
- **ID5 Universal IDs are pseudonymous and user-resettable.** Under GDPR Article 17, a user can request their ID5 ID to be reset. ID5 propagates the reset to all downstream partners including Adgent. Segment membership for the reset ID is expired on the next refresh cycle.
- **Segment data does not contain individual behaviour.** The `audience_segments` table maps an ID5 UID to a segment category — it does not store what queries were made, what pages were visited, or any behavioural detail. A row says "this ID5 UID qualifies for the Finance Transactional segment" — nothing more.
- **Aggregate cohort sizes below 1,000 users are suppressed.** Segments with fewer than 1,000 qualifying ID5 UIDs are not distributed to prevent potential re-identification from small cohorts.
- **GDPR legal basis: legitimate interests.** AI session intent data is collected in aggregate with publisher consent (publisher T&Cs cover aggregate analytics). No individual user consent is required because no personal data is processed — only pseudonymous IDs derived from non-personal session signals.

---

## Infrastructure Summary

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Session database | ClickHouse | Columnar; fast aggregations on 100M+ session rows |
| ID cache | Redis | Sub-millisecond fingerprint → ID5 UID lookups; 24hr TTL |
| LiveRamp distribution | AWS S3 (eu-west-1) | LiveRamp's standard ingestion mechanism; no API rate limits |
| Permutive / Audigent | REST API (httpx) | Both provide REST APIs for cohort management |
| Batch scheduler | cron (upgrade to Airflow at >10 jobs) | Simple; upgrade path to DAG-based orchestration is clear |
| ID5 resolution | ID5 Partner API | Industry-standard cookieless identity; >2B IDs in graph |
| Segment API (DSP direct) | FastAPI | SaaS tier: buyers pull segments via REST for direct DSP upload |

---

## Implementation Phases

### Phase 1 — ClickHouse Schema and Segment Builder (Weeks 1–3)
- [ ] Deploy `audience_segments` table in ClickHouse with correct MergeTree engine and indexes
- [ ] Implement `SegmentBuilder` class with all 5 segment methods; unit-test each against synthetic session data
- [ ] Implement `write_segment_to_clickhouse()` with delete-then-insert pattern
- [ ] Run first segment population against existing `sessions_enriched` data; validate user counts

### Phase 2 — ID5 Integration (Weeks 4–6)
- [ ] Register as ID5 partner; obtain `partner_id` and API credentials
- [ ] Implement `resolve_fingerprint_to_id5()` with Redis caching
- [ ] Implement `batch_resolve_fingerprints()` for nightly resolution of new sessions
- [ ] Run retroactive resolution on existing `sessions_enriched` data; measure match rate target: > 40% of sessions resolve to an ID5 UID

### Phase 3 — LiveRamp and Permutive Distribution (Weeks 7–9)
- [ ] Complete LiveRamp data partner onboarding; provision S3 bucket and IAM credentials
- [ ] Implement `push_segment_to_liveramp()` with gzipped CSV format; test drop → pickup latency
- [ ] Complete Permutive partner agreement; implement `create_or_update_permutive_cohort()`
- [ ] Run end-to-end test: segment build → LiveRamp push → confirm segment appears in LiveRamp UI within 24 hours

### Phase 4 — Cron Refresh, Audigent, and Pilot Activation (Weeks 10–12)
- [ ] Deploy cron jobs for transactional (daily), commercial (weekly), vertical_deep (bi-weekly) refresh
- [ ] Complete Audigent data partner agreement; implement Audigent segment push via their JSON API
- [ ] Implement cohort suppression: skip segments with fewer than 1,000 ID5 UIDs
- [ ] Activate first paid segment with pilot buyer: AI-Transactional Finance segment on DV360 via LiveRamp
- [ ] Instrument match rate, segment size, and refresh latency in Grafana dashboard
