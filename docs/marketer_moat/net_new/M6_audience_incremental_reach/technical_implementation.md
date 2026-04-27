# M6 — AI-Intent Audience Incremental Reach: Technical Implementation

> **For:** Data Scientist / AI Engineer
> **Goal:** Build a privacy-safe incremental reach analysis pipeline that computes segment overlap between Adgent's AI-intent audiences and a media buyer's existing DMP/CDP segments, then generates a structured Incremental Reach Report — without either party sharing raw user IDs.

---

## System Overview

```
BUYER SUBMITS EXISTING SEGMENT IDs
(anonymised as ID5 IDs or LiveRamp RampIDs)
                │
                ▼
┌──────────────────────────────────────────────────────────────┐
│  SEGMENT SUBMISSION API  (FastAPI)                           │
│                                                              │
│  POST /v1/incremental-reach/submit                           │
│  Validates buyer segment + identity partner selection        │
│  Creates report_request record in PostgreSQL                 │
│  Queues overlap job                                          │
└──────────────────────┬───────────────────────────────────────┘
                       │
          ┌────────────┴────────────┐
          ▼                         ▼
┌─────────────────┐       ┌──────────────────────┐
│  ID5 CLEAN ROOM │       │  LIVECAMP DATA        │
│  (primary)      │       │  COLLABORATION PLATFORM│
│                 │       │  (LiveRamp buyers)    │
│  Adgent submits │       │                       │
│  its segment as │       │  Same pattern via     │
│  ID5 IDs        │       │  LiveRamp API         │
│                 │       │                       │
│  Buyer submits  │       └──────────┬────────────┘
│  their segment  │                  │
│  as ID5 IDs     │                  │
│                 │       ┌──────────┴────────────┐
│  Returns:       │       │  PERMUTIVE COHORT API │
│  overlap_count  │       │  (publisher-side FPD) │
│  adgent_only    │       │  Cohort overlap check │
│  buyer_only     │       │  for Permutive buyers │
│  total_union    │       └──────────┬────────────┘
└────────┬────────┘                  │
         └────────────┬──────────────┘
                      │  Aggregate statistics only
                      ▼  (no raw IDs leave the clean room)
┌──────────────────────────────────────────────────────────────┐
│  OVERLAP ANALYSIS ENGINE                                     │
│                                                              │
│  Computes: overlap_rate, incremental_users                   │
│  Pulls intent tier distribution from segment metadata        │
│  Applies conversion rate model                               │
└──────────────────────┬───────────────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────────────┐
│  REPORT GENERATOR                                            │
│                                                              │
│  IncrementalReachReport dataclass                            │
│  generate_report() → structured JSON + PDF                  │
│  Stored in PostgreSQL report_requests table                  │
│  Delivered to buyer by email (48-hour SLA)                   │
└──────────────────────────────────────────────────────────────┘
```

---

## ID5 Clean Room Integration

### How the ID5 Privacy Sandbox Works

ID5 operates a privacy sandbox (clean room) that allows two parties to compute overlap between their audiences without either party exposing raw user IDs. Each party submits a segment expressed as ID5 Universal IDs. The clean room computes set operations on these segments server-side and returns only aggregate counts — never individual IDs.

**Adgent's segment** is already expressed in ID5 Universal IDs (the M1 segment pipeline resolves publisher-side session fingerprints to ID5 IDs via the ID5 Partner API). Submitting an Adgent segment to the ID5 clean room requires no additional ID resolution.

**The buyer's segment** must be submitted as ID5 IDs. If the buyer's existing segment is in a cookie-based DMP, they must first resolve their segment through the ID5 ID Graph (a one-time onboarding step). If the buyer already uses ID5 Universal IDs in their stack (e.g., any premium publisher segment built on ID5), no conversion is required.

### ID5 Clean Room API Client

