"""Upstash Vector storage for text documents.

Use the documented /upsert-data API for raw text, and the lightweight Upstash
SDK for search. Do not require a local machine-learning model.
"""
import json
import os
from functools import lru_cache
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

from dotenv import load_dotenv
from upstash_vector import Index


class UpstashConfigurationError(RuntimeError):
    """Missing or invalid Upstash environment configuration."""


def get_config():
    load_dotenv()
    url = os.getenv("UPSTASH_VECTOR_REST_URL", "").strip().rstrip("/")
    token = os.getenv("UPSTASH_VECTOR_REST_TOKEN", "").strip()
    if not url or not token:
        raise UpstashConfigurationError(
            "Set UPSTASH_VECTOR_REST_URL and UPSTASH_VECTOR_REST_TOKEN "
            "in Vercel Preview Environment Variables."
        )
    if not url.startswith("https://"):
        raise UpstashConfigurationError("Upstash REST URL must use HTTPS.")
    return url, token


@lru_cache(maxsize=1)
def get_index():
    url, token = get_config()
    return Index(url=url, token=token)


def save_faiss_index(chunks, namespace="default"):
    """Replace demo document chunks in an Upstash index with a built-in model.

    Note: the 'default' namespace is shared across users. Do not use this
    app for private documents or multiple users until namespace isolation
    and authorization are implemented.
    """
    if not chunks:
        raise ValueError("Cannot index an empty document.")

    url, token = get_config()
    # Keep the existing single-document behavior. This resets the selected
    # namespace, so it must NOT be shared with other users' documents.
    get_index().reset(namespace=namespace)

    endpoint = f"{url}/upsert-data/{quote(namespace, safe='')}"
    for start in range(0, len(chunks), 100):
        payload = [
            {"id": str(i), "data": chunk, "metadata": {"text": chunk}}
            for i, chunk in enumerate(chunks[start:start + 100], start=start)
        ]
        request = Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        # Upstash requires an index configured with an embedding model.
        with urlopen(request, timeout=25) as response:
            result = json.load(response)
            if result.get("result") != "Success":
                raise RuntimeError("Upstash did not confirm text indexing.")


def load_faiss_index(namespace="default"):
    """Compatibility wrapper: the live index is stored remotely in Upstash."""
    return get_index(), namespace


def embed_query(query):
    """Queries are embedded remotely using the Upstash index model."""
    return query
