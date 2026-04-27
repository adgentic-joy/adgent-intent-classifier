# Real-Time AI Trend Activation — Technical Implementation

> **For:** Data Scientist / AI Engineer
> **Goal:** Build a real-time AI query velocity monitoring system that detects topic spikes within 2 hours of onset and automatically triggers campaign actions via The Trade Desk and DV360 APIs before the trend appears in Google Trends data.

---

## System Overview

```
AI ENGINE QUERY STREAM
(ChatGPT, Gemini, Perplexity, Claude — sampled via partnership / crawl)
              │
              ▼
┌─────────────────────────────────────────────────────────────┐
│  KAFKA CONSUMER — query_velocity_stream                     │
│                                                             │
│  Topic: adgent.query_events                                 │
│  Partition: by vertical (finance, travel, automotive...)    │
│  Throughput: ~50K events/min across all verticals           │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────┐
│  VELOCITY CALCULATOR                                         │
│                                                             │
│  Redis sliding window counters (1h, 6h, 24h)               │
│  per vertical × topic combination                           │
│  Publishes velocity_update events every 60 seconds          │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────┐
│  THRESHOLD MONITOR (TrendMonitor)                            │
│                                                             │
│  Compares current velocity to rolling 24h baseline          │
│  velocity_multiplier_trigger = 2.0x (configurable)          │
│  sustained_minutes = 30 (must hold to avoid false fires)    │
│  Emits TrendEvent when threshold is crossed                 │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────┐
│  CAMPAIGN ACTION DISPATCHER                                  │
│                                                             │
│  Reads advertiser config (YAML per advertiser)              │
│  Routes to correct DSP API based on integration type        │
│  Applies: bid multiplier / budget reallocation /            │
│           creative swap / publisher whitelist update        │
│  Logs all actions to campaign_actions_log                   │
└──────────────────┬──────────────────────────────────────────┘
                   │
         ┌─────────┴─────────┐
         ▼                   ▼
┌──────────────────┐ ┌────────────────────┐
│  TTD API         │ │  DV360 API          │
│  Bid adjustment  │ │  IO budget modifier │
│  (Advertiser v3) │ │  (audience bid mod) │
└──────────────────┘ └────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────┐
│  ALERT SYSTEM                                               │
│                                                             │
│  Slack webhook → campaign manager channel                   │
│  Email → SendGrid → campaign manager                        │
│  Payload: velocity stats, threshold context,                │
│           actions taken, dashboard link                     │
└─────────────────────────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────┐
│  CLICKHOUSE — historical trend store                        │
│                                                             │
│  query_velocity (time-series, partitioned by vertical)      │
│  trend_events (one row per detected trend)                  │
│  campaign_actions_log (all DSP actions taken)               │
│  Used for: baseline recalibration, case study reporting     │
└─────────────────────────────────────────────────────────────┘
```

---

## Data Schema

### `query_velocity` table (ClickHouse — time-series)

```sql
CREATE TABLE query_velocity
(
    ts            DateTime,          -- truncated to minute
    vertical      LowCardinality(String),  -- 'finance', 'travel', 'automotive'
    topic         String,            -- 'fixed_rate_mortgage', 'flights_to_spain'
    query_count   UInt32,            -- queries in this 1-minute bucket
    engine        LowCardinality(String),  -- 'chatgpt', 'gemini', 'perplexity', 'all'
    date          Date MATERIALIZED toDate(ts)
)
ENGINE = MergeTree()
PARTITION BY (vertical, date)
ORDER BY (vertical, topic, ts)
TTL date + INTERVAL 90 DAY;
```

### `trend_events` table (ClickHouse)

```sql
CREATE TABLE trend_events
(
    event_id          UUID DEFAULT generateUUIDv4(),
    detected_at       DateTime,
    vertical          LowCardinality(String),
    topic             String,
    velocity_current  Float32,   -- queries/hour at detection time
    velocity_baseline Float32,   -- 24h rolling average
    velocity_ratio    Float32,   -- current / baseline
    sustained_minutes UInt16,    -- how long threshold was held before firing
    peak_velocity     Float32,   -- max velocity observed during event
    resolved_at       Nullable(DateTime),  -- when velocity returned to baseline
    status            LowCardinality(String)  -- 'active', 'resolved', 'rolled_back'
)
ENGINE = MergeTree()
ORDER BY (vertical, detected_at)
TTL toDate(detected_at) + INTERVAL 180 DAY;
```

### `campaign_actions_log` table (ClickHouse)

