# M4 — AI Intent Bid Automation Library: Technical Implementation

> **For:** Data Scientist / AI Engineer
> **Goal:** Design and build the bid rule engine, signal connector, DSP script generators, and deployment infrastructure for the Adgent Bid Automation Library.

---

## System Overview

```
┌──────────────────────────────────────────────────────────────────┐
│  ADGENT SIGNAL LAYER                                             │
│                                                                  │
│  Signal API  →  intent_tier, acs_score, velocity_index           │
│                 per impression URL (sub-50ms p99)                │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│  BID FACTOR CONNECTOR                                            │
│                                                                  │
│  Authenticates DSP webhook → pulls impression context            │
│  Calls Signal API with impression URL → hydrates signal inputs   │
│  Passes inputs to Rule Engine                                    │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│  RULE ENGINE (Python)                                            │
│                                                                  │
│  BidRule base class → concrete rule implementations              │
│  Rule configuration loaded from JSON parameter file              │
│  compute_multiplier(inputs) → float                              │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│  SCRIPT GENERATOR                                                │
│                                                                  │
│  to_ttd_script()   → JavaScript (TTD custom bidding format)      │
│  to_dv360_script() → JavaScript (DV360 custom bidding format)    │
│  Embeds rule parameters + signal API endpoint into script        │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────┐
│  CAMPAIGN DEPLOYMENT                                             │
│                                                                  │
│  Dashboard: one-click deploy to linked TTD / DV360 account       │
│  GitHub: raw scripts downloadable for manual upload              │
│  rule_performance_log: tracks ROAS vs baseline per rule          │
└──────────────────────────────────────────────────────────────────┘
```

---

## Data Requirements

### Signal API Response Format

At bid time, the generated DSP script calls the Adgent Signal API with the current impression's URL. The API returns the full signal bundle for that URL.

**Request:**
```
GET https://api.adgent.ai/v1/signal?url=https%3A%2F%2Fwww.autocar.co.uk%2Fcar-news%2Fbest-electric-cars
Authorization: Bearer {ADGENT_API_KEY}
```

**Response (JSON):**
```json
{
  "url": "https://www.autocar.co.uk/car-news/best-electric-cars",
  "domain": "autocar.co.uk",
  "intent_tier": "commercial",
  "intent_confidence": 0.91,
  "acs_score": 74.3,
  "acs_components": {
    "freq": 82.0,
    "position": 71.5,
    "breadth": 68.0,
    "intent": 79.0,
    "engines": 66.7,
    "recency": 88.5,
    "cocite": 61.0
  },
  "velocity_index": 1.42,
  "velocity_direction": "rising",
  "category": "Automotive",
  "engines_citing": ["chatgpt", "gemini", "perplexity"],
  "last_cited_hours_ago": 3,
  "computed_at": "2026-04-23T01:00:00Z"
}
```

**Signal field reference:**

| Field | Type | Description |
|-------|------|-------------|
| `intent_tier` | ENUM | `transactional`, `commercial`, `informational`, `navigational` |
| `intent_confidence` | FLOAT 0–1 | Classifier confidence for intent_tier assignment |
| `acs_score` | FLOAT 0–100 | AI Citability Score for this URL (from nightly batch) |
| `velocity_index` | FLOAT | Query velocity ratio: current 7-day vs 30-day baseline. 1.0 = flat; >1.0 = rising |
| `velocity_direction` | ENUM | `rising`, `flat`, `declining` |
| `engines_citing` | LIST[str] | AI engines that cited this URL in the scoring window |

---

## BidRule Base Class

All rules in the library extend a common `BidRule` abstract base class. This enforces the interface contract: every rule must declare its inputs, compute a multiplier, and generate valid DSP scripts.

```python
# adgent_bid_library/base.py

from abc import ABC, abstractmethod
from typing import Any
import json


class BidRule(ABC):
    """
    Abstract base class for all Adgent bid automation rules.

    Subclasses must implement:
      - get_inputs()         → list of signal field names the rule reads
      - compute_multiplier() → float multiplier applied to base bid
      - to_ttd_script()      → valid TTD custom bidding JavaScript string
      - to_dv360_script()    → valid DV360 custom bidding JavaScript string
    """

    def __init__(self, config: dict):
        self.config = config
        self._validate_config(config)

    @abstractmethod
    def get_inputs(self) -> list[str]:
        """Return the list of signal fields this rule requires from the Signal API."""
        ...

    @abstractmethod
    def compute_multiplier(self, inputs: dict[str, Any]) -> float:
        """
        Given a dict of signal values (keyed by field names from get_inputs()),
        return a bid multiplier as a float.

        Contract:
          - Must return a value >= 0.0
          - Should return 1.0 (no adjustment) when inputs are missing or ambiguous
          - Must not raise on missing keys — handle gracefully with defaults
        """
        ...

    @abstractmethod
    def to_ttd_script(self) -> str:
        """Generate a valid TTD custom bidding JavaScript script string."""
        ...

    @abstractmethod
    def to_dv360_script(self) -> str:
        """Generate a valid DV360 custom bidding JavaScript script string."""
        ...

    def _validate_config(self, config: dict) -> None:
        """Subclasses override to enforce required config keys."""
        pass

    def describe(self) -> dict:
        """Return a human-readable description of the rule and its config."""
        return {
            "rule": self.__class__.__name__,
            "inputs": self.get_inputs(),
            "config": self.config,
        }
```

