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
    max_retries: int = 6,
) -> str:
    key = os.environ.get("AI_GATEWAY_API_KEY")
    if not key:
        raise RuntimeError("Set AI_GATEWAY_API_KEY to run Vercel AI Gateway models.")
    user_content = (
        [
            {"type": "text", "text": "Listen to the complete call audio."},
            {
                "type": "file",
                "file": {
                    "filename": "call.wav",
                    "file_data": (
                        "data:audio/wav;base64,"
                        + base64.b64encode(content).decode("ascii")
                    ),
                },
            },
        ]
        if isinstance(content, bytes)
        else content
    )
    payload = {
        "model": model,
        "temperature": 0,
        "max_tokens": 256,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user_content},
        ],
    }
    if model.startswith(("xiaomi/", "meta/")):
        payload["reasoning"] = {"effort": "none"}
    body = json.dumps(payload).encode()
    request = urllib.request.Request(
        "https://ai-gateway.vercel.sh/v1/chat/completions",
        data=body,
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    for attempt in range(max_retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                data = json.loads(response.read())
            return data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as error:
            if error.code != 429 and not 500 <= error.code < 600:
                detail = error.read().decode(errors="replace")[:500]
                raise RuntimeError(
                    f"AI Gateway request failed with HTTP {error.code}: {detail}"
                ) from error
            if attempt == max_retries:
                raise RuntimeError(
                    f"AI Gateway retries exhausted after HTTP {error.code}"
                ) from error
            time.sleep(min(60, 2**attempt))
        except (urllib.error.URLError, TimeoutError) as error:
            if attempt == max_retries:
                raise RuntimeError("AI Gateway network retries exhausted") from error
            time.sleep(min(60, 2**attempt))
    raise RuntimeError("AI Gateway request did not return")
