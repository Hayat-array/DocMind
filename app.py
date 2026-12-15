"""Flask entry point for DocMind, including Vercel serverless deployments."""
import logging
import os
import tempfile

from flask import Flask, render_template, request
from werkzeug.exceptions import RequestEntityTooLarge

from utils.pdf_loader import load_pdf
from utils.chunking import create_chunks
from utils.embeddings import UpstashConfigurationError, save_faiss_index
from utils.retriever import retrieve_context
from utils.generator import generate_answer

logger = logging.getLogger(__name__)
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB
PDF_LIMIT = 10 * 1024 * 1024


@app.errorhandler(RequestEntityTooLarge)
def too_large(error):
    return render_template(
        "index.html",
        answer="",
        question="",
        context=[],
        upload_message="",
        upload_error="PDF upload must be smaller than 10 MB.",
    ), 413


@app.route("/", methods=["GET", "POST"])
def index():
    answer = ""
    context = []
    upload_message = ""
    upload_error = ""
    question = ""

    if request.method == "POST":
        if "pdf" in request.files:
            file = request.files["pdf"]
            if not file.filename or not file.filename.lower().endswith(".pdf"):
                upload_error = "Please choose a PDF file."
            elif file.stream.read(5) != b"%PDF-":
                upload_error = "This file does not appear to be a valid PDF."
            else:
                file.stream.seek(0)
                # Vercel's source directory is read-only. Temporary files are
                # permitted under /tmp and are deleted after each request.
                path = None
                try:
                    with tempfile.NamedTemporaryFile(
                        prefix="docmind-", suffix=".pdf", delete=False
                    ) as tmp:
                        path = tmp.name
                        while True:
                            block = file.stream.read(1024 * 1024)
                            if not block:
                                break
                            tmp.write(block)

                    text = load_pdf(path)
                    if not text.strip():
                        upload_error = "No extractable text was found in the PDF."
                    else:
                        chunks = create_chunks(text)
                        if not chunks:
                            upload_error = "No usable text chunks were found."
                        else:
                            save_faiss_index(chunks)
                            upload_message = "PDF uploaded and indexed successfully."
                except UpstashConfigurationError:
                    logger.warning("DocMind Upstash environment variables are missing")
                    upload_error = (
                        "Upstash is not configured for this deployment. "
                        "Set UPSTASH_VECTOR_REST_URL and "
                        "UPSTASH_VECTOR_REST_TOKEN for the Vercel Preview environment."
                    )
                except Exception:
                    logger.exception("DocMind PDF indexing failed")
                    upload_error = (
                        "Document indexing failed. Confirm the Upstash REST URL/token "
                        "and use an Upstash Vector index created with an embedding model. "
                        "See the Vercel Runtime Logs for the exact error."
                    )
                finally:
                    if path and os.path.exists(path):
                        os.remove(path)

        question = request.form.get("question", "").strip()
        if question:
            try:
                context = retrieve_context(question)
                answer = generate_answer(question, context)
            except Exception:
                logger.exception("DocMind question answering failed")
                answer = (
                    "Question answering is unavailable. Check Groq and "
                    "Upstash configuration in the deployment."
                )

    return render_template(
        "index.html",
        answer=answer,
        question=question,
        context=context,
        upload_message=upload_message,
        upload_error=upload_error,
    )


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
