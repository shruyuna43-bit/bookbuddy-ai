# BookBuddy AI — Global Reading Companion

**Team:** PageForge AI (solo)  
**Track:** Read More Books  
**Stack:** Python, Flask, HTML, CSS, JavaScript, Sarvam AI

BookBuddy AI brings together a searchable international book catalogue, legally available free/borrowable reading links, AI study tools, language options, voice features and a personal reading tracker.

## Important scope and access note

BookBuddy searches **Open Library's catalogue** and **Project Gutenberg's ebook metadata**. It does not contain every book ever published and it does not bypass copyright. A catalogue record may be preview-only; a digital title may be borrow-only; a Project Gutenberg title is labelled as a US public-domain listing. Users should follow the source site's terms and check copyright law in their own country. BookBuddy links out to the provider for reading, borrowing or downloading.

## Language support

- **English, Hindi and Punjabi:** used in the AI reading workflow. Sarvam 105B, Mayura (translation), Bulbul (speech) and Saaras (speech recognition) have published support for these languages, within each product's own language list.
- **Mandarin Chinese:** available as a catalogue filter and an experimental 105B prompt/output option. Mandarin is not in Sarvam's published supported-language lists for 105B, Mayura, Bulbul, Saaras or Sarvam Vision. Do not present Mandarin translation, OCR or voice as production-supported by Sarvam; test any 105B output carefully.

## Features in this package

1. Global book discovery: Open Library + Project Gutenberg/Gutendex search.
2. Free/borrowable filter and provider-owned read/borrow links.
3. Sarvam 105B chapter summaries, grounded Q&A and multiple-choice quizzes.
4. TXT and text-based PDF extraction.
5. Optional Sarvam Vision Document AI parse for scanned PDFs (up to 20 pages per parse request, using supported English/Indic OCR language codes).
6. Mayura translation for supported English/Hindi/Punjabi pairs.
7. Saaras v4 short voice-clip transcription (REST is for clips up to 30 seconds).
8. Bulbul v4 Flash text-to-speech for English, Hindi and Punjabi (up to 2,500 characters per REST request).
9. Reading minutes, completed-book counter and saved-book favourites stored locally in the user's browser.

## 1. Windows setup

Extract this ZIP. Open the folder containing `app.py` directly in VS Code. Do not open its parent folder if it only contains another nested project folder.

In VS Code, select **Terminal → New Terminal** and run:

```powershell
py --version
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this in the same terminal, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Install packages:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create the local environment file:

```powershell
Copy-Item .env.example .env
notepad .env
```

In `.env`, replace the placeholder with your real Indus key:

```text
SARVAM_API_KEY=YOUR_PRIVATE_INDUS_KEY
SARVAM_MODEL=sarvam-105b
```

Save the file. Keep `.env` private; `.gitignore` excludes it. Never paste the key in Python, JavaScript, screenshots, README or GitHub. If a key was ever pushed publicly, revoke it and create a new one.

Start the app:

```powershell
python app.py
```

Open `http://127.0.0.1:5000` and check `http://127.0.0.1:5000/api/health`.

## 2. First test sequence

1. In Discover Books, search `Pride and Prejudice` and try the Free / borrowable filter.
2. Open a provider link. BookBuddy does not host the full text of third-party books.
3. Load `samples/sample_chapter.txt` into the reading desk (paste it or upload it).
4. Generate a chapter summary.
5. Ask a question about the chapter.
6. Generate a quiz and check the answers.
7. Try Mayura translation from English to Hindi or Punjabi (keep it under 950 characters).
8. Try Listen with Bulbul using English, Hindi or Punjabi (up to 2,400 characters in this app).
9. Upload a short voice clip (30 seconds or less) for Saaras transcription.
10. For a scanned printed PDF, choose the PDF under Scanned PDF OCR and use Sarvam Vision. Keep the file to 20 pages or fewer; Sarvam's API credit usage applies.
11. Test Mandarin as an experimental text-output option only. Do not use Bulbul/Mayura/Saaras/Sarvam Vision Mandarin options; their published language lists do not include Mandarin.

## 3. GitHub: replace old project files but keep your repo history

Recommended: **do not delete the GitHub repository itself**. Keep the existing repository and its `.git` history; replace its application files with this fresh package as a new commit.

