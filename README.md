# BookBuddy AI — Multilingual AI Reading Companion

**Discover books. Understand ideas. Learn in your language.**

[![Live Website](https://img.shields.io/badge/Live%20Website-Visit%20BookBuddy-0A7B63?style=for-the-badge)](https://bookbuddy-ai.onrender.com/)
[![GitHub Repository](https://img.shields.io/badge/GitHub-View%20Source-181717?style=for-the-badge&logo=github)](https://github.com/shruyuna43-bit/bookbuddy-ai)

**Live Demo:** https://bookbuddy-ai.onrender.com/  
**Source Code:** https://github.com/shruyuna43-bit/bookbuddy-ai

BookBuddy AI is an AI-powered reading companion built with **Python, Flask and Sarvam AI**. It brings book discovery, multilingual reading assistance, intelligent study tools, speech technologies and AI-powered workflows together in one application.

Designed for the **Read More Books** track of the Sarvam AI Year-End Hackathon, BookBuddy AI explores how advanced language models and Indic AI technologies can make reading and learning more accessible.

The platform combines book discovery through Open Library and Project Gutenberg with Sarvam-powered summaries, contextual question answering, quizzes, translation, speech processing, document intelligence, voice experiences and more.

| Project detail | Information |
|---|---|
| Project | BookBuddy AI |
| Team | PageForge AI |
| Participation | Solo project |
| Track | Read More Books |
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript |
| AI Platform | Sarvam AI |
| Live Website | [bookbuddy-ai.onrender.com](https://bookbuddy-ai.onrender.com/) |
| GitHub Repository | [shruyuna43-bit/bookbuddy-ai](https://github.com/shruyuna43-bit/bookbuddy-ai) |

---

## Contents

- [Overview](#overview)
- [Key Capabilities](#key-capabilities)
- [Sarvam AI Integrations](#sarvam-ai-integrations)
- [AI Workflows and Implementation](#ai-workflows-and-implementation)
- [Repository Structure](#repository-structure)
- [Getting Started](#getting-started)
- [Environment Configuration](#environment-configuration)
- [Running the Application](#running-the-application)
- [Deployment](#deployment)
- [API and Technical Reference](#api-and-technical-reference)
- [Language Support and Limitations](#language-support-and-limitations)
- [Security and Responsible Usage](#security-and-responsible-usage)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [Resources](#resources)
- [License](#license)

## Overview

Reading is more than accessing a book. It involves discovering relevant material, understanding complex ideas, retaining information and being able to learn in a comfortable language.

BookBuddy AI brings these activities into a unified reading environment.

Users can discover books, work with their own reading material, generate chapter summaries, ask context-based questions, practise through quizzes, translate content, listen to generated speech and explore voice-based AI interactions.

The application is designed around three core ideas:

1. **Discover:** Find books and identify available reading or borrowing options.
2. **Understand:** Use AI-powered study tools to explore and learn from reading material.
3. **Experience:** Interact with content through multilingual, speech and document workflows.

## Key Capabilities

| Capability | Description |
|---|---|
| Global book discovery | Search Open Library and Project Gutenberg catalogues. |
| Reading desk | Paste or upload chapter content in supported formats. |
| AI chapter summaries | Generate structured summaries using Sarvam language models. |
| Ask BookBuddy | Ask questions grounded in the supplied reading material. |
| Intelligent quizzes | Generate multiple-choice questions and evaluate answers. |
| Semantic retrieval | Retrieve relevant passages from longer chapters using embeddings. |
| Multilingual translation | Translate reading material using Mayura and Sarvam Translate. |
| Text-to-speech | Listen to supported text through Bulbul. |
| Speech recognition | Convert spoken questions and uploaded recordings into text. |
| Document intelligence | Extract information from supported scanned documents. |
| Document translation | Submit supported documents to asynchronous translation workflows. |
| Audio and video dubbing | Use Content Studio dubbing workflows. |
| Instant voice cloning | Create a saved voice and generate narration using its voice ID. |
| AI voice conversations | Interact with the Lexora AI voice experience. |
| Reading progress | Track reading minutes, completed books and saved favourites. |
| User access | Register and sign in through the application's account interface. |

## Sarvam AI Integrations

BookBuddy AI integrates multiple Sarvam AI products and workflows. Each integration serves a different purpose in the reading experience.

| Sarvam product / model | Implementation in BookBuddy AI | Purpose |
|---|---|---|
| Sarvam 105B | Summaries, contextual Q&A and quizzes | Reading comprehension and reasoning |
| Token Factory | Multi-model selection and inference | Access to supported model endpoints |
| Sarvam Prism | Reading-passage evaluation | Structured decisions and learning insights |
| Mayura | Indic text translation | Multilingual reading |
| Sarvam Translate | Extended language translation | Translation across supported Indian languages |
| Bulbul v4 Flash | Text-to-speech | Narrated reading experiences |
| Saaras v4 | Speech-to-text | Short spoken-question transcription |
| Sarvam Dictate | Audio/video transcription workflows | Speech-to-text processing |
| Sarvam Vision / Document AI | Scanned PDF processing | Document text extraction |
| EmbeddingGemma 2 | Semantic passage retrieval | Context-aware search within longer chapters |
| Document Translation | Asynchronous document translation | Translating supported uploaded files |
| Content Studio — Dubbing | Asynchronous dubbing jobs | Audio/video dubbing workflows |
| Content Studio — Instant Voice Cloning | Saved voice creation and cloned narration | Personalized voice output |
| Sarvam Voice Agents | Browser voice-session integration | Interactive AI voice conversations |
| Sarvam Cowork | Source-grounded task handoff | Preparing reading tasks for the Cowork workspace |

### 1. Token Factory — Multi-model AI Access

Token Factory provides the model-selection workflow within BookBuddy AI.

The application includes model options such as:

- Sarvam 105B
- GLM 5.3
- GLM 5.3 Flash
- Gemma 4
- DeepSeek V4.1 Flash
- Qwen 3.8

Additional provisioned models may be available depending on organisation access and account permissions.

The integration uses the Sarvam Chat Completions API.

**API:** `POST /v2/chat/completions`

**Use cases:**
- Reading assistance
- Text generation
- Chapter analysis
- AI-powered learning workflows

Model availability depends on the user's Sarvam account and enabled access.

### 2. Sarvam Prism — Structured Reading Evaluation

Prism is integrated as a structured decision-making workflow rather than a conventional chat interface.

BookBuddy sends reading-passage content for evaluation and presents structured results such as:

- Difficulty score
- Most likely topic
- Learning-value assessment
- Associated probabilities

**API:** `POST /v2/systemone`

The results are intended as AI-generated estimates and should not be interpreted as guaranteed academic assessments.

### 3. Mayura and Sarvam Translate — Multilingual Reading

BookBuddy uses Mayura and Sarvam Translate to make reading material accessible across supported Indian languages.

The application includes:

- English-to-Indic translation workflows
- Indic-to-English translation workflows
- Translation between supported Indian languages
- Automatic text chunking for longer passages
- Progress-aware translation output

Mayura is used for its supported language pairs, while Sarvam Translate provides the wider scheduled-language coverage.

The application does not assume that every Sarvam product supports the same languages.

### 4. Bulbul — Text-to-Speech

Bulbul converts supported text into generated speech.

In BookBuddy AI, readers can listen to supported reading and summary content rather than relying exclusively on written output.

The integration includes the Bulbul v4 Flash workflow.

Supported voices and languages depend on the model's published capabilities and the application's available selections.

### 5. Saaras and Dictate — Speech-to-Text

The application includes two speech-processing workflows:

**Saaras**
- Transcription of short spoken questions.
- Voice input for reading-related interactions.

**Sarvam Dictate**
- Uploaded audio and video transcription workflows.
- Server-side media handling and audio extraction.
- Transcription and associated language workflows.

Supported formats and duration limits depend on the selected processing workflow and API constraints.

### 6. Sarvam Vision — Document Intelligence

Document AI provides a document-processing workflow for supported scanned PDFs.

BookBuddy can submit scanned documents for text extraction and make the resulting content available for reading and AI-assisted workflows.

The application includes a page limit for the scanned-PDF parsing workflow. Supported document languages and OCR capabilities depend on the selected API configuration.

### 7. EmbeddingGemma 2 — Semantic Retrieval

EmbeddingGemma 2 powers semantic passage retrieval for longer reading material.

Instead of depending exclusively on exact keyword matches, the application can retrieve passages based on semantic relevance to a question.

This supports more context-aware interactions in Ask BookBuddy.

Vectors are generated on demand and are not persisted as a permanent vector database in the current implementation.

### 8. Document Translation

BookBuddy includes an asynchronous document-translation workflow.

The application supports:
- Uploading supported document formats
- Submitting translation jobs
- Checking job status
- Retrieving completed translation output

The exact supported formats and language pairs are determined by the provider's API.

### 9. Content Studio — Audio and Video Dubbing

The Content Studio integration provides an asynchronous dubbing workflow.

Users can submit supported media, monitor job status and retrieve the generated output when processing is complete.

**Workflow:**

1. Submit supported source media.
2. Create a dubbing job.
3. Check processing status.
4. Retrieve the completed output.

### 10. Content Studio — Instant Voice Cloning

BookBuddy includes an instant voice-cloning workflow.

Users can provide a reference recording, create a saved voice and reuse the returned voice ID for narration.

**Workflow:**

1. Provide a clear reference recording.
2. Confirm the required voice rights and consent.
3. Create the voice.
4. Save the returned voice ID.
5. Enter narration text.
6. Select the output language.
7. Generate and play the cloned-voice narration.

The current multilingual narration workflow translates English source narration into the selected supported output language before generating speech with the saved voice.

**API workflows:**
- `POST /voices/create`
- `POST /voices/clone`

Voice cloning is a beta capability and requires the relevant account access. Only use a voice that you own or have explicit permission to reproduce.

### 11. Lexora AI — Sarvam Voice Agents

Lexora AI is the browser-based voice experience integrated into BookBuddy.

It uses the Sarvam Voice Agents browser SDK and a Flask-side proxy to keep the Voice Agents API key on the server.

The integration supports:
- Browser-based voice sessions
- Microphone-enabled interaction
- Sarvam Voice Agent configuration
- Server-side API request forwarding

The optional official hosted widget embed code can also be configured through an environment variable.

The current integration provides a website voice experience. It should not be confused with a separate telephony deployment for inbound or outbound phone calls.

### 12. Sarvam Cowork — Reading Task Handoff

The Cowork panel prepares a source-grounded task brief using the selected reading material, language, title and user objective.

Users can copy the prepared brief into the Sarvam Cowork workspace.

**Important:** This is a copy-and-paste workspace handoff, not a direct programmatic Cowork agent API connection.

## AI Workflows and Implementation

The application combines multiple AI services into practical reading workflows.

| Workflow | Processing sequence |
|---|---|
| Chapter understanding | Reading material → Sarvam language model → Summary |
| Contextual Q&A | User question → Semantic retrieval → Relevant context → AI response |
| Quiz generation | Chapter content → AI-generated questions → Answer evaluation |
| Multilingual reading | Source text → Mayura / Sarvam Translate → Translated content |
| Narrated reading | Supported text → Bulbul → Generated audio |
| Voice questions | Audio input → Saaras → Transcribed question |
| Document intelligence | Scanned PDF → Sarvam Vision → Extracted content |
| Voice cloning | Reference recording → Saved voice ID → Translated narration → Cloned speech |
| Dubbing | Source media → Dubbing job → Status polling → Export |
| Cowork handoff | Reading context → Structured task brief → Cowork workspace |

## Repository Structure

The repository is organised around a Flask backend, browser-based frontend, configuration files and supporting project documentation.

```text
bookbuddy-ai/
│
├── app.py
│
├── templates/
│   └── index.html
│
├── static/
│   ├── app.js
│   └── style.css
│
├── samples/
│   └── sample_chapter.txt
│
├── .env.example
├── .gitignore
├── Procfile
├── render.yaml
├── requirements.txt
├── README.md
├── UPGRADE_NOTES.md
└── DEMO_PLAN.md
```

| File / directory | Responsibility |
|---|---|
| `app.py` | Flask application, API routes and backend integrations |
| `templates/` | Main application HTML |
| `static/app.js` | Frontend interactions and API communication |
| `static/style.css` | Application styling and responsive interface |
| `samples/` | Sample reading material for testing |
| `.env.example` | Environment-variable template |
| `.gitignore` | Excludes local and sensitive files |
| `Procfile` | Application process configuration |
| `render.yaml` | Render deployment configuration |
| `requirements.txt` | Python dependencies |
| `UPGRADE_NOTES.md` | Upgrade and integration notes |
| `DEMO_PLAN.md` | Hackathon demonstration guide |

## Getting Started

### Prerequisites

Before running BookBuddy AI locally, make sure you have:

- Python 3.10 or a compatible version for the installed dependencies
- Git
- A Sarvam AI account
- A Sarvam API key
- An internet connection for external APIs and book catalogues

Create or access your API credentials through the [Sarvam AI Dashboard](https://dashboard.sarvam.ai/).

### 1. Clone the Repository

```bash
git clone https://github.com/shruyuna43-bit/bookbuddy-ai.git
cd bookbuddy-ai
```

### 2. Create a Virtual Environment

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create your local environment file.

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure the required credentials.

See [Environment Configuration](#environment-configuration) below.

### 5. Start the Application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## Environment Configuration

BookBuddy AI uses environment variables to configure Sarvam services and application sessions.

| Variable | Requirement | Description |
|---|---|---|
| `SARVAM_API_KEY` | Required | Main Sarvam API credential |
| `SARVAM_MODEL` | Optional | Default reading model, such as `sarvam-105b` |
| `SARVAM_VOICE_AGENT_API_KEY` | Optional | Separate Voice Agents API credential |
| `SARVAM_VOICE_AGENT_ID` | Optional | Configured voice agent identifier |
| `SARVAM_VOICE_AGENT_ORG_ID` | Optional | Voice Agents organisation identifier |
| `SARVAM_VOICE_AGENT_WORKSPACE_ID` | Optional | Voice Agents workspace identifier |
| `SARVAM_VOICE_AGENT_EMBED_CODE` | Optional | Official hosted voice-widget embed snippet |
| `BOOKBUDDY_SECRET_KEY` | Recommended for deployment | Stable secret for application session signing |

Example:

```env
SARVAM_API_KEY=your_private_sarvam_api_key
SARVAM_MODEL=sarvam-105b

SARVAM_VOICE_AGENT_API_KEY=your_voice_agents_api_key
SARVAM_VOICE_AGENT_ID=your_agent_id
SARVAM_VOICE_AGENT_ORG_ID=your_org_id
SARVAM_VOICE_AGENT_WORKSPACE_ID=your_workspace_id

SARVAM_VOICE_AGENT_EMBED_CODE=

BOOKBUDDY_SECRET_KEY=replace_with_a_long_random_secret
```

Keep real credentials in your local `.env` file or your hosting provider's secret environment-variable settings.

**Never commit `.env` or expose API keys in frontend JavaScript, screenshots, public documentation or GitHub.**

## Running the Application

After launching the application, the following sequence is a useful first-time verification:

1. Open Discover Books.
2. Search for a book title or author.
3. Check the available free or borrowing options.
4. Load the sample chapter or upload your own reading material.
5. Generate a chapter summary.
6. Ask a question about the supplied content.
7. Generate a quiz.
8. Try a supported translation workflow.
9. Test Bulbul speech output.
10. Explore the voice-question and document-processing workflows.
11. Open Content Studio to test dubbing or instant voice cloning, if enabled for your account.
12. Try Lexora AI and the Cowork handoff.

For voice cloning, use a clear reference recording and confirm that you have the rights and consent required to use the voice.

## Deployment

The live BookBuddy AI application is deployed on Render.

**Live application:** https://bookbuddy-ai.onrender.com/

**GitHub source repository:** https://github.com/shruyuna43-bit/bookbuddy-ai

### Deploy Using Render

1. Push the repository to GitHub.
2. Open the [Render Dashboard](https://dashboard.render.com/).
3. Create a new Web Service.
4. Connect the `bookbuddy-ai` GitHub repository.
5. Select the `main` branch.
6. Allow Render to use the repository's `render.yaml` configuration.
7. Add your private environment variables in the Render dashboard.
8. Start the deployment and wait for the build to complete.

### Deployment Commands

If configuring the service manually:

**Build command**

```bash
pip install -r requirements.txt
```

**Start command**

```bash
gunicorn app:app
```

**Health-check endpoint**

```text
/api/health
```

The deployed health-check URL is:

https://bookbuddy-ai.onrender.com/api/health

For persistent account data, configure storage appropriately for your hosting environment. A local SQLite database on an ephemeral instance should not be assumed to survive redeployments or instance replacement.

## API and Technical Reference

The project combines Sarvam API services with external book-discovery providers.

| Service | API / workflow |
|---|---|
| Chat Completions | `/v2/chat/completions` |
| Prism Decisions | `/v2/systemone` |
| Text translation | Mayura / Sarvam Translate |
| Speech recognition | Saaras |
| Speech generation | Bulbul |
| Document parsing | Sarvam Vision |
| Instant voice cloning | `/voices/create`, `/voices/clone` |
| Dubbing | Asynchronous dubbing jobs |
| Voice Agents | Browser SDK and server-side proxy |
| Document Translation | Asynchronous translation jobs |
| Semantic retrieval | EmbeddingGemma 2 |
| Book discovery | Open Library and Gutendex |

### Example: Check the Application Health

Once the Flask server is running, you can verify its health endpoint with Python:

```python
import requests

# Local development
url = "http://127.0.0.1:5000/api/health"

# For the deployed application, use:
# url = "https://bookbuddy-ai.onrender.com/api/health"

response = requests.get(url, timeout=10)

print("Status:", response.status_code)
print("Response:", response.json())
```

This example checks the BookBuddy application. It does not make a direct Sarvam API request.

## Language Support and Limitations

BookBuddy AI brings together several language technologies, but individual Sarvam services have different supported-language lists.

- **Translation:** Mayura and Sarvam Translate provide different language coverage, including supported Indian-language pairs and the wider scheduled-language set.
- **AI reading:** Language output depends on the selected model and its capabilities.
- **Speech:** Bulbul and Saaras have their own supported language and voice configurations.
- **Document intelligence:** OCR language support depends on the selected document-processing configuration.
- **Voice cloning:** Output language support depends on the voice-cloning endpoint and the selected supported language.
- **Experimental model access:** Some Token Factory model options may require additional account or organisation permissions.

A language appearing in the application's translation selector does not automatically mean that it is supported by every speech or document service.

## Security and Responsible Usage

BookBuddy AI is a prototype and hackathon project. Keep the following considerations in mind:

- API keys must remain server-side.
- The main Sarvam API key and Voice Agents API key are separate credentials.
- Use HTTPS for public deployment.
- Configure a stable session secret for deployed environments.
- Monitor API usage and account credits.
- Public deployments should add suitable rate limiting and abuse protection before being used at scale.
- Uploaded documents and recordings may be processed by external service providers.
- Only clone voices for which you have the necessary rights and consent.

### Book Catalogue and Copyright

BookBuddy AI searches external book catalogues; it does not host or redistribute complete copyrighted books.

Book availability can differ between catalogue records, previews, public-domain listings and borrowable titles. Users should follow the original provider's terms and applicable copyright law.

## Troubleshooting

| Issue | Suggested action |
|---|---|
| Application does not start | Check Python installation, virtual environment and dependencies. |
| Missing API key | Verify `SARVAM_API_KEY` in your local `.env` file or deployment environment. |
| Authentication error | Check that the correct API credential is configured. |
| Insufficient credits | Review your Sarvam dashboard balance and API access. |
| Model access error | Confirm that the selected model is enabled for your account. |
| Translation failure | Check the selected language pair and supported API languages. |
| Voice output failure | Check the selected voice, language and service availability. |
| Voice cloning validation error | Verify the reference recording, consent confirmation and narration text. |
| Document processing failure | Check file format, page limits and provider restrictions. |
| Render deployment failure | Review the build logs, environment variables and start command. |
| Missing account data after redeployment | Review SQLite storage and persistent-disk configuration. |

## Contributing

Contributions, suggestions and improvements are welcome.

If you would like to contribute:

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Test the affected functionality.
5. Submit a pull request with a clear explanation of the changes.

Please avoid committing API keys, personal recordings, private documents or other sensitive information.

## Resources

### Sarvam AI

- [Sarvam AI Documentation](https://docs.sarvam.ai/)
- [Sarvam AI Dashboard](https://dashboard.sarvam.ai/)
- [Sarvam AI GitHub](https://github.com/sarvamai/)
- [Token Factory](https://docs.sarvam.ai/api/token-factory)
- [Token Factory Models](https://docs.sarvam.ai/api/token-factory/models)
- [Prism Decisions API](https://docs.sarvam.ai/api/token-factory/decisions-api)
- [Content Studio](https://docs.sarvam.ai/creative/studio-overview)
- [Dubbing API](https://docs.sarvam.ai/creative/api/dubbing/overview)
- [Instant Voice Cloning](https://docs.sarvam.ai/api/api-guides-tutorials/voice-cloning/overview)
- [Cowork Documentation](https://docs.sarvam.ai/cowork/build/chat)

### External Services

- [Open Library](https://openlibrary.org/)
- [Gutendex / Project Gutenberg Catalogue API](https://gutendex.com/)
- [Render Documentation](https://render.com/docs)
- [Flask Documentation](https://flask.palletsprojects.com/)

## Project Links

| Resource | Link |
|---|---|
| Live Website | https://bookbuddy-ai.onrender.com/ |
| GitHub Repository | https://github.com/shruyuna43-bit/bookbuddy-ai |
| GitHub Issues | https://github.com/shruyuna43-bit/bookbuddy-ai/issues |

## License

This project is distributed under the terms described in the [LICENSE](LICENSE) file.

---

**BookBuddy AI — Making reading more accessible through multilingual AI.**
