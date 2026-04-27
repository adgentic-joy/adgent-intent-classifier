# FAISS Index Comparison & Selection Guide

Comparative analysis of FAISS index types for this project. Currently using `IndexFlatIP` (brute-force exact search) for all 3 embedding tiers.

---

## Current State

| Dataset | Vectors | Dimension | Memory | Search Time |
|---------|---------|-----------|--------|-------------|
| Taxonomy (all tiers) | 864 | 768-1000 | ~2.6 MB | < 0.1 ms |
| URL/Response (all tiers) | 274 (2 domains) | 768-1000 | ~0.8 MB | < 0.1 ms |
| **Total** | **~1,138** | — | **~3.4 MB** | **< 0.1 ms** |

*URL/Response count: 199 (basketball) + 75 (travel) = 274 across 2 domains. Grows as new domains are added.*

At this scale, `IndexFlatIP` is optimal. Any approximate index adds complexity with zero benefit.

---

## Index Types Compared

### 1. IndexFlatIP / IndexFlatL2 — Brute-Force Exact Search ✅ (Current)

Computes exact inner product (or L2 distance) between the query and every vector. Pure linear scan — no data structure, no approximation.

| Property | Value |
|----------|-------|
| **Recall@10** | **1.000 (exact)** — ground truth baseline |
| **Search time** | O(n × d) per query |
| **Memory/vector** | 4 × d bytes → **3,072 bytes** for 768-dim |
| **Training required** | No |
| **Build time** | Instant — vectors stored in contiguous array |
| **Supports removal** | No (must rebuild) |
| **Best for** | < 100K vectors, or when exact results are required |

**Why it's right for us:** With 864 taxonomy vectors, the entire search space fits in L1/L2 CPU cache. FAISS's SIMD-optimized inner product scans the full index faster than any graph traversal or hash lookup overhead would take.

---

### 2. IndexHNSWFlat — Hierarchical Navigable Small World

Builds a multi-layer proximity graph. Search starts at the top layer and greedily navigates toward the query vector, descending through layers for refinement. Each vector maintains M bidirectional links to neighbors.

| Property | Value |
|----------|-------|
| **Recall@10** | 0.90–0.99+ (tunable via efSearch) |
| **Search time** | O(log n × d × efSearch) — logarithmic scaling |
| **Memory/vector** | 4d + 8M bytes → **3,328 bytes** for 768-dim, M=32 |
| **Training required** | No — graph built incrementally |
| **Build time** | High: 10–30 min for 1M vectors |
| **Supports removal** | No (breaks graph structure) |
| **Best for** | 50K–10M vectors with high recall requirements |

**Key parameters:**

| Parameter | Range | Default | Effect |
|-----------|-------|---------|--------|
| **M** | 4–64 | 32 | Links per node. Higher = better recall, more memory (+8 bytes/vector per M) |
| **efConstruction** | 40–800 | 200 | Build-time search depth. Higher = better graph quality, slower build. Permanent — cannot improve without rebuilding |
| **efSearch** | 16–512+ | 64 | Query-time search depth. **Only runtime-tunable parameter.** Higher = better recall, slower queries |

**Practical guidance:**
- Build with generous M=32, efConstruction=200
- Tune efSearch at runtime: 64 for ~95% recall, 128 for ~98%, 256+ for ~99%
- efSearch must be ≥ k (number of neighbors requested)

---

### 3. IndexIVFFlat — Inverted File Index

Partitions vector space into `nlist` Voronoi cells via k-means. At search time, only the `nprobe` nearest cells are searched exhaustively. Vectors stored uncompressed within cells.

| Property | Value |
|----------|-------|
| **Recall@10** | 0.80–0.99 (tunable via nprobe) |
| **Search time** | O(nprobe × n/nlist × d) |
| **Memory/vector** | ~4d + 8 bytes → **~3,080 bytes** for 768-dim |
| **Training required** | Yes — k-means on ≥ 30 × nlist vectors |
| **Build time** | Moderate (minutes for 1M vectors) |
| **Supports removal** | Yes (by ID) |
| **Best for** | 100K–10M vectors, good middle ground |

**nprobe effect on recall (benchmark: SIFT1M, nlist=4096):**

