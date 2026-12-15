"""Upstash Vector storage for document text.

The index is intentionally initialized only when a document is uploaded or
queried. A missing deployment secret must not crash the public home page.
"""
from functools import lru_cache

from dotenv import load_dotenv
from upstash_vector import Index


@lru_cache(maxsize=1)
def get_index():
    load_dotenv()
    try:
        return Index.from_env()
    except Exception as exc:
        raise RuntimeError(
            "Upstash Vector is not configured. Set UPSTASH_VECTOR_REST_URL "
            "and UPSTASH_VECTOR_REST_TOKEN in Vercel Environment Variables."
        ) from exc


def save_faiss_index(chunks, namespace="default"):
    """Store chunks using Upstash's server-side embedding model.

    The historical function name is preserved to avoid changing callers.
    Note: the shared default namespace is not multi-user isolation.
    """
    if not chunks:
        raise ValueError("Cannot index an empty document.")

    index = get_index()
    index.reset(namespace=namespace)

    batch_size = 100
    for start in range(0, len(chunks), batch_size):
        batch = [
            (str(i), chunk, {"text": chunk})
            for i, chunk in enumerate(chunks[start:start + batch_size], start=start)
        ]
        index.upsert(vectors=batch, namespace=namespace)


def load_faiss_index(namespace="default"):
    """Compatibility wrapper: the live index is stored remotely in Upstash."""
    return get_index(), namespace


def embed_query(query):
    """Upstash embeds query text server-side; no local model is required."""
    return query
