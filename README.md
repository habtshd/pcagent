# PC Agent

A local-first personal AI agent for Windows. The project is built from source and uses an already-running LM Studio server as its initial local model runtime.

## Current status

**Phase 1.2 — Streaming local chat**

- [x] Initial project structure
- [x] LM Studio OpenAI-compatible API client (standard library only)
- [x] Interactive local chat loop
- [x] Stream generated text immediately instead of waiting for the full answer
- [x] Cache the selected model ID to avoid repeating model discovery on every turn
- [x] Explicit offline mode: network access is limited to loopback
- [ ] Verify streaming with the developer's loaded model
- [ ] Benchmark time to first token and generation speed
- [ ] Add planning and safe tool execution in later phases

This repository does not download models, change LM Studio settings, or control the desktop yet.

## Requirements

- Windows 10/11
- Python 3.10+
- LM Studio installed
- A model loaded in LM Studio
- LM Studio local server enabled (default address: `http://127.0.0.1:1234`)

## Quick start (PowerShell)

```powershell
git clone https://github.com/habtshd/pcagent.git
cd pcagent

# Optional: create an isolated Python environment
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1

# No third-party packages are required in Phase 1.
python main.py --check
python main.py
```

If PowerShell blocks environment activation, run the application directly with:
```powershell
.\.venv\Scripts\python.exe main.py --check
```

## LM Studio setup

1. Open LM Studio.
2. Load a model that fits available memory.
3. Start the Local Server.
4. Keep the server bound to `127.0.0.1` for local-only access.
5. Use the default port `1234`, or set `PCAGENT_BASE_URL` if you chose another local port.

Environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `PCAGENT_BASE_URL` | `http://127.0.0.1:1234/v1` | Local OpenAI-compatible API |
| `PCAGENT_MODEL` | auto-detect first available model | Model identifier |
| `PCAGENT_TIMEOUT` | `120` | Request timeout in seconds |
| `PCAGENT_MAX_TOKENS` | `1024` | Maximum response tokens |

Example:
```powershell
$env:PCAGENT_MODEL = "your-model-id"
python main.py
```

## Offline and safety guarantees

- The application only accepts a loopback API URL (`localhost`, `127.0.0.1`, or `::1`).
- No telemetry, cloud model fallback, or automatic model download.
- No shell, file-system, keyboard, mouse, or browser automation is implemented in this phase.
- Model output is treated as untrusted text, not as executable instructions.
- Future computer-control tools must use explicit permissions and confirmation for sensitive actions.

## Project layout

```text
pcagent/
├── pcagent/
│   ├── __init__.py
│   ├── config.py
│   ├── lm_studio.py
│   └── chat.py
├── tests/
│   └── test_config.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Roadmap

1. **Phase 1:** local model connection and baseline chat.
2. **Phase 2:** task planning, structured tool definitions, and persistent memory.
3. **Phase 3:** permissioned Windows automation with previews, confirmations, and audit logs.
4. **Phase 4:** desktop interface, voice, and advanced workflows.

## License

Not selected yet. Until a license is added, all rights are reserved by the repository owner.
