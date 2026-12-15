import os

from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge

from utils.pdf_loader import load_pdf
from utils.chunking import create_chunks
from utils.embeddings import save_faiss_index
from utils.retriever import retrieve_context
from utils.generator import generate_answer
from utils.upload_validation import MAX_PDF_BYTES, is_pdf_upload

app = Flask(__name__)

UPLOAD_FOLDER = "documents"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_PDF_BYTES


@app.errorhandler(RequestEntityTooLarge)
def upload_too_large(_error):
    return "Upload too large. The maximum request size is 10 MB.", 413


@app.route("/", methods=["GET", "POST"])
def index():
    answer = ""
    retrieved_context = []
    upload_message = ""
    question = ""

    if request.method == "POST":
        if "pdf" in request.files:
            file = request.files["pdf"]
            filename = secure_filename(file.filename or "")

            if not filename or not is_pdf_upload(filename, file.stream):
                upload_message = "Please select a valid PDF file."
            else:
                filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
                file.save(filepath)
                text = load_pdf(filepath)
                chunks = create_chunks(text) if text.strip() else []

                if not chunks:
                    upload_message = "No readable text was found in this PDF."
                else:
                    save_faiss_index(chunks)
                    upload_message = "PDF uploaded and indexed successfully."

        question = request.form.get("question", "").strip()
        if question:
            retrieved_context = retrieve_context(question)
            if retrieved_context:
                answer = generate_answer(question, retrieved_context)
            else:
                answer = "No indexed document context was found. Upload a readable PDF first."

    return render_template(
        "index.html",
        answer=answer,
        question=question,
        context=retrieved_context,
        upload_message=upload_message,
    )


if __name__ == "__main__":
    # Use a production WSGI server for deployments, not Flask's development server.
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