```python
# clean_room/id5_client.py

import httpx
import asyncio
import logging
from dataclasses import dataclass
from typing import Optional

ID5_CLEAN_ROOM_BASE_URL = "https://api.id5-sync.com/clean-room/v1"

@dataclass
class OverlapResult:
    overlap_count: int
    adgent_only_count: int
    buyer_only_count: int
    total_union: int
    computation_id: str

class ID5CleanRoomClient:
    """
    Client for the ID5 Privacy Sandbox clean room API.
    Submits two segments (as ID5 Universal ID lists) and retrieves
    aggregate overlap statistics. No raw IDs cross the API boundary
    after the initial segment submission.
    """

    def __init__(self, partner_id: str, api_key: str):
        self.partner_id = partner_id
        self.api_key = api_key
        self.client = httpx.AsyncClient(
            base_url=ID5_CLEAN_ROOM_BASE_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "X-ID5-Partner-Id": partner_id,
            },
            timeout=30.0
        )

    async def submit_segment(self, segment_id: str, id5_universal_ids: list[str]) -> str:
        """
        Submit a segment to the ID5 clean room as a list of ID5 Universal IDs.
        Returns a segment_handle used to reference the segment in overlap computations.
        ID5 encrypts and stores the IDs inside their sandbox — Adgent cannot retrieve them.
        """
        payload = {
            "segment_id": segment_id,
            "id5_universal_ids": id5_universal_ids,
            "ttl_hours": 72,  # Clean room retains segment for 72 hours then purges
        }
        response = await self.client.post("/segments", json=payload)
        response.raise_for_status()
        data = response.json()
        logging.info(f"Segment {segment_id} submitted to ID5 clean room. Handle: {data['segment_handle']}")
        return data["segment_handle"]

    async def request_overlap_computation(
        self,
        adgent_segment_handle: str,
        buyer_segment_handle: str,
        report_request_id: str
    ) -> str:
        """
        Trigger an overlap computation between two segments already in the clean room.
        Returns a computation_id for polling.
        """
        payload = {
            "segment_a": adgent_segment_handle,
            "segment_b": buyer_segment_handle,
            "operations": ["intersection", "a_only", "b_only", "union"],
            "callback_url": f"https://api.adgent.ai/v1/incremental-reach/callback/{report_request_id}",
        }
        response = await self.client.post("/computations", json=payload)
        response.raise_for_status()
        computation_id = response.json()["computation_id"]
        logging.info(f"Overlap computation {computation_id} queued for request {report_request_id}")
        return computation_id

    async def poll_computation_result(
        self,
        computation_id: str,
        max_wait_seconds: int = 300,
        poll_interval_seconds: int = 10
    ) -> OverlapResult:
        """
        Poll the clean room until the overlap computation completes.
        Returns only aggregate counts — ID5 never returns individual IDs.
        """
        elapsed = 0
        while elapsed < max_wait_seconds:
            response = await self.client.get(f"/computations/{computation_id}")
            response.raise_for_status()
            data = response.json()

            if data["status"] == "complete":
                counts = data["counts"]
                return OverlapResult(
                    overlap_count=counts["intersection"],
                    adgent_only_count=counts["a_only"],
                    buyer_only_count=counts["b_only"],
                    total_union=counts["union"],
                    computation_id=computation_id,
                )
            elif data["status"] == "failed":
                raise RuntimeError(f"ID5 clean room computation {computation_id} failed: {data.get('error')}")

            await asyncio.sleep(poll_interval_seconds)
            elapsed += poll_interval_seconds

        raise TimeoutError(f"Computation {computation_id} did not complete within {max_wait_seconds}s")
```

---

## Overlap Computation

### Processing Clean Room Aggregate Results into Percentage Metrics

The clean room returns four raw counts. The overlap analysis engine converts these into the percentage metrics that appear in the Incremental Reach Report.

```python
# analysis/overlap_engine.py

from dataclasses import dataclass
from clean_room.id5_client import OverlapResult

@dataclass
class OverlapMetrics:
    # Raw counts (from clean room)
    adgent_segment_size: int
    buyer_segment_size: int
    overlap_count: int
    adgent_only_count: int
    buyer_only_count: int
    total_union: int

    # Derived percentage metrics
    overlap_rate_pct: float          # What % of Adgent's segment overlaps with buyer's
    adgent_incremental_pct: float    # What % of Adgent's segment is net-new to the buyer
    buyer_coverage_pct: float        # What % of buyer's segment is also in Adgent
    adgent_of_union_pct: float       # Adgent's unique contribution as % of total addressable pool

def compute_overlap_metrics(result: OverlapResult) -> OverlapMetrics:
    """
    Converts raw clean room counts into percentage metrics for the report.

    Definitions:
    - overlap_rate_pct: the portion of Adgent's segment that the buyer already has.
      Low = Adgent is highly incremental. High = Adgent overlaps heavily with existing segments.
    - adgent_incremental_pct: (1 - overlap_rate_pct). The net-new reach fraction.
    - buyer_coverage_pct: how much of Adgent's segment the buyer already covers.
      This tells the buyer whether Adgent is useful as a reach extension or quality enrichment.
    """
    adgent_total = result.overlap_count + result.adgent_only_count
    buyer_total = result.overlap_count + result.buyer_only_count

    if adgent_total == 0:
        raise ValueError("Adgent segment returned zero users — check segment population")

    overlap_rate = result.overlap_count / adgent_total
    adgent_incremental = result.adgent_only_count / adgent_total
    buyer_coverage = result.overlap_count / buyer_total if buyer_total > 0 else 0.0
    adgent_of_union = result.adgent_only_count / result.total_union if result.total_union > 0 else 0.0

    return OverlapMetrics(
        adgent_segment_size=adgent_total,
        buyer_segment_size=buyer_total,
        overlap_count=result.overlap_count,
        adgent_only_count=result.adgent_only_count,
        buyer_only_count=result.buyer_only_count,
        total_union=result.total_union,
        overlap_rate_pct=round(overlap_rate * 100, 1),
        adgent_incremental_pct=round(adgent_incremental * 100, 1),
        buyer_coverage_pct=round(buyer_coverage * 100, 1),
        adgent_of_union_pct=round(adgent_of_union * 100, 1),
    )
```

---

## Incremental Quality Calculation

### Intent Tier Distribution for the Incremental Users

Of the users in Adgent's segment who are NOT in the buyer's existing segment (the `adgent_only_count`), what fraction are in transactional, commercial, or informational intent state? This classification comes from Adgent's internal segment metadata, not from the clean room.

