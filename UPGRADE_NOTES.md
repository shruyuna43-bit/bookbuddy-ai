# BookBuddy AI — Sarvam integrations upgrade

This package retains the existing BookBuddy AI application and adds:
- Token Factory model selection using Sarvam's OpenAI-compatible V2 Chat Completions endpoint.
- Sarvam Prism passage evaluation using POST /v2/systemone.
- Content Studio instant voice cloning (beta): create a saved voice and generate narration.
- Cowork task handoff: generate a source-grounded prompt to paste into the Cowork workspace.
- Existing Content Studio dubbing, Document AI, Dictate, Saaras, Bulbul, Mayura, Voice Agents and reading tools are retained.

## Setup
1. Extract the ZIP and open the folder containing app.py.
2. Create/activate a Python virtual environment.
3. Run `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and add your Sarvam API key.
5. Run `python app.py`.

The Token Factory model selector uses the same SARVAM_API_KEY. DeepSeek V4 Pro and Kimi K3.1 Pro require provisioned organisation access. Voice cloning is beta and requires the appropriate account capability and explicit permission to clone the recorded voice.

Cowork is implemented as a copy/paste handoff brief, not a direct Cowork agent provisioning API connection. See README.md for details and official documentation.