---

## Rule Implementations

### Rule 1: IntentTierMultiplierRule

The simplest and most widely applicable rule. Reads `intent_tier` from the signal and returns a configured multiplier for each tier. No maths required — pure lookup.

```python
# adgent_bid_library/rules/intent_tier.py

from adgent_bid_library.base import BidRule
from typing import Any

DEFAULT_MULTIPLIERS = {
    "transactional": 3.5,
    "commercial":    2.0,
    "informational": 1.0,
    "navigational":  0.8,
}

class IntentTierMultiplierRule(BidRule):
    """
    Rule 1: AI Intent Tier Multiplier

    Multiplies bids by a configurable factor per intent tier.
    Transactional-intent impressions bid highest; navigational bid lowest.

    Expected ROAS lift: +28–38% vs flat tCPA/ROAS baseline (pilot data, automotive).
    """

    def _validate_config(self, config: dict) -> None:
        assert "intent_multipliers" in config, "Config must include 'intent_multipliers' dict"
        assert "max_multiplier" in config, "Config must include 'max_multiplier' cap"

    def get_inputs(self) -> list[str]:
        return ["intent_tier", "intent_confidence"]

    def compute_multiplier(self, inputs: dict[str, Any]) -> float:
        intent_tier = inputs.get("intent_tier")
        confidence  = inputs.get("intent_confidence", 1.0)

        if intent_tier is None:
            return 1.0  # no signal → no adjustment

        base_multiplier = self.config["intent_multipliers"].get(intent_tier, 1.0)

        # Scale multiplier by classifier confidence: low-confidence signals bid less aggressively
        adjusted = 1.0 + (base_multiplier - 1.0) * confidence

        return min(adjusted, self.config["max_multiplier"])

    def to_ttd_script(self) -> str:
        multipliers = self.config["intent_multipliers"]
        max_mult    = self.config["max_multiplier"]
        api_key     = self.config.get("api_key_placeholder", "YOUR_ADGENT_API_KEY")

        return f"""
// Adgent Bid Automation Library — Rule 1: Intent Tier Multiplier
// TTD Custom Bidding Script — auto-generated, do not edit manually
// Config: {multipliers}

const ADGENT_API = "https://api.adgent.ai/v1/signal";
const API_KEY    = "{api_key}";
const MAX_MULT   = {max_mult};

const INTENT_MULTIPLIERS = {json.dumps(multipliers)};

function adjustBid(bidRequest) {{
  const impressionUrl = bidRequest.referrerUrl || "";
  if (!impressionUrl) return bidRequest.bidPrice;

  try {{
    const response = fetch(
      ADGENT_API + "?url=" + encodeURIComponent(impressionUrl),
      {{ headers: {{ "Authorization": "Bearer " + API_KEY }} }}
    );
    const signal = response.json();

    const intentTier  = signal.intent_tier  || "informational";
    const confidence  = signal.intent_confidence || 1.0;
    const baseMult    = INTENT_MULTIPLIERS[intentTier] || 1.0;
    const adjusted    = 1.0 + (baseMult - 1.0) * confidence;
    const multiplier  = Math.min(adjusted, MAX_MULT);

    return bidRequest.bidPrice * multiplier;
  }} catch (e) {{
    // Signal API unavailable — return unmodified bid
    return bidRequest.bidPrice;
  }}
}}
""".strip()

    def to_dv360_script(self) -> str:
        multipliers = self.config["intent_multipliers"]
        max_mult    = self.config["max_multiplier"]
        api_key     = self.config.get("api_key_placeholder", "YOUR_ADGENT_API_KEY")

        return f"""
// Adgent Bid Automation Library — Rule 1: Intent Tier Multiplier
// DV360 Custom Bidding Script — auto-generated, do not edit manually

const ADGENT_API = "https://api.adgent.ai/v1/signal";
const API_KEY    = "{api_key}";
const MAX_MULT   = {max_mult};

const INTENT_MULTIPLIERS = {json.dumps(multipliers)};

function bidCpmAdjustment(bidResponse) {{
  const pageUrl = bidResponse.pageUrl || "";
  if (!pageUrl) return 1.0;

  try {{
    const resp   = UrlFetchApp.fetch(
      ADGENT_API + "?url=" + encodeURIComponent(pageUrl),
      {{ headers: {{ Authorization: "Bearer " + API_KEY }} }}
    );
    const signal = JSON.parse(resp.getContentText());

    const intentTier = signal.intent_tier || "informational";
    const confidence = signal.intent_confidence || 1.0;
    const baseMult   = INTENT_MULTIPLIERS[intentTier] || 1.0;
    const adjusted   = 1.0 + (baseMult - 1.0) * confidence;

    return Math.min(adjusted, MAX_MULT);
  }} catch (e) {{
    return 1.0;
  }}
}}
""".strip()
```

---

### Rule 2: ACSWeightedBiddingRule

Weights bids proportionally to the ACS score of the impression URL. Higher-quality AI-cited pages receive higher bids. Operates independently of intent tier — can be stacked with Rule 1 or used standalone.