```sql
CREATE TABLE campaign_actions_log
(
    action_id         UUID DEFAULT generateUUIDv4(),
    event_id          UUID,
    advertiser_id     String,
    dsp               LowCardinality(String),  -- 'ttd', 'dv360'
    action_type       LowCardinality(String),  -- 'bid_multiplier', 'budget_realloc',
                                               --  'creative_swap', 'whitelist_update', 'rollback'
    campaign_id       String,
    params_before     String,   -- JSON: state before action
    params_after      String,   -- JSON: state after action
    api_response_code UInt16,
    executed_at       DateTime,
    executed_by       LowCardinality(String),  -- 'auto' or campaign manager email
    rollback_at       Nullable(DateTime)
)
ENGINE = MergeTree()
ORDER BY (advertiser_id, executed_at);
```

---

## Query Velocity Calculator

### Redis Sliding Window Approach

Each vertical × topic combination maintains three sliding window counters in Redis using sorted sets. The score is the Unix timestamp; the member is a unique query identifier. Window counts are derived by ranging the sorted set over the relevant time interval.

```python
# velocity_calculator.py

import redis
import time
from dataclasses import dataclass
from typing import Optional

r = redis.Redis(host='redis-host', port=6379, decode_responses=True)

WINDOWS = {
    '1h':  3600,
    '6h':  21600,
    '24h': 86400,
}

def record_query(vertical: str, topic: str, query_id: str) -> None:
    """
    Add a query event to the sliding window sorted sets for this vertical/topic.
    Called by the Kafka consumer for each ingested query event.
    """
    now = time.time()
    pipe = r.pipeline(transaction=False)

    for window_name, window_seconds in WINDOWS.items():
        key = f"velocity:{vertical}:{topic}:{window_name}"
        # Add event with timestamp as score
        pipe.zadd(key, {query_id: now})
        # Expire old events outside the window
        pipe.zremrangebyscore(key, 0, now - window_seconds)
        # Keep key from persisting indefinitely if topic goes quiet
        pipe.expire(key, window_seconds + 300)

    pipe.execute()


def get_velocity(vertical: str, topic: str) -> dict:
    """
    Return query counts for each sliding window.
    Returns queries-per-hour normalised values for comparison.
    """
    now = time.time()
    result = {}

    for window_name, window_seconds in WINDOWS.items():
        key = f"velocity:{vertical}:{topic}:{window_name}"
        count = r.zcount(key, now - window_seconds, now)
        # Normalise to queries-per-hour for consistent comparison
        result[window_name] = {
            'count': count,
            'per_hour': round((count / window_seconds) * 3600, 1)
        }

    return result


def get_baseline(vertical: str, topic: str) -> float:
    """
    24-hour rolling average queries-per-hour.
    Used as denominator for velocity ratio calculation.
    """
    velocity = get_velocity(vertical, topic)
    return velocity['24h']['per_hour']
```

### ClickHouse Materialized View (for historical baseline recalibration)

```sql
-- Runs nightly to recalibrate per-topic baselines used by TrendMonitor
-- Stored in Redis as: baseline:{vertical}:{topic}

CREATE MATERIALIZED VIEW mv_topic_baseline
ENGINE = AggregatingMergeTree()
PARTITION BY toYYYYMM(date)
ORDER BY (vertical, topic, date)
AS
SELECT
    vertical,
    topic,
    date,
    avgState(query_count * 60) AS baseline_qph_state,  -- queries per hour
    maxState(query_count * 60) AS peak_qph_state
FROM query_velocity
WHERE ts >= now() - INTERVAL 28 DAY
GROUP BY vertical, topic, date;
```

---

## Threshold Monitor (TrendMonitor)

