# === Stage 1: Builder (install deps + pre-download sentence-transformer model) ===
FROM python:3.11-slim AS builder

WORKDIR /app

# Install build dependencies for faiss-cpu
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies
COPY src/main/python/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download the sentence-transformer model so it's baked into the image.
# This avoids a ~90MB download on first container cold start.
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"


# === Stage 2: Runtime ===
FROM python:3.11-slim

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy pre-downloaded sentence-transformer model cache
COPY --from=builder /root/.cache/huggingface /root/.cache/huggingface

# Copy application code
COPY src/main/python/ /app/src/main/python/

# Copy pre-built FAISS indices
COPY data/indices/ /app/data/indices/

# Copy data files (CSVs, taxonomy, classified results, publisher contexts)
COPY src/main/resources/ /app/src/main/resources/

# Copy Streamlit config (Anthropic theme + server settings)
COPY .streamlit/ /app/.streamlit/

# Environment variables
ENV PYTHONUNBUFFERED=1
ENV PRODUCTION_MODE=true
# GEMINI_API_KEY is intentionally NOT set here.
# It must be provided at runtime via Cloud Run secrets or -e flag.

# Expose port 8080 (Cloud Run default)
EXPOSE 8080

# Disable Docker healthcheck — Cloud Run manages its own probes.
# This avoids unnecessary container activity when idle.
HEALTHCHECK NONE

# Run Streamlit
ENTRYPOINT ["streamlit", "run", "src/main/python/app.py", \
    "--server.port=8080", \
    "--server.address=0.0.0.0", \
    "--server.headless=true"]
