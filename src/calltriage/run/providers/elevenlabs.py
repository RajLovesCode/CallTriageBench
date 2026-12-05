from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
import uuid
from pathlib import Path

API_URL = "https://api.elevenlabs.io/v1/speech-to-text"


def transcribe(path: Path) -> str:
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        raise RuntimeError("ElevenLabs Scribe requires ELEVENLABS_API_KEY.")
    boundary = f"----CallTriageBench{uuid.uuid4().hex}"
    audio = path.read_bytes()
    body = b"".join(
        [
            f"--{boundary}\r\n".encode(),
            b'Content-Disposition: form-data; name="model_id"\r\n\r\n',
            b"scribe_v2\r\n",
            f"--{boundary}\r\n".encode(),
            b'Content-Disposition: form-data; name="file"; filename="call.wav"\r\n',
            b"Content-Type: audio/wav\r\n\r\n",
            audio,
            b"\r\n",
            f"--{boundary}--\r\n".encode(),
        ]
    )
    request = urllib.request.Request(
        API_URL,
        data=body,
        headers={
            "xi-api-key": api_key,
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            payload = json.loads(response.read())
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"ElevenLabs Scribe failed with HTTP {error.code}: {detail[:300]}"
        ) from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise RuntimeError(f"ElevenLabs Scribe request failed: {error}") from error
    text = payload.get("text")
    if not isinstance(text, str):
        raise TypeError("ElevenLabs Scribe response did not contain text.")
    return text.strip()
