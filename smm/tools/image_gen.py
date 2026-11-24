"""Image generation via Cloudflare Workers AI (FLUX.1-schnell).

This file is the only place that knows which image provider we use.
Switching providers means rewriting generate_image(); nodes and the graph don't change.
"""
import base64
import io
import os
import uuid
from pathlib import Path

import httpx
from PIL import Image

from smm import config  # noqa: F401  (loads .env)

MODEL = "@cf/black-forest-labs/flux-1-schnell"
OUTPUT_DIR = Path("outputs/images")
MAX_PROMPT_CHARS = 2048  # limit from the model's input schema

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")
URL = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/run/{MODEL}"


class ImageGenError(Exception):
    """Raised when image generation fails.

    `retryable` says whether trying again could help. The tool decides this because
    only the tool knows the provider's error codes; callers just read the flag.
    """

    def __init__(self, message: str, retryable: bool):
        super().__init__(message)
        self.retryable = retryable


def generate_image(prompt: str, aspect_ratio: str = "4:5") -> str:
    """Generate an image, save it to disk, and return the file path. Raises ImageGenError."""
    if not ACCOUNT_ID or not API_TOKEN:
        raise ImageGenError(
            "CLOUDFLARE_ACCOUNT_ID or CLOUDFLARE_API_TOKEN is missing from .env", retryable=False
        )

    try:
        response = httpx.post(
            URL,
            headers={"Authorization": f"Bearer {API_TOKEN}"},
            json={"prompt": prompt[:MAX_PROMPT_CHARS], "steps": 4},
            timeout=90,
        )
    # TimeoutException is a subclass of TransportError, so it must come first
    except httpx.TimeoutException as e:
        raise ImageGenError(f"Image request timed out: {e}", retryable=True) from e
    except httpx.TransportError as e:
        raise ImageGenError(f"Network error: {e}", retryable=True) from e

    if response.status_code != 200:
        # 429 rate limit / 5xx server error -> worth retrying.
        # 401/403 bad token, 400 bad request, quota exhausted -> retrying won't help.
        retryable = response.status_code == 429 or response.status_code >= 500
        raise ImageGenError(
            f"Cloudflare returned {response.status_code}: {response.text[:300]}", retryable
        )

    data = response.json()
    # The REST API wraps model output in {"result": {...}, "success": true}
    image_b64 = data.get("result", data).get("image")
    if not image_b64:
        raise ImageGenError(f"No image in Cloudflare response: {str(data)[:300]}", retryable=False)

    image = Image.open(io.BytesIO(base64.b64decode(image_b64))).convert("RGB")

    # FLUX-schnell on Cloudflare only makes square images, so crop to 4:5 when needed
    if aspect_ratio == "4:5":
        image = _center_crop(image, ratio_w=4, ratio_h=5)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / f"{uuid.uuid4().hex}.jpg"
    image.save(path, quality=95)
    return str(path)


def _center_crop(image: Image.Image, ratio_w: int, ratio_h: int) -> Image.Image:
    """Crop the largest centered region with the given aspect ratio."""
    w, h = image.size
    target_w = min(w, h * ratio_w // ratio_h)
    target_h = min(h, w * ratio_h // ratio_w)
    left = (w - target_w) // 2
    top = (h - target_h) // 2
    return image.crop((left, top, left + target_w, top + target_h))
