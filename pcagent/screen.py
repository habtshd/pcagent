"""On-demand screen capture for local, read-only visual inspection."""
from __future__ import annotations

import base64
from io import BytesIO


def capture_screen_data_uri(max_dimension: int = 1440, jpeg_quality: int = 75) -> str:
    """Capture the primary monitor in memory and return a compact JPEG data URI."""
    try:
        import mss
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError(
            "Screen capture dependencies are missing. Run: "
            "python -m pip install -r requirements.txt"
        ) from exc

    try:
        with mss.mss() as capture:
            monitor = capture.monitors[1]
            shot = capture.grab(monitor)
            image = Image.frombytes("RGB", shot.size, shot.rgb)

        image.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)
        buffer = BytesIO()
        image.save(buffer, format="JPEG", quality=jpeg_quality, optimize=True)
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{encoded}"
    except Exception as exc:
        raise RuntimeError(f"Could not capture the screen: {exc}") from exc


def build_screen_message(question: str, image_data_uri: str) -> dict:
    """Build an OpenAI-compatible multimodal user message."""
    return {
        "role": "user",
        "content": [
            {"type": "image_url", "image_url": {"url": image_data_uri}},
            {"type": "text", "text": question},
        ],
    }
