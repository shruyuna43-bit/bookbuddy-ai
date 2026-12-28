# BookBuddy AI — Global Reading Companion

**Team:** PageForge AI (solo)  
**Track:** Read More Books  
**Stack:** Python, Flask, HTML, CSS, JavaScript, Sarvam AI

BookBuddy AI brings together a searchable international book catalogue, legally available free/borrowable reading links, AI study tools, language options, voice features and a personal reading tracker.

## Important scope and access note

BookBuddy searches **Open Library's catalogue** and **Project Gutenberg's ebook metadata**. It does not contain every book ever published and it does not bypass copyright. A catalogue record may be preview-only; a digital title may be borrow-only; a Project Gutenberg title is labelled as a US public-domain listing. Users should follow the source site's terms and check copyright law in their own country. BookBuddy links out to the provider for reading, borrowing or downloading.

## Language support

- **Multilingual translation:** English plus all 22 scheduled Indian languages. Mayura handles Hindi, Punjabi, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Tamil, Telugu and English; Sarvam Translate handles the wider 22-language set. Long passages are split into API-safe sections and assembled in the interface.
- **AI reading output:** Sarvam 105B prompts are available in the same ten Indian languages and English. The translation panel supports English and all 22 scheduled Indian languages: Mayura handles its 10 Indic languages plus English; Sarvam Translate handles the wider 22-language set.
- **Voice:** Bulbul TTS and Saaras speech transcription remain limited to their published language support in this app (English, Hindi and Punjabi). Other language selections do not imply voice support.

## Features in this package

1. Global book discovery: Open Library + Project Gutenberg/Gutendex search.
2. Free/borrowable filter and provider-owned read/borrow links.
3. Sarvam 105B chapter summaries, grounded Q&A and multiple-choice quizzes.
4. TXT and text-based PDF extraction.
5. Optional Sarvam Vision Document AI parse for scanned PDFs (up to 20 pages per parse request, using supported English/Indic OCR language codes).
6. Mayura and Sarvam Translate for English and India’s 22 scheduled languages, with automatic long-text chunking (1,000 characters per Mayura request; 2,000 per Sarvam Translate request).
7. Saaras v4 short voice-question transcription (REST is for clips up to 30 seconds); Sarvam Dictate Jobs handles uploaded audio/video recordings up to 1 hour.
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
7. Try translation using any supported Indian language. Paste a long passage; BookBuddy automatically splits it into provider-sized sections and shows progress.
8. Try Listen with Bulbul using English, Hindi or Punjabi (up to 2,400 characters in this app).
9. Upload an audio or video recording up to 60 minutes for Sarvam Dictate Jobs; the optional translation selector uses the separate translation API.
10. For a scanned printed PDF, choose the PDF under Scanned PDF OCR and use Sarvam Vision. Keep the file to 20 pages or fewer; Sarvam's API credit usage applies.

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
| Mayura / Sarvam Translate | Text translation | English + 22 scheduled Indian languages; long passages split into API-safe sections |
| Saaras v4 | Short voice-question transcription | REST clips up to 30 seconds |
| Sarvam Dictate Jobs | Long audio/video voice-note transcription | Up to 1 hour per job; about 100 MB gateway limit |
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


## Additional Sarvam integrations

- **Bulbul v4 Flash:** speech output is enabled for all 11 supported languages. Assamese and Urdu are intentionally not listed for Bulbul TTS.
- **Dictate:** short voice-note cleanup (`/api/dictate`), including Assamese and Urdu language detection/support.
- **EmbeddingGemma 2:** semantic passage retrieval is used in Ask BookBuddy for longer chapters; vectors are generated on demand and are not persisted.
- **Document Translation:** upload supported office/PDF/text files, poll the asynchronous translation job, and export completed target languages.
- **Voice Agents:** create and deploy an agent in Sarvam Indus, copy its official widget embed snippet, and set that complete snippet as `SARVAM_VOICE_AGENT_EMBED_CODE` in the server environment. The app does not invent an agent ID or expose the API key to the browser.

All Sarvam API keys must remain server-side in `.env` or the hosting environment. Never commit `.env`.

## Lexora AI — Sarvam Voice Agents

BookBuddy includes a browser voice-session panel for the Sarvam Voice Agent `BookBuddy-edad76be-e650`. It uses Sarvam's `@sarvam/voice-agents-sdk` browser client and a same-origin Flask proxy so the Voice Agents API key is never placed in frontend JavaScript.

Configure these variables in your local `.env` file or hosting environment:

```env
# Keep the existing SARVAM_API_KEY unchanged. This is a separate Voice Agents key.
SARVAM_VOICE_AGENT_API_KEY=your_voice_agents_api_key_here
SARVAM_VOICE_AGENT_ID=BookBuddy-edad76be-e650
SARVAM_VOICE_AGENT_ORG_ID=01a2a20e-ba6e-7e98-bf5b-aef756e7d378
SARVAM_VOICE_AGENT_WORKSPACE_ID=01a2a20e-ba72-7a99-bb46-b85b70f2736e
```

