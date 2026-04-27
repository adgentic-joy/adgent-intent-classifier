"""
URL Context Enrichment using Google GenAI's URL Context tool.

Uses gemini-3-pro-preview with types.UrlContext() to fetch and understand
URL content. This is an optional enrichment layer — the system works
without it using just query + ai_response.
"""

import os
from typing import Optional

from config import GEMINI_API_KEY, GEMINI_URL_CONTEXT_MODEL


def fetch_url_context(url: str, query: str = "") -> Optional[str]:
    """Fetch and summarize URL content using Gemini's URL context tool.

    Args:
        url: The URL to fetch and analyze.
        query: Optional user query for context about what to extract.

    Returns:
        A string summary of the URL content focused on products,
        brands, and purchase-relevant information. Returns None if
        the fetch fails.
    """
    if not GEMINI_API_KEY:
        print("Warning: GEMINI_API_KEY not set. Skipping URL context.")
        return None

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=GEMINI_API_KEY)

        prompt = (
            f"Analyze this URL and provide a concise 200-word summary focused on: "
            f"product categories, brands mentioned, price ranges, target audience, "
            f"and purchase-relevant information."
        )
        if query:
            prompt += f" The user was searching for: '{query}'."

        prompt += f"\n\nURL: {url}"

        contents = [
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=prompt)],
            ),
        ]
        tools = [types.Tool(url_context=types.UrlContext())]

        config = types.GenerateContentConfig(
            tools=tools,
        )

        response = client.models.generate_content(
            model=GEMINI_URL_CONTEXT_MODEL,
            contents=contents,
            config=config,
        )

        return response.text.strip() if response.text else None

    except Exception as e:
        print(f"URL context fetch failed for {url}: {e}")
        return None


def batch_fetch_url_contexts(
    urls: list,
    queries: list = None,
    progress_callback=None,
) -> list:
    """Fetch URL context for a batch of URLs.

    Returns list of (url, context_or_None) tuples.
    """
    results = []
    queries = queries or [""] * len(urls)

    for i, (url, query) in enumerate(zip(urls, queries)):
        context = fetch_url_context(url, query)
        results.append((url, context))

        if progress_callback:
            progress_callback(i + 1, len(urls))

    return results