1. Make a backup copy of your existing local project folder.
2. Open your existing cloned repository folder (the one where `git status` works and `git remote -v` shows your GitHub URL).
3. Keep its hidden `.git` folder. Keep your local `.env` and `.venv` only if you want to reuse them; neither is uploaded because `.gitignore` excludes them.
4. Replace the old tracked project files with the files from this package: `app.py`, `templates/`, `static/`, `requirements.txt`, `.env.example`, `.gitignore`, `README.md`, `Procfile`, `render.yaml`, and `samples/`.
5. Ensure `.env.example` contains only the placeholder, not your real API key.
6. In PowerShell, from the cloned repository folder, run:

```powershell
git status
git add -A
git status
```

Check carefully that `.env` and `.venv` are not staged. Then:

```powershell
git commit -m "Rebuild BookBuddy AI as a multilingual global reading companion"
git push
```

This replaces the current project contents in the latest GitHub commit while preserving earlier commit history. If you intentionally want to erase history too, that is a separate destructive operation and is not recommended for a hackathon project.

## 4. Deploy on Render

1. Push the updated public repository to GitHub.
2. Open <https://dashboard.render.com/> and choose **New → Web Service**.
3. Connect GitHub and choose `bookbuddy-ai`.
4. Render should detect `render.yaml`; otherwise set:
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn app:app`
   - Health check path: `/api/health`
5. Add environment variables in Render:
   - `SARVAM_API_KEY` = your private Indus key
   - `SARVAM_MODEL` = `sarvam-105b`
6. Deploy and open the Render URL. Test `/api/health`, book search, summary, Q&A and quiz.

The free hosting tier may spin down when idle and may have resource/time limits. Public visitors can consume your API credits; this prototype does not yet have user accounts, rate limiting or abuse protection. Monitor Indus credit usage. Do not put the API key in client-side JavaScript.

## 5. Product/API map

| Sarvam product | Feature in BookBuddy | Notes |
|---|---|---|
| Sarvam 105B | Summary, Q&A, quiz | V2 Chat Completions |
| Mayura | Text translation | English, Hindi, Punjabi pairs in this app |
| Saaras v4 | Voice question transcription | REST clips up to 30 seconds |
| Bulbul v4 Flash | Read summaries aloud | English, Hindi, Punjabi; 2,500 chars/request |
| Sarvam Vision / Document AI | Parse scanned PDFs | Printed-document parse flow; English/Indic language codes |

Book discovery is provided by Open Library and Gutendex, not by Sarvam.

## 6. Troubleshooting

- **CSS looks unstyled:** confirm `static/style.css` exists beside `templates/` and `app.py`. Open `/static/style.css`; it should display CSS, not a 404.
- **`app.py` not found:** in the VS Code terminal, run `Get-Location` and `Test-Path .\app.py`. Open the exact folder containing `app.py`.
- **API key not configured:** confirm `.env` is beside `app.py` and is named `.env`, not `.env.txt`. Check `SARVAM_API_KEY=` has the real key locally.
- **Sarvam 401/403:** check the key in Indus; revoke/rotate a key if it was exposed.
- **402:** check remaining API credits.
- **429:** wait and retry later.
- **Book search empty:** try a wider query; provider catalogues and language coverage vary.
- **Mandarin limitations:** Mandarin is experimental for 105B prompt output and is not supported in the published Sarvam translation, speech or OCR language lists used here.

## Official documentation

- Sarvam [V2 Chat Completions](https://docs.sarvam.ai/api/token-factory/chat-completions)
- Sarvam [Text Translation / Mayura](https://docs.sarvam.ai/api/api-guides-tutorials/text-processing/translation)
- Sarvam [Saaras speech-to-text](https://docs.sarvam.ai/api/api-guides-tutorials/speech-to-text/rest-api)
- Sarvam [Bulbul text-to-speech](https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/rest-api)
- Sarvam [Document AI Parse](https://docs.sarvam.ai/api/api-guides-tutorials/document-ai/how-to/parse)
- Sarvam [Supported languages](https://docs.sarvam.ai/api/getting-started/supported-languages)
- [Open Library Search API](https://openlibrary.org/dev/docs/api/search)
- [Gutendex API](https://gutendex.com/)

---

**Project:** BookBuddy AI  
**Team:** PageForge AI  
**Track:** Read More Books  
**Builder:** Solo participant
