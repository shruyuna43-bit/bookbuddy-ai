# BookBuddy AI — Your Global Reading Companion

**Discover. Understand. Listen. Read More.**

BookBuddy AI is an AI-powered reading companion that brings book discovery, conversational AI, multilingual translation, speech technologies, document intelligence, and semantic search together in one platform.

Built for the **Read More Books** hackathon track, BookBuddy AI aims to make reading more accessible, interactive, and engaging. Readers can discover books, understand complex passages, explore content in different languages, interact with an AI assistant, and use voice-based features to experience reading beyond conventional text.

---

## Project Information

| Detail | Information |
|---|---|
| Project Name | BookBuddy AI |
| AI Assistant | Lexora AI |
| Team Name | PageForge AI |
| Participation | Solo |
| Hackathon Track | Read More Books |
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript |
| AI Platform | Sarvam AI |
| Database | SQLite |
| Deployment | Render |

## Live Application

**Website:** https://bookbuddy-ai.onrender.com/login

**GitHub Repository:** https://github.com/shruyuna43-bit/bookbuddy-ai

### How to Access BookBuddy AI

1. Open the live application using the website link above.
2. Register for an account if you are a new user.
3. Log in using your account credentials.
4. Explore the available sections from the application interface.
5. Select a reading, translation, voice, or document feature and follow its on-screen instructions.

Some features use external AI services and require their corresponding API configurations.

---

## Platform Overview — Seven Main Areas

BookBuddy AI organizes its reading experience into seven main areas.

### 1. Account Access

The account section provides registration and login functionality.

- Create an account.
- Log in to access the application.
- Maintain user-specific account information.
- Access the reading experience after authentication.

The application uses Flask-based authentication with SQLite for account data.

### 2. Discover Books

The book discovery section helps readers explore books and find reading material.

- Discover books using external book catalogues.
- Explore available book information.
- Find reading resources through supported providers.
- Access external reading or download links where available.

**Integrated sources:**
- Open Library
- Gutendex / Project Gutenberg

Book availability and access options depend on the respective external providers and applicable book rights.

### 3. Reading Desk and AI Study Tools

The Reading Desk provides an interactive space for working with reading material.

Readers can use Lexora AI to understand and explore their content.

**Available capabilities include:**
- Chapter and passage summaries.
- Contextual questions and answers.
- Explanations of difficult concepts.
- Quiz generation for reading comprehension.
- Assistance with longer reading material.
- Relevant passage retrieval for context-based responses.

The goal is to help readers understand what they read rather than simply display book content.

### 4. Translation Portal

The Translation Portal makes reading content accessible across configured languages.

- Translate text and longer passages.
- Select source and target languages.
- Process longer text in manageable sections.
- Use the configured Sarvam translation services.

The application is configured for English and 22 Indian languages.

### 5. Voice and Language Portal

This area brings together speech and voice capabilities.

It includes:
- Text-to-speech using Bulbul v4 Flash.
- Short audio transcription using Saaras v4.
- Longer audio and video dictation using Sarvam Dictate.
- Browser-based conversational voice interaction using Sarvam Voice Agents.

Each service has its own supported languages, input limits, and processing requirements.

### 6. Document Intelligence Portal

The document section supports working with document-based reading material.

- Extract text from supported PDF documents.
- Process scanned documents using Sarvam Vision.
- Make extracted content available for reading workflows.
- Submit and track document translation jobs.

The configured document parsing workflow supports PDFs of up to 20 pages per request.

### 7. Reading Tracker

The Reading Tracker helps readers monitor their reading activity.

It supports:
- Reading progress.
- Reading time.
- Favourite books.
- Completed books.
- Personal reading activity.

Tracker information is maintained using browser-side storage in the current implementation.

---

## AI Reading Assistant — Lexora AI

**Powered by Sarvam 105B**

Lexora AI is the conversational reading assistant integrated into BookBuddy AI.

Instead of treating reading as a passive activity, Lexora AI allows readers to interact with their reading material and explore its meaning.

### Capabilities

- Generate summaries of chapters and passages.
- Answer questions about reading content.
- Explain difficult concepts and unfamiliar information.
- Generate quizzes to reinforce understanding.
- Support configured multilingual reading interactions.
- Use relevant passage context when responding to questions about longer content.

### How It Works

