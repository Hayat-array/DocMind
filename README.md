# DocMind

DocMind is a Flask-based retrieval-augmented generation (RAG) application for asking questions about uploaded PDF documents.

## Features

- Upload PDF files and extract their text.
- Split extracted text into searchable chunks.
- Store and search document chunks using Upstash Vector.
- Generate context-grounded answers with Groq.
- View retrieved context in a chat-style web interface.

## Technology

Python, Flask, pypdf, LangChain text splitters, Upstash Vector, Groq, HTML, CSS and JavaScript.

> **Implementation note:** The functions `save_faiss_index` and `load_faiss_index` retain their legacy names for compatibility, but the current implementation uses Upstash Vector rather than a local FAISS index.

## Getting started

### Requirements

- Python 3.10+ (recommended)
- An Upstash Vector index configured for server-side text embeddings
- A Groq API key

### Install

```bash
git clone https://github.com/Hayat-array/DocMind.git
cd DocMind
python -m venv .venv
```

Activate the environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

Create a `.env` file in the project root with:

```dotenv
GROQ_API_KEY=your_groq_api_key
UPSTASH_VECTOR_REST_URL=your_upstash_vector_rest_url
UPSTASH_VECTOR_REST_TOKEN=your_upstash_vector_rest_token
```

Do not commit `.env` or real API keys.

### Run

```bash
python app.py
```

Open the local URL printed by Flask, upload a PDF, and ask a question.

## How it works

1. `utils/pdf_loader.py` extracts PDF text.
2. `utils/chunking.py` creates text chunks.
3. `utils/embeddings.py` resets the default namespace and upserts chunks to Upstash Vector.
4. `utils/retriever.py` retrieves relevant chunks.
5. `utils/generator.py` uses Groq to produce an answer from the retrieved text.

## Current limitations

- Uploads are stored in the local `documents/` directory.
- Index updates reset the default Upstash namespace; a new upload can replace previously indexed content. This setup is **not suitable for multiple independent users or documents** without isolated namespaces.
- The Flask development server currently runs with `debug=True`; do not expose it directly to the public internet.
- The current upload path does not enforce a PDF extension, MIME/content verification, or an upload size limit. Use only trusted files in a local development environment until upload validation is implemented.
- This project has not yet been verified as production-ready.

## Project checks

Run the Python syntax check without installing dependencies:

```bash
python -m compileall -q app.py utils
```

The GitHub Actions workflow performs this syntax check on pushes and pull requests; it does not replace integration or functional tests.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for local checks and pull-request guidance. Useful improvements include secure upload validation, per-document namespaces, automated tests, and production configuration.

## License

No license is currently included in this repository. Contact the maintainer before reusing or redistributing its code.
