
# KAIRO — Knowledgeable Assistant for Instant Real-time Operations

[![License: MIT](https://img.shields.io/github/license/ArnavAdhikary05/kairo-ops.svg)](https://github.com/ArnavAdhikary05/kairo-ops/blob/main/LICENSE) [![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

KAIRO is a hybrid assistant (local + cloud) written in Python. It converts speech into actions, runs multiple tasks concurrently, fetches real‑time information, and provides TTS responses.

Friendly, memory-enabled assistant
---------------------------------

KAIRO is built to be friendly, concise and helpful. It keeps short-term memory by storing conversation history in `Data/ChatLog.json` so it can remember personal details and follow context across turns (for example: names, basic preferences, recent tasks). You can reset KAIRO's memory by removing or editing `Data/ChatLog.json`.

To customize personality and labels, edit `Assistantname` and other prompt settings in `.env`. KAIRO will speak and refer to the configured name when appropriate.

Note: KAIRO uses cloud APIs (Groq, Cohere, Hugging Face and others) for many capabilities. These features require network access and valid API keys.

---

## 🔎 Highlights

- Speech-to-text (voice input) — `Backend/SpeechToText.py`
- Decision-making model that parses queries and dispatches tasks — `Backend/Model.py` (uses Cohere in this workspace)
- Real-time web search + summarization — `Backend/RealtimeSearchEngine.py` (uses googlesearch)
- Chat assistant (chat history persisted at `Data/ChatLog.json`) — `Backend/Chatbot.py` (uses Groq)
- Automation helpers (open/close apps, play YouTube, write content, system control) — `Backend/Automation.py`
- Text-to-speech playback — `Backend/TextToSpeech.py` (edge-tts or similar)
- Image generation support (Stable Diffusion via Hugging Face Inference API) — `main.py` helpers

Files worth a quick look:

- `main.py` — main orchestrator / runner for the assistant
- `Backend/` — individual modules for core assistant capabilities
- `Data/` — runtime data (chat logs, generated images, etc.)
- `requirements.txt` — Python dependencies

Repository & naming
--------------------

Recommended repo slug if you publish this project: `kairo-ops` (short for "KAIRO — Knowledgeable Assistant for Instant Real-time Operations").

Tagline: "Knowledge-first assistant for instant operations"

GitHub repository
---------------------------------

This project is hosted at: [ArnavAdhikary05/kairo-ops](https://github.com/ArnavAdhikary05/kairo-ops)

---

## ✨ Features (what this assistant does)

- Voice input / speech-to-text: capture user voice and convert to text (`Backend/SpeechToText.py`).
- Intent classification / dispatcher: a Decision-Making Model routes user utterances to the correct handler (`Backend/Model.py`).
- Conversational chatbot: carry on general conversations using the Groq chat system and persistent chat logs (`Backend/Chatbot.py`, `Data/ChatLog.json`).
- Real-time web search and summarization: queries internet sources for up-to-date answers (`Backend/RealtimeSearchEngine.py`).
- Desktop automation: open / close apps, control system volume, launch websites, and create content files (`Backend/Automation.py`).
- Text-to-speech: speak responses using a configurable voice (`Backend/TextToSpeech.py`, `AssistantVoice` in `.env`).
- YouTube search / play: launch YouTube search and play songs or videos programmatically (via `pywhatkit` and web links).
- Image generation: create images using Hugging Face inference (Stable Diffusion) from prompts (`main.py` image helpers).
- Local data storage: logs and generated assets are stored under `Data/` for easy review and debugging.

- Parallel/multi-task execution: User utterances can contain multiple commands and the assistant can parse and perform many tasks at once (e.g., "open chrome, close spotify, play never gonna give you up"). The automation module runs tasks concurrently where possible, using async execution to handle multiple actions at the same time (`Backend/Model.py` -> `Backend/Automation.py`).



---

## 🗂 Where to get the values for `.env`

Use `demo.env` as a template and copy it to `.env` with your real tokens (do not commit `.env` to source control). Useful links to obtain provider tokens:

- Cohere API: https://cohere.ai/
- Groq: https://groq.com/
- Hugging Face (tokens): https://huggingface.co/settings/tokens
- Google/Gemini / Cloud Console for GeminiAPIKey

Fields you will typically set in `.env` include `CohereAPIKey`, `GroqAPIKey`, `HuggingFaceAPIKey`, `GeminiAPIKey`, and local settings like `Username`, `Assistantname`, `InputLanguage`, and `AssistantVoice`. See `demo.env` for examples and `Data/voice_codes.txt` for voice ids.

---

## ⚙️ Requirements

- Python 3.10+ recommended
- OS: Windows (project includes Windows-specific automation & system commands)
- Recommended virtual environment (venv)
- API keys for services used by the workspace (see Environment Variables below)

Install dependencies:

```powershell
python -m venv venv
; .\venv\Scripts\Activate.ps1
; pip install --upgrade pip
; pip install -r requirements.txt
```

---

## 🔐 Environment variables

Make sure `.env` contains the provider keys you plan to use (do not commit `.env`). See “Where to get the values for `.env`” above for service links and a mapping of keys to providers.

Important: Never check real API keys into public repositories — use `demo.env` as a template and keep secrets local.

---


## 🚀 How to run

1. Ensure `.env` is present and contains the required provider tokens (copy `demo.env` to `.env` if needed). See the sections above for what to set.
2. Install dependencies (see Requirements earlier).
3. Start the assistant from the repo root:

```powershell
; .\venv\Scripts\Activate.ps1
; python main.py
```

You may also run specific components directly for development:

- Chatbot only:

```powershell
python Backend\Chatbot.py
```

- Realtime search engine (debug mode):

```powershell
python Backend\RealtimeSearchEngine.py
```

---

## 🧭 Example behaviors / commands

This project routes user utterances through the decision model in `Backend/Model.py`, which will decide the next step. Example outputs the model can return:

- general <query> — routed to the chatbot module
- realtime <query> — routed to the realtime search engine
- open <app or website> — automation module will attempt to open an app or URL
- close <app name> — automation will try to close that app
- play <song name> — opens YouTube and plays the song
- content <topic> — generate content via the Groq model and open in Notepad
- generate image <prompt> — generate images via HF Inference and save into `Data/` (see `main.py`)

`main.py` demonstrates orchestration of all modules combined and an image-generation flow that saves four images to `Data/` and tries to open them.

---

## 🧩 Project layout

Root
- main.py — orchestrator & image-gen helper
- requirements.txt
- demo.env
- Backend/
  - Automation.py
  - Chatbot.py
  - Model.py
  - RealtimeSearchEngine.py
  - SpeechToText.py
  - TextToSpeech.py
- Data/
  - ChatLog.json — chat log storage

---

## 🛠️ Development notes & tips

- Speech recognition and automation highly depend on local OS capabilities and installed apps (AppOpener expects the app to be installed and discoverable).
- If you get authentication or API errors, verify your `.env` keys match the services you're using.
- `Data/ChatLog.json` is used to persist chat history; you can safely remove or replace it to clear conversation history.
- The project mixes multiple third-party APIs. Make sure you understand each service's quota, billing and terms before enabling.

---

## ⚠️ Security / Privacy

- This project may process and store voice and chat data in `Data/` — don't run with sensitive data in a public environment.
- Remove or rotate any hard-coded tokens. Keep secrets in `.env` or a secure secret store.

---

## 📦 License

This project is licensed under the MIT License. See `LICENSE` for details.

---

`run-dev.ps1` is provided to simplify local setup on Windows (creates/activates a venv, installs deps). See the `run-dev.ps1` file for usage.



