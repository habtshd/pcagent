"""Interactive chat loop with explicit, read-only screen inspection."""
from __future__ import annotations

import shlex

from pcagent.config import Config
from pcagent.lm_studio import LMStudioClient, LMStudioError
from pcagent.screen import (
    build_screen_message,
    capture_screen_data_uri,
    list_monitors,
)


def _stream_answer(client: LMStudioClient, request_messages: list[dict]) -> str:
    print("\nPC Agent > ", end="", flush=True)
    response_parts: list[str] = []
    for chunk in client.stream_chat(request_messages):
        print(chunk, end="", flush=True)
        response_parts.append(chunk)
    print("\n")
    return "".join(response_parts)


def _parse_screen_arguments(command: str) -> tuple[int, str]:
    """Parse /screen [--monitor NUMBER] [question]."""
    try:
        parts = shlex.split(command)
    except ValueError as exc:
        raise ValueError(f"Could not parse screen command: {exc}") from exc

    monitor_index = 1
    question_parts: list[str] = []
    index = 1
    while index < len(parts):
        part = parts[index]
        if part == "--monitor":
            if index + 1 >= len(parts):
                raise ValueError("Usage: /screen [--monitor NUMBER] [question]")
            index += 1
            raw_number = parts[index]
            try:
                monitor_index = int(raw_number)
            except ValueError as exc:
                raise ValueError("Monitor number must be a positive integer.") from exc
        elif part.startswith("--monitor="):
            try:
                monitor_index = int(part.split("=", 1)[1])
            except ValueError as exc:
                raise ValueError("Monitor number must be a positive integer.") from exc
        else:
            question_parts.append(part)
        index += 1

    if monitor_index < 1:
        raise ValueError("Monitor number must be a positive integer.")
    question = " ".join(question_parts).strip()
    if not question:
        question = (
            "Describe what is visible on my screen. Identify the active "
            "application and any visible error or task. Do not assume "
            "you can interact with the computer."
        )
    return monitor_index, question


def run_chat(client: LMStudioClient, config: Config) -> int:
    messages: list[dict] = [{"role": "system", "content": config.system_prompt}]
    print("\nPC Agent is ready (local chat + on-demand screen inspection).")
    print("Commands: /screen [--monitor NUMBER] [question], /monitors, /reset, /exit")
    print("Screen capture happens only when you explicitly enter /screen.\n")

    while True:
        try:
            user_text = input("You > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return 0

        if not user_text:
            continue
        command = user_text.lower()
        if command in {"/exit", "/quit"}:
            print("Goodbye.")
            return 0
        if command == "/reset":
            messages = [{"role": "system", "content": config.system_prompt}]
            print("Conversation cleared.")
            continue

        if command == "/monitors":
            try:
                monitors = list_monitors()
                if not monitors:
                    print("No physical monitors were reported.")
                else:
                    print("\nAvailable monitors:")
                    for monitor in monitors:
                        print(
                            f"  {monitor['index']}: {monitor['label']} — "
                            f"{monitor['width']}x{monitor['height']} "
                            f"at ({monitor['left']}, {monitor['top']})"
                        )
                    print()
            except RuntimeError as exc:
                print(f"\n[Monitor listing error] {exc}\n")
            continue

        if command.startswith("/screen"):
            try:
                monitor_index, question = _parse_screen_arguments(user_text)
            except ValueError as exc:
                print(f"\n[Screen command error] {exc}\n")
                continue

            print(f"Capturing monitor {monitor_index} locally...")
            try:
                image_data_uri = capture_screen_data_uri(monitor_index=monitor_index)
                screen_message = build_screen_message(question, image_data_uri)
                answer = _stream_answer(client, messages + [screen_message])
            except (RuntimeError, ValueError, LMStudioError) as exc:
                print(f"\n[Screen inspection error] {exc}\n")
                continue

            # Store only a text note, never the image bytes, in conversation history.
            messages.append({"role": "user", "content": f"[Screen inspection, monitor {monitor_index}] {question}"})
            messages.append({"role": "assistant", "content": answer})
            del image_data_uri, screen_message
            continue

        messages.append({"role": "user", "content": user_text})
        try:
            answer = _stream_answer(client, messages)
        except LMStudioError as exc:
            print(f"\n[Local model error] {exc}\n")
            messages.pop()
            continue
        messages.append({"role": "assistant", "content": answer})
