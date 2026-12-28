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
import secrets
import subprocess
import tempfile
import sqlite3
import time
import zipfile
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv
from flask import Flask, Response, jsonify, render_template, request, redirect, url_for, session, flash
from pypdf import PdfReader
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.security import generate_password_hash, check_password_hash
import imageio_ffmpeg

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
# Optional developer fallback for the original Windows workspace; hosted env vars take priority.
if not os.getenv("SARVAM_API_KEY"):
    load_dotenv(Path.home() / "Downloads" / "BookBuddy-AI-Global-Day2-4" / "BookBuddy-AI-Global-Day2-4" / ".env")

app = Flask(__name__)
app.secret_key = os.getenv("BOOKBUDDY_SECRET_KEY") or secrets.token_hex(32)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024  # 100 MB transport ceiling; no character-count cap in the editor

SARVAM_BASE = "https://api.sarvam.ai"
CHAT_URL = f"{SARVAM_BASE}/v2/chat/completions"
SARVAM_MODEL = os.getenv("SARVAM_MODEL", "sarvam-105b")
# Voice Agents uses a separate key from the existing speech/chat API key.
VOICE_AGENT_API_BASE = "https://apps.sarvam.ai/api/app-runtime/"
VOICE_AGENT_ORG_ID = os.getenv("SARVAM_VOICE_AGENT_ORG_ID", "01a2a20e-ba6e-7e98-bf5b-aef756e7d378")
VOICE_AGENT_WORKSPACE_ID = os.getenv("SARVAM_VOICE_AGENT_WORKSPACE_ID", "01a2a20e-ba72-7a99-bb46-b85b70f2736e")
VOICE_AGENT_ID = os.getenv("SARVAM_VOICE_AGENT_ID", "Lexora-AI-375f27a6-1513")

LANGUAGES = {
    "English": {"chat": "English", "code": "en-IN", "openlibrary": "eng", "gutenberg": "en", "tts": True},
    "Hindi": {"chat": "Hindi", "code": "hi-IN", "openlibrary": "hin", "gutenberg": "hi", "tts": True},
    "Punjabi": {"chat": "Punjabi", "code": "pa-IN", "openlibrary": "pan", "gutenberg": "pa", "tts": True},
    "Bengali": {"chat": "Bengali", "code": "bn-IN", "openlibrary": "ben", "gutenberg": "bn", "tts": True},
    "Gujarati": {"chat": "Gujarati", "code": "gu-IN", "openlibrary": "guj", "gutenberg": "gu", "tts": True},
    "Kannada": {"chat": "Kannada", "code": "kn-IN", "openlibrary": "kan", "gutenberg": "kn", "tts": True},
    "Malayalam": {"chat": "Malayalam", "code": "ml-IN", "openlibrary": "mal", "gutenberg": "ml", "tts": True},
    "Marathi": {"chat": "Marathi", "code": "mr-IN", "openlibrary": "mar", "gutenberg": "mr", "tts": True},
    "Odia": {"chat": "Odia", "code": "od-IN", "openlibrary": "ori", "gutenberg": "or", "tts": True},
    "Tamil": {"chat": "Tamil", "code": "ta-IN", "openlibrary": "tam", "gutenberg": "ta", "tts": True},
    "Telugu": {"chat": "Telugu", "code": "te-IN", "openlibrary": "tel", "gutenberg": "te", "tts": True},
    "Assamese": {"chat": "Assamese", "code": "as-IN", "openlibrary": "asm", "gutenberg": "", "tts": False},
    "Urdu": {"chat": "Urdu", "code": "ur-IN", "openlibrary": "urd", "gutenberg": "", "tts": False},
}

TRANSLATION_LANGUAGES = {
    "English": "en-IN", "Hindi": "hi-IN", "Bengali": "bn-IN", "Gujarati": "gu-IN",
    "Kannada": "kn-IN", "Malayalam": "ml-IN", "Marathi": "mr-IN", "Odia": "od-IN",
    "Punjabi": "pa-IN", "Tamil": "ta-IN", "Telugu": "te-IN", "Assamese": "as-IN",
    "Bodo": "brx-IN", "Dogri": "doi-IN", "Kashmiri": "ks-IN", "Konkani": "kok-IN",
    "Maithili": "mai-IN", "Manipuri (Meiteilon)": "mni-IN", "Nepali": "ne-IN",
    "Sanskrit": "sa-IN", "Santali": "sat-IN", "Sindhi": "sd-IN", "Urdu": "ur-IN",
}
MAYURA_CODES = {"en-IN", "hi-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN", "mr-IN", "od-IN", "pa-IN", "ta-IN", "te-IN"}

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
        raise AppInputError("Choose English or one of the supported reading languages.")
    return value


