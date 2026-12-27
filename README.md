
# BookBuddy AI

### Your Global Reading Companion

**Discover. Understand. Listen. Read More.**

BookBuddy AI is an AI-powered reading companion designed to make reading more accessible, interactive, and engaging. It combines book discovery, conversational AI, multilingual translation, speech technologies, and document intelligence in one platform.

Built for the **Read More Books** hackathon track, BookBuddy AI helps readers explore books, understand complex passages, overcome language barriers, and develop consistent reading habits.

---

## Project Overview

| | |
|---|---|
| **Project** | BookBuddy AI |
| **AI Assistant** | Lexora AI |
| **Team** | PageForge AI |
| **Participation** | Solo |
| **Track** | Read More Books |
| **Backend** | Python, Flask |
| **Frontend** | HTML, CSS, JavaScript |
| **AI Platform** | Sarvam AI |
| **Database** | SQLite |
| **Deployment** | Render |

## Key Features

- **AI Reading Assistant:** Ask questions, understand difficult concepts, generate summaries, and create quizzes with Lexora AI.
- **Book Discovery:** Explore books through Open Library and Gutendex.
- **Multilingual Translation:** Translate reading content using Sarvam's translation technologies.
- **Text-to-Speech:** Listen to supported reading content using Sarvam Bulbul.
- **Voice Assistant:** Interact with a browser-based AI voice agent.
- **Speech-to-Text:** Convert short audio recordings into text.
- **Audio and Video Dictation:** Transcribe supported longer recordings through asynchronous jobs.
- **Document Intelligence:** Extract text from supported documents and scanned PDFs.
- **Semantic Search:** Retrieve relevant passages using EmbeddingGemma 2.
- **Document Translation:** Submit and track document translation jobs.
- **Reading Tracker:** Monitor reading activity and completed books.

---

## Lexora AI — Your AI Reading Assistant

Lexora AI is the conversational assistant integrated into BookBuddy AI. Powered by Sarvam 105B, it helps readers interact with their reading material instead of simply consuming static text.

Its capabilities include:

- Chapter and passage summarization.
- Contextual question answering.
- Explanations of difficult concepts.
- AI-generated reading quizzes.
- Multilingual reading assistance.
- Context-based responses supported by relevant passages.

The goal is to make reading a more interactive learning experience.

## Multilingual Translation

BookBuddy AI integrates Sarvam's language technologies to make reading content accessible across Indian languages.

The application is configured for English and 22 Indian languages:

English, Hindi, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, Telugu, Assamese, Bodo, Dogri, Kashmiri, Konkani, Maithili, Manipuri (Meiteilon), Nepali, Sanskrit, Santali, Sindhi, and Urdu.

**Translation technologies:**

- **Mayura:** Translation for configured supported language pairs.
- **Sarvam Translate:** Broader multilingual translation coverage.
- **Text Chunking:** Longer passages are divided into smaller sections for processing.

Language availability varies by service and selected language pair. Translation support does not automatically imply speech or voice support for every language.

## Speech and Voice Technologies

BookBuddy AI provides separate speech workflows for listening, transcription, dictation, and voice interaction.

### 1. Text-to-Speech — Bulbul v4 Flash

Sarvam Bulbul v4 Flash converts supported text into natural-sounding speech.

The application currently enables speech output in 11 languages:

English, Hindi, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, and Telugu.

Assamese and Urdu are not enabled in the current Bulbul configuration.

### 2. Short Audio Transcription — Saaras v4

Sarvam Saaras v4 powers the short audio transcription workflow.

- Converts supported audio clips into text.
- Uses Sarvam's speech-to-text API.
- Configured for clips up to 30 seconds.

### 3. Long Audio and Video Dictation — Sarvam Dictate Jobs

The application also supports asynchronous dictation for longer recordings.

- Audio and supported video uploads.
- Audio extraction using FFmpeg where required.
- Asynchronous transcription jobs.
- Job-status checking and result retrieval.
- Configured for recordings up to 60 minutes per job.

Supported formats include MP3, WAV, M4A, MP4, MOV, and WebM, subject to processing requirements. The upload gateway has an approximately 100 MB limit.

### 4. Browser Voice Assistant — Sarvam Voice Agents

BookBuddy AI integrates the Sarvam Voice Agents JavaScript SDK for browser-based voice conversations.

The integration uses a same-origin Flask proxy to communicate with the voice service while keeping the API credential on the server.

The experience supports starting a conversation, microphone interaction, muting, and ending a session.

A configured Sarvam voice agent and valid credentials are required.

---

## Document Intelligence

### Sarvam Vision — Document AI

Sarvam Vision is integrated for document parsing and text extraction.

It supports workflows involving:

- Text-based PDFs.
- Scanned PDF documents.
- Document layout and text extraction.
- Making extracted content available to reading workflows.

The current application configuration supports up to 20 pages per request.

### Document Translation

BookBuddy AI includes an asynchronous document translation workflow.

Users can submit translation jobs, check their processing status, and export completed translations where supported.

---

## Semantic Search — EmbeddingGemma 2

BookBuddy AI uses EmbeddingGemma 2 to retrieve relevant passages from longer reading material.

Instead of depending only on exact keyword matches, semantic retrieval compares the meaning of a question with the meaning of available passages.

**How it works:**

