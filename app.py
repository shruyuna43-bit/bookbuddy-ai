"""BookBuddy AI — global multilingual reading companion.

Sarvam integrations: 105B chat, Mayura translation, Saaras speech-to-text,
Bulbul text-to-speech, and Sarvam Vision Document AI (PDF parsing).
Book discovery: Open Library catalogue + Gutendex / Project Gutenberg metadata.
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
import time
import zipfile
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from pypdf import PdfReader
from werkzeug.exceptions import RequestEntityTooLarge

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024

SARVAM_BASE = "https://api.sarvam.ai"
CHAT_URL = f"{SARVAM_BASE}/v2/chat/completions"
SARVAM_MODEL = os.getenv("SARVAM_MODEL", "sarvam-105b")
MAX_CHAPTER_CHARS = 24_000
LANGUAGES = {
    "English": {"chat": "English", "code": "en-IN", "openlibrary": "eng", "gutenberg": "en", "tts": True},
    "Hindi": {"chat": "Hindi", "code": "hi-IN", "openlibrary": "hin", "gutenberg": "hi", "tts": True},
    "Punjabi": {"chat": "Punjabi", "code": "pa-IN", "openlibrary": "pan", "gutenberg": "pa", "tts": True},
    "Mandarin Chinese": {"chat": "Mandarin Chinese (Simplified Chinese characters)", "code": "zh-CN", "openlibrary": "chi", "gutenberg": "zh", "tts": False},
}

class AppInputError(ValueError):
    pass

class SarvamError(RuntimeError):
    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.status_code = status_code


def api_key() -> str:
    return os.getenv("SARVAM_API_KEY", "").strip()


def validate_language(value: Any) -> str:
    value = str(value or "English").strip()
    if value not in LANGUAGES:
        raise AppInputError("Choose English, Hindi, Punjabi, or Mandarin Chinese.")
    return value


def chapter_payload(data: dict[str, Any]) -> tuple[str, str, str]:
    title = str(data.get("title") or "Untitled chapter").strip()[:140]
    chapter = str(data.get("chapter_text") or data.get("text") or "").strip()
    if len(chapter) < 40:
        raise AppInputError("Please provide at least 40 characters of chapter text.")
    if len(chapter) > MAX_CHAPTER_CHARS:
        raise AppInputError(f"Please keep the chapter under {MAX_CHAPTER_CHARS:,} characters.")
    return title, chapter, validate_language(data.get("language"))


def sarvam_post(path: str, payload: dict[str, Any], timeout: tuple[int, int] = (15, 100)) -> dict[str, Any]:
    key = api_key()
    if not key:
        raise SarvamError("Sarvam API key is missing. Add SARVAM_API_KEY to your local .env file or hosting environment.", 503)
    try:
        response = requests.post(
            f"{SARVAM_BASE}{path}",
            headers={"api-subscription-key": key, "Content-Type": "application/json"},
            json=payload,
            timeout=timeout,
        )
    except requests.Timeout as exc:
        raise SarvamError("Sarvam took too long to respond. Please try again.", 504) from exc
    except requests.RequestException as exc:
        raise SarvamError("Could not reach Sarvam. Check your internet connection.", 502) from exc
    try:
        body = response.json()
    except ValueError:
        body = {}
    if not response.ok:
        error = body.get("error") if isinstance(body, dict) else ""
        if isinstance(error, dict):
            detail = error.get("message", "")
        else:
            detail = str(error or body.get("message", "")) if isinstance(body, dict) else ""
        hints = {
            401: "Sarvam did not accept the API key. Check the value in .env.",
            402: "The account may not have enough Sarvam credits.",
            403: "Sarvam rejected the key. Check its status and permissions in Indus.",
            404: "The requested model or endpoint was not found.",
            429: "Sarvam rate limit or model capacity was reached. Wait and retry.",
        }
        message = hints.get(response.status_code, f"Sarvam returned HTTP {response.status_code}.")
        if detail:
            message += f" Details: {detail[:300]}"
        raise SarvamError(message, response.status_code if response.status_code < 500 else 502)
    return body if isinstance(body, dict) else {}


def chat(messages: list[dict[str, str]], max_tokens: int = 1000, json_mode: bool = False) -> str:
    payload: dict[str, Any] = {
    "model": SARVAM_MODEL,
    "messages": messages,
    "temperature": 0.2,
    "max_tokens": max_tokens,
    "reasoning_effort": None,
}
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    body = sarvam_post("/v2/chat/completions", payload)
    try:
        content = body["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise SarvamError("Sarvam replied in an unexpected format. Please try again.") from exc
    if not isinstance(content, str) or not content.strip():
        raise SarvamError("Sarvam returned an empty response. Please try again.")
    return content.strip()


def safe_json(text: str) -> dict[str, Any]:
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end <= start:
            raise SarvamError("The AI response was not valid JSON. Please generate it again.")
        try:
            value = json.loads(text[start:end + 1])
        except json.JSONDecodeError as exc:
            raise SarvamError("The AI response could not be read. Please try again.") from exc
    return value if isinstance(value, dict) else {}


@app.get("/")
def home():
    return render_template("index.html", model=SARVAM_MODEL)


@app.get("/api/health")
def health():
    return jsonify(status="ok", api_key_configured=bool(api_key()), model=SARVAM_MODEL,
                   integrations={"chat": True, "translation": True, "speech_to_text": True,
                                 "text_to_speech": True, "document_ai": True,
                                 "global_catalog": True})


@app.get("/api/library/search")
def library_search():
    """Search Open Library's global catalogue and Gutendex's free ebook index."""
    query = (request.args.get("q") or "popular books").strip()[:140]
    language = (request.args.get("language") or "all").strip()
    free_only = request.args.get("free", "false").lower() == "true"
    results: list[dict[str, Any]] = []
    errors: list[str] = []
    lang = LANGUAGES.get(language)

    # Open Library is a worldwide catalogue; catalogue entries are not all free ebooks.
    try:
        params: dict[str, Any] = {
            "q": query,
            "limit": 12,
            "fields": "key,title,author_name,first_publish_year,cover_i,language,ebook_access,has_fulltext,public_scan_b,ia,isbn",
        }
        if lang and language != "Mandarin Chinese":
            params["language"] = lang["openlibrary"]
        elif lang and language == "Mandarin Chinese":
            params["language"] = "chi"
        res = requests.get("https://openlibrary.org/search.json", params=params, timeout=15,
                           headers={"User-Agent": "BookBuddyAI/1.0 (student hackathon prototype)"})
        res.raise_for_status()
        docs = res.json().get("docs", [])
        for item in docs[:12]:
            key = item.get("key", "")
            access = item.get("ebook_access", "no_ebook")
            if access == "public":
                access_label, free = "Free digital access", True
            elif access in {"borrowable", "printdisabled"}:
                access_label, free = "Borrow / accessible lending", True
            else:
                access_label, free = "Catalogue / preview only", False
            if free_only and not free:
                continue
            cover = f"https://covers.openlibrary.org/b/id/{item['cover_i']}-M.jpg" if item.get("cover_i") else ""
            results.append({
                "id": f"ol:{key}", "title": item.get("title") or "Untitled",
                "author": ", ".join(item.get("author_name", [])[:2]) or "Author not listed",
                "year": item.get("first_publish_year"), "language_codes": item.get("language", [])[:4],
                "cover": cover, "source": "Open Library", "access": access_label,
                "is_free_or_borrowable": free, "url": f"https://openlibrary.org{key}" if key else "https://openlibrary.org/",
                "format_url": "",
            })
    except (requests.RequestException, ValueError) as exc:
        errors.append(f"Open Library: {type(exc).__name__}")

    # Gutendex indexes Project Gutenberg books. `copyright=false` means public domain in the US.
    try:
        params = {"search": query, "page": 1}
        if free_only:
            params["copyright"] = "false"
        if lang:
            params["languages"] = lang["gutenberg"]
        res = requests.get("https://gutendex.com/books/", params=params, timeout=15,
                           headers={"User-Agent": "BookBuddyAI/1.0 student reading project"})
        res.raise_for_status()
        for item in res.json().get("results", [])[:12]:
            formats = item.get("formats") or {}
            read_url = formats.get("text/html; charset=utf-8") or formats.get("text/html") or formats.get("text/plain; charset=utf-8") or formats.get("text/plain") or ""
            if not read_url:
                read_url = f"https://www.gutenberg.org/ebooks/{item.get('id')}"
            authors = [a.get("name", "") for a in item.get("authors", [])]
            languages = item.get("languages", [])
            # Gutendex's copyright=false means public domain in the USA; do not infer this for other records.
            is_us_pd = item.get("copyright") is False
            if free_only and not is_us_pd:
                continue
            access_label = ("Free ebook · public domain in the USA" if is_us_pd
                            else "Project Gutenberg listing · verify access and local rights")
            results.append({
                "id": f"pg:{item.get('id')}", "title": item.get("title") or "Untitled",
                "author": ", ".join(authors[:2]) or "Author not listed", "year": None,
                "language_codes": languages, "cover": item.get("formats", {}).get("image/jpeg", ""),
                "source": "Project Gutenberg", "access": access_label,
                "is_free_or_borrowable": is_us_pd, "url": f"https://www.gutenberg.org/ebooks/{item.get('id')}",
                "format_url": read_url,
            })
    except (requests.RequestException, ValueError) as exc:
        errors.append(f"Project Gutenberg: {type(exc).__name__}")

    # De-duplicate by normalised title + author, preserving source order.
    seen: set[str] = set()
    unique = []
    for book in results:
        identity = re.sub(r"\W+", "", (book["title"] + book["author"]).lower())
        if identity and identity not in seen:
            seen.add(identity)
            unique.append(book)
    if free_only:
        unique = [b for b in unique if b["is_free_or_borrowable"]]
    return jsonify(query=query, language=language, free_only=free_only, results=unique[:18],
                   notice="This is a searchable catalogue, not every book ever published. Free and borrowing options depend on provider availability and local copyright law.",
                   source_errors=errors)


@app.post("/api/extract")
def extract_file():
    uploaded = request.files.get("file")
    if not uploaded or not uploaded.filename:
        return jsonify(error="Choose a TXT or text-based PDF file first."), 400
    raw = uploaded.read()
    try:
        if uploaded.filename.lower().endswith(".txt"):
            text = raw.decode("utf-8-sig")
        elif uploaded.filename.lower().endswith(".pdf"):
            reader = PdfReader(io.BytesIO(raw))
            text = "\n\n".join(page.extract_text() or "" for page in reader.pages)
        else:
            return jsonify(error="Only TXT and PDF files are supported."), 400
    except Exception:
        return jsonify(error="Could not read that file. Try a text-based PDF or UTF-8 TXT file."), 400
    text = text.strip()[:MAX_CHAPTER_CHARS]
    if not text:
        return jsonify(error="No selectable text found. For a scanned PDF, use Sarvam Vision OCR.") ,400
    return jsonify(text=text, filename=uploaded.filename, characters=len(text))


@app.post("/api/summarize")
def summarize():
    try:
        data = request.get_json(silent=True) or {}
        title, chapter, language = chapter_payload(data)
        note = "Mandarin Chinese is experimental here; the published Sarvam-105B language list does not include Mandarin. Check the output carefully." if language == "Mandarin Chinese" else ""
        output = chat([
            {"role": "system", "content": (
                "You are BookBuddy, a careful multilingual reading companion. Use only the supplied chapter; do not invent facts. "
                f"Write in {LANGUAGES[language]['chat']}. Use headings: Short Summary, Key Ideas, Important Details, Remember This. "
                "Keep it clear and suitable for students. " + note
            )},
            {"role": "user", "content": f"Title: {title}\n\nChapter:\n{chapter}\n\nCreate a helpful summary."},
        ], 1100)
        return jsonify(summary=output, model=SARVAM_MODEL, language=language,
                       language_note=note)
    except AppInputError as exc:
        return jsonify(error=str(exc)), 400
    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code


@app.post("/api/ask")
def ask():
    try:
        data = request.get_json(silent=True) or {}
        title, chapter, language = chapter_payload(data)
        question = str(data.get("question") or "").strip()[:600]
        if len(question) < 3:
            raise AppInputError("Write a question of at least 3 characters.")
        answer = chat([
            {"role": "system", "content": (
                "You are BookBuddy, a patient reading tutor. Answer only from the provided chapter. "
                "If the chapter does not answer the question, say that clearly; never invent quotes or plot details. "
                f"Respond in {LANGUAGES[language]['chat']}."
            )},
            {"role": "user", "content": f"Chapter title: {title}\n\nChapter:\n{chapter}\n\nQuestion: {question}"},
        ], 850)
        return jsonify(answer=answer, model=SARVAM_MODEL)
    except AppInputError as exc:
        return jsonify(error=str(exc)), 400
    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code


@app.post("/api/quiz")
def quiz():
    try:
        data = request.get_json(silent=True) or {}
        title, chapter, language = chapter_payload(data)
        difficulty = str(data.get("difficulty") or "Easy").title()
        if difficulty not in {"Easy", "Medium", "Hard"}:
            difficulty = "Easy"
        prompt = (
            f"Create 5 multiple-choice reading-comprehension questions based only on this chapter. Difficulty: {difficulty}. "
            f"Write all question text, options and explanations in {LANGUAGES[language]['chat']}. "
            "Return JSON only: {\"questions\":[{\"question\":\"...\",\"options\":{\"A\":\"...\",\"B\":\"...\",\"C\":\"...\",\"D\":\"...\"},\"answer\":\"A\",\"explanation\":\"...\"}]}"
        )
        data_out = safe_json(chat([
            {"role": "system", "content": "You create accurate reading comprehension quizzes. Return valid JSON only."},
            {"role": "user", "content": f"{prompt}\n\nTitle: {title}\n\nChapter:\n{chapter}"},
        ], 1700, True))
        cleaned = []
        for q in data_out.get("questions", [])[:5]:
            if not isinstance(q, dict):
                continue
            options = q.get("options") or {}
            answer = str(q.get("answer", "")).upper()
            if answer in "ABCD" and all(str(options.get(k, "")).strip() for k in "ABCD"):
                cleaned.append({"question": str(q.get("question", "")),
                                "options": {k: str(options[k]) for k in "ABCD"},
                                "answer": answer, "explanation": str(q.get("explanation", ""))})
        if len(cleaned) < 3:
            raise SarvamError("The quiz response did not contain enough valid questions. Try again.")
        return jsonify(questions=cleaned, model=SARVAM_MODEL)
    except AppInputError as exc:
        return jsonify(error=str(exc)), 400
    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code


@app.post("/api/translate")
def translate():
    """Use Mayura for supported English/Indic language pairs; Mandarin is not supported by Mayura."""
    data = request.get_json(silent=True) or {}
    text = str(data.get("text") or "").strip()
    source = str(data.get("source") or "en-IN")
    target = str(data.get("target") or "hi-IN")
    if not text or len(text) > 950:
        return jsonify(error="Enter text up to 950 characters for Mayura translation."), 400
    supported = {"en-IN", "hi-IN", "pa-IN"}
    if source not in supported or target not in supported:
        return jsonify(error="Mayura translation in this app currently supports English, Hindi and Punjabi only. Mandarin is not in Sarvam's published translation language list."), 400
    try:
        body = sarvam_post("/translate", {
            "input": text, "source_language_code": source,
            "target_language_code": target, "model": "mayura:v1",
            "mode": "modern-colloquial", "output_script": "fully-native",
        })
        return jsonify(translated_text=body.get("translated_text", ""), model="mayura:v1")
    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code


@app.post("/api/speak")
def speak():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text") or "").strip()
    language = str(data.get("language") or "English")
    code = {"English": "en-IN", "Hindi": "hi-IN", "Punjabi": "pa-IN"}.get(language)
    if not code:
        return jsonify(error="Bulbul voice output supports English, Hindi and Punjabi in this app. Mandarin speech is not supported by Bulbul's published language list."), 400
    if not text or len(text) > 2400:
        return jsonify(error="Select text containing 1–2,400 characters to speak."), 400
    try:
        body = sarvam_post("/text-to-speech", {
            "text": text, "target_language_code": code, "language_code": code,
            "model": "bulbul:v4-flash", "speaker": "simran_en_customer",
            "output_audio_codec": "mp3", "speech_sample_rate": 22050,
        })
        audios = body.get("audios") or []
        if not audios:
            raise SarvamError("Bulbul returned no audio. Please try again.")
        return jsonify(audio_base64=audios[0], mime_type="audio/mpeg", model="bulbul:v4-flash")
    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code


@app.post("/api/transcribe")
def transcribe():
    uploaded = request.files.get("audio")
    if not uploaded or not uploaded.filename:
        return jsonify(error="Choose a short audio recording first."), 400
    if not api_key():
        return jsonify(error="Add SARVAM_API_KEY to .env first."), 503
    try:
        response = requests.post(
            f"{SARVAM_BASE}/speech-to-text",
            headers={"api-subscription-key": api_key()},
            files={"file": (uploaded.filename, uploaded.stream, uploaded.mimetype or "audio/webm")},
            data={"model": "saaras:v4", "mode": "transcribe"}, timeout=(15, 60),
        )
        body = response.json()
        if not response.ok:
            msg = (body.get("error") or {}).get("message", "") if isinstance(body.get("error"), dict) else str(body.get("error", ""))
            return jsonify(error=msg or f"Saaras returned HTTP {response.status_code}."), response.status_code
        return jsonify(transcript=body.get("transcript", ""), language_code=body.get("language_code", "unknown"), model="saaras:v4")
    except requests.RequestException:
        return jsonify(error="Could not reach Saaras. Please retry."), 502
    except ValueError:
        return jsonify(error="Saaras returned an unreadable response."), 502


@app.post("/api/document/parse")
def document_parse():
    """Use Sarvam Vision Document AI Parse for scanned/text-layout PDFs (up to 20 pages)."""
    uploaded = request.files.get("file")
    language = str(request.form.get("language") or "en-IN")
    if not uploaded or not uploaded.filename or not uploaded.filename.lower().endswith(".pdf"):
        return jsonify(error="Choose a PDF file for Sarvam Vision Document AI."), 400
    allowed = {v["code"] for v in LANGUAGES.values() if v["code"] != "zh-CN"}
    if language not in allowed:
        return jsonify(error="Sarvam Vision OCR language must be English, Hindi or Punjabi in this interface."), 400
    if not api_key():
        return jsonify(error="Add SARVAM_API_KEY to .env first."), 503
    try:
        from sarvamai import SarvamAI
        client = SarvamAI(api_subscription_key=api_key())
        raw = uploaded.read()
        job = client.doc_ai.parse(file=[(uploaded.filename, io.BytesIO(raw), "application/pdf")],
                                  language=language, output_format="md", content_type="printed")
        terminal = {"completed", "partially_completed", "failed", "rejected"}
        status = None
        for _ in range(30):
            status = client.doc_ai.get_status(job_id=job.job_id)
            if status.status in terminal:
                break
            time.sleep(3)
        if status is None or status.status not in {"completed", "partially_completed"}:
            state = getattr(status, "status", "timeout")
            return jsonify(error=f"Sarvam Vision parse did not complete (status: {state}). Try a shorter PDF (up to 20 pages)."), 502
        download = client.doc_ai.get_download_url(job_id=job.job_id)
        archive = requests.get(download.url, timeout=45)
        archive.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(archive.content)) as zf:
            md_files = [n for n in zf.namelist() if n.lower().endswith(".md")]
            if not md_files:
                raise ValueError("No Markdown output was included by Document AI.")
            extracted = zf.read(md_files[0]).decode("utf-8", errors="replace")
        return jsonify(text=extracted[:MAX_CHAPTER_CHARS], model="sarvam-vision-v1", job_id=job.job_id)
    except ImportError:
        return jsonify(error="Sarvam SDK is missing. Run: pip install -r requirements.txt"), 500
    except Exception as exc:
        return jsonify(error=f"Document AI could not parse this PDF: {str(exc)[:260]}"), 502


@app.errorhandler(RequestEntityTooLarge)
def too_large(_error):
    return jsonify(error="That upload is too large. Please keep files under 12 MB."), 413


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
