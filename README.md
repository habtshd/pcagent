# PC Agent

A local-first personal AI assistant for Windows, built from source and connected to an already-running LM Studio model.

## Current status

**Phase 2.1 — Configurable, read-only screen capture**

- [x] Local LM Studio chat with streamed responses
- [x] Cache the selected model ID
- [x] Explicit, on-demand screen capture
- [x] List available physical monitors with `/monitors`
- [x] Select a monitor with `/screen --monitor NUMBER`
- [x] Validate monitor number, image dimensions, and JPEG quality
- [x] Keep screenshot bytes out of persistent chat history
- [ ] Verify screenshot analysis on the developer's Windows machine
- [ ] Add mouse and keyboard control behind explicit confirmation

A screenshot is captured only when the user explicitly enters `/screen`. The image is held in memory and sent to the local LM Studio server; PC Agent does not save it to disk or continuously record the screen.

## Requirements

- Windows 10/11
- Python 3.10+
- LM Studio installed, with a vision-capable model loaded
- LM Studio local server enabled (default: `http://127.0.0.1:1234/v1`)

## Setup (Windows PowerShell)

Use a dedicated virtual environment so packages are installed into PC Agent's Python, not another application's Python (for example, Inkscape).

```powershell
git clone https://github.com/habtshd/pcagent.git
cd pcagent
py -3 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py --check
python main.py
```

If PowerShell says that `py` is not recognized, install Python 3 from python.org and enable the Python Launcher during setup. Then reopen PowerShell and repeat the commands.

If the repository is already cloned:

```powershell
cd $HOME\\Downloads\\pcagent
git pull origin main
py -3 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks virtual-environment activation, run this for the current terminal only, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\\.venv\\Scripts\\Activate.ps1
```

## Commands

- `/monitors` — list available physical monitors and their dimensions.
- `/screen [question]` — capture the primary monitor once and ask the local model about it.
- `/screen --monitor 2 [question]` — capture monitor 2 (use a number shown by `/monitors`).
- `/reset` — clear conversation history.
- `/exit` — close PC Agent.

Examples:

```text
/monitors
/screen What error message is visible?
/screen --monitor 2 Describe the open application.
```

Monitor numbers are 1-based: monitor 1 is the primary monitor. The virtual-desktop entry reported by the capture library is not selectable.

## Tests

Run the automated tests with:

```powershell
python -m unittest discover -s tests -v
```

Tests use pure validation logic and do not require an actual monitor. They do not prove that the local LM Studio model accepts image inputs; verify that separately by running PC Agent and using `/screen`.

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

1. **Phase 1:** local model connection and chat.
2. **Phase 2:** screen observation and perception.
3. **Phase 3:** permissioned computer-control tools.
4. **Phase 4:** persistent memory and multi-step task execution.
5. **Phase 5:** desktop UI, monitoring, settings, and packaging.

## License

Not selected yet. Until a license is added, all rights are reserved by the repository owner.
