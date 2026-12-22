# Friday Agent

Friday Agent is a desktop AI assistant built for Windows. It combines voice wake word handling, local memory, Google connector support, and a fallback LLM chat flow through Ollama.

**Official project page:** https://lokeshsaravanan.work/projects/friday-agent.html  
**Portfolio:** https://lokeshsaravanan.work/


## What it does

- Voice wake word: say `Hey Friday`
- Local memory: saves conversation context and facts
- Gmail support: read inbox, unread count, and email search
- Google Takeout import: load local Takeout exports and query them
- Desktop actions: open apps, search the web, play YouTube, take screenshots, type text, and send WhatsApp messages
- UI: branded 16:9 desktop shell with the Friday logo

## Important

- Do not commit `tools/credentials.json`, `tools/token.json`, `memory/episodic/`, `memory/vector/`, `memory/voiceprint.pkl`, or `whatsapp_coords.txt` to GitHub.
- This repo is for local use first. Each user must connect their own Google account or import their own Takeout export.
- Ollama must be running locally if you want full model responses.
- Vector memory is optional. If `chromadb` or `sentence-transformers` are missing, the app still starts with SQLite history only.

## Setup

1. Install Python 3.12 or newer.
2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Start Ollama:

```powershell
ollama serve
```

4. Launch Friday Agent:

```powershell
python friday.py
```

You can also run the package entrypoint:

```powershell
python -m friday_agent
```

## Google Takeout

After exporting Google Takeout locally, point Friday Agent at the extracted folder or ZIP:

```text
connect takeout C:\path\to\Takeout
```

You can then ask:

- `takeout summary`
- `show my calendar`
- `find contacts`
- `show tasks`
- `takeout search demo`

## Gmail

If you want Gmail access, place your OAuth files locally and keep them out of GitHub:

- `tools/credentials.json`
- `tools/token.json`

## Build Windows EXE

Run:

```powershell
python build_exe.py
```

The build produces `FridayAgent.exe` in the PyInstaller output directory.

## Notes

- The app is designed to stay usable when Ollama is offline, but replies will be limited.
- This repository is structured to be GitHub-safe after you remove any private runtime data.