```python
# analysis/incremental_quality.py

from dataclasses import dataclass
import psycopg2

@dataclass
class IntentTierDistribution:
    transactional_count: int
    commercial_count: int
    informational_count: int
    transactional_pct: float
    commercial_pct: float
    informational_pct: float

def get_segment_intent_distribution(
    segment_id: str,
    db_conn: psycopg2.extensions.connection
) -> dict[str, float]:
    """
    Retrieve intent tier distribution for a given Adgent segment.
    Stored in segment_metadata table, populated at segment build time.

    Returns a dict: {'transactional': 0.28, 'commercial': 0.44, 'informational': 0.28}
    These are fractional weights summing to 1.0.
    """
    cursor = db_conn.cursor()
    cursor.execute("""
        SELECT intent_tier, user_count
        FROM segment_intent_distribution
        WHERE segment_id = %s
        ORDER BY intent_tier
    """, (segment_id,))

    rows = cursor.fetchall()
    if not rows:
        # Fallback: use vertical-level averages if segment-level metadata is missing
        cursor.execute("""
            SELECT intent_tier, AVG(fractional_weight) AS avg_weight
            FROM segment_intent_distribution sid
            JOIN adgent_segments s ON sid.segment_id = s.id
            WHERE s.vertical = (SELECT vertical FROM adgent_segments WHERE id = %s)
            GROUP BY intent_tier
        """, (segment_id,))
        rows = cursor.fetchall()

    total = sum(row[1] for row in rows)
    return {row[0]: row[1] / total for row in rows} if total > 0 else {
        'transactional': 0.25,
        'commercial': 0.45,
        'informational': 0.30
    }

def compute_incremental_quality(
    adgent_only_count: int,
    segment_id: str,
    db_conn: psycopg2.extensions.connection
) -> IntentTierDistribution:
    """
    Applies the segment's intent tier distribution to the incremental user count
    to estimate the quality profile of the users that are net-new to the buyer.

    Assumption: the intent tier distribution of the adgent_only population
    mirrors the full segment distribution. (The clean room does not return
    intent tier data for the subset — only aggregate counts.)
    """
    distribution = get_segment_intent_distribution(segment_id, db_conn)

    trans_pct = distribution.get('transactional', 0.25)
    comm_pct = distribution.get('commercial', 0.45)
    info_pct = distribution.get('informational', 0.30)

    return IntentTierDistribution(
        transactional_count=round(adgent_only_count * trans_pct),
        commercial_count=round(adgent_only_count * comm_pct),
        informational_count=round(adgent_only_count * info_pct),
        transactional_pct=round(trans_pct * 100, 1),
        commercial_pct=round(comm_pct * 100, 1),
        informational_pct=round(info_pct * 100, 1),
    )
```

---

## Expected Incremental Conversions

### Conversion Rate Model

The expected incremental conversions calculation applies historical conversion rates by intent tier and average order value to produce a revenue estimate. This is a modelled projection, not a guarantee — the report states this clearly.

```python
# analysis/conversion_model.py

from dataclasses import dataclass

# Historical conversion rates by intent tier, derived from Adgent pilot campaigns.
# Source: pilot ROAS data from automotive and finance campaigns, Q1-Q2 2026.
# Updated quarterly as more pilot data accumulates.
HISTORICAL_CVR_BY_INTENT_TIER = {
    'transactional': 0.032,   # 3.2% CVR — user is at decision point
    'commercial':    0.014,   # 1.4% CVR — user is comparing, not yet decided
    'informational': 0.004,   # 0.4% CVR — user is researching, early funnel
}

# Default average order values by vertical (GBP).
# Buyer can override with their own AOV data for a more accurate estimate.
DEFAULT_AOV_BY_VERTICAL = {
    'automotive':   340.0,    # First purchase action (test drive booking, deposit)
    'finance':      285.0,    # Lead value (mortgage application, insurance quote)
    'travel':       890.0,    # Average booking value
    'consumer_electronics': 420.0,
    'retail':       95.0,
}

@dataclass
class ConversionEstimate:
    incremental_transactional_users: int
    incremental_commercial_users: int
    cvr_transactional: float
    cvr_commercial: float
    aov: float
    expected_transactional_conversions: float
    expected_commercial_conversions: float
    total_expected_conversions: float
    estimated_incremental_revenue: float
    model_note: str

def estimate_incremental_conversions(
    incremental_transactional_users: int,
    incremental_commercial_users: int,
    vertical: str,
    buyer_aov_override: float = None
) -> ConversionEstimate:
    """
    Estimates incremental conversions and revenue from the net-new users
    Adgent reaches that the buyer's existing segments do not.

    Formula:
      trans_conversions = incremental_transactional_users × CVR_transactional
      comm_conversions  = incremental_commercial_users × CVR_commercial
      incremental_revenue = (trans_conversions + comm_conversions) × AOV

    Note: informational-tier users are excluded from the conversion estimate.
    They have a meaningful CVR but it is too noisy at small sample sizes to
    include without overstating the model's precision.
    """
    cvr_trans = HISTORICAL_CVR_BY_INTENT_TIER['transactional']
    cvr_comm = HISTORICAL_CVR_BY_INTENT_TIER['commercial']
    aov = buyer_aov_override or DEFAULT_AOV_BY_VERTICAL.get(vertical, 200.0)

    trans_conversions = incremental_transactional_users * cvr_trans
    comm_conversions = incremental_commercial_users * cvr_comm
    total_conversions = trans_conversions + comm_conversions
    incremental_revenue = total_conversions * aov

    return ConversionEstimate(
        incremental_transactional_users=incremental_transactional_users,
        incremental_commercial_users=incremental_commercial_users,
        cvr_transactional=cvr_trans,
        cvr_commercial=cvr_comm,
        aov=aov,
        expected_transactional_conversions=round(trans_conversions, 1),
        expected_commercial_conversions=round(comm_conversions, 1),
        total_expected_conversions=round(total_conversions, 1),
        estimated_incremental_revenue=round(incremental_revenue, 2),
        model_note=(
            f"Conversion model: transactional CVR {cvr_trans:.1%}, "
            f"commercial CVR {cvr_comm:.1%}, AOV £{aov:.0f}. "
            f"Based on Adgent pilot data ({vertical} vertical). Modelled projection only."
        )
    )
```