| nprobe | Recall@1 | Relative Speed |
|--------|----------|----------------|
| 1 | ~41% | 1× (fastest) |
| 16 | ~83% | ~4× slower |
| 64 | ~95% | ~16× slower |
| 128 | ~97% | ~32× slower |
| 256 | ~99% | ~64× slower |

**nlist sizing rule:** nlist = 4√n to 16√n where n = dataset size.

---

### 4. IndexIVFPQ — Inverted File + Product Quantization

Combines IVF partitioning with PQ compression. Vectors are split into `m` subvectors, each quantized to 256 centroids (8-bit codes). Distance computed in compressed domain.

| Property | Value |
|----------|-------|
| **Recall@10** | 0.50–0.85 (depends on m and nprobe) |
| **Search time** | O(nprobe × n/nlist × m) — much faster than IVFFlat |
| **Memory/vector** | m + 8 bytes → **56 bytes** for m=48 (55× compression!) |
| **Training required** | Yes — k-means + PQ codebooks |
| **Build time** | Moderate to high |
| **Supports removal** | Yes (by ID) |
| **Best for** | 1M–1B+ vectors where memory is the constraint |

The FAISS team describes this as "probably the most useful indexing structure for large-scale search."

**With OPQ preprocessing** (Optimized Product Quantization): adds 5–15 percentage points of recall by learning a rotation that minimizes quantization error before PQ encoding.

---

### 5. IndexScalarQuantizer — Simple Compression

Quantizes each float32 dimension to fewer bits. Still exhaustive search, but over smaller data.

| Variant | Memory/Vector (768-dim) | Compression | Recall Impact |
|---------|------------------------|-------------|---------------|
| SQ8 (8-bit) | 768 bytes | 4× | Negligible (~99%+) |
| SQ6 (6-bit) | 576 bytes | 5.3× | Slight (~95–98%) |
| SQ4 (4-bit) | 384 bytes | 8× | Noticeable (~85–92%) |
| fp16 | 1,536 bytes | 2× | Virtually none |

**Best for:** When you want simple memory reduction with near-exact recall. SQ8 is the sweet spot — 4× compression with almost no quality loss.

---

### 6. IndexPQ — Product Quantization (no IVF)

Same compression as IVFPQ but with exhaustive scan (no cell partitioning). Better recall than IVFPQ at the same compression ratio because no vectors are missed due to wrong cell assignment.

| Property | Value |
|----------|-------|
| **Recall@10** | 0.50–0.80 (higher than IVFPQ at same compression) |
| **Memory/vector** | m bytes → **48 bytes** for m=48 |
| **Training required** | Yes — PQ codebooks |
| **Best for** | 100K–10M vectors, memory-constrained, no partitioning loss |

---

### 7. IndexLSH — Locality-Sensitive Hashing

Projects vectors through random hyperplanes to produce binary hash codes. Hamming distance on binary codes approximates real distance.

| Property | Value |
|----------|-------|
| **Recall@10** | 0.40–0.60 (poor vs. other methods) |
| **Memory/vector** | ceil(nbits/8) → **96 bytes** for nbits=768 |
| **Best for** | Largely superseded by PQ in practice |

> The FAISS wiki explicitly notes that LSH "performs worse than PQ in the tradeoffs between memory vs. accuracy and speed vs. accuracy." Not recommended.

---

## Summary Comparison (768-dim float32 vectors)

| Index | Memory/Vector | Recall@10 | Search Speed | Training | Removal |
|-------|---------------|-----------|-------------|----------|---------|
| **IndexFlatIP** ✅ | 3,072 B | 1.000 (exact) | O(n×d) | No | No |
| **IndexHNSWFlat** | 3,328 B | 0.90–0.99+ | O(log n) | No | No |
| **IndexIVFFlat** | 3,080 B | 0.80–0.99 | O(n/nlist×nprobe) | Yes | Yes |
| **IndexIVFPQ** (m=48) | 56 B | 0.50–0.85 | Very fast | Yes | Yes |
| **IndexScalarQuantizer** (SQ8) | 768 B | 0.99+ | O(n×d), faster | Yes (fast) | No |
| **IndexPQ** (m=48) | 48 B | 0.50–0.80 | O(n×m) | Yes | No |
| **IndexLSH** | 96 B | 0.40–0.60 | O(n×nbits/64) | Yes | No |