1. Reading content is divided into passages.
2. Embeddings are generated for relevant passages.
3. The reader submits a question.
4. Semantic similarity identifies relevant passages.
5. Retrieved context can support the AI assistant's response.

Embeddings are generated on demand in the current implementation rather than stored in a persistent vector database.

---

## Book Discovery and Reading Tracker

### Book Discovery

BookBuddy AI connects to:

- [Open Library](https://openlibrary.org/)
- [Gutendex](https://gutendex.com/)

These sources help readers discover available books and explore reading material. Book access depends on the availability and rights associated with each title.

### Reading Tracker

The reading tracker encourages consistent reading through:

- Reading activity tracking.
- Reading-time information.
- Completed-book tracking.
- Favourite-book information.

The current tracker uses browser-side storage for its local tracking data.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | SQLite |
| AI Model | Sarvam 105B |
| Translation | Mayura, Sarvam Translate |
| Text-to-Speech | Bulbul v4 Flash |
| Speech Recognition | Saaras v4 |
| Long-form Dictation | Sarvam Dictate Jobs |
| Document AI | Sarvam Vision |
| Embeddings | EmbeddingGemma 2 |
| Voice Interaction | Sarvam Voice Agents SDK |
| Book Discovery | Open Library, Gutendex |
| Deployment | Render |

## Application Architecture

```text
                 BOOKBUDDY AI
                      |
                Web Interface
                      |
              HTML / CSS / JS
                      |
                Flask Backend
                      |
       +--------------+--------------+
       |              |              |
   Book APIs      Sarvam APIs     SQLite
       |              |
   Open Library    Sarvam 105B
   Gutendex        Mayura
                   Translate
                   Bulbul
                   Saaras
                   Dictate
                   Vision
                   Embeddings
                   Voice Agents
                   Document Translation
```

## Project Structure

```text
bookbuddy-ai/
|
|-- app.py
|-- requirements.txt
|-- .env.example
|-- .gitignore
|
|-- templates/
|   |-- HTML templates
|
|-- static/
|   |-- css/
|   |-- js/
|   |-- assets/
|
|-- README.md
```

This is a high-level representation; the exact folder contents may evolve with the repository.

---

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Git
- Sarvam API credentials for the features being used
- FFmpeg for supported audio/video processing

### Step 1 — Clone the Repository

```bash
git clone https://github.com/shruyuna43-bit/bookbuddy-ai.git
cd bookbuddy-ai
```

### Step 2 — Create a Virtual Environment

**Windows:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Configure Environment Variables

Create a local `.env` file using `.env.example` as a reference.

Configure the required credentials for the services you intend to use. Refer to the actual variable names in `.env.example`.

Never commit real API keys or private credentials to GitHub.

### Step 5 — Run the Application

```bash
python app.py
```

Open the local Flask address in your browser.

---

## Deployment

BookBuddy AI is deployed on Render.

Typical deployment configuration:

| Setting | Value |
|---|---|
| Runtime | Python |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app` |

Required environment variables should be configured securely in the Render dashboard.

For reliable production operation, consider persistent database storage, upload validation, rate limiting, and monitoring of external API usage.

## Security and Responsible Usage

- API credentials are configured through environment variables.
- Sensitive credentials should never be committed to the repository.
- Uploaded files should be validated before processing.
- User data and uploaded documents should be handled responsibly.
- External APIs remain subject to their own availability, quotas, and usage policies.
- Production deployments should include suitable security and abuse-prevention measures.

## Testing Checklist

Before a demonstration or final submission, verify:

- [ ] Registration and login.
- [ ] Book discovery.
- [ ] Lexora AI responses.
- [ ] Summaries and quizzes.
- [ ] Translation for configured language pairs.
- [ ] Bulbul speech output.
- [ ] Saaras short audio transcription.
- [ ] Dictate Jobs submission and retrieval.
- [ ] Document parsing.
- [ ] Semantic passage retrieval.
- [ ] Document translation.
- [ ] Browser voice interaction.
- [ ] Reading tracker updates.
- [ ] Deployment configuration.

## Current Limitations

- Language coverage differs between translation, AI, and speech services.
- Bulbul speech output is enabled for 11 configured languages.
- Voice interaction requires a configured Sarvam voice agent.
- Audio/video processing depends on supported formats, FFmpeg, file limits, and service availability.
- Document extraction quality depends on document quality and layout.
- Semantic embeddings are generated on demand in the current implementation.
- Reading tracker data is browser-specific.
- SQLite persistence depends on the hosting environment.

## Future Scope

Potential improvements include:

- Persistent semantic indexing.
- More personalized book recommendations.
- Advanced reading analytics.
- Expanded accessibility features.
- Richer multilingual voice experiences.
- Improved audiobook and document workflows.
- Production-grade database infrastructure.
- Enhanced upload validation and API monitoring.

## Acknowledgements

- [Sarvam AI](https://www.sarvam.ai/) — AI, translation, speech, document, embedding, and voice technologies.
- [Open Library](https://openlibrary.org/) — Book discovery.
- [Gutendex](https://gutendex.com/) — Public-domain book discovery.
- [Render](https://render.com/) — Application deployment.

---

## Project Links

**GitHub Repository:**  
https://github.com/shruyuna43-bit/bookbuddy-ai

**Live Application:**  
https://bookbuddy-ai.onrender.com/login

---

<p align="center">
  <strong>BookBuddy AI</strong><br>
  Making reading more accessible, interactive, and engaging.
</p>