```python
# trend_monitor.py

import time
import logging
from dataclasses import dataclass, field
from typing import Optional, Dict
from enum import Enum

logger = logging.getLogger(__name__)


class TrendStatus(Enum):
    INACTIVE = "inactive"
    BUILDING  = "building"   # threshold crossed but not yet sustained
    ACTIVE    = "active"     # sustained — trend event fired
    RESOLVING = "resolving"  # velocity declining — decay in progress
    RESOLVED  = "resolved"


@dataclass
class TrendState:
    vertical: str
    topic: str
    status: TrendStatus = TrendStatus.INACTIVE
    threshold_crossed_at: Optional[float] = None   # Unix ts when first crossed
    event_fired_at: Optional[float] = None          # Unix ts when TrendEvent emitted
    peak_velocity: float = 0.0
    current_velocity: float = 0.0
    baseline_velocity: float = 0.0


@dataclass
class TrendEvent:
    event_id: str
    vertical: str
    topic: str
    detected_at: float
    velocity_current: float
    velocity_baseline: float
    velocity_ratio: float
    sustained_minutes: int


class TrendMonitor:
    """
    Monitors query velocity for a single vertical/topic combination.
    Emits a TrendEvent when velocity exceeds threshold and is sustained.
    """

    def __init__(
        self,
        vertical: str,
        topic: str,
        velocity_multiplier_trigger: float = 2.0,
        sustained_minutes: int = 30,
    ):
        self.vertical = vertical
        self.topic = topic
        self.velocity_multiplier_trigger = velocity_multiplier_trigger
        self.sustained_seconds = sustained_minutes * 60
        self.state = TrendState(vertical=vertical, topic=topic)

    def update(self, current_velocity: float, baseline_velocity: float) -> Optional[TrendEvent]:
        """
        Called every 60 seconds by the velocity calculator.
        Returns a TrendEvent if the trend has crossed threshold and sustained.
        Returns None otherwise.
        """
        now = time.time()
        self.state.current_velocity = current_velocity
        self.state.baseline_velocity = baseline_velocity
        self.state.peak_velocity = max(self.state.peak_velocity, current_velocity)

        if baseline_velocity == 0:
            return None  # Cannot compute ratio without a baseline

        ratio = current_velocity / baseline_velocity
        threshold_met = ratio >= self.velocity_multiplier_trigger

        if threshold_met:
            if self.state.status == TrendStatus.INACTIVE:
                # First time crossing threshold — begin sustained window
                self.state.status = TrendStatus.BUILDING
                self.state.threshold_crossed_at = now
                logger.info(
                    f"Trend building: {self.vertical}/{self.topic} "
                    f"velocity ratio {ratio:.2f}x — waiting {self.sustained_seconds//60}m to confirm"
                )
                return None

            elif self.state.status == TrendStatus.BUILDING:
                elapsed = now - self.state.threshold_crossed_at
                if elapsed >= self.sustained_seconds:
                    # Threshold sustained — fire the event
                    self.state.status = TrendStatus.ACTIVE
                    self.state.event_fired_at = now
                    sustained_minutes = int(elapsed // 60)

                    import uuid
                    event = TrendEvent(
                        event_id=str(uuid.uuid4()),
                        vertical=self.vertical,
                        topic=self.topic,
                        detected_at=now,
                        velocity_current=current_velocity,
                        velocity_baseline=baseline_velocity,
                        velocity_ratio=ratio,
                        sustained_minutes=sustained_minutes,
                    )
                    logger.warning(
                        f"TREND EVENT FIRED: {self.vertical}/{self.topic} "
                        f"at {ratio:.2f}x baseline (sustained {sustained_minutes}m)"
                    )
                    return event

        else:
            # Threshold not met — reset if we were building
            if self.state.status == TrendStatus.BUILDING:
                logger.info(
                    f"Trend aborted (threshold not sustained): {self.vertical}/{self.topic}"
                )
                self.state.status = TrendStatus.INACTIVE
                self.state.threshold_crossed_at = None

        return None

    def is_active(self) -> bool:
        return self.state.status == TrendStatus.ACTIVE

    def resolve(self) -> None:
        """Call when velocity returns to baseline. Begins decay phase."""
        self.state.status = TrendStatus.RESOLVING
        self.state.peak_velocity = 0.0
        self.state.threshold_crossed_at = None
```

---

## Campaign Action Dispatcher

### Configuration YAML (per advertiser)

```yaml
# config/advertisers/finance_brand_uk.yaml

advertiser_id: "fin_brand_001"
name: "UK Finance Brand — Mortgage Division"
dsp: "ttd"                          # or 'dv360'
ttd_advertiser_id: "ttd_adv_abc123"
dv360_advertiser_id: null

verticals:
  - vertical: "finance"
    topics:
      - "fixed_rate_mortgage"
      - "mortgage_rates_uk"
      - "best_savings_account"
    thresholds:
      velocity_multiplier_trigger: 2.0
      sustained_minutes: 30

    campaign_actions:
      bid_multiplier:
        enabled: true
        campaign_ids:
          - "ttd_camp_001"
          - "ttd_camp_002"
        multiplier: 2.5              # raise bids to 2.5x baseline
        max_multiplier: 5.0          # hard cap — never exceed 5x regardless of config
        mode: "auto"                 # 'auto' or 'alert_only'

      budget_reallocation:
        enabled: true
        source_campaign_ids:
          - "ttd_camp_003"           # low-priority campaign to pull from
        target_campaign_ids:
          - "ttd_camp_001"
        max_daily_reallocation_pct: 30   # max 30% of daily budget can be shifted

      creative_swap:
        enabled: true
        campaign_id: "ttd_camp_001"
        surge_creative_id: "cr_highintent_mortgage_v2"
        revert_on_resolve: true

      publisher_whitelist_update:
        enabled: false               # disabled — requires manual review

    alerts:
      slack_webhook: "https://hooks.slack.com/services/xxx/yyy/zzz"
      slack_channel: "#campaign-alerts-finance"
      email:
        - "campaigns@finbrand.co.uk"
        - "joy@adgent.ai"
      mode: "always"                 # 'always', 'action_taken_only', 'never'

safeguards:
  max_bid_multiplier: 5.0
  max_daily_budget_uplift_pct: 200   # total daily spend can never exceed 3x original
  rollback_on_ctr_drop_pct: 30       # roll back if CTR falls > 30% post-activation
  human_in_the_loop: false           # if true, alerts fire but no API calls are made
```