---

## When to Switch: Scaling Roadmap

| Dataset Size | Recommended Index | Rationale |
|-------------|-------------------|-----------|
| **~1,000** (current) | `IndexFlatIP` | Exact in microseconds. ANN overhead exceeds scan cost. |
| **~10K** | `IndexFlatIP` | Still < 1 ms per query. No reason to approximate. |
| **~100K** | `IndexFlatIP` or `IndexHNSWFlat(M=16)` | Flat is ~5 ms. HNSW if high QPS needed. |
| **~1M** | `IndexHNSWFlat(M=32)` or `IVF4096,Flat` | HNSW if memory allows (~3.3 GB). IVFFlat if tighter. |
| **~10M** | `IVF65536_HNSW32,Flat` or `IVF65536_HNSW32,PQ48` | IVF with HNSW coarse quantizer. PQ if memory-constrained. |
| **~100M+** | `OPQ48_768,IVF262144_HNSW32,PQ48` | Full compression pipeline mandatory. |

---

## Would Switching Index Types Improve Our Results?

**Short answer: No. Not at our current scale.**

### Why IndexFlatIP is Correct for Us

1. **Exact search = perfect recall.** Any approximate index can only be *worse* (or equal, never better) than exact search. Switching to HNSW or IVF means trading recall for speed — but we don't need speed. Our search already takes < 0.1 ms.

2. **The bottleneck is embedding quality, not search.** The difference between TF-IDF and GenAI embeddings is dramatic (completely different top-5 results). The difference between HNSW 98% recall and Flat 100% recall is invisible — at most 1–2 results shift in rank ordering.

3. **864 vectors fit in CPU cache.** Modern CPUs have 6–32 MB of L3 cache. Our 864 × 768-dim taxonomy index is ~2.6 MB. The entire brute-force scan happens in-cache, making it faster than graph traversal overhead.

### When Switching Would Matter

The interesting comparison isn't Flat vs. HNSW for taxonomy search — it's for **URL/response similarity search at scale**:

| Scenario | Vectors | Index Worth Considering |
|----------|---------|----------------------|
| Current (274 URLs, 2 domains) | 274 | Flat (obvious) |
| All publisher URLs | ~50K | Flat still fine |
| Cross-publisher URL graph | ~500K | HNSW(M=32) for sub-ms similarity |
| Full web-scale URL corpus | ~10M+ | IVF + PQ compression mandatory |

---

## Benchmarking Raw Embeddings Across Index Types

The embedding system uses two storage layers:

1. **Per-domain `.npz` cache** — individual domain embeddings with SHA256 staleness detection
2. **Unified FAISS indices** — combined vectors from all domains, used at search time

```
data/indices/<tier>/
├── taxonomy/                   ← 864 taxonomy vectors (domain-independent)
│   ├── vectors.npy
│   └── metadata.json
├── url_response/               ← Combined URL vectors from all domains
│   ├── vectors.npy
│   └── metadata.json
└── embeddings/                 ← Per-domain cached .npz files
    ├── basketball.npz          ← {vectors, metadata_json, data_hash}
    └── travel.npz
```

### Existing saved embeddings:

**Taxonomy (domain-independent):**

| Path | Shape | Size |
|------|-------|------|
| `data/indices/tfidf/taxonomy/vectors.npy` | (864, 1000) | ~3.5 MB |
| `data/indices/sentence_transformer/taxonomy/vectors.npy` | (864, 384) | ~1.3 MB |
| `data/indices/genai/taxonomy/vectors.npy` | (864, 768) | ~2.7 MB |

**URL/Response (combined from all domains):**

| Path | Shape | Size |
|------|-------|------|
| `data/indices/tfidf/url_response/vectors.npy` | (274, 1000) | ~1.1 MB |
| `data/indices/sentence_transformer/url_response/vectors.npy` | (274, 384) | ~0.4 MB |
| `data/indices/genai/url_response/vectors.npy` | (274, 768) | ~0.8 MB |

