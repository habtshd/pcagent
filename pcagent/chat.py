"""Interactive chat loop. This phase intentionally has no computer tools."""
from __future__ import annotations

from pcagent.config import Config
from pcagent.lm_studio import LMStudioClient, LMStudioError


def run_chat(client: LMStudioClient, config: Config) -> int:
    messages: list[dict[str, str]] = [
        {"role": "system", "content": config.system_prompt}
    ]
    print("\nPC Agent is ready (local chat-only mode).")
    print("Type /exit to quit or /reset to clear this conversation.\n")

    while True:
        try:
            user_text = input("You > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return 0

        if not user_text:
            continue
        if user_text.lower() in {"/exit", "/quit"}:
            print("Goodbye.")
            return 0
        if user_text.lower() == "/reset":
            messages = [{"role": "system", "content": config.system_prompt}]
            print("Conversation cleared.")
            continue

        messages.append({"role": "user", "content": user_text})
        print("\nPC Agent > ", end="", flush=True)
        response_parts: list[str] = []
        try:
            for chunk in client.stream_chat(messages):
                print(chunk, end="", flush=True)
                response_parts.append(chunk)
        except LMStudioError as exc:
            print(f"\n[Local model error] {exc}\n")
            messages.pop()
            continue

        answer = "".join(response_parts)
        print("\n")
        messages.append({"role": "assistant", "content": answer})