```python
# adgent_bid_library/rules/acs_weighted.py

from adgent_bid_library.base import BidRule
from typing import Any

class ACSWeightedBiddingRule(BidRule):
    """
    Rule 2: ACS-Weighted Bidding

    Scales bids proportionally to the ACS score of the impression URL.
    ACS 100 → max_multiplier; ACS 0 → floor_multiplier.

    Expected ROAS lift: +15–22% vs flat baseline (pilot data, finance vertical).
    """

    def _validate_config(self, config: dict) -> None:
        assert "max_multiplier"   in config, "Config must include 'max_multiplier'"
        assert "floor_multiplier" in config, "Config must include 'floor_multiplier'"
        assert "acs_threshold"    in config, "Config must include 'acs_threshold' (min ACS to apply rule)"

    def get_inputs(self) -> list[str]:
        return ["acs_score"]

    def compute_multiplier(self, inputs: dict[str, Any]) -> float:
        acs_score = inputs.get("acs_score")

        if acs_score is None:
            return 1.0  # no ACS data → no adjustment

        if acs_score < self.config["acs_threshold"]:
            return self.config["floor_multiplier"]

        max_mult   = self.config["max_multiplier"]
        floor_mult = self.config["floor_multiplier"]

        # Linear interpolation between floor and max across 0–100 ACS range
        normalised  = acs_score / 100.0
        multiplier  = floor_mult + (max_mult - floor_mult) * normalised

        return round(multiplier, 3)

    def to_ttd_script(self) -> str:
        max_mult    = self.config["max_multiplier"]
        floor_mult  = self.config["floor_multiplier"]
        threshold   = self.config["acs_threshold"]
        api_key     = self.config.get("api_key_placeholder", "YOUR_ADGENT_API_KEY")

        return f"""
// Adgent Bid Automation Library — Rule 2: ACS-Weighted Bidding
// TTD Custom Bidding Script — auto-generated

const ADGENT_API   = "https://api.adgent.ai/v1/signal";
const API_KEY      = "{api_key}";
const MAX_MULT     = {max_mult};
const FLOOR_MULT   = {floor_mult};
const ACS_THRESH   = {threshold};

function adjustBid(bidRequest) {{
  const impressionUrl = bidRequest.referrerUrl || "";
  if (!impressionUrl) return bidRequest.bidPrice;

  try {{
    const response = fetch(
      ADGENT_API + "?url=" + encodeURIComponent(impressionUrl),
      {{ headers: {{ "Authorization": "Bearer " + API_KEY }} }}
    );
    const signal   = response.json();
    const acsScore = signal.acs_score;

    if (acsScore === undefined || acsScore === null) return bidRequest.bidPrice;
    if (acsScore < ACS_THRESH) return bidRequest.bidPrice * FLOOR_MULT;

    const normalised = acsScore / 100.0;
    const multiplier = FLOOR_MULT + (MAX_MULT - FLOOR_MULT) * normalised;

    return bidRequest.bidPrice * multiplier;
  }} catch (e) {{
    return bidRequest.bidPrice;
  }}
}}
""".strip()

    def to_dv360_script(self) -> str:
        max_mult   = self.config["max_multiplier"]
        floor_mult = self.config["floor_multiplier"]
        threshold  = self.config["acs_threshold"]
        api_key    = self.config.get("api_key_placeholder", "YOUR_ADGENT_API_KEY")

        return f"""
// Adgent Bid Automation Library — Rule 2: ACS-Weighted Bidding
// DV360 Custom Bidding Script — auto-generated

const ADGENT_API = "https://api.adgent.ai/v1/signal";
const API_KEY    = "{api_key}";
const MAX_MULT   = {max_mult};
const FLOOR_MULT = {floor_mult};
const ACS_THRESH = {threshold};

function bidCpmAdjustment(bidResponse) {{
  const pageUrl = bidResponse.pageUrl || "";
  if (!pageUrl) return 1.0;

  try {{
    const resp     = UrlFetchApp.fetch(
      ADGENT_API + "?url=" + encodeURIComponent(pageUrl),
      {{ headers: {{ Authorization: "Bearer " + API_KEY }} }}
    );
    const signal   = JSON.parse(resp.getContentText());
    const acsScore = signal.acs_score;

    if (acsScore === undefined || acsScore === null) return 1.0;
    if (acsScore < ACS_THRESH) return FLOOR_MULT;

    const normalised = acsScore / 100.0;
    return FLOOR_MULT + (MAX_MULT - FLOOR_MULT) * normalised;
  }} catch (e) {{
    return 1.0;
  }}
}}
""".strip()
```

---

### Rule 5: CompositeBidRule

The most powerful rule in the library. Combines `intent_tier`, `acs_score`, and `velocity_index` into a single normalised composite multiplier. Each component is independently weighted and configurable. This is the rule buyers graduate to after validating Rule 1 or Rule 2.

