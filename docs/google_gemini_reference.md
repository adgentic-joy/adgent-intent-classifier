# Google Gemini API Reference

Quick reference for the Gemini API as used in this project. All code uses the `google-genai` Python SDK (`pip install google-genai`).

---

## 1. Authentication

```python
from google import genai

# Option A: Explicit API key
client = genai.Client(api_key="YOUR_API_KEY")

# Option B: From environment (GOOGLE_API_KEY or GEMINI_API_KEY)
client = genai.Client()
```

---

## 2. Embedding Model

### Model: `gemini-embedding-001`

Replaces the deprecated `text-embedding-004`. Uses Matryoshka Representation Learning (MRL) — embeddings can be truncated to smaller dimensions without retraining.

| Property | Value |
|----------|-------|
| Model ID | `gemini-embedding-001` |
| Default dimension | 3,072 |
| Configurable range | 128 → 3,072 |
| Input token limit | 2,048 tokens |
| Input type | Text only |
| Pricing | $0.15 / 1M tokens (standard), $0.075 / 1M tokens (batch) |

### MTEB Benchmark Scores

| Dimension | MTEB Score | Notes |
|-----------|-----------|-------|
| 3,072 | — | Pre-normalized, no extra normalization needed |
| 2,048 | 68.16 | |
| 1,536 | 68.17 | Sweet spot if storage allows |
| **768** | **67.99** | **Best tradeoff for our use case** |
| 512 | 67.55 | |
| 256 | 66.19 | |
| 128 | 63.31 | Too much quality loss |

### Why We Chose 768 Over 1,536

The 1,536-dim option scores 68.17 vs 768's 67.99 — a gap of just **0.18 MTEB points**. For our taxonomy matching task (864 categories, sports/footwear domain), this translates to perhaps 1–2 URLs out of 200 getting a slightly different rank ordering. The final ensemble vote would likely produce identical top-4 intents.

The cost of going to 1,536:

| Factor | 768-dim | 1,536-dim | Impact |
|--------|---------|-----------|--------|
| Memory per vector | 3 KB | 6 KB | 2× FAISS index size |
| Storage (864 taxonomy + 200 URLs) | ~3.2 MB | ~6.4 MB | Negligible at current scale |
| API cost | Same | Same | Tokens are the same; dimension doesn't affect API pricing |
| FAISS search time | ~0.05 ms | ~0.08 ms | Both instant at this scale |
| Quality (MTEB) | 67.99 | 68.17 | +0.18 — essentially noise |

**Verdict:** 768-dim captures 99.7% of the quality at 50% of the storage. The 3-tier progression (TF-IDF → MiniLM → Gemini Embeddings) already tells a compelling quality story without needing a second GenAI dimension. If scaling to millions of vectors, the 2× memory difference becomes meaningful; at that point, 768 is the clear winner.

### Normalization Rule

> **Only the full 3,072-dim embedding is pre-normalized.** For any reduced dimension (768, 1536, etc.), you MUST L2-normalize after receiving the embedding.

```python
import numpy as np

def normalize(embedding):
    norm = np.linalg.norm(embedding)
    return embedding / norm if norm > 0 else embedding
```

### Task Types

The `task_type` parameter optimizes the embedding for a specific use case:

| Task Type | Description | When to Use |
|-----------|-------------|-------------|
| `SEMANTIC_SIMILARITY` | Assess text similarity | **Our primary use**: comparing query/response against taxonomy paths |
| `CLASSIFICATION` | Classify texts by preset labels | Alternative for our use case (labeling URLs with intents) |
| `CLUSTERING` | Group texts by similarities | Topic modeling, grouping similar URLs |
| `RETRIEVAL_DOCUMENT` | Index documents for search | Embedding the taxonomy / document corpus |
| `RETRIEVAL_QUERY` | Optimize for search queries | Embedding the user query |
| `CODE_RETRIEVAL_QUERY` | Code search via natural language | Not relevant for this project |
| `QUESTION_ANSWERING` | Find docs answering questions | Could work for our AI response matching |
| `FACT_VERIFICATION` | Retrieve evidence for verification | Not relevant |

### Python Code — Single Embedding

```python
from google import genai
from google.genai import types
import numpy as np

client = genai.Client(api_key="YOUR_KEY")

result = client.models.embed_content(
    model="gemini-embedding-001",
    contents="Purchase Intent > Sporting Goods > Basketball Equipment",
    config=types.EmbedContentConfig(
        task_type="SEMANTIC_SIMILARITY",
        output_dimensionality=768,
    ),
)

# Extract and normalize (required for dim < 3072)
embedding = np.array(result.embeddings[0].values, dtype=np.float32)
embedding = embedding / np.linalg.norm(embedding)
```

### No Batch Endpoint

The Gemini embedding API does **NOT** have a batch embedding endpoint. Each text requires a separate `embed_content()` call. For large batches, loop with rate limiting:

```python
import time

def embed_batch(client, texts, dim=768, task_type="SEMANTIC_SIMILARITY"):
    embeddings = []
    for i, text in enumerate(texts):
        result = client.models.embed_content(
            model="gemini-embedding-001",
            contents=text,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=dim,
            ),
        )
        emb = np.array(result.embeddings[0].values, dtype=np.float32)
        emb = emb / np.linalg.norm(emb)  # normalize for reduced dims
        embeddings.append(emb)

        if (i + 1) % 50 == 0:
            time.sleep(0.5)  # rate limit pause
    return np.array(embeddings, dtype=np.float32)
```