### CampaignAction Dataclass and Dispatcher

```python
# campaign_dispatcher.py

from dataclasses import dataclass, field
from typing import Optional, List
from enum import Enum
import logging
import httpx
import asyncio

logger = logging.getLogger(__name__)


class ActionType(Enum):
    BID_MULTIPLIER        = "bid_multiplier"
    BUDGET_REALLOCATION   = "budget_realloc"
    CREATIVE_SWAP         = "creative_swap"
    WHITELIST_UPDATE      = "whitelist_update"
    ROLLBACK              = "rollback"


@dataclass
class CampaignAction:
    action_type: ActionType
    advertiser_id: str
    campaign_id: str
    dsp: str                           # 'ttd' or 'dv360'
    event_id: str
    params: dict = field(default_factory=dict)
    executed_by: str = "auto"


class CampaignActionDispatcher:

    def __init__(self, ttd_api_key: str, dv360_credentials: dict):
        self.ttd_api_key = ttd_api_key
        self.dv360_credentials = dv360_credentials

    async def dispatch(self, action: CampaignAction) -> dict:
        """
        Route action to the correct DSP API.
        Returns API response or raises on failure.
        """
        if action.dsp == "ttd":
            return await self._ttd_dispatch(action)
        elif action.dsp == "dv360":
            return await self._dv360_dispatch(action)
        else:
            raise ValueError(f"Unknown DSP: {action.dsp}")

    # ------------------------------------------------------------------
    # The Trade Desk — Campaign Bid Adjustment
    # ------------------------------------------------------------------

    async def _ttd_dispatch(self, action: CampaignAction) -> dict:
        if action.action_type == ActionType.BID_MULTIPLIER:
            return await self._ttd_set_bid_multiplier(
                ttd_advertiser_id=action.params['ttd_advertiser_id'],
                campaign_id=action.campaign_id,
                multiplier=action.params['multiplier'],
            )
        elif action.action_type == ActionType.BUDGET_REALLOCATION:
            return await self._ttd_reallocate_budget(
                source_campaign_id=action.params['source_campaign_id'],
                target_campaign_id=action.campaign_id,
                shift_pct=action.params['shift_pct'],
                ttd_advertiser_id=action.params['ttd_advertiser_id'],
            )
        elif action.action_type == ActionType.ROLLBACK:
            return await self._ttd_set_bid_multiplier(
                ttd_advertiser_id=action.params['ttd_advertiser_id'],
                campaign_id=action.campaign_id,
                multiplier=1.0,  # restore to baseline
            )

    async def _ttd_set_bid_multiplier(
        self,
        ttd_advertiser_id: str,
        campaign_id: str,
        multiplier: float,
    ) -> dict:
        """
        The Trade Desk Advertiser API v3 — update bid factor on a campaign.
        TTD applies the bid_factor as a multiplier on the campaign's base bid.
        """
        url = f"https://api.thetradedesk.com/v3/adgroup/{campaign_id}"
        headers = {
            "TTD-Auth": self.ttd_api_key,
            "Content-Type": "application/json",
        }
        # TTD uses BidAdjustments on the AdGroup level
        payload = {
            "AdGroupId": campaign_id,
            "BidAdjustments": {
                "DefaultBidAdjustment": round(multiplier, 4)
            }
        }

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.put(url, json=payload, headers=headers)
            response.raise_for_status()
            result = response.json()
            logger.info(
                f"TTD bid multiplier set: campaign={campaign_id} "
                f"multiplier={multiplier}x — response={result.get('AdGroupId')}"
            )
            return result

    async def _ttd_reallocate_budget(
        self,
        source_campaign_id: str,
        target_campaign_id: str,
        shift_pct: float,
        ttd_advertiser_id: str,
    ) -> dict:
        """
        Pull budget from source campaign and add to target campaign.
        Uses TTD Campaign API to adjust daily budget caps.
        """
        # Step 1: Get current budgets
        async with httpx.AsyncClient(timeout=10.0) as client:
            headers = {"TTD-Auth": self.ttd_api_key}

            source_resp = await client.get(
                f"https://api.thetradedesk.com/v3/campaign/{source_campaign_id}",
                headers=headers
            )
            source_resp.raise_for_status()
            source_data = source_resp.json()

            target_resp = await client.get(
                f"https://api.thetradedesk.com/v3/campaign/{target_campaign_id}",
                headers=headers
            )
            target_resp.raise_for_status()
            target_data = target_resp.json()

            source_budget = source_data['DailyBudgetInAdvertiserCurrency']
            target_budget = target_data['DailyBudgetInAdvertiserCurrency']
            shift_amount = round(source_budget * (shift_pct / 100), 2)

            new_source_budget = round(source_budget - shift_amount, 2)
            new_target_budget = round(target_budget + shift_amount, 2)

            # Step 2: Update both campaigns
            for camp_id, new_budget in [
                (source_campaign_id, new_source_budget),
                (target_campaign_id, new_target_budget)
            ]:
                resp = await client.put(
                    f"https://api.thetradedesk.com/v3/campaign/{camp_id}",
                    json={"CampaignId": camp_id, "DailyBudgetInAdvertiserCurrency": new_budget},
                    headers={**headers, "Content-Type": "application/json"}
                )
                resp.raise_for_status()

            logger.info(
                f"TTD budget reallocated: {source_campaign_id} "
                f"£{source_budget}→£{new_source_budget} | "
                f"{target_campaign_id} £{target_budget}→£{new_target_budget}"
            )
            return {
                "source_campaign_id": source_campaign_id,
                "target_campaign_id": target_campaign_id,
                "shift_amount": shift_amount,
            }

    # ------------------------------------------------------------------
    # DV360 — Insertion Order Budget Modification
    # ------------------------------------------------------------------

    async def _dv360_dispatch(self, action: CampaignAction) -> dict:
        if action.action_type == ActionType.BID_MULTIPLIER:
            return await self._dv360_set_audience_bid_modifier(
                advertiser_id=action.params['dv360_advertiser_id'],
                insertion_order_id=action.campaign_id,
                multiplier=action.params['multiplier'],
            )
        elif action.action_type == ActionType.BUDGET_REALLOCATION:
            return await self._dv360_modify_io_budget(
                advertiser_id=action.params['dv360_advertiser_id'],
                insertion_order_id=action.campaign_id,
                new_budget_amount=action.params['new_budget_amount'],
            )
        elif action.action_type == ActionType.ROLLBACK:
            return await self._dv360_set_audience_bid_modifier(
                advertiser_id=action.params['dv360_advertiser_id'],
                insertion_order_id=action.campaign_id,
                multiplier=1.0,
            )

    async def _dv360_set_audience_bid_modifier(
        self,
        advertiser_id: str,
        insertion_order_id: str,
        multiplier: float,
    ) -> dict:
        """
        DV360 Display & Video 360 API v2 — set bid modifier on an insertion order.
        Uses audienceBidModifier on the IO's bidStrategy.
        """
        url = (
            f"https://displayvideo.googleapis.com/v2/"
            f"advertisers/{advertiser_id}/insertionOrders/{insertion_order_id}"
        )
        # DV360 bid modifier is expressed as a percentage adjustment:
        # multiplier 2.5 → bidModifier 150 (i.e., +150% = 2.5x)
        bid_modifier_pct = int((multiplier - 1.0) * 100)

        payload = {
            "bidStrategy": {
                "fixedBid": {
                    "bidAmountMicros": None  # keep existing; only adjust modifier
                },
                "bidModifiers": [
                    {
                        "audienceBidModifier": bid_modifier_pct,
                        "modifier": bid_modifier_pct
                    }
                ]
            }
        }

        # DV360 uses OAuth2 — credentials injected from dv360_credentials
        access_token = await self._get_dv360_token()
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.patch(
                url,
                json=payload,
                headers=headers,
                params={"updateMask": "bidStrategy"}
            )
            response.raise_for_status()
            result = response.json()
            logger.info(
                f"DV360 bid modifier set: IO={insertion_order_id} "
                f"modifier={bid_modifier_pct}% ({multiplier}x)"
            )
            return result

    async def _dv360_modify_io_budget(
        self,
        advertiser_id: str,
        insertion_order_id: str,
        new_budget_amount: float,
    ) -> dict:
        """
        DV360 API — update the budget segments on an insertion order.
        """
        url = (
            f"https://displayvideo.googleapis.com/v2/"
            f"advertisers/{advertiser_id}/insertionOrders/{insertion_order_id}"
        )
        # Budget in micros (1 GBP = 1,000,000 micros)
        budget_micros = int(new_budget_amount * 1_000_000)
        payload = {
            "budget": {
                "budgetUnit": "BUDGET_UNIT_CURRENCY",
                "budgetSegments": [
                    {"budgetAmountMicros": str(budget_micros)}
                ]
            }
        }

        access_token = await self._get_dv360_token()
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.patch(
                url,
                json=payload,
                headers=headers,
                params={"updateMask": "budget"}
            )
            response.raise_for_status()
            return response.json()

    async def _get_dv360_token(self) -> str:
        """OAuth2 service account token for DV360 API."""
        import google.oauth2.service_account as sa
        import google.auth.transport.requests as ga_requests

        credentials = sa.Credentials.from_service_account_info(
            self.dv360_credentials,
            scopes=["https://www.googleapis.com/auth/display-video"]
        )
        request = ga_requests.Request()
        credentials.refresh(request)
        return credentials.token
```