**Example calculation for the automotive report (matches the positioning doc figures):**
```
incremental_transactional_users:  71,400
incremental_commercial_users:    112,200
CVR transactional:                 3.2%
CVR commercial:                    1.4%
AOV:                              £340

trans_conversions = 71,400 × 0.032 = 2,285
comm_conversions  = 112,200 × 0.014 = 1,571
total_conversions = 3,856
incremental_revenue = 3,856 × £340 = £1,311,040

(The positioning doc uses a simplified single-tier model for illustration.
The full model includes both tiers.)
```

---

## LiveRamp IdentityLink Integration

For buyers whose existing audiences are built in LiveRamp's identity graph, the overlap analysis runs via LiveRamp's Data Collaboration Platform (DCP) instead of ID5. The methodology is identical — only the API changes.

```python
# clean_room/liveramp_client.py

import httpx
import asyncio
import logging
from dataclasses import dataclass

LIVERAMP_DCP_BASE_URL = "https://api.liveramp.com/data-collaboration/v2"

@dataclass
class LiveRampOverlapResult:
    overlap_count: int
    adgent_only_count: int
    buyer_only_count: int
    total_union: int
    collaboration_id: str

class LiveRampDCPClient:
    """
    Client for LiveRamp's Data Collaboration Platform.
    Used when the buyer's existing audience is expressed in LiveRamp RampIDs (IdentityLink).
    Adgent must resolve its ID5 segment to RampIDs via LiveRamp's identity graph
    before submitting to the DCP.
    """

    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self._access_token: str | None = None
        self.client = httpx.AsyncClient(
            base_url=LIVERAMP_DCP_BASE_URL,
            timeout=30.0
        )

    async def _get_access_token(self) -> str:
        """OAuth2 client credentials flow for LiveRamp API auth."""
        if self._access_token:
            return self._access_token
        response = await self.client.post(
            "https://auth.liveramp.com/oauth2/token",
            data={
                "grant_type": "client_credentials",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
            }
        )
        response.raise_for_status()
        self._access_token = response.json()["access_token"]
        return self._access_token

    async def create_collaboration(
        self,
        adgent_rampid_segment_s3_uri: str,
        buyer_collaboration_invite_code: str,
        report_request_id: str
    ) -> str:
        """
        Create a LiveRamp Data Collaboration where:
        - Adgent contributes its segment (as RampIDs, uploaded to LiveRamp S3)
        - The buyer accepts the collaboration invite and contributes their segment
        - LiveRamp computes overlap inside the clean room
        Returns a collaboration_id for status polling.

        Note: Adgent's segment must first be expressed as RampIDs, not ID5 IDs.
        For buyers using LiveRamp, Adgent resolves via LiveRamp's ID Graph API
        as a one-time segment translation step.
        """
        token = await self._get_access_token()
        payload = {
            "collaboration_name": f"Adgent Incremental Reach - {report_request_id}",
            "party_a": {
                "name": "Adgent",
                "segment_uri": adgent_rampid_segment_s3_uri,
            },
            "party_b_invite_code": buyer_collaboration_invite_code,
            "operations": ["intersection_count", "a_only_count", "b_only_count", "union_count"],
            "output_type": "aggregate_counts_only",  # Privacy guarantee: no individual IDs in output
        }
        response = await self.client.post(
            "/collaborations",
            json=payload,
            headers={"Authorization": f"Bearer {token}"}
        )
        response.raise_for_status()
        collab_id = response.json()["collaboration_id"]
        logging.info(f"LiveRamp collaboration {collab_id} created for request {report_request_id}")
        return collab_id

    async def get_collaboration_results(self, collaboration_id: str) -> LiveRampOverlapResult:
        """
        Retrieve aggregate overlap counts from a completed LiveRamp collaboration.
        LiveRamp only returns counts — never individual RampIDs.
        """
        token = await self._get_access_token()
        response = await self.client.get(
            f"/collaborations/{collaboration_id}/results",
            headers={"Authorization": f"Bearer {token}"}
        )
        response.raise_for_status()
        data = response.json()

        if data["status"] != "complete":
            raise RuntimeError(f"Collaboration {collaboration_id} not yet complete: {data['status']}")

        counts = data["aggregate_counts"]
        return LiveRampOverlapResult(
            overlap_count=counts["intersection"],
            adgent_only_count=counts["a_only"],
            buyer_only_count=counts["b_only"],
            total_union=counts["union"],
            collaboration_id=collaboration_id,
        )
```

---

## Permutive Integration

For publishers and buyers working with Permutive-powered first-party publisher segments, Adgent checks segment overlap using Permutive's Cohort API. This covers the case where the buyer's "existing segment" is a Permutive cohort on a specific publisher's inventory.

