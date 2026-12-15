"""Tests for Upstash raw-text data objects and configuration error handling."""
import os
import unittest
from unittest.mock import MagicMock, patch

from utils import embeddings


class UpstashIndexingTests(unittest.TestCase):
    def setUp(self):
        embeddings.get_index.cache_clear()

    def tearDown(self):
        embeddings.get_index.cache_clear()

    def test_missing_credentials_are_reported_without_values(self):
        with patch.dict(
            os.environ,
            {"UPSTASH_VECTOR_REST_URL": "", "UPSTASH_VECTOR_REST_TOKEN": ""},
        ):
            with self.assertRaises(embeddings.UpstashConfigurationError) as ctx:
                embeddings.get_index()
            self.assertIn("UPSTASH_VECTOR_REST_TOKEN", str(ctx.exception))

    def test_upsert_uses_data_objects_not_numeric_vector_tuples(self):
        index = MagicMock()
        with patch.object(embeddings, "get_index", return_value=index):
            embeddings.save_faiss_index(["first chunk", "second chunk"])
        index.reset.assert_called_once_with(namespace="default")
        index.upsert.assert_called_once()
        kwargs = index.upsert.call_args.kwargs
        self.assertEqual(kwargs["namespace"], "default")
        self.assertEqual(len(kwargs["vectors"]), 2)
        vector = kwargs["vectors"][0]
        self.assertIsInstance(vector, embeddings.Data)
        self.assertEqual(vector.id, "0")
        self.assertEqual(vector.data, "first chunk")
        self.assertEqual(vector.metadata["text"], "first chunk")

    def test_empty_chunks_never_reset_remote_index(self):
        with patch.object(embeddings, "get_index") as get:
            with self.assertRaises(ValueError):
                embeddings.save_faiss_index([])
            get.assert_not_called()

    def test_batching_preserves_unique_ids(self):
        index = MagicMock()
        chunks = [f"chunk-{i}" for i in range(105)]
        with patch.object(embeddings, "get_index", return_value=index):
            embeddings.save_faiss_index(chunks, namespace="test")
        self.assertEqual(index.upsert.call_count, 2)
        first = index.upsert.call_args_list[0].kwargs["vectors"]
        second = index.upsert.call_args_list[1].kwargs["vectors"]
        self.assertEqual(len(first), 100)
        self.assertEqual(len(second), 5)
        self.assertEqual(second[0].id, "100")


if __name__ == "__main__":
    unittest.main()