---

## Velocity Decay Function

When a trend recedes below baseline, the bid multiplier is not abruptly reset to 1.0x. It decays gradually over 4 hours using a linear decay function — avoiding a sudden CPM cliff that could distort campaign performance reporting.

```python
# velocity_decay.py

import time
from typing import Optional


def compute_decay_multiplier(
    peak_multiplier: float,
    decay_start_time: float,
    decay_duration_hours: float = 4.0,
    floor_multiplier: float = 1.0,
) -> float:
    """
    Linear decay from peak_multiplier back to floor_multiplier over decay_duration_hours.
    Called every 60 seconds during the RESOLVING phase.

    Args:
        peak_multiplier:      The bid multiplier that was active at peak (e.g. 2.5)
        decay_start_time:     Unix timestamp when decay began (trend resolved)
        decay_duration_hours: Total decay window in hours (default: 4)
        floor_multiplier:     Target multiplier to decay toward (default: 1.0 = baseline)

    Returns:
        Current multiplier at this point in the decay curve.
    """
    elapsed_seconds = time.time() - decay_start_time
    total_seconds = decay_duration_hours * 3600

    if elapsed_seconds >= total_seconds:
        return floor_multiplier  # decay complete

    progress = elapsed_seconds / total_seconds  # 0.0 → 1.0
    current = peak_multiplier - (progress * (peak_multiplier - floor_multiplier))
    return round(max(current, floor_multiplier), 4)


class DecayManager:
    """
    Manages the decay phase for a given campaign after a trend resolves.
    Yields the next multiplier value each time tick() is called.
    """

    def __init__(
        self,
        campaign_id: str,
        peak_multiplier: float,
        decay_duration_hours: float = 4.0,
    ):
        self.campaign_id = campaign_id
        self.peak_multiplier = peak_multiplier
        self.decay_duration_hours = decay_duration_hours
        self.decay_start_time = time.time()
        self.complete = False

    def tick(self) -> Optional[float]:
        """
        Returns the current multiplier, or None if decay is complete.
        """
        current = compute_decay_multiplier(
            peak_multiplier=self.peak_multiplier,
            decay_start_time=self.decay_start_time,
            decay_duration_hours=self.decay_duration_hours,
        )
        if current <= 1.0001:  # floating point tolerance
            self.complete = True
            return None
        return current

# Example decay trajectory for peak_multiplier=2.5, decay_duration=4h:
#
# t=0h:   2.50x  (trend resolved — decay begins)
# t=1h:   2.13x
# t=2h:   1.75x
# t=3h:   1.38x
# t=4h:   1.00x  (decay complete — baseline restored)
```