def chapter_payload(data: dict[str, Any]) -> tuple[str, str, str]:
    title = str(data.get("title") or "Untitled chapter").strip()[:140]
    chapter = str(data.get("chapter_text") or data.get("text") or "").strip()
    if len(chapter) < 40:
        raise AppInputError("Please provide at least 40 characters of chapter text.")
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
        "model": SARVAM_MODEL, "messages": messages,
        "temperature": 0.2, "max_tokens": max_tokens,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    body = sarvam_post("/v2/chat/completions", payload)
    choices = body.get("choices")
    choice = choices[0] if isinstance(choices, list) and choices else {}
    message = choice.get("message") if isinstance(choice, dict) else {}
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, list):
        content = "\\n".join(item.get("text", "") for item in content
                              if isinstance(item, dict) and isinstance(item.get("text"), str))
    if not isinstance(content, str) or not content.strip():
        app.logger.warning("Sarvam chat returned no usable text; response_keys=%s", list(body.keys()))
        raise SarvamError("Sarvam returned no usable text. Please retry.")
    return content.strip()


def chapter_brief(title: str, chapter: str, language: str) -> str:
    """Create a compact evidence-based brief for long chapters without truncating user text."""
    if len(chapter) <= 18_000:
        return chapter
    sections = []
    start = 0
    while start < len(chapter):
        end = min(start + 16_000, len(chapter))
        if end < len(chapter):
            boundary = max(chapter.rfind("\n\n", start, end), chapter.rfind(". ", start, end), chapter.rfind("। ", start, end))
            if boundary > start + 8_000:
                end = boundary + (2 if chapter[boundary:boundary+2] == "\n\n" else 1)
        section = chapter[start:end].strip()
        if section:
            sections.append(chat([
                {"role": "system", "content": f"Summarise this section faithfully in {LANGUAGES[language]['chat']}. Preserve names, events, arguments and key details. Do not invent."},
                {"role": "user", "content": f"Title: {title}\nSection {len(sections)+1}:\n{section}\n\nCreate concise study notes."},
            ], 450))
        start = end
    notes = "\n\n".join(f"Section {i+1}: {note}" for i, note in enumerate(sections))
    # If a very large book creates too many section notes, recursively condense
    # those notes rather than silently dropping the later chapters.
    while len(notes) > 18_000:
        condensed = []
        cursor = 0
        while cursor < len(notes):
            part = notes[cursor:cursor + 15_000]
            condensed.append(chat([
                {"role": "system", "content": f"Compress these chapter notes faithfully in {LANGUAGES[language]['chat']}. Keep important names, facts, events and arguments. Do not invent."},
                {"role": "user", "content": part},
            ], 500))
            cursor += 15_000
        notes = "\n\n".join(condensed)
    return "COMPACTED NOTES FROM THE FULL CHAPTER (some detail may be compressed):\n" + notes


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


AUTH_DB = BASE_DIR / "bookbuddy_users.sqlite3"

def db_connection():
    conn = sqlite3.connect(AUTH_DB)
    conn.row_factory = sqlite3.Row
    return conn

with db_connection() as _db:
    _db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")

@app.before_request
def require_login():
    public_endpoints = {"login", "register", "static", "health"}
    if request.endpoint in public_endpoints or request.endpoint is None:
        return None
    if not session.get("user_id"):
        if request.path.startswith("/api/"):
            return jsonify(error="Please sign in to continue."), 401
        return redirect(url_for("login", next=request.path))

@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("home"))
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        with db_connection() as db:
            user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear(); session["user_id"] = user["id"]; session["user_email"] = user["email"]
            return redirect(request.args.get("next") or url_for("home"))
        flash("Email or password is incorrect.", "error")
    return render_template("auth.html", mode="login")

@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("home"))
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Enter a valid email address.", "error")
        elif len(password) < 8:
            flash("Use a password with at least 8 characters.", "error")
        else:
            try:
                with db_connection() as db:
                    cur = db.execute("INSERT INTO users(email,password_hash) VALUES(?,?)", (email, generate_password_hash(password)))
                    session.clear(); session["user_id"] = cur.lastrowid; session["user_email"] = email
                return redirect(url_for("home"))
            except sqlite3.IntegrityError:
                flash("An account with that email already exists. Please sign in.", "error")
    return render_template("auth.html", mode="register")

@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.get("/")
def home():
    return render_template(
        "index.html", model=SARVAM_MODEL,
        voice_agent_embed_code=os.getenv("SARVAM_VOICE_AGENT_EMBED_CODE", ""),
        voice_agent_id=VOICE_AGENT_ID,
        voice_agent_ready=bool(os.getenv("SARVAM_VOICE_AGENT_API_KEY", "").strip()),
        user_email=session.get("user_email", ""),
    )


