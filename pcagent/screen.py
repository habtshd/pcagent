"""On-demand, read-only screen capture for local visual inspection."""
from __future__ import annotations

import base64
from io import BytesIO


def validate_capture_options(monitor_index: int, max_dimension: int, jpeg_quality: int) -> None:
    """Validate user-configurable capture options before loading native dependencies."""
    if not isinstance(monitor_index, int) or monitor_index < 1:
        raise ValueError("Monitor number must be a positive integer (1 is the primary monitor).")
    if not isinstance(max_dimension, int) or max_dimension < 64:
        raise ValueError("Maximum image dimension must be an integer of at least 64 pixels.")
    if not isinstance(jpeg_quality, int) or not 1 <= jpeg_quality <= 95:
        raise ValueError("JPEG quality must be an integer between 1 and 95.")


def _load_capture_dependencies():
    try:
        import mss
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError(
            "Screen capture dependencies are missing from this Python environment. "
            "Activate PC Agent's .venv, then run: "
            "python -m pip install -r requirements.txt"
        ) from exc
    return mss, Image


def list_monitors() -> list[dict[str, int | str]]:
    """Return physical monitors using 1-based indexes; monitor 0 is the virtual desktop."""
    mss, _ = _load_capture_dependencies()
    try:
        with mss.mss() as capture:
            return [
                {
                    "index": index,
                    "left": int(monitor["left"]),
                    "top": int(monitor["top"]),
                    "width": int(monitor["width"]),
                    "height": int(monitor["height"]),
                    "label": "Primary monitor" if index == 1 else f"Monitor {index}",
                }
                for index, monitor in enumerate(capture.monitors[1:], start=1)
            ]
    except Exception as exc:
        raise RuntimeError(f"Could not enumerate monitors: {exc}") from exc


def capture_screen_data_uri(
    monitor_index: int = 1,
    max_dimension: int = 1440,
    jpeg_quality: int = 75,
) -> str:
    """Capture one physical monitor in memory and return a compact JPEG data URI."""
    validate_capture_options(monitor_index, max_dimension, jpeg_quality)
    mss, Image = _load_capture_dependencies()

    try:
        with mss.mss() as capture:
            if monitor_index >= len(capture.monitors):
                available = max(0, len(capture.monitors) - 1)
                raise ValueError(
                    f"Monitor {monitor_index} does not exist. "
                    f"This computer reports {available} physical monitor(s)."
                )
            monitor = capture.monitors[monitor_index]
            shot = capture.grab(monitor)
            image = Image.frombytes("RGB", shot.size, shot.rgb)

        image.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)
        buffer = BytesIO()
        image.save(buffer, format="JPEG", quality=jpeg_quality, optimize=True)
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{encoded}"
    except (ValueError, RuntimeError):
        raise
    except Exception as exc:
        raise RuntimeError(f"Could not capture monitor {monitor_index}: {exc}") from exc


def build_screen_message(question: str, image_data_uri: str) -> dict:
    """Build an OpenAI-compatible multimodal user message."""
    return {
        "role": "user",
        "content": [
            {"type": "image_url", "image_url": {"url": image_data_uri}},
            {"type": "text", "text": question},
        ],
    }