Restart/redeploy the Flask app after setting the variables. Open BookBuddy over HTTPS (or `localhost` during development), visit **Voice & languages**, and select **Start voice conversation**. Allow microphone access. The agent must have a committed version in Sarvam Indus. The browser SDK is loaded from the published ESM package at runtime, so an internet connection is required. The Flask proxy forwards SDK API requests to `https://apps.sarvam.ai/api` with the server-side `X-API-Key` header.

The existing `SARVAM_API_KEY` continues to serve BookBuddy's speech, translation and chat endpoints; do not replace it with the Voice Agents key. This browser integration provides live website voice conversations. Actual inbound/outbound phone calling requires a separate telephony deployment in Sarvam Indus.


## Account access and Dictate update

BookBuddy now includes local email/password registration and sign-in. User accounts are stored in a local SQLite database (`bookbuddy_users.sqlite3`). Set `BOOKBUDDY_SECRET_KEY` in the server environment to a stable random secret for persistent sessions. Do not commit `.env` or real API keys.

Sarvam Dictate Jobs accepts audio or short video uploads, extracts and normalizes the audio server-side, and enforces a 30-second clip limit. Supported upload examples: MP3, WAV, M4A, MP4, MOV and WebM. A video must contain an audio track.

No subscription, payment, billing, or premium-tier UI is included. Existing API integrations remain configured through your private environment variables.

## 7. Extended Sarvam integrations — final upgrade

This build adds the requested model and workflow integrations while retaining the existing midnight-purple BookBuddy interface.

| Sarvam product | BookBuddy implementation | Endpoint / workflow |
|---|---|---|
| Token Factory | Model selector for Sarvam 105B, GLM 5.3, GLM 5.3 Flash, Gemma 4, DeepSeek V4.1 Flash, Qwen 3.8 and optional provisioned models | `POST /v2/chat/completions` |
| Sarvam Prism | Reading-passage evaluator: difficulty score, topic choice and learning-value yes/no with probabilities | `POST /v2/systemone` |
| Content Studio — Dubbing | Existing asynchronous dubbing workflow with export status | `/dubbing/jobs` |
| Content Studio — Instant Voice Cloning | Create a saved voice from a reference recording, then generate a short narration using its voice ID | `POST /voices/create`, `POST /voices/clone` |
| Cowork | Builds a source-grounded, copyable task brief for use in the Sarvam Cowork workspace | Copy/paste handoff; not a direct Cowork agent API connection |

### Token Factory notes

The model selector uses the same `SARVAM_API_KEY` and Sarvam credit balance as the rest of the application. `deepseekv4-pro` and `kimi-k3.1-pro` require provisioned organisation access; they may return an access error if not enabled for your account. The Qwen model ID is `qwen38-27b`.

### Prism notes

Prism is a Decisions API, not a chat model. BookBuddy sends the current chapter excerpt as structured state and asks three typed questions. The UI displays its difficulty score, most likely topic and probability of a learning point. Probabilities are estimates and should not be treated as guaranteed judgements.

### Content Studio voice-cloning notes

Use a clear reference recording of approximately 10–15 seconds. The application requires the user to check the consent/rights confirmation before uploading the clip. The API has a 50 MB create-voice upload limit; generated narration is limited here to 1,000 characters per request. Voice cloning is beta and requires the relevant account capability. Only clone a voice you own or have explicit permission to use. The saved voice ID can be reused in later narration requests.

### Cowork notes

The Cowork panel packages the chapter title, selected language, user goal and supplied chapter excerpt into a grounded task brief. Copy that brief into Sarvam Cowork to run it. This is deliberately described as a handoff rather than a direct Cowork API integration: the current public developer documentation describes Cowork's workspace experience, but this BookBuddy build does not provision or execute Cowork agents programmatically.

### Extended integration test checklist

- [ ] Run a short task with `sarvam-105b` in Token Factory.
- [ ] Try a serverless open-weight model such as `glm5.3` or `qwen38-27b`.
- [ ] Run Prism on a chapter with at least 40 characters and inspect all three typed results.
- [ ] Create a voice only after confirming rights/consent; save the returned voice ID.
- [ ] Generate a short narration with the saved voice ID and play the returned audio.
- [ ] Submit an audio/video dubbing job and check its export status.
- [ ] Prepare a Cowork brief, copy it, and run it in the Cowork workspace.

### Official references for the added integrations

- Token Factory overview: https://docs.sarvam.ai/api/token-factory
- Open-weight model IDs: https://docs.sarvam.ai/api/token-factory/models
- Prism Decisions API: https://docs.sarvam.ai/api/token-factory/decisions-api
- Content Studio overview: https://docs.sarvam.ai/creative/studio-overview
- Dubbing API: https://docs.sarvam.ai/creative/api/dubbing/overview
- Instant Voice Cloning API: https://docs.sarvam.ai/api/api-guides-tutorials/voice-cloning/overview
- Cowork chat and task workspace: https://docs.sarvam.ai/cowork/build/chat
