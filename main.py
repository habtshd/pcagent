"""Entry point for the PC Agent local-first application."""
from __future__ import annotations

import argparse
import sys

from pcagent.chat import run_chat
from pcagent.config import Config
from pcagent.lm_studio import LMStudioClient, LMStudioError


def main() -> int:
    parser = argparse.ArgumentParser(description="Local-first personal PC AI agent")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check the local LM Studio server and available models, then exit.",
    )
    args = parser.parse_args()

    config = Config.from_environment()
    client = LMStudioClient(config)

    try:
        models = client.list_models()
    except LMStudioError as exc:
        print(f"LM Studio connection failed: {exc}", file=sys.stderr)
        print(
            "\nOpen LM Studio, load a model, start its Local Server, "
            f"and verify {config.base_url}",
            file=sys.stderr,
        )
        return 1

    print(f"Connected to local LM Studio at {config.base_url}")
    print("Available models:")
    for model in models:
        print(f"  - {model}")

    if args.check:
        if not models:
            print("No model is currently available. Load one in LM Studio.")
            return 2
        print("Connection check passed.")
        return 0

    if not models:
        print("No model is currently available. Load one in LM Studio.")
        return 2

    return run_chat(client, config)


if __name__ == "__main__":
    raise SystemExit(main())
