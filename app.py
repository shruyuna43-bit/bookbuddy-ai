"""BookBuddy AI — Flask backend for the Sarvam Year-End Hackathon."""

import io
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from pypdf import PdfReader
from sarvamai import SarvamAI

load_dotenv()

logging.basicConfig(level=logging.INFO)
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB upload limit
MODEL_ID = "sarvam-105b"
ALLOWED_EXTENSIONS = {"txt", "pdf"}
MAX_BOOK_CHARS = 18_000


def get_sarvam_client():
    """Create an SDK client only when the secret is configured."""
    api_key = os.getenv("SARVAM_API_KEY", "").strip()
    if not api_key:
        return None
    return SarvamAI(api_subscription_key=api_key)


def extract_uploaded_text(upload):
    """Extract text from a small TXT or text-based PDF upload."""
    filename = (upload.filename or "").strip()
    extension = Path(filename).suffix.lower().lstrip(".")
    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Please upload a .txt or .pdf file.")

    raw = upload.read()
    if not raw:
        raise ValueError("The uploaded file is empty.")

    if extension == "txt":
        return raw.decode("utf-8-sig", errors="replace").strip()

    reader = PdfReader(io.BytesIO(raw))
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    extracted = "\n".join(pages).strip()
    if not extracted:
        raise ValueError(
            "No selectable text was found in this PDF. For this first version, "
            "please use a text-based PDF or paste the text into the box."
        )
    return extracted


def ask_sarvam(system_prompt, user_prompt, max_tokens=900):
    client = get_sarvam_client()
    if client is None:
        raise RuntimeError("SARVAM_API_KEY is missing. Add it to your local .env file and restart the app.")

    response = client.chat.completions_v2(
        model=MODEL_ID,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=max_tokens,
        reasoning_effort=None,  # Keep simple summaries fast and reserve tokens for the visible answer.
    )
    return response.choices[0].message.content


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "api_key_configured": bool(os.getenv("SARVAM_API_KEY", "").strip()),
        "model": MODEL_ID,
    })


@app.post("/api/test-sarvam")
def test_sarvam():
    try:
        answer = ask_sarvam(
            "You are BookBuddy AI, a friendly reading assistant. Keep replies brief.",
            "Reply with exactly: BookBuddy AI is connected to Sarvam-105B!",
            max_tokens=80,
        )
        return jsonify({"ok": True, "model": MODEL_ID, "message": answer})
    except Exception as exc:  # Do not send exception details or secrets to the browser.
        app.logger.exception("Sarvam connection test failed")
        if "SARVAM_API_KEY is missing" in str(exc):
            return jsonify({"ok": False, "error": str(exc)}), 400
        return jsonify({
            "ok": False,
            "error": "The API request failed. Check your key, available credits, internet connection and the server terminal, then try again.",
        }), 502


@app.post("/api/summarize")
def summarize_book():
    title = (request.form.get("title") or "Untitled book").strip()[:120]
    language = (request.form.get("language") or "English").strip()
    book_text = (request.form.get("book_text") or "").strip()

    upload = request.files.get("book_file")
    if upload and upload.filename:
        try:
            uploaded_text = extract_uploaded_text(upload)
            book_text = "\n\n".join(part for part in [book_text, uploaded_text] if part).strip()
        except ValueError as exc:
            return jsonify({"ok": False, "error": str(exc)}), 400
        except Exception:
            app.logger.exception("Could not read uploaded book")
            return jsonify({"ok": False, "error": "I could not read that file. Try a text-based PDF or TXT file."}), 400

    if len(book_text) < 80:
        return jsonify({"ok": False, "error": "Please paste at least 80 characters of book text or upload a TXT/PDF file."}), 400
    if len(book_text) > MAX_BOOK_CHARS:
        return jsonify({"ok": False, "error": f"For this first version, please keep the text under {MAX_BOOK_CHARS:,} characters. You can summarize one chapter at a time."}), 400

    system_prompt = (
        "You are BookBuddy AI, a careful reading companion for students and book lovers. "
        "Summarize only the supplied text. Do not invent plot details, facts, quotes, "
        "or chapter events. If something is unclear or absent, say so. "
        f"Write the answer in {language}. Use clear headings: Short Summary, Key Ideas, "
        "Important Terms or Characters, and 3 Things to Remember. Keep it readable and useful."
    )
    user_prompt = f"Book or chapter title: {title}\n\nText to summarize:\n{book_text}"

    try:
        result = ask_sarvam(system_prompt, user_prompt, max_tokens=1_200)
        return jsonify({"ok": True, "title": title, "summary": result, "model": MODEL_ID})
    except Exception as exc:
        app.logger.exception("Book summary request failed")
        if "SARVAM_API_KEY is missing" in str(exc):
            return jsonify({"ok": False, "error": str(exc)}), 400
        return jsonify({"ok": False, "error": "Sarvam could not create the summary. Check the API key, credits and server terminal, then retry."}), 502


@app.post("/api/ask")
def ask_about_book():
    """Answer a question using only the chapter text supplied by the reader."""
    payload = request.get_json(silent=True) or {}
    title = (payload.get("title") or "Untitled book").strip()[:120]
    language = (payload.get("language") or "English").strip()[:40]
    book_text = (payload.get("book_text") or "").strip()
    question = (payload.get("question") or "").strip()

    if len(book_text) < 80:
        return jsonify({"ok": False, "error": "Paste at least 80 characters of chapter text in the AI Chapter Summary text box first."}), 400
    if len(book_text) > MAX_BOOK_CHARS:
        return jsonify({"ok": False, "error": f"Please keep the chapter text under {MAX_BOOK_CHARS:,} characters."}), 400
    if not question or len(question) > 500:
        return jsonify({"ok": False, "error": "Enter a question of up to 500 characters."}), 400

    system_prompt = (
        "You are BookBuddy AI, a careful reading tutor. Answer the reader's question "
        "using only the supplied book or chapter text. Do not use outside knowledge "
        "or invent details. If the text does not contain the answer, clearly say: "
        "I cannot find that information in the supplied chapter. Explain your answer "
        f"in {language}, using simple, student-friendly language."
    )
    user_prompt = (
        f"Book or chapter: {title}\n\nSUPPLIED CHAPTER TEXT:\n{book_text}\n\n"
        f"READER'S QUESTION:\n{question}"
    )

    try:
        answer = ask_sarvam(system_prompt, user_prompt, max_tokens=700)
        return jsonify({"ok": True, "answer": answer, "model": MODEL_ID})
    except Exception as exc:
        app.logger.exception("Book question request failed")
        if "SARVAM_API_KEY is missing" in str(exc):
            return jsonify({"ok": False, "error": str(exc)}), 400
        return jsonify({"ok": False, "error": "BookBuddy could not answer right now. Check the API key, available credits and server terminal, then retry."}), 502


@app.errorhandler(413)
def file_too_large(_error):
    return jsonify({"ok": False, "error": "That file is larger than 10 MB. Please choose a smaller file."}), 413


if __name__ == "__main__":
    # Local development only. Use a production WSGI server when deploying.
    app.run(host="127.0.0.1", port=5000, debug=True)