@app.route("/api/sarvam/<path:api_path>", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
def sarvam_voice_agent_proxy(api_path: str):
    """Server-side proxy for Sarvam Voice Agents SDK; never expose its key to the browser."""
    key = os.getenv("SARVAM_VOICE_AGENT_API_KEY", "").strip()
    if not key:
        return jsonify(error="Voice Agent is not configured. Add SARVAM_VOICE_AGENT_API_KEY to the server environment."), 503
    if request.method == "OPTIONS":
        return Response(status=204, headers={"Access-Control-Allow-Origin": request.headers.get("Origin", ""),
                                             "Access-Control-Allow-Headers": "Content-Type, X-Requested-With",
                                             "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE, OPTIONS"})
    url = f"{VOICE_AGENT_API_BASE.rstrip('/')}/{api_path.lstrip('/')}"
    try:
        upstream = requests.request(
            request.method, url, params=request.args,
            headers={"X-API-Key": key, "Content-Type": request.content_type or "application/json"},
            data=request.get_data(), timeout=(10, 60),
        )
    except requests.RequestException:
        return jsonify(error="Could not connect to Sarvam Voice Agents. Please try again."), 502
    excluded = {"content-encoding", "content-length", "transfer-encoding", "connection"}
    headers = [(name, value) for name, value in upstream.headers.items() if name.lower() not in excluded]
    return Response(upstream.content, status=upstream.status_code, headers=headers)


@app.get("/api/health")
def health():
    return jsonify(status="ok", api_key_configured=bool(api_key()), model=SARVAM_MODEL,
                   integrations={"chat": True, "translation": True, "speech_to_text": True,
                                 "text_to_speech": True, "document_ai": True, "dictate": True,
                                 "embeddings": True, "document_translation": True, "dubbing": True,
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
        if lang:
            params["language"] = lang["openlibrary"]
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
    text = text.strip()
    if not text:
        return jsonify(error="No selectable text found. For a scanned PDF, use Sarvam Vision OCR.") ,400
    return jsonify(text=text, filename=uploaded.filename, characters=len(text))


@app.post("/api/summarize")
def summarize():
    try:
        data = request.get_json(silent=True) or {}
        title, chapter, language = chapter_payload(data)
        note = ""
        context = chapter_brief(title, chapter, language)
        output = chat([
            {"role": "system", "content": (
                "You are BookBuddy, a careful multilingual reading companion. Use only the supplied chapter or section notes; do not invent facts. "
                f"Write in {LANGUAGES[language]['chat']}. Use headings: Short Summary, Key Ideas, Important Details, Remember This. "
                "Keep it clear and suitable for students. " + note
            )},
            {"role": "user", "content": f"Title: {title}\n\nChapter or full-chapter notes:\n{context}\n\nCreate a helpful summary."},
        ], 1100)
        return jsonify(summary=output, model=SARVAM_MODEL, language=language,
                       language_note=note)
    except AppInputError as exc:
        return jsonify(error=str(exc)), 400
    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code


@app.post("/api/token-factory/chat")
def token_factory_chat():
    """Run a reading task on a selected OpenAI-compatible Token Factory model."""
    try:
        data = request.get_json(silent=True) or {}
        model = str(data.get("model") or "sarvam-105b").strip()
        allowed_models = {
            "sarvam-105b", "sarvam-105b-conversations", "glm5.3", "glm5.3-flash",
            "gemma4", "deepseekv4.1-flash-1017", "deepseekv4.1-flash-1214",
            "qwen38-27b", "kimi-k3.1-pro", "deepseekv4-pro",
        }
        if model not in allowed_models:
            raise AppInputError("Choose a supported Token Factory model from the list.")
        prompt = str(data.get("prompt") or "").strip()
        if len(prompt) < 3:
            raise AppInputError("Enter a reading task or question.")
        title = str(data.get("title") or "BookBuddy reading task").strip()[:140]
        context = str(data.get("chapter_text") or "").strip()[:90000]
        language = validate_language(data.get("language"))
        messages = [
            {"role": "system", "content": (
                "You are BookBuddy AI, a careful reading companion. Use the supplied chapter as evidence. "
                "If the answer is not in the chapter, say so. Do not invent quotations, plot details or facts. "
                f"Respond in {LANGUAGES[language]['chat']} and format clearly for a student."
            )},
            {"role": "user", "content": f"Task: {prompt}\n\nChapter title: {title}\n\nChapter context:\n{context or '[No chapter supplied]'}"},
        ]
        body = sarvam_post("/v2/chat/completions", {
            "model": model, "messages": messages, "temperature": 0.2, "max_tokens": 1200,
        })
        choices = body.get("choices") or []
        message = (choices[0].get("message") or {}) if choices else {}
        answer = message.get("content")
        if isinstance(answer, list):
            answer = "\n".join(x.get("text", "") for x in answer if isinstance(x, dict))
        if not isinstance(answer, str) or not answer.strip():
            raise SarvamError("The selected model returned no readable answer. Try another model.")
        return jsonify(answer=answer.strip(), model=model, usage=body.get("usage", {}))
    except AppInputError as exc:
        return jsonify(error=str(exc)), 400
    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code


@app.post("/api/prism/evaluate")
def prism_evaluate():
    """Use Sarvam Prism's typed Decisions API to score reading material."""
    try:
        data = request.get_json(silent=True) or {}
        title = str(data.get("title") or "Untitled chapter").strip()[:140]
        chapter = str(data.get("chapter_text") or "").strip()
        if len(chapter) < 40:
            raise AppInputError("Add at least 40 characters of chapter text in the Reading Desk first.")
        state = {"title": title, "chapter_excerpt": chapter[:18000]}
        body = sarvam_post("/v2/systemone", {
            "model": "sarvam-prism", "state": state,
            "questions": {
                "difficulty": {"type": "score", "instructions": "How difficult is this passage for a typical secondary-school reader?", "criteria": ["Beginner", "Accessible", "Moderate", "Advanced", "Very advanced"]},
                "topic": {"type": "choice", "instructions": "Which category best describes the main subject of this passage?", "criteria": {"fiction": "Narrative fiction, story or novel", "personal_growth": "Personal growth, habits or motivation", "science_technology": "Science, technology or mathematics", "history_society": "History, culture or society", "education": "Academic learning or practical instruction", "other": "Another subject or mixed topics"}},
                "has_learning_value": {"type": "noul", "instructions": "Does this passage contain a clear idea, explanation or lesson that a reader can learn from?", "criteria": {"true": "It contains at least one identifiable idea or learning point", "false": "It contains no clear learning point"}},
            },
        }, timeout=(15, 75))
        return jsonify(model="sarvam-prism", answers=body.get("answers", {}), usage=body.get("usage", {}))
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
        try:
            passages = semantic_passages(chapter, question, 4) if len(chapter) > 2500 else [chapter]
            chapter = "\\n\\n[SEMANTICALLY RETRIEVED PASSAGES]\\n\\n".join(passages) or chapter_brief(title, chapter, language)
        except (requests.RequestException, SarvamError):
            chapter = chapter_brief(title, chapter, language)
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


def get_embeddings(texts: list[str]) -> list[list[float]]:
    response = requests.post(
        f"{SARVAM_BASE}/v2/embeddings",
        headers={"api-subscription-key": api_key(), "Content-Type": "application/json"},
        json={"model": "embeddinggemma-2", "input": texts},
        timeout=(15, 90),
    )
    try:
        body = response.json()
    except ValueError:
        body = {}
    if not response.ok:
        raise SarvamError(f"EmbeddingGemma 2 returned HTTP {response.status_code}.")
    items = body.get("data", [])
    return [item.get("embedding", []) for item in items if isinstance(item, dict)]


def semantic_passages(text: str, query: str, limit: int = 4) -> list[str]:
    chunks = [text[i:i+1800] for i in range(0, len(text), 1800)]
    if not chunks:
        return []
    vectors = get_embeddings(["title: none | text: " + c for c in chunks] +
                             ["task: search result | query: " + query])
    if len(vectors) != len(chunks) + 1:
        return []
    qv = vectors[-1]
    scored = []
    for chunk, vector in zip(chunks, vectors[:-1]):
        score = sum(float(a) * float(b) for a, b in zip(qv, vector))
        scored.append((score, chunk))
    return [chunk for _, chunk in sorted(scored, reverse=True)[:limit]]


@app.post("/api/semantic-search")
def semantic_search():
    try:
        data = request.get_json(silent=True) or {}
        _, chapter, _ = chapter_payload(data)
        query = str(data.get("question") or "").strip()
        if len(query) < 3:
            raise AppInputError("Enter a search question of at least 3 characters.")
        passages = semantic_passages(chapter, query)
        return jsonify(passages=passages, model="embeddinggemma-2")
    except AppInputError as exc:
        return jsonify(error=str(exc)), 400
    except (SarvamError, requests.RequestException) as exc:
        return jsonify(error=str(exc)), getattr(exc, "status_code", 502)


@app.post("/api/quiz")
def quiz():
    try:
        data = request.get_json(silent=True) or {}
        title, chapter, language = chapter_payload(data)
        chapter = chapter_brief(title, chapter, language)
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
                # Re-map options so the correct letter is not repeatedly A (or any fixed position).
                option_pairs = [(str(options[k]), k == answer) for k in "ABCD"]
                secrets.SystemRandom().shuffle(option_pairs)
                shuffled = {letter: option_pairs[i][0] for i, letter in enumerate("ABCD")}
                correct_letter = next("ABCD"[i] for i, pair in enumerate(option_pairs) if pair[1])
                cleaned.append({"question": str(q.get("question", "")),
                                "options": shuffled,
                                "answer": correct_letter, "explanation": str(q.get("explanation", ""))})
        if len(cleaned) < 3:
            raise SarvamError("The quiz response did not contain enough valid questions. Try again.")
        return jsonify(questions=cleaned, model=SARVAM_MODEL)
    except AppInputError as exc:
        return jsonify(error=str(exc)), 400
    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code


@app.post("/api/translate")
def translate():
    """Translate one API-safe chunk; the browser streams long passages chunk by chunk."""
    data = request.get_json(silent=True) or {}
    text = str(data.get("text") or "").strip()
    source = str(data.get("source") or "en-IN")
    target = str(data.get("target") or "hi-IN")
    if not text:
        return jsonify(error="Paste some text to translate."), 400
    supported = set(TRANSLATION_LANGUAGES.values())
    model = "mayura:v1" if source in MAYURA_CODES and target in MAYURA_CODES else "sarvam-translate:v1"
    chunk_limit = 950 if model == "mayura:v1" else 1900
    if len(text) > chunk_limit:
        return jsonify(error=f"This section exceeds the {chunk_limit}-character limit for {model}. BookBuddy splits long passages automatically; please retry."), 400
    if source not in supported or target not in supported:
        return jsonify(error="Choose English or one of Sarvam's supported Indian languages."), 400
    if source == target:
        return jsonify(error="Choose two different languages."), 400
    try:
        body = sarvam_post("/translate", {
            "input": text, "source_language_code": source,
            "target_language_code": target, "model": model,
            **({"mode": "modern-colloquial", "output_script": "fully-native"} if model == "mayura:v1" else {}),
        })
        return jsonify(translated_text=body.get("translated_text", ""), model=model)
    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code


@app.post("/api/speak")
def speak():
    data = request.get_json(silent=True) or {}
    text = str(data.get("text") or "").strip()
    language = str(data.get("language") or "English")
    lang = LANGUAGES.get(language)
    if not lang or not lang.get("tts"):
        return jsonify(error="Bulbul supports 11 languages: English, Hindi, Punjabi, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Tamil and Telugu. Assamese and Urdu are not supported by Bulbul."), 400
    if not text or len(text) > 2500:
        return jsonify(error="Select text containing 1–2,500 characters to speak. Your chapter remains unchanged."), 400
    # The documented v4 Flash default persona works with every supported language_code.
    try:
        body = sarvam_post("/text-to-speech", {
            "text": text, "language_code": lang["code"],
            "model": "bulbul:v4-flash",
            "output_audio_codec": "mp3", "speech_sample_rate": 22050,
        })
        audios = body.get("audios") or []
        if not audios:
            raise SarvamError("Bulbul returned no audio. Please try again.")
        return jsonify(audio_base64=audios[0], mime_type="audio/mpeg", model="bulbul:v4-flash")
    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code


@app.post("/api/dictate")
def dictate():
    """Create an asynchronous Sarvam Dictate job for recordings up to one hour."""
    uploaded = request.files.get("audio") or request.files.get("file")
    if not uploaded or not uploaded.filename:
        return jsonify(error="Choose an audio or video recording first."), 400
    if not api_key():
        return jsonify(error="Sarvam API key is not configured."), 503

    # Save the upload to disk rather than loading a long video into application memory.
    if request.content_length and request.content_length > 100 * 1024 * 1024:
        return jsonify(error="Choose a source video or audio file smaller than 100 MB."), 413

    language = (request.form.get("language") or "auto").strip()
    allowed = set(TRANSLATION_LANGUAGES.values()) | {"or-IN"}
    if language not in allowed and language not in {"auto", ""}:
        return jsonify(error="Choose one of the listed Dictate languages."), 400
    # Sarvam Dictate's language code for Odia is or-IN (the Translate API uses od-IN).
    if language == "od-IN":
        language = "or-IN"

    try:
        safe_name = Path(uploaded.filename).name or "voice-note"
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / safe_name
            mp3 = Path(tmp) / "dictate-audio.mp3"
            uploaded.save(source)
            if not source.exists() or source.stat().st_size == 0:
                return jsonify(error="The selected file contains no data. Please choose it again."), 400
            ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
            # Probe metadata only, then extract just the first audio track to a compact speech-friendly file.
            probe = subprocess.run(
                [ffmpeg, "-hide_banner", "-i", str(source)],
                capture_output=True, text=True, timeout=35,
            )
            diagnostic = (probe.stderr or "") + (probe.stdout or "")
            duration_match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", diagnostic)
            if "Audio:" not in diagnostic:
                return jsonify(error="This file has no readable audio track. Choose an audio file or a video with sound."), 400
            if duration_match:
                hours, minutes, seconds = duration_match.groups()
                duration = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
                if duration > 3600.5:
                    return jsonify(error=f"This recording is {duration/60:.1f} minutes long. Sarvam Dictate supports up to 60 minutes per job."), 400
            convert = subprocess.run(
                [ffmpeg, "-y", "-i", str(source), "-map", "0:a:0", "-vn", "-ac", "1", "-ar", "16000", "-b:a", "96k", "-t", "3600", "-f", "mp3", str(mp3)],
                capture_output=True, text=True, timeout=600,
            )
            if convert.returncode != 0 or not mp3.exists() or mp3.stat().st_size < 1000:
                return jsonify(error="Could not extract the audio track. Try an MP3, WAV, M4A or a video with clear sound."), 400
            # The compact MP3 stays comfortably below Sarvam's approximately 100 MB upload gateway limit.
            form_data = {}
            if language and language != "auto":
                form_data["language_code"] = language
            with mp3.open("rb") as audio_stream:
                response = requests.post(
                    f"{SARVAM_BASE}/v2/dictate/jobs",
                    headers={"api-subscription-key": api_key()},
                    files={"file": ("dictate-audio.mp3", audio_stream, "audio/mpeg")},
                    data=form_data,
                    timeout=(30, 600),
                )
        try:
            body = response.json()
        except ValueError:
            body = {}
        if not response.ok:
            err = body.get("error", {}) if isinstance(body, dict) else {}
            detail = err.get("message", "") if isinstance(err, dict) else str(err)
            return jsonify(error=detail or f"Sarvam Dictate job creation failed (HTTP {response.status_code})."), response.status_code
        job_id = body.get("job_id")
        if not job_id:
            return jsonify(error="Sarvam accepted the request but did not return a job ID. Check the Sarvam dashboard before retrying to avoid duplicate billing."), 502
        return jsonify(job_id=job_id, job_state=body.get("job_state", "Accepted"), model="sarvam-dictate-jobs"), 202
    except subprocess.TimeoutExpired:
        return jsonify(error="Audio extraction took too long. Try a smaller MP4, MP3, WAV or M4A recording."), 408
    except requests.Timeout:
        return jsonify(error="The upload timed out. Check the Sarvam dashboard before retrying; the job may have been accepted."), 504
    except requests.RequestException:
        return jsonify(error="Could not reach Sarvam Dictate. Please check your connection and retry only after checking whether a job was created."), 502
    except Exception:
        app.logger.exception("Dictate job creation failed")
        return jsonify(error="Could not process this recording. Try an MP3, WAV, M4A or MP4 file."), 400


@app.get("/api/dictate/<job_id>")
def dictate_job_status(job_id: str):
    """Poll one previously-created Dictate job. Poll no more often than every 5 seconds."""
    if not re.fullmatch(r"[0-9a-fA-F-]{36}", job_id):
        return jsonify(error="Invalid Dictate job ID."), 400
    try:
        response = requests.get(
            f"{SARVAM_BASE}/v2/dictate/jobs/{job_id}",
            headers={"api-subscription-key": api_key()},
            timeout=(15, 45),
        )
        try:
            body = response.json()
        except ValueError:
            body = {}
        if not response.ok:
            err = body.get("error", {}) if isinstance(body, dict) else {}
            detail = err.get("message", "") if isinstance(err, dict) else str(err)
            return jsonify(error=detail or f"Could not check Dictate job (HTTP {response.status_code})."), response.status_code
        state = body.get("job_state", "Pending")
        if state == "Failed":
            err = body.get("error") or {}
            detail = err.get("message", "The recording could not be transcribed.") if isinstance(err, dict) else str(err)
            return jsonify(job_state=state, error=detail), 422
        if state == "Completed":
            result = body.get("result") or {}
            return jsonify(
                job_state=state,
                text=result.get("text", ""),
                transcript=result.get("transcript", ""),
                language_code=result.get("language_code"),
                degraded=result.get("degraded"),
                audio_duration_s=(result.get("usage") or {}).get("audio_duration_s"),
            )
        return jsonify(job_state=state)
    except requests.RequestException:
        return jsonify(error="Could not check transcription progress. Please try again."), 502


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
        return jsonify(error="Choose a supported language for Sarvam Vision OCR."), 400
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
        return jsonify(text=extracted, model="sarvam-vision-v1", job_id=job.job_id)
    except ImportError:
        return jsonify(error="Sarvam SDK is missing. Run: pip install -r requirements.txt"), 500
    except Exception as exc:
        return jsonify(error=f"Document AI could not parse this PDF: {str(exc)[:260]}"), 502


DOCUMENT_TRANSLATION_LANGS = set(TRANSLATION_LANGUAGES.values()) - {"od-IN"}
DOCUMENT_TRANSLATION_LANGS.add("or-IN")


def sarvam_request(method: str, url: str, **kwargs):
    headers = kwargs.pop("headers", {})
    headers["api-subscription-key"] = api_key()
    headers.setdefault("Content-Type", "application/json")
    response = requests.request(method, url, headers=headers, timeout=(20, 120), **kwargs)
    try:
        body = response.json()
    except ValueError:
        body = {}
    if not response.ok:
        err = body.get("error", {}) if isinstance(body, dict) else {}
        detail = err.get("message", "") if isinstance(err, dict) else str(err)
        raise SarvamError(detail or f"Sarvam returned HTTP {response.status_code}.",
                          response.status_code if response.status_code < 500 else 502)
    return body


@app.post("/api/document-translation")
def document_translation_create():
    uploaded = request.files.get("file")
    source = (request.form.get("source") or "en-IN").strip()
    targets = [v.strip() for v in request.form.get("targets", "").split(",") if v.strip()]
    if not uploaded or not uploaded.filename:
        return jsonify(error="Choose a document to translate."), 400
    allowed_ext = {".pdf",".doc",".docx",".odt",".xls",".xlsx",".ods",".ppt",".pptx",".odp",".html",".xhtml",".mhtml",".md",".markdown",".txt"}
    ext = Path(uploaded.filename).suffix.lower()
    if ext not in allowed_ext:
        return jsonify(error="Unsupported document format."), 400
    if source not in DOCUMENT_TRANSLATION_LANGS or not targets or len(targets) > 12 or any(t not in DOCUMENT_TRANSLATION_LANGS for t in targets):
        return jsonify(error="Choose a supported source and 1–12 target languages."), 400
    try:
        created = sarvam_request("POST", f"{SARVAM_BASE}/translate/document/jobs", json={
            "source_language_code": source, "target_language_codes": targets,
            "original_filename": Path(uploaded.filename).name,
            "job_name": Path(uploaded.filename).stem[:255],
        })
        upload = requests.put(created["upload_url"], data=uploaded.read(),
                              headers={"Content-Type": uploaded.mimetype or "application/octet-stream",
                                       "x-ms-blob-type": "BlockBlob"}, timeout=(20, 180))
        upload.raise_for_status()
        job_id = created["job_id"]
        sarvam_request("POST", f"{SARVAM_BASE}/translate/document/jobs/{job_id}/start")
        return jsonify(job_id=job_id, message="Document uploaded; translation is processing.")
    except (SarvamError, requests.RequestException, KeyError) as exc:
        return jsonify(error=str(exc)[:400]), getattr(exc, "status_code", 502)


@app.get("/api/document-translation/<job_id>")
def document_translation_status(job_id):
    try:
        status = sarvam_request("GET", f"{SARVAM_BASE}/translate/document/jobs/{job_id}/live-status")
        translations = status.get("translations", [])
        return jsonify(job_state=status.get("job_state"), progress=status.get("progress", 0),
                       translations=translations)
    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code


@app.post("/api/document-translation/<job_id>/export")
def document_translation_export(job_id):
    lang = (request.get_json(silent=True) or {}).get("language", "")
    if lang not in DOCUMENT_TRANSLATION_LANGS:
        return jsonify(error="Choose a supported export language."), 400
    try:
        result = sarvam_request("POST", f"{SARVAM_BASE}/translate/document/jobs/{job_id}/export",
                                params={"lang": lang})
        return jsonify(export_id=result.get("export_id"), language=lang, state=result.get("export_state", "Pending"))
    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code


@app.get("/api/document-translation/<job_id>/exports")
def document_translation_exports(job_id):
    try:
        results = []
        for lang in request.args.getlist("lang"):
            status = sarvam_request("GET", f"{SARVAM_BASE}/translate/document/jobs/{job_id}/export/status",
                                    params={"lang": lang})
            if status.get("download_url"):
                results.append({"language": lang, "filename": status.get("filename"),
                                "download_url": status["download_url"], "state": status.get("export_state")})
        return jsonify(exports=results)
    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code


@app.post("/api/voice-clone/create")
def voice_clone_create():
    """Create a reusable Content Studio voice clone after explicit user consent."""
    uploaded = request.files.get("file")
    name = str(request.form.get("name") or "BookBuddy narrator").strip()[:80]
    language = str(request.form.get("language") or "en-IN").strip()
    consent = request.form.get("consent") == "true"
    allowed_languages = {"en-IN", "hi-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN", "mr-IN", "od-IN", "pa-IN", "ta-IN", "te-IN", "as-IN"}
    if not uploaded or not uploaded.filename:
        return jsonify(error="Choose a 10–15 second reference voice recording."), 400
    if not consent:
        return jsonify(error="Confirm that you own the voice or have explicit permission to clone it."), 400
    if language not in allowed_languages:
        return jsonify(error="Choose a supported voice-reference language."), 400
    raw = uploaded.read()
    if len(raw) > 50 * 1024 * 1024:
        return jsonify(error="Reference recording must be smaller than 50 MB."), 400
    if not raw:
        return jsonify(error="The reference recording is empty."), 400
    key = api_key()
    if not key:
        return jsonify(error="SARVAM_API_KEY is not configured."), 503
    try:
        response = requests.post(f"{SARVAM_BASE}/voices/create",
            headers={"api-subscription-key": key},
            data={"name": name, "language": language},
            files={"file": (Path(uploaded.filename).name, io.BytesIO(raw), uploaded.mimetype or "audio/wav")},
            timeout=(20, 180))
        try: body = response.json()
        except ValueError: body = {}
        if not response.ok:
            detail = body.get("message") or body.get("error") or f"Sarvam returned HTTP {response.status_code}."
            return jsonify(error=str(detail)[:350]), response.status_code if response.status_code < 500 else 502
        data = body.get("data", body)
        voice_id = data.get("voice_id") or data.get("id")
        if not voice_id:
            return jsonify(error="Sarvam did not return a voice ID."), 502
        return jsonify(voice_id=voice_id, reference_text=data.get("reference_text", ""), name=name)
    except requests.RequestException as exc:
        return jsonify(error=f"Could not create the voice clone: {str(exc)[:250]}"), 502



@app.post("/api/voice-clone/speak")
def voice_clone_speak():
    data = request.get_json(silent=True) or {}
    voice_id = str(data.get("voice_id") or "").strip()
    text = str(data.get("text") or "").strip()
    language_code = str(data.get("language_code") or "en-IN").strip()

    allowed_languages = {
        "en-IN", "hi-IN", "bn-IN", "gu-IN", "kn-IN", "ml-IN",
        "mr-IN", "od-IN", "pa-IN", "ta-IN", "te-IN", "as-IN"
    }

    if not voice_id or len(voice_id) > 200:
        return jsonify(error="Create or enter a valid saved voice ID."), 400

    if not text or len(text) > 1000:
        return jsonify(error="Enter narration text (up to 1,000 characters)."), 400

    if language_code not in allowed_languages:
        return jsonify(error="Choose a supported output language."), 400

    try:
        key = api_key()
        if not key:
            raise SarvamError("SARVAM_API_KEY is not configured.", 503)

        # Translate English narration into the selected output language.
        narration_text = text
        translation_model = None

        if language_code != "en-IN":
            source_language = "en-IN"
            model = (
                "mayura:v1"
                if source_language in MAYURA_CODES
                and language_code in MAYURA_CODES
                else "sarvam-translate:v1"
            )

            chunk_limit = 950 if model == "mayura:v1" else 1900

            if len(text) > chunk_limit:
                raise SarvamError(
                    f"Text exceeds the {chunk_limit}-character translation limit for {model}.",
                    400
                )

            translated = sarvam_post("/translate", {
                "input": text,
                "source_language_code": source_language,
                "target_language_code": language_code,
                "model": model,
                **(
                    {
                        "mode": "modern-colloquial",
                        "output_script": "fully-native"
                    }
                    if model == "mayura:v1"
                    else {}
                ),
            })

            narration_text = str(
                translated.get("translated_text") or ""
            ).strip()

            if not narration_text:
                raise SarvamError("Sarvam translation returned empty text.")

            translation_model = model

        # Generate cloned speech using the translated narration.
        response = requests.post(
            f"{SARVAM_BASE}/voices/clone",
            headers={"api-subscription-key": key},
            files={
                "voice_id": (None, voice_id),
                "text": (None, narration_text),
                "language_code": (None, language_code),
            },
            timeout=(15, 120),
        )

        try:
            body = response.json()
        except ValueError:
            body = {}

        if not response.ok:
            detail = (
                body.get("message")
                or body.get("error")
                or f"Sarvam returned HTTP {response.status_code}."
            )
            raise SarvamError(str(detail)[:350], response.status_code)

        audio = body.get("audio_b64") or body.get("audio")

        if not audio:
            raise SarvamError("Sarvam returned no audio.")

        return jsonify(
            audio=audio,
            mime_type="audio/wav",
            request_id=body.get("request_id"),
            narration_text=narration_text,
            translated=(language_code != "en-IN"),
            translation_model=translation_model
        )

    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code

    except requests.RequestException as exc:
        return jsonify(
            error=f"Could not generate narration: {str(exc)[:250]}"
        ), 502
@app.post("/api/dubbing")
def dubbing_create():
    uploaded = request.files.get("file")
    source = (request.form.get("source") or "auto").strip()
    targets = [v.strip() for v in request.form.get("targets", "").split(",") if v.strip()]
    if not uploaded or not uploaded.filename:
        return jsonify(error="Choose an audio or video file to dub."), 400
    if not targets or len(targets) > 12:
        return jsonify(error="Choose 1–12 dubbing target languages."), 400
    try:
        created = sarvam_request("POST", f"{SARVAM_BASE}/dubbing/jobs", json={
            "src_lang": source, "target_langs": targets,
            "export_options": ["video", "audio", "srt"],
            "voice_cloning": True, "num_speakers": 1,
            "register": "modern-colloquial", "editor_flow": False,
            "job_name": Path(uploaded.filename).stem[:255],
        })
        data = created.get("data", created)
        upload = requests.put(data["upload_url"], data=uploaded.read(),
                              headers={"Content-Type": uploaded.mimetype or "application/octet-stream",
                                       "x-ms-blob-type": "BlockBlob"}, timeout=(20, 300))
        upload.raise_for_status()
        job_id = data["job_id"]
        sarvam_request("POST", f"{SARVAM_BASE}/dubbing/jobs/{job_id}/start")
        return jsonify(job_id=job_id, message="Media uploaded; dubbing job started.")
    except (SarvamError, requests.RequestException, KeyError) as exc:
        return jsonify(error=str(exc)[:400]), getattr(exc, "status_code", 502)


@app.get("/api/dubbing/<job_id>")
def dubbing_status(job_id):
    try:
        progress = sarvam_request("GET", f"{SARVAM_BASE}/dubbing/jobs/{job_id}/live-status")
        exports = sarvam_request("GET", f"{SARVAM_BASE}/dubbing/jobs/{job_id}/export-status",
                                 params={"limit": 100})
        return jsonify(progress=progress.get("data", progress),
                       exports=exports.get("data", {}).get("exports", []))
    except SarvamError as exc:
        return jsonify(error=str(exc)), exc.status_code


@app.errorhandler(RequestEntityTooLarge)
def too_large(_error):
    return jsonify(error="That upload is too large. Please keep files under 100 MB."), 413


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
