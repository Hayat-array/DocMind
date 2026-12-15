"""Generate grounded answers with Groq, created lazily per request."""
import os

from dotenv import load_dotenv
from groq import Groq


def generate_answer(question, context_chunks):
    """Answer a document question using the retrieved chunks."""
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Groq is not configured. Set GROQ_API_KEY in Vercel Environment Variables."
        )

    if not context_chunks:
        return "I couldn't find the answer in the provided document."

    context = "\n\n".join(
        f"Chunk {index}: {chunk}"
        for index, chunk in enumerate(context_chunks, start=1)
    )
    prompt = f"""You are a precise document QA assistant.

Use only the context below. Do not guess, and do not add outside facts.
If the context does not contain the answer, reply exactly:
I couldn't find the answer in the provided document.

Context:
{context}

Question:
{question}

Answer:"""

    response = Groq(api_key=api_key).chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You answer questions only from the provided document context.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.0,
        max_tokens=256,
    )
    return response.choices[0].message.content or ""