---

## Alert System (Slack)

```python
# alert_system.py

import httpx
import asyncio
import logging
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class TrendAlert:
    event_id: str
    vertical: str
    topic: str
    velocity_current: float    # queries/hour
    velocity_baseline: float   # queries/hour
    velocity_ratio: float
    actions_taken: List[str]
    dashboard_url: str
    advertiser_name: str
    mode: str                  # 'auto' or 'alert_only'


def format_slack_message(alert: TrendAlert) -> dict:
    """
    Returns a Slack Block Kit message payload.
    """
    action_lines = "\n".join([f"• {a}" for a in alert.actions_taken]) or "• None (alert-only mode)"
    mode_note = (
        "Campaign actions executed automatically."
        if alert.mode == "auto"
        else "Alert-only mode — no campaign actions taken. Review and act manually."
    )
    color = "#F59E0B"  # amber — trend active

    return {
        "attachments": [
            {
                "color": color,
                "blocks": [
                    {
                        "type": "header",
                        "text": {
                            "type": "plain_text",
                            "text": f"Trend Detected: {alert.topic.replace('_', ' ').title()}",
                        }
                    },
                    {
                        "type": "section",
                        "fields": [
                            {
                                "type": "mrkdwn",
                                "text": f"*Vertical:*\n{alert.vertical.title()}"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Advertiser:*\n{alert.advertiser_name}"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Current velocity:*\n{alert.velocity_current:.0f} queries/hour"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Baseline:*\n{alert.velocity_baseline:.0f} queries/hour"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Velocity ratio:*\n*{alert.velocity_ratio:.1f}x* baseline"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Detected at:*\n{datetime.utcnow().strftime('%H:%M UTC')}"
                            },
                        ]
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*Campaign actions taken:*\n{action_lines}"
                        }
                    },
                    {
                        "type": "context",
                        "elements": [
                            {
                                "type": "mrkdwn",
                                "text": f"_{mode_note}_"
                            }
                        ]
                    },
                    {
                        "type": "actions",
                        "elements": [
                            {
                                "type": "button",
                                "text": {"type": "plain_text", "text": "View Dashboard"},
                                "url": alert.dashboard_url,
                                "style": "primary"
                            },
                            {
                                "type": "button",
                                "text": {"type": "plain_text", "text": "Roll Back Actions"},
                                "url": f"{alert.dashboard_url}/rollback/{alert.event_id}",
                                "style": "danger"
                            }
                        ]
                    }
                ]
            }
        ]
    }


async def send_slack_alert(webhook_url: str, alert: TrendAlert) -> bool:
    payload = format_slack_message(alert)
    async with httpx.AsyncClient(timeout=5.0) as client:
        try:
            response = await client.post(webhook_url, json=payload)
            response.raise_for_status()
            return True
        except Exception as e:
            logger.error(f"Slack alert failed: {e}")
            return False
```