```python
# adgent_bid_library/rules/composite.py

from adgent_bid_library.base import BidRule
from typing import Any

INTENT_SCORES = {
    "transactional": 1.0,
    "commercial":    0.75,
    "informational": 0.40,
    "navigational":  0.25,
}

class CompositeBidRule(BidRule):
    """
    Rule 5: Composite Intent Score Bid

    Combines intent_tier + acs_score + velocity_index into a single normalised
    bid multiplier. Each component is independently weighted (weights sum to 1.0).

    Composite score C = (w_intent * intent_score) + (w_acs * acs_norm) + (w_vel * vel_norm)
    Multiplier = floor + (max - floor) * C

    Expected ROAS lift: +40–55% vs flat baseline (pilot data, automotive + finance).
    """

    def _validate_config(self, config: dict) -> None:
        required = ["weight_intent", "weight_acs", "weight_velocity",
                    "max_multiplier", "floor_multiplier", "velocity_baseline"]
        for key in required:
            assert key in config, f"Config must include '{key}'"
        weight_sum = config["weight_intent"] + config["weight_acs"] + config["weight_velocity"]
        assert abs(weight_sum - 1.0) < 0.01, f"Weights must sum to 1.0 (got {weight_sum})"

    def get_inputs(self) -> list[str]:
        return ["intent_tier", "intent_confidence", "acs_score", "velocity_index"]

    def compute_multiplier(self, inputs: dict[str, Any]) -> float:
        intent_tier  = inputs.get("intent_tier", "informational")
        confidence   = inputs.get("intent_confidence", 0.5)
        acs_score    = inputs.get("acs_score", 50.0)   # default: category average
        velocity_idx = inputs.get("velocity_index", 1.0)

        # Component 1: Intent score (0–1), confidence-adjusted
        raw_intent   = INTENT_SCORES.get(intent_tier, 0.4)
        intent_score = raw_intent * confidence

        # Component 2: ACS normalised to 0–1
        acs_norm = min(max(acs_score / 100.0, 0.0), 1.0)

        # Component 3: Velocity normalised. Baseline = 1.0; cap at 2.0 (100% above baseline)
        baseline     = self.config["velocity_baseline"]  # typically 1.0
        vel_norm     = min(max((velocity_idx - baseline) / baseline + 0.5, 0.0), 1.0)
        # velocity_idx == baseline → vel_norm = 0.5 (neutral)
        # velocity_idx == 2x      → vel_norm = 1.0 (maximum boost)
        # velocity_idx == 0       → vel_norm = 0.0 (no boost)

        composite = (
            self.config["weight_intent"]   * intent_score +
            self.config["weight_acs"]      * acs_norm +
            self.config["weight_velocity"] * vel_norm
        )

        floor_mult = self.config["floor_multiplier"]
        max_mult   = self.config["max_multiplier"]
        multiplier = floor_mult + (max_mult - floor_mult) * composite

        return round(multiplier, 4)

    def to_ttd_script(self) -> str:
        cfg     = self.config
        api_key = cfg.get("api_key_placeholder", "YOUR_ADGENT_API_KEY")

        return f"""
// Adgent Bid Automation Library — Rule 5: Composite Intent Score Bid
// TTD Custom Bidding Script — auto-generated
// Weights: intent={cfg['weight_intent']} acs={cfg['weight_acs']} velocity={cfg['weight_velocity']}

const ADGENT_API = "https://api.adgent.ai/v1/signal";
const API_KEY    = "{api_key}";

const CONFIG = {{
  weightIntent:  {cfg['weight_intent']},
  weightAcs:     {cfg['weight_acs']},
  weightVelocity:{cfg['weight_velocity']},
  maxMult:       {cfg['max_multiplier']},
  floorMult:     {cfg['floor_multiplier']},
  velBaseline:   {cfg['velocity_baseline']},
}};

const INTENT_SCORES = {{ transactional: 1.0, commercial: 0.75, informational: 0.40, navigational: 0.25 }};

function adjustBid(bidRequest) {{
  const impressionUrl = bidRequest.referrerUrl || "";
  if (!impressionUrl) return bidRequest.bidPrice;

  try {{
    const response = fetch(
      ADGENT_API + "?url=" + encodeURIComponent(impressionUrl),
      {{ headers: {{ "Authorization": "Bearer " + API_KEY }} }}
    );
    const s = response.json();

    const intentScore = (INTENT_SCORES[s.intent_tier] || 0.4) * (s.intent_confidence || 0.5);
    const acsNorm     = Math.min(Math.max((s.acs_score || 50) / 100, 0), 1);
    const velRaw      = (s.velocity_index || CONFIG.velBaseline);
    const velNorm     = Math.min(Math.max((velRaw - CONFIG.velBaseline) / CONFIG.velBaseline + 0.5, 0), 1);

    const composite   = CONFIG.weightIntent * intentScore
                      + CONFIG.weightAcs     * acsNorm
                      + CONFIG.weightVelocity * velNorm;
    const multiplier  = CONFIG.floorMult + (CONFIG.maxMult - CONFIG.floorMult) * composite;

    return bidRequest.bidPrice * multiplier;
  }} catch (e) {{
    return bidRequest.bidPrice;
  }}
}}
""".strip()

    def to_dv360_script(self) -> str:
        cfg     = self.config
        api_key = cfg.get("api_key_placeholder", "YOUR_ADGENT_API_KEY")

        return f"""
// Adgent Bid Automation Library — Rule 5: Composite Intent Score Bid
// DV360 Custom Bidding Script — auto-generated

const ADGENT_API = "https://api.adgent.ai/v1/signal";
const API_KEY    = "{api_key}";

const CONFIG = {{
  weightIntent:  {cfg['weight_intent']},
  weightAcs:     {cfg['weight_acs']},
  weightVelocity:{cfg['weight_velocity']},
  maxMult:       {cfg['max_multiplier']},
  floorMult:     {cfg['floor_multiplier']},
  velBaseline:   {cfg['velocity_baseline']},
}};

const INTENT_SCORES = {{ transactional: 1.0, commercial: 0.75, informational: 0.40, navigational: 0.25 }};

function bidCpmAdjustment(bidResponse) {{
  const pageUrl = bidResponse.pageUrl || "";
  if (!pageUrl) return 1.0;

  try {{
    const resp = UrlFetchApp.fetch(
      ADGENT_API + "?url=" + encodeURIComponent(pageUrl),
      {{ headers: {{ Authorization: "Bearer " + API_KEY }} }}
    );
    const s = JSON.parse(resp.getContentText());

    const intentScore = (INTENT_SCORES[s.intent_tier] || 0.4) * (s.intent_confidence || 0.5);
    const acsNorm     = Math.min(Math.max((s.acs_score || 50) / 100, 0), 1);
    const velRaw      = (s.velocity_index || CONFIG.velBaseline);
    const velNorm     = Math.min(Math.max((velRaw - CONFIG.velBaseline) / CONFIG.velBaseline + 0.5, 0), 1);

    const composite   = CONFIG.weightIntent * intentScore
                      + CONFIG.weightAcs     * acsNorm
                      + CONFIG.weightVelocity * velNorm;

    return CONFIG.floorMult + (CONFIG.maxMult - CONFIG.floorMult) * composite;
  }} catch (e) {{
    return 1.0;
  }}
}}
""".strip()
```