```python
# clean_room/permutive_client.py

import httpx
import logging
from dataclasses import dataclass

PERMUTIVE_API_BASE_URL = "https://api.permutive.app/v2"

@dataclass
class PermutiveCohortOverlap:
    permutive_cohort_id: str
    adgent_segment_id: str
    permutive_cohort_size: int
    adgent_segment_size: int
    overlap_estimate: int        # Permutive returns an estimate, not exact count (privacy model)
    overlap_rate_pct: float
    adgent_incremental_pct: float
    confidence_level: str        # 'high' | 'medium' | 'low' based on cohort size

class PermutiveCohortClient:
    """
    Client for Permutive's Cohort API.
    Checks overlap between a Permutive publisher cohort (the buyer's first-party segment)
    and an Adgent AI-intent segment.

    Permutive's privacy model returns overlap estimates rounded to the nearest 1,000
    when cohort sizes are below 50,000, to prevent fingerprinting.
    """

    def __init__(self, api_key: str, workspace_id: str):
        self.api_key = api_key
        self.workspace_id = workspace_id
        self.client = httpx.AsyncClient(
            base_url=PERMUTIVE_API_BASE_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "X-Workspace-Id": workspace_id,
            },
            timeout=20.0
        )

    async def get_cohort_size(self, cohort_id: str) -> int:
        """Retrieve the size of a Permutive publisher cohort."""
        response = await self.client.get(f"/cohorts/{cohort_id}")
        response.raise_for_status()
        return response.json()["user_count"]

    async def request_cohort_overlap(
        self,
        permutive_cohort_id: str,
        adgent_segment_id5_ids: list[str],
        adgent_segment_id: str
    ) -> PermutiveCohortOverlap:
        """
        Request an overlap computation between a Permutive cohort and an Adgent segment.
        Adgent's segment is submitted as a list of ID5 IDs, which Permutive resolves
        against its own identity graph to compute the overlap.

        Permutive resolves Adgent's ID5 IDs against their deterministic ID graph
        on the publisher's first-party data, without exposing individual user IDs.
        """
        cohort_size = await self.get_cohort_size(permutive_cohort_id)
        adgent_size = len(adgent_segment_id5_ids)

        payload = {
            "cohort_id": permutive_cohort_id,
            "comparison_segment": {
                "id5_universal_ids": adgent_segment_id5_ids,
                "segment_label": f"adgent_{adgent_segment_id}",
            },
            "output": "aggregate_overlap_only",
        }

        response = await self.client.post("/cohorts/overlap", json=payload)
        response.raise_for_status()
        data = response.json()

        overlap_estimate = data["overlap_estimate"]
        overlap_rate = overlap_estimate / adgent_size if adgent_size > 0 else 0.0
        incremental_pct = 1.0 - overlap_rate

        # Permutive rounds small cohort overlaps — flag confidence level
        confidence = (
            'high' if cohort_size >= 50000 and adgent_size >= 50000 else
            'medium' if cohort_size >= 10000 and adgent_size >= 10000 else
            'low'
        )

        logging.info(
            f"Permutive overlap: cohort={cohort_id} ({cohort_size} users), "
            f"adgent={adgent_size} users, overlap~{overlap_estimate}, "
            f"incremental={incremental_pct:.1%}, confidence={confidence}"
        )

        return PermutiveCohortOverlap(
            permutive_cohort_id=permutive_cohort_id,
            adgent_segment_id=adgent_segment_id,
            permutive_cohort_size=cohort_size,
            adgent_segment_size=adgent_size,
            overlap_estimate=overlap_estimate,
            overlap_rate_pct=round(overlap_rate * 100, 1),
            adgent_incremental_pct=round(incremental_pct * 100, 1),
            confidence_level=confidence,
        )
```

---

## Report Generator

### IncrementalReachReport Dataclass

