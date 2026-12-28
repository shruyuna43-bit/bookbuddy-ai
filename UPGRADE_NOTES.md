# BookBuddy AI — Upgrade Notes

**Project:** BookBuddy AI — A Global AI Reading Companion  
**AI Assistant:** Lexora AI  
**Team:** PageForge AI  
**Participation:** Solo Project  
**Hackathon Track:** Read More Books  
**Deployment:** Render

**Live Application:** https://bookbuddy-ai.onrender.com/  
**GitHub Repository:** https://github.com/shruyuna43-bit/bookbuddy-ai  
**Health Endpoint:** https://bookbuddy-ai.onrender.com/api/health

---

## 1. Project Evolution

BookBuddy AI has evolved from a basic AI-powered reading application into a multilingual reading and content-assistance platform.

The upgraded application brings together book discovery, AI-assisted learning, multilingual processing, speech technologies, document intelligence, semantic retrieval, voice interaction, and additional AI productivity workflows.

The objective of this upgrade is to create a unified experience where users can discover reading material, understand it, interact with it, listen to it, and work with different content formats.

## 2. Major Application Upgrades

### 2.1 Reading Experience and Book Discovery

- Integrated external book discovery through Open Library and Gutendex.
- Added book exploration and access information.
- Included free-to-read and borrowable filtering where provider data supports it.
- Added reading material input through text and supported document uploads.
- Improved the reading workflow around chapter-based interaction.
- Added reading activity, favourites, and progress-tracking capabilities.

BookBuddy links readers to provider-controlled content. It does not claim unrestricted access to copyrighted books.

### 2.2 Lexora AI — Intelligent Reading Assistant

The reading assistant uses Sarvam language-model capabilities to support:

- Chapter and passage summarisation.
- Context-based question answering.
- Explanation of difficult concepts.
- Comprehension quiz generation.
- Multilingual reading assistance.
- Semantic passage retrieval for longer reading material.

The assistant is designed to help readers understand their material rather than simply produce generic answers.

### 2.3 Multilingual Intelligence

The application combines multiple language-processing workflows:

- Mayura for supported translation pairs.
- Sarvam Translate for the broader configured language set.
- Chunk-based processing for longer passages.
- Language-aware reading and content workflows.

The configured translation language list includes English and 22 Indian languages. Actual availability depends on the selected service and language pair.

Translation, language-model generation, and speech output have different language coverage.

## 3. Sarvam AI Integrations

The upgraded application brings multiple Sarvam technologies into a single interface.

| Technology | BookBuddy AI application |
|---|---|
| Sarvam 105B | Reading assistance, summaries, Q&A and quizzes |
| Token Factory | Model selection and AI experimentation |
| Mayura | Supported multilingual translation |
| Sarvam Translate | Extended configured translation workflows |
| Bulbul v4 Flash | Text-to-speech |
| Saaras v4 | Short audio transcription |
| Sarvam Dictate | Asynchronous audio/video transcription |
| Sarvam Vision / Document AI | Document parsing and scanned PDF extraction |
| EmbeddingGemma 2 | Semantic passage retrieval |
| Sarvam Voice Agents | Browser-based conversational voice experience |
| Content Studio | Voice cloning and content-generation workflows |
| Document Translation | Asynchronous document translation |
| Prism | Structured passage evaluation |
| Cowork workflow | Preparation of structured task handoff briefs |

The exact capabilities available depend on provider permissions, configured credentials, supported formats, and service availability.

## 4. Advanced Content and Voice Workflows

### 4.1 Content Studio — Instant Voice Cloning

BookBuddy includes an instant voice-cloning workflow designed around a reference recording and a saved voice identity.

The workflow includes:

1. Provide a reference audio recording.
2. Enter the required voice information.
3. Select the reference recording language.
4. Submit the voice creation request.
5. Retrieve the saved voice ID when creation succeeds.
6. Enter narration text.
7. Select the intended output language.
8. Generate narration using the saved voice configuration.

The multilingual narration workflow can translate source narration before synthesising it in a selected supported language.

**Important:** Voice cloning requires appropriate consent and rights to the reference voice. Provider access and supported languages apply.

### 4.2 Content Studio — Dubbing Workflow

The content workflow includes dubbing-related processing for supported media.

The intended workflow is to submit supported content, process the dubbing request, and retrieve the resulting output according to the provider's job and response format.

### 4.3 Sarvam Voice Agents — Lexora AI

The application includes a browser-based conversational voice experience.

The integration supports a configured voice agent and microphone-based interaction.

The implementation uses a browser SDK and a Flask-side proxy to keep private voice-agent credentials on the server.

This is a browser voice experience, not a telephone-calling deployment.

## 5. Token Factory — Model Experimentation

Token Factory is included as an AI model experimentation area.

The application provides a model-selection workflow for configured models, including:

- Sarvam 105B
- GLM 5.3
- GLM 5.3 Flash
- Gemma 4
- DeepSeek V4.1 Flash
- Qwen 3.8

Model availability depends on the account's provisioned access and provider-side support. The model list should not be interpreted as a guarantee that every model is available to every account.

