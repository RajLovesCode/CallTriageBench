from __future__ import annotations

import base64
import json

from calltriage.run.providers import vercel


def test_audio_request_uses_gateway_file_format(monkeypatch) -> None:
    captured = {}

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def read(self):
            return b'{"choices":[{"message":{"content":"ok"}}]}'

    def fake_urlopen(request, timeout):
        captured["body"] = json.loads(request.data)
        captured["timeout"] = timeout
        return Response()

    monkeypatch.setenv("AI_GATEWAY_API_KEY", "test")
    monkeypatch.setattr(vercel.urllib.request, "urlopen", fake_urlopen)
    assert vercel.generate("vendor/model", "system", b"wav") == "ok"
    part = captured["body"]["messages"][1]["content"][1]["file"]
    assert part["filename"] == "call.wav"
    assert part["file_data"] == (
        "data:audio/wav;base64," + base64.b64encode(b"wav").decode("ascii")
    )
