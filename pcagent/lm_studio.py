"""Small OpenAI-compatible client for a local LM Studio server.

Uses urllib from the Python standard library; no cloud fallback is present.
"""
from __future__ import annotations

import json
from typing import Iterator
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from pcagent.config import Config


class LMStudioError(RuntimeError):
    """Raised when the local model server cannot complete a request."""


class LMStudioClient:
    def __init__(self, config: Config) -> None:
        self.config = config
        self._resolved_model = config.model

    def _resolve_model(self) -> str:
        if self._resolved_model:
            return self._resolved_model

        models = self.list_models()
        if not models:
            raise LMStudioError("No loaded model was reported by LM Studio.")

        # Resolve once; avoid an extra /models request on every chat turn.
        self._resolved_model = models[0]
        return self._resolved_model

    def list_models(self) -> list[str]:
        request = Request(f"{self.config.base_url}/models", method="GET")
        try:
            with urlopen(request, timeout=10) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            raise LMStudioError(f"LM Studio returned HTTP {exc.code}.") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise LMStudioError(f"Could not reach local LM Studio: {exc}") from exc
        except json.JSONDecodeError as exc:
            raise LMStudioError("LM Studio returned invalid JSON.") from exc

        return [
            item["id"]
            for item in payload.get("data", [])
            if isinstance(item, dict) and isinstance(item.get("id"), str)
        ]

    def stream_chat(self, messages: list[dict[str, str]]) -> Iterator[str]:
        """Yield generated text as soon as LM Studio sends each SSE chunk."""
        payload = {
            "model": self._resolve_model(),
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": self.config.max_tokens,
            "stream": True,
        }
        request = Request(
            f"{self.config.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Accept": "text/event-stream",
            },
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.config.timeout) as response:
                for raw_line in response:
                    line = raw_line.decode("utf-8").strip()
                    if not line or not line.startswith("data:"):
                        continue

                    data = line[5:].strip()
                    if data == "[DONE]":
                        return

                    try:
                        event = json.loads(data)
                    except json.JSONDecodeError as exc:
                        raise LMStudioError("LM Studio sent an invalid streaming event.") from exc

                    choices = event.get("choices", [])
                    if not choices:
                        continue
                    delta = choices[0].get("delta", {})
                    content = delta.get("content")
                    if isinstance(content, str) and content:
                        yield content
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise LMStudioError(f"LM Studio returned HTTP {exc.code}: {detail}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise LMStudioError(f"Could not reach local LM Studio: {exc}") from exc

    def chat(self, messages: list[dict[str, str]]) -> str:
        """Compatibility helper that collects a complete streamed response."""
        return "".join(self.stream_chat(messages))
