"""Upstash Vector storage for text documents.

The index is initialized lazily, so missing credentials don't prevent
the Flask home page from loading. A text-embedding Upstash index is required.
"""
import os
from functools import lru_cache

from dotenv import load_dotenv
from upstash_vector import Data, Index


class UpstashConfigurationError(RuntimeError):
    """Missing Upstash environment configuration."""


@lru_cache(maxsize=1)
def get_index():
    load_dotenv()
    if not os.getenv("UPSTASH_VECTOR_REST_URL") or not os.getenv(
        "UPSTASH_VECTOR_REST_TOKEN"
    ):
        raise UpstashConfigurationError(
            "Upstash Vector is not configured. Set "
            "UPSTASH_VECTOR_REST_URL and UPSTASH_VECTOR_REST_TOKEN "
            "in the Vercel Preview environment."
        )
    return Index.from_env()


def save_faiss_index(chunks, namespace="default"):
    """Store text using an Upstash index with a built-in embedding model.

    The historical function name remains for compatibility with app.py.
    Note: the shared default namespace is not safe for multiple independent users.
    """
    if not chunks:
        raise ValueError("Cannot index an empty document.")

    index = get_index()
    # This demo intentionally replaces the current namespace's document.
    # Never reset a shared namespace when other users may store data in it.
    index.reset(namespace=namespace)

    batch_size = 100
    for start in range(0, len(chunks), batch_size):
        batch = [
            Data(id=str(i), data=chunk, metadata={"text": chunk})
            for i, chunk in enumerate(chunks[start:start + batch_size], start=start)
        ]
        index.upsert(vectors=batch, namespace=namespace)


def load_faiss_index(namespace="default"):
    """Compatibility wrapper; the live index is stored remotely in Upstash."""
    return get_index(), namespace


def embed_query(query):
    """Queries are embedded remotely by the Upstash index's model."""
    return query
