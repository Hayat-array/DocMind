"""Regression tests for Upstash's raw-text REST indexing endpoint."""
import io
import json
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
            with self.assertRaises(embeddings.UpstashConfigurationError):
                embeddings.get_index()

    def test_upsert_posts_raw_text_to_embedding_endpoint(self):
        index = MagicMock()
        response = io.BytesIO(b'{"result": "Success"}')
        with patch.dict(
            os.environ,
            {
                "UPSTASH_VECTOR_REST_URL": "https://example.upstash.io",
                "UPSTASH_VECTOR_REST_TOKEN": "example-test-only-token",
            },
        ), patch.object(embeddings, "get_index", return_value=index), patch.object(
            embeddings, "urlopen"
        ) as open_url:
            open_url.return_value.__enter__.return_value = response
            embeddings.save_faiss_index(["first chunk", "second chunk"])

        index.reset.assert_called_once_with(namespace="default")
        request = open_url.call_args.args[0]
        self.assertEqual(request.full_url, "https://example.upstash.io/upsert-data/default")
        self.assertEqual(request.get_method(), "POST")
        payload = json.loads(request.data)
        self.assertEqual(payload[0]["id"], "0")
        self.assertEqual(payload[0]["data"], "first chunk")
        self.assertEqual(payload[0]["metadata"]["text"], "first chunk")

    def test_empty_chunks_do_not_reset_remote_index(self):
        with patch.object(embeddings, "get_index") as get:
            with self.assertRaises(ValueError):
                embeddings.save_faiss_index([])
            get.assert_not_called()

    def test_batching_maintains_unique_ids(self):
        index = MagicMock()
        requests = []

        def fake_open(request, timeout=25):
            requests.append(request)
            response = MagicMock()
            response.__enter__.return_value = io.BytesIO(b'{"result":"Success"}')
            return response

        with patch.dict(
            os.environ,
            {
                "UPSTASH_VECTOR_REST_URL": "https://example.upstash.io",
                "UPSTASH_VECTOR_REST_TOKEN": "example-test-only-token",
            },
        ), patch.object(embeddings, "get_index", return_value=index), patch.object(
            embeddings, "urlopen", side_effect=fake_open
        ):
            embeddings.save_faiss_index([f"chunk-{i}" for i in range(105)], namespace="test")

        self.assertEqual(len(requests), 2)
        first = json.loads(requests[0].data)
        second = json.loads(requests[1].data)
        self.assertEqual(len(first), 100)
        self.assertEqual(len(second), 5)
        self.assertEqual(second[0]["id"], "100")


if __name__ == "__main__":
    unittest.main()