## 6. Prism — Structured Content Evaluation

Prism adds a structured evaluation workflow for reading passages.

Its intended outputs include:

- Passage difficulty assessment.
- Likely topic identification.
- Learning-value assessment.
- Structured evaluation results and probability estimates.

Prism is intended for content evaluation rather than general-purpose conversational responses. Evaluation scores and probabilities are estimates, not definitive academic judgments.

## 7. Cowork — AI Task Handoff

The Cowork workflow helps prepare structured, source-grounded task briefs from BookBuddy content.

It is designed to make it easier to transfer a clearly described task into a compatible Cowork workflow.

This integration prepares a handoff brief; it should not be described as direct execution of Cowork tasks through an official Cowork API.

## 8. Speech and Transcription

### Bulbul v4 Flash

- Converts supported text into speech.
- Supports the application's configured speech languages.
- Provides an audio-based way to consume reading content.

### Saaras v4

- Handles supported short audio recordings.
- Converts spoken questions into text.
- Supports voice-input workflows.

### Sarvam Dictate

- Supports asynchronous transcription jobs for eligible audio and video files.
- Provides job submission and status-checking workflows.
- Retrieves transcription output when processing is complete.
- Uses audio extraction/conversion where required by the application.

Supported formats, processing duration, file size, and language availability depend on the configured application and provider limits.

## 9. Document Intelligence

### Sarvam Vision / Document AI

- Extracts text from supported documents.
- Supports configured scanned-PDF parsing workflows.
- Makes extracted material available for reading and AI-assisted processing.

### Document Translation

- Submit supported document translation requests.
- Check asynchronous job status.
- Retrieve or export completed translated output where available.

Document quality, file structure, supported formats, and service limits can affect results.

## 10. Semantic Retrieval — EmbeddingGemma 2

The semantic retrieval workflow improves the way BookBuddy handles longer reading material.

It is designed to:

1. Divide reading material into smaller passages.
2. Generate embeddings for relevant passages.
3. Compare the meaning of a reader's question with passage embeddings.
4. Retrieve relevant content.
5. Supply useful context to the reading assistant.

Embeddings are generated on demand in the current architecture. This should not be described as a persistent vector database.

## 11. Technical and Interface Improvements

The upgraded application uses:

- Python and Flask for backend services.
- HTML, CSS and JavaScript for the frontend.
- SQLite for account-related data.
- Environment-based configuration for API credentials.
- Server-side API communication for protected integrations.
- Render for public deployment.
- Gunicorn for production application serving.

Additional improvements include:

- Consolidated AI workflows.
- Improved feature organisation.
- Configurable model and service integration.
- Environment-variable templates.
- Updated setup and deployment documentation.
- Health-check endpoint for deployment monitoring.

## 12. Configuration and Security

Use `.env.example` as the reference for environment-variable names.

Private configuration may include:

- `SARVAM_API_KEY`
- `SARVAM_MODEL`
- `BOOKBUDDY_SECRET_KEY`
- `SARVAM_VOICE_AGENT_API_KEY`
- `SARVAM_VOICE_AGENT_ID`
- `SARVAM_VOICE_AGENT_ORG_ID`
- `SARVAM_VOICE_AGENT_WORKSPACE_ID`

Never publish actual API keys, passwords, session secrets, or private credentials.

The main Sarvam API key and Voice Agents API key must remain separate where the integration requires them.

## 13. Deployment Information

**Live Application:** https://bookbuddy-ai.onrender.com/

**Health Endpoint:** https://bookbuddy-ai.onrender.com/api/health

**Repository:** https://github.com/shruyuna43-bit/bookbuddy-ai

The deployment uses the Flask application with Gunicorn.

Typical Render configuration:

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Health check path: `/api/health`

A successful health response verifies that the health endpoint is responding. It does not independently verify every AI integration.

## 14. Known Limitations and Responsible Use

- Third-party API availability, credits, quotas, and permissions affect feature availability.
- Different AI, translation, and speech services have different language support.
- Voice cloning must only be used with appropriate permission.
- Document parsing depends on input quality and supported formats.
- Semantic retrieval is generated on demand.
- Browser-based reading tracker data may be device-specific.
- SQLite data on ephemeral hosting storage may not survive redeployment.
- Public deployments should use appropriate rate limiting, monitoring, and abuse protection.
- Features should be demonstrated as operational only after testing them on the deployed application.

## 15. Future Development

Potential areas for further improvement:

- Persistent cloud-based reading history.
- More personalised book recommendations.
- Advanced reading analytics.
- Expanded accessibility features.
- More extensive multilingual voice experiences.
- Improved document and audiobook workflows.
- Stronger production database infrastructure.
- Enhanced API monitoring and usage protection.

## 16. Project Links

- **Live Application:** https://bookbuddy-ai.onrender.com/
- **GitHub Repository:** https://github.com/shruyuna43-bit/bookbuddy-ai
- **Deployment Health Check:** https://bookbuddy-ai.onrender.com/api/health

---

**BookBuddy AI — Discover. Understand. Listen. Read More.**