---

## Rule Configuration: JSON Schema

Every rule is parameterised via a JSON config file. This is what a buyer edits in the dashboard — no code required.

**Rule 1 — Intent Tier Multiplier (automotive vertical defaults):**
```json
{
  "rule": "IntentTierMultiplierRule",
  "version": "1.0.0",
  "description": "Bid higher on transactional-intent AI-cited impressions",
  "api_key_placeholder": "YOUR_ADGENT_API_KEY",
  "intent_multipliers": {
    "transactional": 3.5,
    "commercial":    2.0,
    "informational": 1.0,
    "navigational":  0.7
  },
  "max_multiplier": 4.0
}
```

**Rule 2 — ACS-Weighted Bidding (finance vertical defaults):**
```json
{
  "rule": "ACSWeightedBiddingRule",
  "version": "1.0.0",
  "description": "Bid higher on premium AI-cited publisher pages",
  "api_key_placeholder": "YOUR_ADGENT_API_KEY",
  "max_multiplier": 3.0,
  "floor_multiplier": 0.5,
  "acs_threshold": 20.0
}
```

**Rule 5 — Composite Intent Score (cross-vertical, balanced weights):**
```json
{
  "rule": "CompositeBidRule",
  "version": "1.0.0",
  "description": "Full composite: intent tier + ACS + velocity",
  "api_key_placeholder": "YOUR_ADGENT_API_KEY",
  "weight_intent":   0.50,
  "weight_acs":      0.30,
  "weight_velocity": 0.20,
  "max_multiplier":  4.5,
  "floor_multiplier": 0.6,
  "velocity_baseline": 1.0
}
```

---

## Script Generator: Usage Example

The script generator is invoked server-side when a buyer clicks "Deploy" in the dashboard, or can be run locally from the GitHub repo:

```python
# generate_script.py

import json
from adgent_bid_library.rules.intent_tier import IntentTierMultiplierRule
from adgent_bid_library.rules.acs_weighted import ACSWeightedBiddingRule
from adgent_bid_library.rules.composite import CompositeBidRule

# Load config from JSON
with open("configs/rule1_automotive.json") as f:
    config = json.load(f)

# Instantiate rule
rule = IntentTierMultiplierRule(config)

# Generate TTD script
ttd_script = rule.to_ttd_script()
with open("output/rule1_ttd.js", "w") as f:
    f.write(ttd_script)

# Generate DV360 script
dv360_script = rule.to_dv360_script()
with open("output/rule1_dv360.js", "w") as f:
    f.write(dv360_script)

print(f"Scripts generated for rule: {rule.describe()['rule']}")
print(f"Inputs required: {rule.get_inputs()}")
```

**Sample generated TTD script (Rule 1, automotive config):**
```javascript
// Adgent Bid Automation Library — Rule 1: Intent Tier Multiplier
// TTD Custom Bidding Script — auto-generated, do not edit manually
// Config: {"transactional": 3.5, "commercial": 2.0, "informational": 1.0, "navigational": 0.7}

const ADGENT_API = "https://api.adgent.ai/v1/signal";
const API_KEY    = "YOUR_ADGENT_API_KEY";
const MAX_MULT   = 4.0;

const INTENT_MULTIPLIERS = {
  "transactional": 3.5,
  "commercial": 2.0,
  "informational": 1.0,
  "navigational": 0.7
};

function adjustBid(bidRequest) {
  const impressionUrl = bidRequest.referrerUrl || "";
  if (!impressionUrl) return bidRequest.bidPrice;

  try {
    const response = fetch(
      ADGENT_API + "?url=" + encodeURIComponent(impressionUrl),
      { headers: { "Authorization": "Bearer " + API_KEY } }
    );
    const signal = response.json();

    const intentTier  = signal.intent_tier  || "informational";
    const confidence  = signal.intent_confidence || 1.0;
    const baseMult    = INTENT_MULTIPLIERS[intentTier] || 1.0;
    const adjusted    = 1.0 + (baseMult - 1.0) * confidence;
    const multiplier  = Math.min(adjusted, MAX_MULT);

    return bidRequest.bidPrice * multiplier;
  } catch (e) {
    // Signal API unavailable — return unmodified bid
    return bidRequest.bidPrice;
  }
}
```

