from __future__ import annotations

import json
from pathlib import Path

from scipy.io import wavfile

from calltriage.grade import grade

ROOT = Path(__file__).resolve().parents[1]


def test_all_final_reference_answers_and_noops() -> None:
    key_paths = sorted((ROOT / "tasks/full").glob("*/tests/key.json"))
    assert len(key_paths) == 260
    for path in key_paths:
        key = json.loads(path.read_text())
        assert grade(json.dumps(key["answer"]), key)["reward"] == 1
        assert grade('{"tool":"do_nothing","args":{}}', key)["reward"] == 0


def test_all_final_audio_and_metadata_checks() -> None:
    metadata_paths = sorted((ROOT / "tasks/full").glob("*/metadata.json"))
    assert len(metadata_paths) == 260
    for path in metadata_paths:
        metadata = json.loads(path.read_text())
        assert all(metadata["audio_checks"].values())
        rate, audio = wavfile.read(path.parent / "environment/clip.wav")
        assert rate == 8_000
        assert audio.ndim == 1
        assert 10 <= len(audio) / rate <= 30
        if metadata["family"] == "F6":
            assert metadata["whisper_masked_field_recovered"] is False