> **Batch API (async, 50% cheaper)**: Google offers an async Batch API at half price for non-latency-sensitive workloads. See: https://ai.google.dev/gemini-api/docs/batch

---

## 3. Text Generation Models

### Available Models (as of March 2026)

| Model | Best For | Input Price (per 1M tokens) | Output Price (per 1M tokens) |
|-------|---------|---------------------------|----------------------------|
| `gemini-3.1-pro-preview` | Complex reasoning, agentic tasks | $2.00 (≤200K), $4.00 (>200K) | $12.00 (≤200K), $18.00 (>200K) |
| `gemini-3-flash-preview` | High performance, lower cost | — | — |
| `gemini-3.1-flash-lite-preview` | Budget-friendly, fast | $0.25 | $1.50 |
| `gemini-2.5-pro` | Deep reasoning, coding | $1.25 (≤200K), $2.50 (>200K) | $10.00 (≤200K), $15.00 (>200K) |
| `gemini-2.5-flash` | Best price-performance | $0.30 | $2.50 |
| `gemini-2.5-flash-lite` | Cheapest, fastest | $0.10 | $0.40 |
| `gemini-2.0-flash` | Legacy, still available | — | — |

### Python Code — Text Generation

```python
from google import genai
from google.genai import types

client = genai.Client(api_key="YOUR_KEY")

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="What are the best basketball shoes for flat feet?",
    config=types.GenerateContentConfig(
        system_instruction="You are a product recommendation expert.",
        temperature=1.0,   # recommended default for Gemini 3+ models
        top_p=0.95,
        max_output_tokens=2048,
    ),
)

print(response.text)
```

### Streaming

```python
for chunk in client.models.generate_content_stream(
    model="gemini-2.5-flash",
    contents="Explain embeddings",
):
    print(chunk.text, end="")
```

---

## 4. URL Context Tool

Used in this project for scraping URL content via AI. The AI fetches and understands the page.

```python
from google import genai
from google.genai import types

client = genai.Client(api_key="YOUR_KEY")

response = client.models.generate_content(
    model="gemini-3-pro-preview",  # must support URL context
    contents=f"Summarize the content of this URL in the context of: best basketball shoes",
    config=types.GenerateContentConfig(
        tools=[types.Tool(url_context=types.UrlContext())],
    ),
)
print(response.text)
```

> **Note**: Not all models support `UrlContext`. Use `gemini-3-pro-preview` or newer.

---

## 5. Pricing Summary (as of March 2026)

### Embeddings
| Tier | Price per 1M tokens |
|------|-------------------|
| Standard | $0.15 |
| Batch (async) | $0.075 |

### Text Generation (most relevant models)
| Model | Input / 1M tokens | Output / 1M tokens |
|-------|-------------------|-------------------|
| gemini-2.5-flash | $0.30 | $2.50 |
| gemini-2.5-flash-lite | $0.10 | $0.40 |
| gemini-2.5-pro | $1.25 - $2.50 | $10.00 - $15.00 |

### Google Search (Grounding)
- 5,000 prompts/month free, then $14 / 1,000 queries

### Free Tier
- Available with limited access to certain models
- Content may be used to improve Google products

---

## 6. Cost Estimate for This Project

For our dataset (864 taxonomy paths + 200 URL/response texts = 1,064 texts):

| What | Est. Tokens | Cost (standard) | Cost (batch) |
|------|------------|-----------------|-------------|
| Embed taxonomy (864 texts × ~30 tokens avg) | ~26K | $0.004 | $0.002 |
| Embed URLs (200 texts × ~500 tokens avg) | ~100K | $0.015 | $0.008 |
| **Total embedding** | **~126K** | **$0.019** | **$0.010** |
| LLM re-ranking (200 URLs × ~2K tokens) | ~400K | $0.12 (flash) | — |

> Embedding the full dataset costs less than 2 cents. The expensive part is time (1,064 sequential API calls), not money.

---

## 7. Deprecated Models

| Model | Status | Replacement |
|-------|--------|-------------|
| `text-embedding-004` | **Deprecated, returns 404** | `gemini-embedding-001` |
| `gemini-3-pro` | Discontinuing March 9, 2026 | `gemini-3.1-pro-preview` |

---

## 8. Key Differences from Old API

The `google-genai` SDK (new) vs `google-generativeai` (old):

| Aspect | Old (`google-generativeai`) | New (`google-genai`) |
|--------|---------------------------|---------------------|
| Import | `import google.generativeai as genai` | `from google import genai` |
| Client | `genai.configure(api_key=...)` | `client = genai.Client(api_key=...)` |
| Embed | `genai.embed_content(model=..., content=...)` | `client.models.embed_content(model=..., contents=..., config=...)` |
| Generate | `model.generate_content(...)` | `client.models.generate_content(model=..., contents=..., config=...)` |
| Config | Keyword args | `types.GenerateContentConfig(...)` or `types.EmbedContentConfig(...)` |
| Task type | `task_type="..."` as kwarg | `config=types.EmbedContentConfig(task_type="...")` |
| Dimensions | Not configurable | `config=types.EmbedContentConfig(output_dimensionality=768)` |
