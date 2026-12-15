import io
import unittest

from utils.upload_validation import is_pdf_upload


class PdfUploadValidationTests(unittest.TestCase):
    def test_valid_pdf_header(self):
        self.assertTrue(is_pdf_upload("sample.pdf", io.BytesIO(b"%PDF-1.7\nexample")))

    def test_reject_non_pdf_extension(self):
        self.assertFalse(is_pdf_upload("sample.txt", io.BytesIO(b"%PDF-1.7\n")))

    def test_reject_fake_pdf(self):
        self.assertFalse(is_pdf_upload("sample.pdf", io.BytesIO(b"not-a-pdf")))

    def test_reject_empty_name(self):
        self.assertFalse(is_pdf_upload("", io.BytesIO(b"%PDF-1.7\n")))

    def test_keeps_stream_position(self):
        stream = io.BytesIO(b"%PDF-1.7\n")
        self.assertTrue(is_pdf_upload("sample.PDF", stream))
        self.assertEqual(stream.tell(), 0)


if __name__ == "__main__":
    unittest.main()