---

## Performance Tracking

After each campaign flight, rule performance is logged and compared against the pre-rule baseline. This data is used to:
- Validate expected ROAS lift claims in the rule documentation
- Calibrate recommended starting parameters for each vertical
- Surface rule performance reports in the Adgent dashboard

### Database Schema

```sql
-- PostgreSQL

CREATE TABLE rule_performance_log (
    id              SERIAL PRIMARY KEY,
    rule_name       TEXT        NOT NULL,
    rule_version    TEXT        NOT NULL,
    dsp             TEXT        NOT NULL,    -- 'ttd' or 'dv360'
    campaign_id     TEXT        NOT NULL,    -- DSP campaign identifier
    vertical        TEXT        NOT NULL,    -- 'automotive', 'finance', 'travel'
    config_snapshot JSONB       NOT NULL,    -- full config used in this flight
    period_start    DATE        NOT NULL,
    period_end      DATE        NOT NULL,
    impressions     BIGINT      NOT NULL,
    spend_gbp       NUMERIC(12,2) NOT NULL,
    conversions     INT         NOT NULL,
    revenue_gbp     NUMERIC(12,2),
    roas            NUMERIC(6,4),           -- revenue / spend
    roas_baseline   NUMERIC(6,4),           -- same campaign pre-rule baseline
    roas_lift_pct   NUMERIC(6,2),           -- ((roas - roas_baseline) / roas_baseline) * 100
    avg_multiplier  NUMERIC(6,4),           -- mean bid multiplier applied
    created_at      TIMESTAMP   DEFAULT NOW()
);

CREATE INDEX idx_rule_perf_rule_name ON rule_performance_log (rule_name);
CREATE INDEX idx_rule_perf_vertical  ON rule_performance_log (vertical);
CREATE INDEX idx_rule_perf_period    ON rule_performance_log (period_start, period_end);
```

### Performance Report Query

```sql
-- ROAS lift summary by rule and vertical, last 90 days
SELECT
    rule_name,
    vertical,
    COUNT(*)                           AS campaigns,
    ROUND(AVG(roas_lift_pct), 1)       AS avg_roas_lift_pct,
    ROUND(MIN(roas_lift_pct), 1)       AS min_roas_lift_pct,
    ROUND(MAX(roas_lift_pct), 1)       AS max_roas_lift_pct,
    ROUND(AVG(avg_multiplier), 3)      AS avg_bid_multiplier,
    SUM(impressions)                   AS total_impressions,
    ROUND(SUM(spend_gbp), 0)           AS total_spend_gbp
FROM rule_performance_log
WHERE period_end >= NOW() - INTERVAL '90 days'
GROUP BY rule_name, vertical
ORDER BY avg_roas_lift_pct DESC;
```

**Sample output:**

| rule_name | vertical | campaigns | avg_roas_lift_pct | avg_bid_multiplier | total_spend_gbp |
|-----------|---------|-----------|------------------|--------------------|-----------------|
| CompositeBidRule | automotive | 4 | +47.3% | 2.81 | £84,200 |
| IntentTierMultiplierRule | automotive | 7 | +33.8% | 2.14 | £142,600 |
| CompositeBidRule | finance | 2 | +41.9% | 2.63 | £51,400 |
| ACSWeightedBiddingRule | finance | 5 | +18.7% | 1.87 | £93,800 |
| IntentTierMultiplierRule | travel | 3 | +29.2% | 1.96 | £38,100 |

---

## Testing Framework

Unit tests for every rule follow the same pattern: define inputs, call `compute_multiplier()`, assert the output is within expected bounds or equals an expected value.

