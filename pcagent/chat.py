"""Interactive chat loop with explicit, read-only screen inspection."""
from __future__ import annotations

from pcagent.config import Config
from pcagent.lm_studio import LMStudioClient, LMStudioError
from pcagent.screen import build_screen_message, capture_screen_data_uri


def _stream_answer(client: LMStudioClient, request_messages: list[dict]) -> str:
    print("\nPC Agent > ", end="", flush=True)
    response_parts: list[str] = []
    for chunk in client.stream_chat(request_messages):
        print(chunk, end="", flush=True)
        response_parts.append(chunk)
    print("\n")
    return "".join(response_parts)


def run_chat(client: LMStudioClient, config: Config) -> int:
    messages: list[dict] = [
        {"role": "system", "content": config.system_prompt}
    ]
    print("\nPC Agent is ready (local chat + on-demand screen inspection).")
    print("Commands: /screen [question], /reset, /exit")
    print("Screen capture happens only when you explicitly enter /screen.\n")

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

        if user_text.lower().startswith("/screen"):
            question = user_text[len("/screen"):].strip()
            if not question:
                question = (
                    "Describe what is visible on my screen. Identify the active "
                    "application and any visible error or task. Do not assume "
                    "you can interact with the computer."
                )
            print("Capturing the primary screen locally...")
            try:
                image_data_uri = capture_screen_data_uri()
                screen_message = build_screen_message(question, image_data_uri)
                request_messages = messages + [screen_message]
                answer = _stream_answer(client, request_messages)
            except (RuntimeError, LMStudioError) as exc:
                print(f"\n[Screen inspection error] {exc}\n")
                continue
            messages.append({"role": "user", "content": f"[Screen inspection] {question}"})
            messages.append({"role": "assistant", "content": answer})
            continue

        messages.append({"role": "user", "content": user_text})
        try:
            answer = _stream_answer(client, messages)
        except LMStudioError as exc:
            print(f"\n[Local model error] {exc}\n")
            messages.pop()
            continue

        messages.append({"role": "assistant", "content": answer})