**Example Slack message output:**

```
┌─────────────────────────────────────────────────────────┐
│ 🔸 Trend Detected: Fixed Rate Mortgage                  │
├─────────────────────────────────────────────────────────┤
│ Vertical:          Finance                              │
│ Advertiser:        UK Finance Brand — Mortgage Division │
│ Current velocity:  847 queries/hour                     │
│ Baseline:          368 queries/hour                     │
│ Velocity ratio:    2.3x baseline                        │
│ Detected at:       10:22 UTC                            │
├─────────────────────────────────────────────────────────┤
│ Campaign actions taken:                                 │
│ • TTD bid multiplier raised to 2.5x (ttd_camp_001)      │
│ • TTD bid multiplier raised to 2.5x (ttd_camp_002)      │
│ • Budget reallocated: £840 shifted from ttd_camp_003    │
│   to ttd_camp_001                                       │
│ • Creative swap triggered: cr_highintent_mortgage_v2    │
├─────────────────────────────────────────────────────────┤
│ Campaign actions executed automatically.                │
├─────────────────────────────────────────────────────────┤
│  [ View Dashboard ]          [ Roll Back Actions ]      │
└─────────────────────────────────────────────────────────┘
```

---

## Safeguards

```python
# safeguards.py

from dataclasses import dataclass
from typing import Optional
import logging

logger = logging.getLogger(__name__)


@dataclass
class SafeguardConfig:
    max_bid_multiplier: float = 5.0         # hard cap — never exceed 5x
    max_daily_budget_uplift_pct: float = 200 # daily spend cap: 3x original daily budget
    rollback_on_ctr_drop_pct: float = 30.0  # rollback if CTR drops > 30% post-activation
    human_in_the_loop: bool = False          # if True: alerts only, no API calls


class SafeguardStack:

    def __init__(self, config: SafeguardConfig):
        self.config = config

    def validate_multiplier(self, requested_multiplier: float) -> float:
        """
        Clamp the bid multiplier to the configured maximum.
        Never allows exceeding 5x regardless of advertiser config.
        """
        clamped = min(requested_multiplier, self.config.max_bid_multiplier)
        if clamped < requested_multiplier:
            logger.warning(
                f"Bid multiplier clamped from {requested_multiplier}x "
                f"to {clamped}x (max cap)"
            )
        return clamped

    def validate_budget_shift(
        self,
        original_daily_budget: float,
        current_daily_spend: float,
        proposed_additional_budget: float,
    ) -> float:
        """
        Ensure total daily spend does not exceed the configured uplift cap.
        Returns the permitted additional budget (may be less than proposed).
        """
        max_daily_spend = original_daily_budget * (1 + self.config.max_daily_budget_uplift_pct / 100)
        remaining_headroom = max(0.0, max_daily_spend - current_daily_spend)
        permitted = min(proposed_additional_budget, remaining_headroom)

        if permitted < proposed_additional_budget:
            logger.warning(
                f"Budget uplift capped: proposed £{proposed_additional_budget:.2f}, "
                f"permitted £{permitted:.2f} (daily budget protection)"
            )
        return permitted

    def check_ctr_rollback(
        self,
        ctr_before_activation: float,
        ctr_post_activation: float,
        event_id: str,
    ) -> bool:
        """
        Returns True if a rollback should be triggered (CTR drop > threshold).
        """
        if ctr_before_activation == 0:
            return False

        drop_pct = ((ctr_before_activation - ctr_post_activation) / ctr_before_activation) * 100
        if drop_pct > self.config.rollback_on_ctr_drop_pct:
            logger.warning(
                f"CTR DROP ROLLBACK TRIGGERED: event_id={event_id} "
                f"CTR before={ctr_before_activation:.3%} "
                f"after={ctr_post_activation:.3%} "
                f"drop={drop_pct:.1f}%"
            )
            return True
        return False

    def is_action_permitted(self) -> bool:
        """
        If human_in_the_loop is True, no automated campaign actions are executed.
        Only alerts fire.
        """
        if self.config.human_in_the_loop:
            logger.info("Human-in-the-loop mode: alert fired, no campaign actions taken.")
            return False
        return True
```

