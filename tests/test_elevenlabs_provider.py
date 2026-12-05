import json

from calltriage.run.providers import elevenlabs


class _Response:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return None

    def read(self):
        return json.dumps({"text": "A caller transcript."}).encode()


def test_scribe_sends_wav_and_returns_text(tmp_path, monkeypatch):
    clip = tmp_path / "clip.wav"
    clip.write_bytes(b"RIFFtest")
    captured = {}

    def fake_urlopen(request, timeout):
        captured["request"] = request
        captured["timeout"] = timeout
        return _Response()

    monkeypatch.setenv("ELEVENLABS_API_KEY", "test-key")
    monkeypatch.setattr(elevenlabs.urllib.request, "urlopen", fake_urlopen)

    assert elevenlabs.transcribe(clip) == "A caller transcript."
    assert captured["request"].get_header("Xi-api-key") == "test-key"
    assert b"scribe_v2" in captured["request"].data
    assert b"RIFFtest" in captured["request"].data