1. The reader provides or opens reading material.
2. Relevant content is prepared for the AI workflow.
3. The reader asks a question or selects a study tool.
4. Relevant context can be retrieved for longer content.
5. Sarvam 105B generates the response.

Lexora AI is designed to support comprehension, exploration, and more interactive reading.

---

## Sarvam AI Integrations

BookBuddy AI integrates multiple Sarvam models and services. Each integration serves a different purpose in the reading experience.

### 1. Sarvam 105B — Conversational AI

Used to power Lexora AI.

**Application use:**
- Reading assistance.
- Contextual question answering.
- Summaries and explanations.
- Quiz generation.

The application uses Sarvam's chat completions API with the configured `sarvam-105b` model.

### 2. Mayura — Translation

Mayura is used for supported language pairs within the application's configured Mayura language coverage.

**Application use:**
- Translate reading passages.
- Process supported language combinations.
- Handle text in smaller sections when required by input limits.

The configured Mayura language set includes English and 10 Indian languages.

### 3. Sarvam Translate — Multilingual Translation

Sarvam Translate provides broader translation coverage across the application's configured language list.

**Application use:**
- Translate reading material.
- Support language pairs outside the configured Mayura set.
- Process longer passages through text chunking.

The application selects the translation service according to the configured language coverage.

### Configured Translation Languages

The application supports a configuration of English and 22 Indian languages.

| No. | Language | Code |
|---:|---|---|
| 1 | English | `en-IN` |
| 2 | Hindi | `hi-IN` |
| 3 | Bengali | `bn-IN` |
| 4 | Gujarati | `gu-IN` |
| 5 | Kannada | `kn-IN` |
| 6 | Malayalam | `ml-IN` |
| 7 | Marathi | `mr-IN` |
| 8 | Odia | `od-IN` |
| 9 | Punjabi | `pa-IN` |
| 10 | Tamil | `ta-IN` |
| 11 | Telugu | `te-IN` |
| 12 | Assamese | `as-IN` |
| 13 | Bodo | `brx-IN` |
| 14 | Dogri | `doi-IN` |
| 15 | Kashmiri | `ks-IN` |
| 16 | Konkani | `kok-IN` |
| 17 | Maithili | `mai-IN` |
| 18 | Manipuri (Meiteilon) | `mni-IN` |
| 19 | Nepali | `ne-IN` |
| 20 | Sanskrit | `sa-IN` |
| 21 | Santali | `sat-IN` |
| 22 | Sindhi | `sd-IN` |
| 23 | Urdu | `ur-IN` |

**Language coverage note:** The 23-language translation configuration does not mean that every Sarvam product supports all 23 languages. Translation, speech generation, transcription, and conversational AI have separate language coverage.

### 4. Bulbul v4 Flash — Text-to-Speech

BookBuddy AI integrates Sarvam Bulbul v4 Flash to convert supported text into speech.

**Application use:**
- Generate spoken output from text.
- Listen to supported reading content.
- Add an audio-based reading experience.

**Enabled speech languages:**

1. English
2. Hindi
3. Bengali
4. Gujarati
5. Kannada
6. Malayalam
7. Marathi
8. Odia
9. Punjabi
10. Tamil
11. Telugu

Assamese and Urdu are not enabled in the current Bulbul TTS configuration.

The application uses the `bulbul:v4-flash` model. The configured API text limit is 2,500 characters per request.

### 5. Saaras v4 — Short Audio Transcription

Saaras v4 provides the short-clip speech-to-text workflow.

**Application use:**
- Convert supported short audio recordings into text.
- Process speech through Sarvam's speech-to-text API.
- Make transcribed content available as text.

The configured short-clip workflow supports recordings up to 30 seconds.

### 6. Sarvam Dictate Jobs — Long-form Audio and Video Transcription

BookBuddy AI includes a separate asynchronous dictation workflow using Sarvam Dictate Jobs.

Unlike the short-clip Saaras workflow, Dictate is designed for longer recordings.

**Application use:**
- Upload supported audio recordings.
- Upload supported video files containing audio.
- Extract or convert audio using FFmpeg where required.
- Submit asynchronous transcription jobs.
- Check job-processing status.
- Retrieve completed transcription results.

**Configured processing limits:**
- Maximum recording duration: 60 minutes per job.
- Upload gateway limit: approximately 100 MB.
- Supported formats include MP3, WAV, M4A, MP4, MOV, and WebM, subject to processing requirements.