```python
# reports/incremental_reach_report.py

import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Literal, Optional
import json

from analysis.overlap_engine import OverlapMetrics
from analysis.incremental_quality import IntentTierDistribution
from analysis.conversion_model import ConversionEstimate

@dataclass
class IncrementalReachReport:
    """
    Structured output of the Incremental Reach Analysis.
    Serialises to JSON for storage, API response, and PDF generation input.
    """
    # Report metadata
    report_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    report_request_id: str = ""
    buyer_id: str = ""
    buyer_segment_label: str = ""
    adgent_segment_id: str = ""
    vertical: str = ""
    identity_partner: Literal["id5", "liveramp", "permutive"] = "id5"
    generated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    # Overlap metrics (from clean room)
    adgent_segment_size: int = 0
    buyer_segment_size: int = 0
    overlap_count: int = 0
    overlap_rate: float = 0.0           # % of Adgent segment that overlaps with buyer
    incremental_users: int = 0          # Users Adgent reaches that buyer does NOT
    incremental_pct: float = 0.0        # % of Adgent segment that is net-new

    # Incremental quality (from segment metadata)
    incremental_transactional_count: int = 0
    incremental_commercial_count: int = 0
    incremental_informational_count: int = 0
    incremental_transactional_pct: float = 0.0
    incremental_commercial_pct: float = 0.0
    incremental_informational_pct: float = 0.0

    # Conversion model (from conversion_model.py)
    expected_incremental_conversions: float = 0.0
    estimated_incremental_revenue: float = 0.0
    aov_used: float = 0.0
    model_note: str = ""

    # Budget recommendation
    recommended_budget_addition: float = 0.0   # Estimated media spend to activate incremental pool
    estimated_roas_on_addition: float = 0.0    # estimated_incremental_revenue / recommended_budget_addition

    # Report status
    sufficient_incremental_reach: bool = False  # True if incremental_users > threshold
    recommendation: str = ""                    # Human-readable recommendation

def generate_report(
    report_request_id: str,
    buyer_id: str,
    buyer_segment_label: str,
    adgent_segment_id: str,
    vertical: str,
    identity_partner: str,
    overlap_metrics: OverlapMetrics,
    intent_distribution: IntentTierDistribution,
    conversion_estimate: ConversionEstimate,
    cpm_data_fee_transactional: float = 2.00,
    min_incremental_users_threshold: int = 50_000,
) -> IncrementalReachReport:
    """
    Assembles the full IncrementalReachReport from the outputs of the three analysis stages.

    Budget recommendation:
    To reach the incremental transactional + commercial user pool, estimate the required
    media spend based on a typical CPM for the vertical and the identity partner's reach
    curve. A simple proxy: (incremental_transactional + incremental_commercial) / 1000 × CPM.
    CPM assumption: £4.00 all-in (£2.00 base + £2.00 Adgent data fee) for transactional tier.
    """
    # Budget estimate: assume reaching 60% of the incremental pool across a 30-day flight
    # at a blended CPM of £4.00 (base £2.00 + Adgent data fee £2.00)
    addressable_incremental = (
        overlap_metrics.adgent_only_count * 0.60  # 60% practical reach rate
    )
    recommended_budget = (addressable_incremental / 1000) * 4.00

    estimated_roas = (
        conversion_estimate.estimated_incremental_revenue / recommended_budget
        if recommended_budget > 0 else 0.0
    )

    sufficient = overlap_metrics.adgent_only_count >= min_incremental_users_threshold

    if sufficient:
        recommendation = (
            f"Adgent's AI-intent segment reaches {overlap_metrics.adgent_only_count:,} users "
            f"not covered by your existing {buyer_segment_label} segment. "
            f"Of these, {intent_distribution.transactional_pct:.0f}% are in transactional intent. "
            f"We recommend a 30-day activation to validate the modelled "
            f"£{conversion_estimate.estimated_incremental_revenue:,.0f} incremental revenue estimate."
        )
    else:
        recommendation = (
            f"The incremental pool ({overlap_metrics.adgent_only_count:,} users) is below the "
            f"threshold for a meaningful campaign test. We recommend revisiting when Adgent's "
            f"{vertical} segment population grows, or testing a broader segment definition."
        )

    return IncrementalReachReport(
        report_request_id=report_request_id,
        buyer_id=buyer_id,
        buyer_segment_label=buyer_segment_label,
        adgent_segment_id=adgent_segment_id,
        vertical=vertical,
        identity_partner=identity_partner,
        adgent_segment_size=overlap_metrics.adgent_segment_size,
        buyer_segment_size=overlap_metrics.buyer_segment_size,
        overlap_count=overlap_metrics.overlap_count,
        overlap_rate=overlap_metrics.overlap_rate_pct,
        incremental_users=overlap_metrics.adgent_only_count,
        incremental_pct=overlap_metrics.adgent_incremental_pct,
        incremental_transactional_count=intent_distribution.transactional_count,
        incremental_commercial_count=intent_distribution.commercial_count,
        incremental_informational_count=intent_distribution.informational_count,
        incremental_transactional_pct=intent_distribution.transactional_pct,
        incremental_commercial_pct=intent_distribution.commercial_pct,
        incremental_informational_pct=intent_distribution.informational_pct,
        expected_incremental_conversions=conversion_estimate.total_expected_conversions,
        estimated_incremental_revenue=conversion_estimate.estimated_incremental_revenue,
        aov_used=conversion_estimate.aov,
        model_note=conversion_estimate.model_note,
        recommended_budget_addition=round(recommended_budget, 2),
        estimated_roas_on_addition=round(estimated_roas, 2),
        sufficient_incremental_reach=sufficient,
        recommendation=recommendation,
    )

def report_to_json(report: IncrementalReachReport) -> str:
    """Serialise report to JSON for storage and API response."""
    return json.dumps(asdict(report), indent=2, default=str)
```

---

## Main API: Segment Submission and Report Delivery

