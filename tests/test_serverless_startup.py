"""Regression tests for serverless startup without Vercel credentials."""
import io
import os
import unittest
from unittest.mock import patch


class ServerlessStartupTests(unittest.TestCase):
    def test_import_and_home_page_without_service_keys(self):
        with patch.dict(
            os.environ,
            {
                "GROQ_API_KEY": "",
                "UPSTASH_VECTOR_REST_URL": "",
                "UPSTASH_VECTOR_REST_TOKEN": "",
            },
        ):
            from app import app
            response = app.test_client().get("/")
            self.assertEqual(response.status_code, 200)
            self.assertIn(b"DocMind", response.data)

    def test_invalid_pdf_does_not_use_external_services(self):
        from app import app
        response = app.test_client().post(
            "/",
            data={"pdf": (io.BytesIO(b"not a PDF"), "document.pdf")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"valid PDF", response.data)

    def test_file_size_limit(self):
        from app import app
        response = app.test_client().post(
            "/",
            data={"pdf": (io.BytesIO(b"%PDF-" + b"x" * (10 * 1024 * 1024)), "document.pdf")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 413)

    def test_answer_without_context_is_safe(self):
        from utils.generator import generate_answer
        self.assertEqual(
            generate_answer("hello", []),
            "I couldn't find the answer in the provided document.",
        )


if __name__ == "__main__":
    unittest.main()
