from __future__ import annotations

import base64
import json
import os
import urllib.request


def generate(model: str, system: str, content: str | bytes) -> str:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("Set OPENAI_API_KEY to run OpenAI models.")
    user_content = (
        [
            {
                "type": "input_audio",
                "input_audio": {
                    "data": base64.b64encode(content).decode(),
                    "format": "wav",
                },
            }
        ]
        if isinstance(content, bytes)
        else content
    )
    request = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(
            {
                "model": model,
                "temperature": 0,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user_content},
                ],
            }
        ).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=180) as response:
        data = json.loads(response.read())
    return data["choices"][0]["message"]["content"]