```python
# tests/test_bid_rules.py

import pytest
from adgent_bid_library.rules.intent_tier import IntentTierMultiplierRule
from adgent_bid_library.rules.acs_weighted import ACSWeightedBiddingRule
from adgent_bid_library.rules.composite import CompositeBidRule

# ─── Fixtures ───────────────────────────────────────────────────────

@pytest.fixture
def intent_tier_rule():
    return IntentTierMultiplierRule({
        "intent_multipliers": {"transactional": 3.5, "commercial": 2.0,
                               "informational": 1.0, "navigational": 0.7},
        "max_multiplier": 4.0,
        "api_key_placeholder": "TEST_KEY",
    })

@pytest.fixture
def acs_rule():
    return ACSWeightedBiddingRule({
        "max_multiplier": 3.0,
        "floor_multiplier": 0.5,
        "acs_threshold": 20.0,
        "api_key_placeholder": "TEST_KEY",
    })

@pytest.fixture
def composite_rule():
    return CompositeBidRule({
        "weight_intent": 0.50, "weight_acs": 0.30, "weight_velocity": 0.20,
        "max_multiplier": 4.5, "floor_multiplier": 0.6,
        "velocity_baseline": 1.0,
        "api_key_placeholder": "TEST_KEY",
    })

# ─── IntentTierMultiplierRule ────────────────────────────────────────

def test_intent_transactional_returns_max_adjusted(intent_tier_rule):
    result = intent_tier_rule.compute_multiplier({
        "intent_tier": "transactional", "intent_confidence": 1.0
    })
    assert result == pytest.approx(3.5, rel=1e-3)

def test_intent_commercial_returns_correct_multiplier(intent_tier_rule):
    result = intent_tier_rule.compute_multiplier({
        "intent_tier": "commercial", "intent_confidence": 1.0
    })
    assert result == pytest.approx(2.0, rel=1e-3)

def test_intent_low_confidence_reduces_multiplier(intent_tier_rule):
    full_conf = intent_tier_rule.compute_multiplier({
        "intent_tier": "transactional", "intent_confidence": 1.0
    })
    low_conf = intent_tier_rule.compute_multiplier({
        "intent_tier": "transactional", "intent_confidence": 0.5
    })
    assert low_conf < full_conf

def test_intent_missing_tier_returns_neutral(intent_tier_rule):
    result = intent_tier_rule.compute_multiplier({"intent_confidence": 0.9})
    assert result == 1.0

def test_intent_respects_max_multiplier(intent_tier_rule):
    # Even with transactional + max confidence, cap at max_multiplier
    result = intent_tier_rule.compute_multiplier({
        "intent_tier": "transactional", "intent_confidence": 1.0
    })
    assert result <= intent_tier_rule.config["max_multiplier"]

def test_intent_ttd_script_is_string_and_nonempty(intent_tier_rule):
    script = intent_tier_rule.to_ttd_script()
    assert isinstance(script, str)
    assert "adjustBid" in script
    assert "INTENT_MULTIPLIERS" in script

def test_intent_dv360_script_is_string_and_nonempty(intent_tier_rule):
    script = intent_tier_rule.to_dv360_script()
    assert isinstance(script, str)
    assert "bidCpmAdjustment" in script

# ─── ACSWeightedBiddingRule ──────────────────────────────────────────

def test_acs_high_score_approaches_max_multiplier(acs_rule):
    result = acs_rule.compute_multiplier({"acs_score": 100.0})
    assert result == pytest.approx(3.0, rel=1e-3)

def test_acs_zero_score_returns_floor(acs_rule):
    result = acs_rule.compute_multiplier({"acs_score": 0.0})
    assert result == pytest.approx(0.5, rel=1e-3)

def test_acs_below_threshold_returns_floor(acs_rule):
    result = acs_rule.compute_multiplier({"acs_score": 10.0})  # below threshold of 20
    assert result == acs_rule.config["floor_multiplier"]

def test_acs_missing_score_returns_neutral(acs_rule):
    result = acs_rule.compute_multiplier({})
    assert result == 1.0

def test_acs_mid_score_is_between_floor_and_max(acs_rule):
    result = acs_rule.compute_multiplier({"acs_score": 50.0})
    assert acs_rule.config["floor_multiplier"] < result < acs_rule.config["max_multiplier"]

def test_acs_monotonic_with_score(acs_rule):
    scores = [25.0, 50.0, 75.0, 100.0]
    results = [acs_rule.compute_multiplier({"acs_score": s}) for s in scores]
    assert results == sorted(results), "Multiplier should increase monotonically with ACS"

# ─── CompositeBidRule ────────────────────────────────────────────────

def test_composite_full_signal_within_bounds(composite_rule):
    result = composite_rule.compute_multiplier({
        "intent_tier": "transactional", "intent_confidence": 1.0,
        "acs_score": 90.0, "velocity_index": 1.8
    })
    assert composite_rule.config["floor_multiplier"] <= result <= composite_rule.config["max_multiplier"]

def test_composite_weak_signal_near_floor(composite_rule):
    result = composite_rule.compute_multiplier({
        "intent_tier": "informational", "intent_confidence": 0.3,
        "acs_score": 10.0, "velocity_index": 0.5
    })
    assert result < 1.5  # should be well below midpoint

def test_composite_strong_signal_near_max(composite_rule):
    result = composite_rule.compute_multiplier({
        "intent_tier": "transactional", "intent_confidence": 1.0,
        "acs_score": 95.0, "velocity_index": 2.0
    })
    assert result > 3.5  # should approach max_multiplier

def test_composite_missing_inputs_uses_defaults(composite_rule):
    # Should not raise; should return a sensible mid-range value
    result = composite_rule.compute_multiplier({})
    assert composite_rule.config["floor_multiplier"] <= result <= composite_rule.config["max_multiplier"]

def test_composite_weights_sum_enforced():
    with pytest.raises(AssertionError):
        CompositeBidRule({
            "weight_intent": 0.6, "weight_acs": 0.6, "weight_velocity": 0.2,  # sums to 1.4
            "max_multiplier": 4.5, "floor_multiplier": 0.6, "velocity_baseline": 1.0,
        })

def test_composite_ttd_script_contains_all_components(composite_rule):
    script = composite_rule.to_ttd_script()
    assert "weightIntent" in script
    assert "weightAcs" in script
    assert "weightVelocity" in script
    assert "adjustBid" in script
```

---

## Signal API: FastAPI Implementation