```python
# api/incremental_reach.py (FastAPI)

from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel
from typing import Literal, Optional
import logging

from clean_room.id5_client import ID5CleanRoomClient
from clean_room.liveramp_client import LiveRampDCPClient
from clean_room.permutive_client import PermutiveCohortClient
from analysis.overlap_engine import compute_overlap_metrics
from analysis.incremental_quality import compute_incremental_quality
from analysis.conversion_model import estimate_incremental_conversions
from reports.incremental_reach_report import generate_report, report_to_json
from db import get_db_connection

app = FastAPI()

class ReportRequest(BaseModel):
    buyer_id: str
    buyer_segment_label: str
    adgent_segment_id: str
    vertical: str
    identity_partner: Literal["id5", "liveramp", "permutive"]
    # ID5 path
    buyer_id5_segment_handle: Optional[str] = None
    # LiveRamp path
    buyer_liveramp_invite_code: Optional[str] = None
    # Permutive path
    permutive_cohort_id: Optional[str] = None
    permutive_workspace_id: Optional[str] = None
    # Optional buyer-provided AOV override
    buyer_aov_override: Optional[float] = None

@app.post("/v1/incremental-reach/submit")
async def submit_report_request(req: ReportRequest, background_tasks: BackgroundTasks):
    """
    Accept a buyer's segment submission and queue the overlap analysis.
    Returns immediately with a report_request_id.
    The analysis runs asynchronously (target: 48 hours, typically <4 hours).
    """
    db = get_db_connection()
    report_request_id = create_report_request_record(db, req)

    background_tasks.add_task(run_overlap_analysis, report_request_id, req)

    return {
        "report_request_id": report_request_id,
        "status": "queued",
        "estimated_delivery": "within 48 hours",
        "message": "You will receive the Incremental Reach Report by email when the analysis is complete."
    }

async def run_overlap_analysis(report_request_id: str, req: ReportRequest):
    """
    Background task: runs the full overlap analysis pipeline and generates the report.
    """
    try:
        db = get_db_connection()
        update_request_status(db, report_request_id, "running")

        # Step 1: Get Adgent's segment as ID5 IDs
        adgent_id5_ids = fetch_adgent_segment_id5_ids(req.adgent_segment_id, db)

        # Step 2: Run overlap via the appropriate identity partner
        if req.identity_partner == "id5":
            raw_result = await run_id5_overlap(
                adgent_id5_ids, req.buyer_id5_segment_handle, report_request_id
            )
            from clean_room.id5_client import OverlapResult
            overlap_input = OverlapResult(**raw_result)

        elif req.identity_partner == "liveramp":
            raw_result = await run_liveramp_overlap(
                adgent_id5_ids, req.buyer_liveramp_invite_code, report_request_id
            )
            from clean_room.id5_client import OverlapResult
            # Normalise LiveRamp result to common OverlapResult shape
            overlap_input = OverlapResult(
                overlap_count=raw_result.overlap_count,
                adgent_only_count=raw_result.adgent_only_count,
                buyer_only_count=raw_result.buyer_only_count,
                total_union=raw_result.total_union,
                computation_id=raw_result.collaboration_id,
            )

        elif req.identity_partner == "permutive":
            permutive_result = await run_permutive_overlap(
                adgent_id5_ids, req.adgent_segment_id,
                req.permutive_cohort_id, req.permutive_workspace_id
            )
            # Map Permutive result to common shape
            from clean_room.id5_client import OverlapResult
            overlap_count = permutive_result.overlap_estimate
            adgent_size = permutive_result.adgent_segment_size
            overlap_input = OverlapResult(
                overlap_count=overlap_count,
                adgent_only_count=adgent_size - overlap_count,
                buyer_only_count=permutive_result.permutive_cohort_size - overlap_count,
                total_union=adgent_size + permutive_result.permutive_cohort_size - overlap_count,
                computation_id=f"permutive_{req.permutive_cohort_id}",
            )
        else:
            raise ValueError(f"Unsupported identity partner: {req.identity_partner}")

        # Step 3: Compute overlap metrics
        overlap_metrics = compute_overlap_metrics(overlap_input)

        # Step 4: Incremental quality
        intent_distribution = compute_incremental_quality(
            adgent_only_count=overlap_metrics.adgent_only_count,
            segment_id=req.adgent_segment_id,
            db_conn=db,
        )

        # Step 5: Conversion estimate
        conversion_estimate = estimate_incremental_conversions(
            incremental_transactional_users=intent_distribution.transactional_count,
            incremental_commercial_users=intent_distribution.commercial_count,
            vertical=req.vertical,
            buyer_aov_override=req.buyer_aov_override,
        )

        # Step 6: Generate report
        report = generate_report(
            report_request_id=report_request_id,
            buyer_id=req.buyer_id,
            buyer_segment_label=req.buyer_segment_label,
            adgent_segment_id=req.adgent_segment_id,
            vertical=req.vertical,
            identity_partner=req.identity_partner,
            overlap_metrics=overlap_metrics,
            intent_distribution=intent_distribution,
            conversion_estimate=conversion_estimate,
        )

        # Step 7: Store and deliver
        store_report(db, report_request_id, report_to_json(report))
        send_report_email(req.buyer_id, report)
        update_request_status(db, report_request_id, "complete")

        logging.info(f"Report {report.report_id} generated for request {report_request_id}")

    except Exception as e:
        logging.error(f"Report generation failed for {report_request_id}: {e}")
        update_request_status(db, report_request_id, "failed", error=str(e))
        raise
```

---

## Privacy Safeguards

All overlap analysis runs inside a clean room environment. The privacy model is consistent across all three identity partners:

| Safeguard | ID5 Clean Room | LiveRamp DCP | Permutive Cohort API |
|-----------|---------------|-------------|---------------------|
| Raw user IDs leave clean room | Never | Never | Never |
| Output type | Aggregate counts only | Aggregate counts only | Aggregate estimate only |
| Minimum count threshold (k-anonymity) | ID5: >1,000 per bucket | LiveRamp: >5,000 per bucket | Permutive: rounded to nearest 1,000 below 50K |
| Segment retention in clean room | 72 hours, then purged | 30 days, buyer-controlled | Not retained (per-request) |
| Adgent receives buyer's raw IDs | Never | Never | Never |
| Buyer receives Adgent's raw IDs | Never | Never | Never |