The Dictate workflow also includes Assamese and Urdu language detection/support configuration.

### 7. Sarvam Voice Agents — Browser-based Voice Interaction

BookBuddy AI integrates the Sarvam Voice Agents JavaScript SDK for conversational voice interaction in the browser.

**Application use:**
- Start a voice conversation.
- Interact through microphone input.
- Manage microphone access during a session.
- Mute and end a conversation.

The integration uses a same-origin Flask proxy to communicate with the voice service. Voice-agent credentials are configured server-side rather than exposed in browser code.

A configured voice agent and valid credentials are required for this feature.

### 8. Sarvam Vision — Document Intelligence

Sarvam Vision is integrated for document parsing and text extraction.

**Application use:**
- Process supported PDF documents.
- Extract text from document layouts.
- Handle scanned PDFs through document processing.
- Make extracted content available for reading workflows.

The current application configuration supports documents of up to 20 pages per request. Extraction quality depends on document quality, layout, and service constraints.

### 9. EmbeddingGemma 2 — Semantic Passage Retrieval

BookBuddy AI uses EmbeddingGemma 2 to support semantic retrieval for longer reading material.

Unlike basic keyword matching, semantic retrieval helps identify passages that are conceptually related to a reader's question.

**Retrieval workflow:**

1. Reading material is divided into passages.
2. Embeddings are generated for relevant passages.
3. A reader submits a question.
4. Semantic similarity is used to identify relevant passages.
5. Retrieved context can support the AI assistant's response.

Embeddings are generated on demand in the current implementation rather than stored in a persistent vector database.

### 10. Sarvam Document Translation

The application includes an asynchronous document translation workflow.

**Application use:**
- Create a document translation job.
- Check the processing status.
- Export the completed translated document when available.

Supported formats and processing capabilities depend on the underlying service.

### 11. Sarvam Dubbing

BookBuddy AI also includes an asynchronous dubbing workflow through Sarvam's dubbing integration.

**Application use:**
- Submit a dubbing job.
- Track the processing status.
- Retrieve the result when the job is completed.

Dubbing is a separate capability from ordinary text translation and speech generation. Supported media and language options depend on the service configuration and provider limits.

---

## Sarvam Integration Summary

| Product / Model | Purpose |
|---|---|
| Sarvam 105B | Conversational AI and reading assistance |
| Mayura | Translation for configured language pairs |
| Sarvam Translate | Broader multilingual text translation |
| Bulbul v4 Flash | Text-to-speech generation |
| Saaras v4 | Short audio transcription |
| Sarvam Dictate Jobs | Longer audio and video transcription |
| Sarvam Voice Agents | Browser-based voice conversations |
| Sarvam Vision | Document parsing and text extraction |
| EmbeddingGemma 2 | Semantic passage retrieval |
| Document Translation | Asynchronous document translation |
| Sarvam Dubbing | Asynchronous dubbing workflow |

These integrations provide separate capabilities and do not share identical language coverage, input limits, or access requirements.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | SQLite |
| Conversational AI | Sarvam 105B |
| Translation | Mayura, Sarvam Translate |
| Speech Generation | Bulbul v4 Flash |
| Speech Recognition | Saaras v4 |
| Long-form Dictation | Sarvam Dictate Jobs |
| Document Processing | Sarvam Vision |
| Embeddings | EmbeddingGemma 2 |
| Voice Interaction | Sarvam Voice Agents SDK |
| Book Discovery | Open Library, Gutendex |
| Audio/Video Processing | FFmpeg |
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
          +-----------------+-----------------+
          |                 |                 |
      Book APIs        Sarvam Services      SQLite
          |                 |
     Open Library        Sarvam 105B
     Gutendex            Mayura
                         Sarvam Translate
                         Bulbul v4 Flash
                         Saaras v4
                         Dictate Jobs
                         Voice Agents
                         Sarvam Vision
                         EmbeddingGemma 2
                         Document Translation
                         Dubbing
                            |
                   Reading and Language
                        Workflows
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

This is a high-level representation of the project structure.

---

## Installation and Local Setup

### Prerequisites

- Python 3.10 or later.
- Git.
- Sarvam API credentials for the services being used.
- FFmpeg for supported audio and video processing workflows.

### 1. Clone the Repository