```python
# api/signal.py — FastAPI endpoint serving bid-time signal lookups

from fastapi import FastAPI, Query, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import redis
import json
from datetime import datetime

app    = FastAPI(title="Adgent Signal API", version="1.0.0")
cache  = redis.Redis(host="localhost", decode_responses=True)
bearer = HTTPBearer()

CACHE_TTL_SECONDS = 300  # 5-minute cache at bid time (freshness vs latency tradeoff)

def authenticate(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    token = credentials.credentials
    if not is_valid_api_key(token):
        raise HTTPException(status_code=401, detail="Invalid API key")
    return token

@app.get("/v1/signal")
def get_signal(
    url:         str  = Query(..., description="Full URL of the impression page"),
    credentials:  str  = Depends(authenticate),
):
    """
    Return AI intent signal bundle for the given URL.
    Called at bid time from within TTD/DV360 custom bidding scripts.
    p99 target: < 30ms (cache hit), < 80ms (cache miss).
    """
    cache_key = f"signal:url:{url}"
    cached    = cache.get(cache_key)

    if cached:
        return json.loads(cached)

    # Fetch from url_scores and citation_events tables
    score = db.query(
        "SELECT * FROM url_scores WHERE url = %s", url
    ).one_or_none()

    velocity = db.query(
        """
        SELECT
          COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '7 days')  AS count_7d,
          COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '30 days') AS count_30d
        FROM citation_events WHERE url = %s
        """,
        url
    ).one()

    if score is None:
        # URL not in catalogue — return neutral signal
        result = {
            "url":                url,
            "intent_tier":        None,
            "intent_confidence":  0.0,
            "acs_score":          None,
            "velocity_index":     1.0,
            "velocity_direction": "flat",
            "category":           None,
            "engines_citing":     [],
            "last_cited_hours_ago": None,
            "computed_at":        datetime.utcnow().isoformat(),
        }
    else:
        weekly_baseline  = max(velocity.count_30d / 4.0, 1)  # avoid div-by-zero
        velocity_index   = round(velocity.count_7d / weekly_baseline, 3)

        result = {
            "url":                url,
            "domain":             score.domain,
            "intent_tier":        score.dominant_intent_tier,
            "intent_confidence":  score.dominant_intent_confidence,
            "acs_score":          score.acs_total,
            "acs_components":     extract_components(score),
            "velocity_index":     velocity_index,
            "velocity_direction": classify_velocity(velocity_index),
            "category":           score.category,
            "engines_citing":     score.engines_citing,
            "last_cited_hours_ago": score.last_cited_hours_ago,
            "computed_at":        score.computed_at.isoformat(),
        }

    cache.setex(cache_key, CACHE_TTL_SECONDS, json.dumps(result))
    return result


def classify_velocity(velocity_index: float) -> str:
    if velocity_index > 1.15:
        return "rising"
    elif velocity_index < 0.85:
        return "declining"
    return "flat"
```

---

## Infrastructure

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| Rule engine | Python 3.12, abstract base class | Clean interface for extensible rule catalogue |
| Signal API | FastAPI + Redis | Sub-30ms cached response for bid-time calls |
| Primary DB | PostgreSQL | `url_scores`, `rule_performance_log`, `domain_scores` |
| Script output | Python string templates | Generates valid JS without a JS runtime dependency |
| CI/CD | GitHub Actions | Runs pytest on every PR; blocks merge on test failure |
| Dashboard deploy | Next.js + REST call to Signal API | One-click deploy to linked TTD/DV360 via DSP APIs |
| Hosting | GCP Cloud Run | Scales to zero between batch runs; cost-efficient |

### GitHub Actions CI

```yaml
# .github/workflows/test_rules.yml

name: Bid Rule Tests

on:
  push:
    paths: ["adgent_bid_library/**", "tests/**"]
  pull_request:
    paths: ["adgent_bid_library/**", "tests/**"]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dependencies
        run: pip install -r requirements.txt pytest pytest-cov

      - name: Run rule tests
        run: pytest tests/ -v --cov=adgent_bid_library --cov-report=term-missing

      - name: Enforce coverage threshold
        run: pytest tests/ --cov=adgent_bid_library --cov-fail-under=90
```

---

## Implementation Phases

### Phase 1 — Core Rule Engine (Weeks 1–3)
- [ ] Implement `BidRule` abstract base class with full interface
- [ ] Implement `IntentTierMultiplierRule` (Rule 1) — Python + TTD + DV360 script generators
- [ ] Implement `ACSWeightedBiddingRule` (Rule 2) — Python + TTD + DV360 script generators
- [ ] Write unit test suite (pytest); enforce 90% coverage in CI
- [ ] Validate generated TTD scripts against TTD custom bidding script validator

### Phase 2 — Composite Rule + Signal API (Weeks 4–6)
- [ ] Implement `CompositeBidRule` (Rule 5) — Python + TTD + DV360 generators
- [ ] Build FastAPI Signal API (`/v1/signal`) with Redis caching
- [ ] Instrument `rule_performance_log` schema; build performance report query
- [ ] Set up GitHub Actions CI for automated rule testing on every PR

### Phase 3 — Dashboard Deploy + Pilot (Weeks 7–10)
- [ ] Build dashboard rule browser: browse catalogue, view documentation, edit JSON config
- [ ] Build script generator UI: preview generated script, download, or deploy to linked DSP
- [ ] Pilot with 3 trading desks: live rule deployment, ROAS tracking, performance reporting
- [ ] Publish GitHub repo with Rules 1, 2, 5 — documentation, README, config schema examples

### Phase 4 — Remaining Rules + Community (Weeks 11–16)
- [ ] Implement Rules 3, 4, 6 (Trend Momentum, Citation Quality Floor, Defensive Bidding)
- [ ] Open GitHub Issues for community rule requests
- [ ] Publish first vertical playbook (automotive): recommended parameters backed by pilot data
- [ ] List `rule_performance_log` aggregates in public leaderboard on library docs site
