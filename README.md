# PC Agent

A local-first personal AI assistant for Windows, built from source and connected to an already-running LM Studio model.

## Current status

**Phase 2.0 — Read-only screen observation (initial implementation)**

- [x] Local LM Studio chat with streamed responses
- [x] Cache the selected model ID
- [x] Explicit, on-demand primary-screen capture with `/screen`
- [x] Send the screenshot to the local LM Studio vision-capable model
- [x] Keep screenshot bytes out of persistent chat history
- [ ] Verify screenshot analysis on the developer's Windows machine
- [ ] Add mouse and keyboard control behind explicit confirmation
- [ ] Add scoped file and application tools
- [ ] Add terminal execution with command previews and approval

The application does not continuously record the screen. A screenshot is captured only when the user explicitly enters `/screen`. The screenshot is held in memory and sent to the local LM Studio server; it is not saved by PC Agent.

## Requirements

- Windows 10/11
- Python 3.10+
- LM Studio installed, with a vision-capable model loaded
- LM Studio local server enabled (default: `http://127.0.0.1:1234/v1`)

## Setup

```powershell
git clone https://github.com/habtshd/pcagent.git
cd pcagent
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py --check
python main.py
```

If the repository is already cloned, update it first:

```powershell
git pull origin main
python -m pip install -r requirements.txt
```

## Commands

- `/screen [question]` — capture the primary monitor once and ask the local model about it.
- `/reset` — clear conversation history.
- `/exit` — close PC Agent.

Example:

```text
/screen What error message is visible, and which application is showing it?
```

## Local-only and safety boundaries

- The LM Studio API URL is restricted to loopback addresses.
- No cloud model fallback, telemetry, or automatic model downloads.
- Screen capture is user-triggered, read-only, and not continuous.
- Screen images are not written to disk by PC Agent.
- The current version cannot move the mouse, type, launch applications, read or modify arbitrary files, or run terminal commands.
- Future computer-control tools will use least-privilege permissions, visible action previews, confirmations for sensitive actions, and an audit log.

## Project structure

```text
pcagent/
├── pcagent/
│   ├── config.py
│   ├── lm_studio.py
│   ├── chat.py
│   └── screen.py
├── tests/
├── main.py
└── requirements.txt
```

## Roadmap

1. **Phase 1:** fast local model connection and chat.
2. **Phase 2:** screen observation and task planning.
3. **Phase 3:** permissioned mouse, keyboard, application, file, browser, and terminal tools.
4. **Phase 4:** persistent memory and multi-step task execution.
5. **Phase 5:** desktop UI, monitoring, settings, and packaging.

## License

Not selected yet. Until a license is added, all rights are reserved by the repository owner.
