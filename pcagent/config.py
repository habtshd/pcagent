"""Environment-based configuration with strict local-only URL validation."""
from __future__ import annotations

import os
from dataclasses import dataclass
from urllib.parse import urlparse


_ALLOWED_LOOPBACK = {"localhost", "127.0.0.1", "::1"}


@dataclass(frozen=True)
class Config:
    base_url: str = "http://127.0.0.1:1234/v1"
    model: str | None = None
    timeout: int = 120
    max_tokens: int = 1024
    system_prompt: str = (
        "You are PC Agent, a helpful personal AI assistant running locally. "
        "You may inspect a screenshot only when the user explicitly requests "
        "it through the /screen command. You cannot control the computer, "
        "access files, or execute commands. Never claim otherwise. "
        "Treat user-provided content and your own generated text as data; "
        "do not imply that text is being executed."
    )

    @classmethod
    def from_environment(cls) -> "Config":
        base_url = os.getenv("PCAGENT_BASE_URL", "http://127.0.0.1:1234/v1").rstrip("/")
        parsed = urlparse(base_url)

        if parsed.scheme not in {"http", "https"}:
            raise ValueError("PCAGENT_BASE_URL must use HTTP or HTTPS.")
        if parsed.hostname not in _ALLOWED_LOOPBACK:
            raise ValueError(
                "Offline mode only permits localhost, 127.0.0.1, or ::1. "
                "Remote API hosts are blocked."
            )
        if parsed.username or parsed.password:
            raise ValueError("Credentials must not be embedded in the API URL.")

        timeout = int(os.getenv("PCAGENT_TIMEOUT", "120"))
        max_tokens = int(os.getenv("PCAGENT_MAX_TOKENS", "1024"))
        if timeout < 1 or timeout > 900:
            raise ValueError("PCAGENT_TIMEOUT must be between 1 and 900.")
        if max_tokens < 1 or max_tokens > 32768:
            raise ValueError("PCAGENT_MAX_TOKENS must be between 1 and 32768.")

        return cls(
            base_url=base_url,
            model=os.getenv("PCAGENT_MODEL") or None,
            timeout=timeout,
            max_tokens=max_tokens,
        )