```bash
git clone https://github.com/shruyuna43-bit/bookbuddy-ai.git
cd bookbuddy-ai
```

### 2. Create a Virtual Environment

**Windows PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a local `.env` file using `.env.example` as a reference.

Configure the required API credentials and application settings using the exact variable names defined in the repository.

Configuration categories include:

- Sarvam API credentials.
- Voice-agent API credentials.
- Voice-agent configuration.
- Flask application secret.

Never publish real API keys, passwords, or private configuration values.

### 5. Run the Application

```bash
python app.py
```

Open the local Flask address in your browser.

---

## API Configuration and Access Requirements

BookBuddy AI uses multiple Sarvam services. Each service has its own API endpoint, supported model, usage limits, and access requirements.

- A valid Sarvam API key is required for applicable API integrations.
- Voice Agents use a separate server-side voice-agent credential and configured agent.
- Required services must be enabled and accessible for their associated features.
- API quotas, credits, rate limits, and pricing depend on the applicable Sarvam account and service.
- Document, dictation, and dubbing workflows may be asynchronous and require status polling.
- A successful application deployment does not automatically guarantee that every external API service is available.

Credentials are stored through environment variables and should never be committed to GitHub.

## Deployment

BookBuddy AI is deployed using Render.

Typical deployment configuration:

| Setting | Value |
|---|---|
| Runtime | Python |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app` |

Configure the required environment variables through the Render dashboard.

### Deployment Considerations

- Verify required environment variables.
- Confirm that the voice agent is configured.
- Ensure FFmpeg is available for workflows that require it.
- Check upload limits and external API availability.
- Use persistent storage if SQLite account data must survive instance replacement or redeployment.
- Monitor external API usage and service limits.

**Live deployment:** https://bookbuddy-ai.onrender.com/login

---

## Security and Responsible Usage

- Keep API keys and credentials server-side.
- Never commit `.env` files or private keys.
- Validate uploaded files and user input.
- Handle documents and recordings responsibly.
- Follow the usage policies and limits of external providers.
- Use appropriate rate limiting and abuse protection for production deployment.

The current application uses SQLite for account data. Production use should include reliable persistent storage and appropriate database protection.

## Testing and Verification

The application workflows and integrated features have been tested as part of the final project preparation.

The tested areas include:

- Account registration and login.
- Book discovery.
- Lexora AI reading assistance.
- Summaries, explanations, and quizzes.
- Configured translation workflows.
- Bulbul text-to-speech.
- Saaras short audio transcription.
- Dictate audio/video job processing.
- Browser-based voice interaction.
- Sarvam Vision document parsing.
- Semantic passage retrieval.
- Document translation workflow.
- Dubbing workflow.
- Reading tracker functionality.
- Live Render deployment.

External service availability and API usage remain subject to provider conditions.

## Current Limitations

- Translation, AI, transcription, and speech generation have different language coverage.
- Bulbul speech output is enabled for 11 configured languages.
- Voice interaction requires a configured Sarvam voice agent.
- Dictation and dubbing depend on supported media formats and provider limits.
- Document extraction quality depends on document layout and scan quality.
- Semantic embeddings are generated on demand in the current implementation.
- Reading tracker data is browser-specific.
- SQLite persistence depends on the hosting environment.
- External API availability and usage limits are controlled by the respective providers.

## Future Scope

Potential improvements include:

- Persistent semantic indexing for larger reading collections.
- More personalized book recommendations.
- Advanced reading analytics and progress visualization.
- Expanded accessibility features.
- Improved multilingual voice experiences.
- Enhanced audiobook and document workflows.
- Production-grade database infrastructure.
- Stronger upload validation and API monitoring.

## Acknowledgements

- [Sarvam AI](https://www.sarvam.ai/) — Language models, translation, speech, document intelligence, embeddings, and voice technologies.
- [Open Library](https://openlibrary.org/) — Book discovery.
- [Gutendex](https://gutendex.com/) — Public-domain book discovery.
- [Render](https://render.com/) — Application deployment.

---

## Project Links

**GitHub Repository**

https://github.com/shruyuna43-bit/bookbuddy-ai

**Live Application**

https://bookbuddy-ai.onrender.com/login

---

<p align="center">
  <strong>BookBuddy AI</strong><br>
  Discover. Understand. Listen. Read More.
</p>