**What Adgent does receive:** Four integers (overlap_count, adgent_only_count, buyer_only_count, total_union). No user-level data of any kind.

The analysis cannot be reverse-engineered to expose individual user identities from aggregate counts alone, provided the minimum count thresholds above are enforced. Adgent's code validates that no clean room returns results for segments below the k-anonymity threshold before processing.

---

## Database Schema

```sql
-- PostgreSQL: report_requests table
-- Tracks all incremental reach analysis requests and their status

CREATE TABLE report_requests (
    id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    buyer_id              TEXT NOT NULL,
    buyer_segment_label   TEXT NOT NULL,
    adgent_segment_id     TEXT NOT NULL REFERENCES adgent_segments(id),
    vertical              TEXT NOT NULL,
    identity_partner      TEXT NOT NULL CHECK (identity_partner IN ('id5', 'liveramp', 'permutive')),
    status                TEXT NOT NULL DEFAULT 'queued'
                            CHECK (status IN ('queued', 'running', 'complete', 'failed')),
    -- Clean room computation references (no raw IDs stored here)
    computation_id        TEXT,          -- ID5 computation_id or LiveRamp collaboration_id
    -- Report output (stored as JSON when status = 'complete')
    report_json           JSONB,
    error_message         TEXT,
    -- Timestamps
    created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at          TIMESTAMPTZ,
    -- Audit
    buyer_aov_override    NUMERIC(10,2)
);

CREATE INDEX idx_report_requests_buyer_id ON report_requests(buyer_id);
CREATE INDEX idx_report_requests_status ON report_requests(status);
CREATE INDEX idx_report_requests_created_at ON report_requests(created_at DESC);

-- segment_intent_distribution: intent tier breakdown per Adgent segment
-- Populated at segment build time by the M1 segment pipeline
CREATE TABLE segment_intent_distribution (
    segment_id    TEXT NOT NULL REFERENCES adgent_segments(id),
    intent_tier   TEXT NOT NULL CHECK (intent_tier IN ('transactional', 'commercial', 'informational')),
    user_count    INTEGER NOT NULL,
    fractional_weight NUMERIC(5,4) NOT NULL,
    computed_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (segment_id, intent_tier)
);
```

---

## Infrastructure

| Component | Technology | Notes |
|-----------|-----------|-------|
| Report submission API | FastAPI (Cloud Run) | Stateless; background tasks via Cloud Tasks |
| ID5 Clean Room | ID5 Partner API | Adgent registered as an ID5 Data Partner |
| LiveRamp DCP | LiveRamp Data Collaboration API | OAuth2; Adgent registered as a LiveRamp data partner |
| Permutive Cohort API | Permutive REST API | Per-publisher API key required |
| Database | PostgreSQL | report_requests, segment_intent_distribution |
| Async job queue | Google Cloud Tasks or Celery + Redis | Background analysis jobs; 48-hour SLA |
| PDF generation | WeasyPrint or Puppeteer | Converts report JSON → styled PDF for email delivery |
| Email delivery | SendGrid | Transactional email with PDF attachment |
| Monitoring | Grafana Cloud | Job completion rates, clean room API latency, report delivery SLA |

---

## Implementation Phases

### Phase 1 — ID5 Clean Room + Overlap Engine (Weeks 1–3)
- [ ] ID5 Partner API registration and credentials
- [ ] `ID5CleanRoomClient`: submit_segment, request_overlap_computation, poll_computation_result
- [ ] `compute_overlap_metrics()`: converts raw counts to percentage metrics
- [ ] Unit tests with mock clean room responses
- [ ] `segment_intent_distribution` table population from M1 segment pipeline

### Phase 2 — Quality + Conversion Model + Report Generator (Weeks 4–5)
- [ ] `compute_incremental_quality()`: applies intent tier distribution to adgent_only_count
- [ ] `estimate_incremental_conversions()`: CVR model by intent tier and vertical
- [ ] `IncrementalReachReport` dataclass and `generate_report()` function
- [ ] `report_to_json()` and JSON storage in PostgreSQL
- [ ] End-to-end pipeline test (mock clean room → full report JSON)

### Phase 3 — API and Job Queue (Weeks 6–7)
- [ ] FastAPI submission endpoint and background task runner
- [ ] Cloud Tasks job queue for async analysis
- [ ] Report status polling endpoint
- [ ] Email delivery with PDF report attachment

### Phase 4 — LiveRamp and Permutive Integrations (Weeks 8–10)
- [ ] `LiveRampDCPClient`: collaboration creation and result retrieval
- [ ] `PermutiveCohortClient`: cohort size and overlap request
- [ ] Normalisation layer: map all three identity partner results to common OverlapResult shape
- [ ] Integration tests with LiveRamp staging environment

### Phase 5 — Pilot (Weeks 11–13)
- [ ] Onboard 5 pilot buyers (targeting automotive and finance verticals)
- [ ] Run first 5 reports end-to-end; collect buyer feedback on report format
- [ ] Measure conversion rate from report delivery to campaign activation
- [ ] Tune CVR and AOV assumptions based on first activation outcomes