**Per-domain `.npz` (used for incremental rebuilds):**

| Path | Vectors | Contents |
|------|---------|----------|
| `data/indices/<tier>/embeddings/basketball.npz` | 199 | vectors + metadata + SHA256 hash |
| `data/indices/<tier>/embeddings/travel.npz` | 75 | vectors + metadata + SHA256 hash |

The `.npz` files enable adding new domains without re-embedding existing ones. Only new/changed domains are re-embedded (Phase 1), then all `.npz` files are combined into the unified FAISS index (Phase 2).

### How to load and test with different index types:

```python
import numpy as np
import faiss

# Load raw embeddings (no API calls needed!)
taxonomy_vectors = np.load("data/indices/genai/taxonomy/vectors.npy")
url_vectors = np.load("data/indices/genai/url_response/vectors.npy")
dim = taxonomy_vectors.shape[1]  # 768

# --- Option A: IndexFlatIP (current, exact) ---
index_flat = faiss.IndexFlatIP(dim)
vecs_norm = taxonomy_vectors.copy()
faiss.normalize_L2(vecs_norm)
index_flat.add(vecs_norm)

# --- Option B: IndexHNSWFlat ---
index_hnsw = faiss.IndexHNSWFlat(dim, 32)  # M=32
index_hnsw.hnsw.efConstruction = 200
vecs_norm = taxonomy_vectors.copy()
faiss.normalize_L2(vecs_norm)
index_hnsw.add(vecs_norm)
index_hnsw.hnsw.efSearch = 64  # tune at query time

# --- Option C: IndexIVFFlat ---
quantizer = faiss.IndexFlatIP(dim)
nlist = 32  # sqrt(864) ≈ 29, so 32 cells
index_ivf = faiss.IndexIVFFlat(quantizer, dim, nlist, faiss.METRIC_INNER_PRODUCT)
vecs_norm = taxonomy_vectors.copy()
faiss.normalize_L2(vecs_norm)
index_ivf.train(vecs_norm)
index_ivf.add(vecs_norm)
index_ivf.nprobe = 8  # search 8 of 32 cells

# --- Option D: IndexScalarQuantizer (SQ8 — 4x compression) ---
index_sq = faiss.IndexScalarQuantizer(dim, faiss.ScalarQuantizer.QT_8bit, faiss.METRIC_INNER_PRODUCT)
vecs_norm = taxonomy_vectors.copy()
faiss.normalize_L2(vecs_norm)
index_sq.train(vecs_norm)
index_sq.add(vecs_norm)

# --- Compare search results ---
query = url_vectors[0:1].copy()
faiss.normalize_L2(query)

for name, idx in [("Flat", index_flat), ("HNSW", index_hnsw), ("IVF", index_ivf), ("SQ8", index_sq)]:
    scores, indices = idx.search(query, 10)
    top5 = list(indices[0][:5])
    print(f"{name:6s} Top-5 indices: {top5}  scores: {[f'{s:.4f}' for s in scores[0][:5]]}")
```

At 864 taxonomy vectors (or 274 URL vectors), all four should produce identical or near-identical results. The comparison becomes meaningful when you load this same code against 100K+ vectors.

**Note:** You can also load per-domain embeddings directly from `.npz` files:
```python
from domain_embeddings import load_domain_embeddings
vectors, metadata, data_hash = load_domain_embeddings(GENAI_INDEX_DIR, "basketball")
```

---

## References

- [FAISS Wiki: Guidelines to Choose an Index](https://github.com/facebookresearch/faiss/wiki/Guidelines-to-choose-an-index)
- [FAISS Wiki: Indexing 1M Vectors](https://github.com/facebookresearch/faiss/wiki/Indexing-1M-vectors)
- [FAISS Wiki: Indexing 1G Vectors](https://github.com/facebookresearch/faiss/wiki/Indexing-1G-vectors)
- [FAISS Wiki: The Index Factory](https://github.com/facebookresearch/faiss/wiki/The-index-factory)
- [FAISS: The AI Similarity Search Library (arXiv)](https://arxiv.org/html/2401.08281v4)
- [Pinecone: FAISS Tutorial Series](https://www.pinecone.io/learn/series/faiss/)
