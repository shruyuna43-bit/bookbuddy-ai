# BookBuddy AI 📚

An AI-powered reading companion prototype for the **Sarvam Year-End Hackathon — Read More Books** track.

Day 1 MVP features:
- Flask backend connected to Sarvam Chat Completions V2 using `sarvam-105b`.
- Real API connection test from the dashboard.
- Chapter summarization with headings for a short summary, key ideas, important terms/characters, and three takeaways.
- Paste text or upload a text-based PDF / TXT file.
- English and Hindi summary output.
- Responsive student-built reading dashboard.

## 1. Requirements

- Python 3.9 or newer
- A Sarvam Indus API key
- Internet connection for the API call

## 2. Run on Windows (PowerShell)

Open this folder in VS Code, then open **Terminal → New Terminal** and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this once in the same terminal, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Add your API key

Copy `.env.example` and name the copy `.env`:

```powershell
Copy-Item .env.example .env
notepad .env
```

Replace the placeholder with your real key:

```env
SARVAM_API_KEY=PASTE_YOUR_PRIVATE_KEY_HERE
```

Save the file. **Never commit `.env` or share your API key.** The `.gitignore` file already excludes it.

## 4. Start BookBuddy AI

```powershell
python app.py
```

Open this address in your browser:

```text
http://127.0.0.1:5000
```

Click **Test API connection**. A successful response confirms that the Flask backend reached Sarvam-105B. Then paste at least 80 characters from a chapter or upload a text-based PDF / TXT and click **Create my summary**.

## 5. Troubleshooting

- **SARVAM_API_KEY is missing:** ensure `.env` is in the same folder as `app.py`, then stop and restart `python app.py`.
- **403 / authentication error:** check that the key was copied correctly and is active. Do not paste it into Discord or GitHub.
- **429 / credit or rate limit error:** check your Indus dashboard and available hackathon credits.
- **PDF has no text:** scanned/image-only PDFs are not supported in this first version. Paste selectable text or use a text-based PDF.
- **Port 5000 is busy:** close the other app using it, or change the port in the final line of `app.py`.

## 6. Suggested GitHub commit

After testing the app, run:

```powershell
git add .
git status
git commit -m "Build BookBuddy AI with Sarvam-105B chapter summaries"
git push
```

Before committing, check that `.env` is not listed by `git status`.

## Notes

- The book text is sent to Sarvam to generate the requested summary. Do not upload copyrighted or private material unless you have the right to process it.
- This is a hackathon prototype. The Ask AI, quiz, saved library, and real reading-time tracking cards are planned for later iterations and are not represented as working features yet.
- Flask debug mode is for local development. Use a production WSGI server for a public deployment.
