from __future__ import annotations

import base64
import json
import os
import time
import urllib.error
import urllib.request


def generate(
    model: str,
    system: str,
    content: str | bytes,
    *,
    mime_type: str = "audio/wav",
    max_retries: int = 6,
) -> str:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("Set GEMINI_API_KEY to run Gemini models.")
    part = (
        {
            "inline_data": {
                "mime_type": mime_type,
                "data": base64.b64encode(content).decode(),
            }
        }
        if isinstance(content, bytes)
        else {"text": content}
    )
    body = json.dumps(
        {
            "system_instruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [part]}],
            "generationConfig": {"temperature": 0},
        }
    ).encode()
    request = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=body,
        headers={"Content-Type": "application/json", "x-goog-api-key": key},
        method="POST",
    )
    for attempt in range(max_retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                data = json.loads(response.read())
            return "\n".join(
                part.get("text", "")
                for part in data["candidates"][0]["content"]["parts"]
            )
        except urllib.error.HTTPError as error:
            if error.code != 429 and not 500 <= error.code < 600:
                raise RuntimeError(
                    f"Gemini request failed with HTTP {error.code}"
                ) from error
            if attempt == max_retries:
                raise RuntimeError(
                    f"Gemini retries exhausted after HTTP {error.code}"
                ) from error
            time.sleep(min(60, 2**attempt))
    raise RuntimeError("Gemini request did not return")