---

## FastAPI Webhook Endpoint (Campaign Action Trigger)

```python
# api/trend_webhook.py
# External systems (or Adgent's own scheduler) can trigger campaign actions
# via this webhook — useful for manual overrides and custom integrations.

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import logging

app = FastAPI()
logger = logging.getLogger(__name__)


class TrendWebhookPayload(BaseModel):
    advertiser_id: str
    vertical: str
    topic: str
    action: str                    # 'activate', 'deactivate', 'rollback'
    override_multiplier: Optional[float] = None
    triggered_by: Optional[str] = "webhook"


@app.post("/v1/trend/activate")
async def activate_trend(payload: TrendWebhookPayload, request: Request):
    """
    Manually trigger a campaign activation for a given trend.
    Used for: pre-scheduled event activation, manual overrides, testing.
    """
    logger.info(f"Webhook activation: advertiser={payload.advertiser_id} action={payload.action}")

    try:
        config = await load_advertiser_config(payload.advertiser_id)
        safeguards = SafeguardStack(SafeguardConfig(**config.get('safeguards', {})))

        if not safeguards.is_action_permitted():
            return JSONResponse({"status": "alert_only", "message": "Human-in-the-loop mode active"})

        multiplier = payload.override_multiplier or config['verticals'][0]['campaign_actions']['bid_multiplier']['multiplier']
        safe_multiplier = safeguards.validate_multiplier(multiplier)

        # Dispatch to DSP
        dispatcher = CampaignActionDispatcher(
            ttd_api_key=config['ttd_api_key'],
            dv360_credentials=config.get('dv360_credentials', {})
        )

        actions_taken = []
        for vertical_cfg in config['verticals']:
            if vertical_cfg['vertical'] == payload.vertical:
                for campaign_id in vertical_cfg['campaign_actions']['bid_multiplier']['campaign_ids']:
                    action = CampaignAction(
                        action_type=ActionType.BID_MULTIPLIER,
                        advertiser_id=payload.advertiser_id,
                        campaign_id=campaign_id,
                        dsp=config['dsp'],
                        event_id=f"webhook_{payload.advertiser_id}_{payload.topic}",
                        params={
                            'ttd_advertiser_id': config.get('ttd_advertiser_id'),
                            'dv360_advertiser_id': config.get('dv360_advertiser_id'),
                            'multiplier': safe_multiplier,
                        },
                        executed_by=payload.triggered_by or "webhook"
                    )
                    result = await dispatcher.dispatch(action)
                    actions_taken.append(f"bid_multiplier:{campaign_id}:{safe_multiplier}x")

        return JSONResponse({
            "status": "activated",
            "actions_taken": actions_taken,
            "multiplier_applied": safe_multiplier,
        })

    except Exception as e:
        logger.error(f"Webhook activation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

---

## Infrastructure

| Component | Technology | Role |
|-----------|-----------|------|
| Query stream ingestion | Kafka (MSK or Confluent Cloud) | High-throughput query event stream; partitioned by vertical |
| Velocity counters | Redis 7.x (ElastiCache) | Sliding window sorted sets; sub-ms reads; 24h TTL |
| Historical trend data | ClickHouse Cloud | Time-series velocity tables; trend event log; campaign action log |
| Trend monitor service | Python (asyncio) | Polls Redis velocity every 60s; manages TrendMonitor state per topic |
| Campaign dispatcher | Python (asyncio + httpx) | Async DSP API calls; concurrent action dispatch |
| Alert system | Python + httpx | Slack webhook + SendGrid email; fire-and-forget async |
| Webhook API | FastAPI (Cloud Run) | Inbound manual triggers; rollback endpoint |
| Config store | YAML files + S3 | Per-advertiser trend configs; versioned |
| Monitoring | Grafana Cloud | Velocity charts, threshold events, API latency, action log |

**Latency targets:**

| Step | Target | Notes |
|------|--------|-------|
| Kafka → Redis velocity update | < 5 seconds | Rolling 1-min bucket; near-real-time |
| Threshold detection cycle | 60 seconds | TrendMonitor polls velocity every 60s |
| Trend event → DSP API call | < 2 minutes | Async dispatch immediately on event |
| Trend event → Slack alert | < 30 seconds | Fire-and-forget; not on critical path |
| End-to-end: query spike → campaign live | < 15 minutes | Includes 30-minute sustained window |

**Key safeguard:** The 30-minute sustained window is the primary false-positive filter. A spike that does not hold for 30 consecutive minutes does not trigger campaign actions. This prevents reacting to momentary noise while still being 45–60x faster than the 48-72h Google Trends lag.
