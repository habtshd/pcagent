"""Small OpenAI-compatible client for a local LM Studio server.

Uses urllib from the Python standard library; no cloud fallback is present.
"""
from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from pcagent.config import Config


class LMStudioError(RuntimeError):
    """Raised when the local model server cannot complete a request."""


class LMStudioClient:
    def __init__(self, config: Config) -> None:
        self.config = config

    def _post_json(self, endpoint: str, payload: dict) -> dict:
        url = f"{self.config.base_url}{endpoint}"
        body = json.dumps(payload).encode("utf-8")
        request = Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.config.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise LMStudioError(f"LM Studio returned HTTP {exc.code}: {detail}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise LMStudioError(f"Could not reach local LM Studio: {exc}") from exc
        except json.JSONDecodeError as exc:
            raise LMStudioError("LM Studio returned invalid JSON.") from exc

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

    def chat(self, messages: list[dict[str, str]]) -> str:
        model = self.config.model
        if not model:
            models = self.list_models()
            if not models:
                raise LMStudioError("No loaded model was reported by LM Studio.")
            model = models[0]

        payload = {
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": self.config.max_tokens,
            "stream": False,
        }
        result = self._post_json("/chat/completions", payload)
        try:
            return result["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise LMStudioError("Unexpected chat response from LM Studio.") from exc
