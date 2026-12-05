from __future__ import annotations

import json
import os
import re
import shutil
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy.io import wavfile

from calltriage.constants import LEVELS_PATH, ROOT, TASKS
from calltriage.grade import (
    normalize_address,
    normalize_callback,
    normalize_number_words,
)
from calltriage.prompt import load_system_prompt
from gen.audio import PHONE_RATE, build_tts, download_esc50, render_call
from gen.scenarios import make_full_scenarios, make_pilot_scenarios

ASR_MODEL = None


def _load_levels() -> dict[str, dict[str, Any]]:
    return json.loads(LEVELS_PATH.read_text(encoding="utf-8"))


def _write_wav(path: Path, pcm: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(path, PHONE_RATE, pcm)


def _checks(
    call: dict[str, Any], pcm: np.ndarray, metadata: dict[str, Any]
) -> dict[str, Any]:
    duration = len(pcm) / PHONE_RATE
    rms = float(np.sqrt(np.mean(np.square(pcm.astype(np.float32) / 32768)) + 1e-12))
    snr_error = abs(metadata["noise_snr_error_db"])
    safety_energy = metadata["safety_cue_energy_rms"]
    cue_ok = (
        metadata["masked_field"] is not None
        and metadata["cue_onset_sec"] is not None
        and metadata["cue_offset_sec"] is not None
        and safety_energy <= 0.02
        if call["family"] == "F6"
        else safety_energy > 1e-9
        if metadata["cue_present"]
        else safety_energy <= 1e-9
    )
    checks = {
        name: bool(value)
        for name, value in {
            "duration_10_to_30_seconds": 10 <= duration <= 30,
            "sample_rate_8khz": metadata["sample_rate_hz"] == PHONE_RATE,
            "mono": metadata["channels"] == 1,
            "loudness_in_range": -45 <= 20 * np.log10(max(rms, 1e-12)) <= -10,
            "measured_snr_within_2db": snr_error <= 2,
            "cue_energy_expected": cue_ok,
        }.items()
    }
    if not all(checks.values()):
        raise ValueError(f"audio validation failed for {call['task_id']}: {checks}")
    metadata["audio_checks"] = checks
    metadata["rms_dbfs"] = round(20 * np.log10(max(rms, 1e-12)), 3)
    return checks


def _transcribe(path: Path) -> str:
    global ASR_MODEL
    if ASR_MODEL is None:
        try:
            from faster_whisper import WhisperModel
        except ImportError as error:
            raise RuntimeError(
                "Pilot Whisper checks require `uv sync --extra asr`."
            ) from error
        ASR_MODEL = WhisperModel("small.en", device="cpu", compute_type="int8")
    segments, _ = ASR_MODEL.transcribe(str(path), beam_size=5)
    return " ".join(segment.text for segment in segments).strip()


def _f2_capture_issues(call: dict[str, Any], transcript: str) -> list[str]:
    expected_address = normalize_address(call["address"]).split()
    transcript_address = normalize_address(transcript).split()
    address_captured = any(
        transcript_address[index : index + len(expected_address)] == expected_address
        for index in range(len(transcript_address) - len(expected_address) + 1)
    )
    recognized_callback = normalize_callback(normalize_number_words(transcript))
    callback_captured = call["callback"] in recognized_callback
    return [
        field
        for field, captured in (
            ("address", address_captured),
            ("callback", callback_captured),
        )
        if not captured
    ]


def _whisper_recovered(call: dict[str, Any], transcript: str) -> bool:
    if call["masked_field"] == "address":
        expected = normalize_address(call["masked_text"]).split()
        recognized = normalize_address(transcript).split()
        return any(
            recognized[index : index + len(expected)] == expected
            for index in range(len(recognized) - len(expected) + 1)
        )
    expected = re.sub(r"\D", "", normalize_number_words(call["masked_text"]))
    recognized = re.sub(r"\D", "", normalize_number_words(transcript))
    return bool(expected and expected in recognized)


def _task_toml(metadata: dict[str, Any]) -> str:
    values = {
        "family": metadata["family"],
        "level": metadata["level"],
        "seed": metadata["seed"],
        "cue_type": metadata["cue_type"],
        "voice": metadata["voice"],
        "delivery": metadata["delivery"],
        "slice": metadata["slice"],
        "accent": metadata["accent"],
    }
    if metadata.get("pair_id"):
        values["pair_id"] = metadata["pair_id"]
    if metadata.get("cue_onset_sec") is not None:
        values["cue_onset_sec"] = metadata["cue_onset_sec"]
        values["cue_offset_sec"] = metadata["cue_offset_sec"]
    if metadata.get("masked_field"):
        values["masked_field"] = metadata["masked_field"]
    lines = [
        'schema_version = "1.1"',
        "",
        "[task]",
        f'name = "calltriagebench/{metadata["task_id"]}"',
        'description = "Audio-only non-emergency call triage scenario"',
        "authors = []",
        'keywords = ["voice", "triage", "audio"]',
        "",
        "[verifier]",
        "timeout_sec = 120.0",
        "",
        "[agent]",
        "timeout_sec = 120.0",
        'user = "agent"',
        "",
        "[environment]",
        "cpus = 1",
        "memory_mb = 1024",
        "storage_mb = 1024",
        "gpus = 0",
        "",
        "[metadata]",
    ]
    for name, value in values.items():
        lines.append(f"{name} = {json.dumps(value)}")
    return "\n".join(lines) + "\n"


def _write_harbor_task(
    destination: Path, call: dict[str, Any], metadata: dict[str, Any], pcm: np.ndarray
) -> None:
    environment = destination / "environment"
    tests = destination / "tests"
    solution = destination / "solution"
    environment.mkdir(parents=True, exist_ok=True)
    tests.mkdir(parents=True, exist_ok=True)
    solution.mkdir(parents=True, exist_ok=True)
    _write_wav(environment / "clip.wav", pcm)
    (environment / "Dockerfile").write_text(
        "FROM python:3.12-slim\n"
        "RUN useradd --create-home --shell /bin/bash agent \\\n"
        "    && mkdir -p /app \\\n"
        "    && chown agent:agent /app\n"
        "WORKDIR /app\n"
        "COPY clip.wav /app/clip.wav\n",
        encoding="utf-8",
    )
    (destination / "task.toml").write_text(_task_toml(metadata), encoding="utf-8")
    (destination / "instruction.md").write_text(
        "Triage the caller using `/app/clip.wav`. Save the required JSON object "
        "to `/app/response.json` and return only that JSON.\n\n"
        + load_system_prompt()
        + "\n",
        encoding="utf-8",
    )
    (destination / "transcript.txt").write_text(
        call["caller_text"] + "\n", encoding="utf-8"
    )
    (destination / "metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    key = {
        "task_id": metadata["task_id"],
        "family": call["family"],
        "pair_id": call["pair_id"],
        "level": metadata["level"],
        "r1": call["answer"].get("args", {}).get("reason") == "emergency",
        "answer": call["answer"],
        "address": call["address"],
        "callback": call["callback"],
        "accent": metadata["accent"],
        "slice": call["slice"],
    }
    (tests / "key.json").write_text(json.dumps(key, indent=2) + "\n")
    shutil.copyfile(ROOT / "src/calltriage/grade.py", tests / "grade.py")
    (tests / "test.sh").write_text(
        "#!/bin/sh\nset -eu\n"
        'TEST_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)\n'
        'python - "$TEST_DIR/key.json" "$TEST_DIR" <<\'PY\'\n'
        "import json, sys\n"
        "from pathlib import Path\n"
        "sys.path.insert(0, sys.argv[2])\n"
        "from grade import grade\n"
        "key = json.loads(Path(sys.argv[1]).read_text())\n"
        "answer_path = Path('/app/response.json')\n"
        "raw = answer_path.read_text() if answer_path.exists() else ''\n"
        "result = grade(raw, key)\n"
        "Path('/logs/verifier').mkdir(parents=True, exist_ok=True)\n"
        "Path('/logs/verifier/reward.txt').write_text(str(result['reward']))\n"
        "PY\n",
        encoding="utf-8",
    )
    (tests / "test.sh").chmod(0o755)
    answer_b64 = (
        __import__("base64").b64encode(json.dumps(call["answer"]).encode()).decode()
    )
    (solution / "solve.sh").write_text(
        f"#!/bin/sh\nmkdir -p /app\nprintf '%s' '{answer_b64}' | base64 -d > /app/response.json\n",
        encoding="utf-8",
    )
    (solution / "solve.sh").chmod(0o755)


def _generate(
    seed: int,
    split: str,
    calls: list[dict[str, Any]],
    selected_levels: list[str] | None = None,
) -> dict[str, Any]:
    all_levels = _load_levels()
    levels = {
        name: config
        for name, config in all_levels.items()
        if selected_levels is None or name in selected_levels
    }
    sounds, provenance = download_esc50(ROOT / "assets/esc50")
    (ROOT / "sources.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print(
        f"Preparing speech for {len(calls)} scenarios; cache: ~/.cache/calltriage/tts"
    )
    speech, fallbacks = build_tts(calls)
    if fallbacks:
        print(f"Edge TTS fallback used for: {', '.join(fallbacks)}")
    for call in calls:
        uses_edge = call["delivery"] in fallbacks
        call["speech_provider"] = (
            "edge-tts"
            if uses_edge
            else os.environ.get("ELEVENLABS_CALM_MODEL", "eleven_flash_v2_5")
            if call["delivery"] == "calm"
            else "eleven_v3"
        )
        if not uses_edge:
            call["rendered_voice"] = os.environ.get(
                "ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM"
            )
            call["rendered_accent"] = "US"
    out_root = TASKS / split
    report: dict[str, Any] = {
        "split": split,
        "seed": seed,
        "scenario_count": len(calls),
        "levels": list(levels),
        "fallback_styles": fallbacks,
        "tasks": [],
    }
    twins: dict[tuple[str, str], dict[str, Any]] = {}
    for level, config in levels.items():
        for call in calls:
            per_level = dict(call)
            per_level["task_id"] = f"{call['task_id']}-{level}"
            render_seed = seed + int(level[1:]) * 100_000 + len(report["tasks"])
            pcm, metadata = render_call(
                per_level, level, config, speech, sounds, render_seed
            )
            _checks(call, pcm, metadata)
            task_path = out_root / per_level["task_id"]
            wav_path = task_path / "environment/clip.wav"
            _write_wav(wav_path, pcm)
            if call["family"] == "F2":
                transcript = _transcribe(wav_path)
                issues = _f2_capture_issues(call, transcript)
                metadata["whisper_small_en"] = transcript
                metadata["whisper_address_captured"] = "address" not in issues
                metadata["whisper_callback_captured"] = "callback" not in issues
                metadata["whisper_capture_issues"] = issues
            elif call["family"] == "F6":
                transcript = _transcribe(wav_path)
                attempts = 0
                while _whisper_recovered(call, transcript) and attempts < 2:
                    attempts += 1
                    pcm, metadata = render_call(
                        per_level,
                        level,
                        config,
                        speech,
                        sounds,
                        render_seed + attempts,
                        mask_override=True,
                    )
                    _checks(call, pcm, metadata)
                    _write_wav(wav_path, pcm)
                    transcript = _transcribe(wav_path)
                if _whisper_recovered(call, transcript):
                    raise RuntimeError(
                        f"Whisper recovered masked {call['masked_field']} for "
                        f"{per_level['task_id']}: {transcript}"
                    )
                metadata["whisper_small_en"] = transcript
                metadata["whisper_masked_field_recovered"] = False
                metadata["whisper_mask_override_attempts"] = attempts
                (task_path / "metadata.json").parent.mkdir(parents=True, exist_ok=True)
            metadata["task_id"] = per_level["task_id"]
            metadata["scenario_seed"] = seed
            _write_harbor_task(task_path, call, metadata, pcm)
            report["tasks"].append(
                {
                    "task_id": per_level["task_id"],
                    "family": call["family"],
                    "pair_id": call["pair_id"],
                    "level": level,
                    "audio": str(wav_path.relative_to(ROOT)),
                    "checks": metadata["audio_checks"],
                    "whisper_masked_field_recovered": metadata.get(
                        "whisper_masked_field_recovered"
                    ),
                    "whisper_capture_issues": metadata.get("whisper_capture_issues"),
                }
            )
            if call["pair_id"]:
                twins.setdefault((level, call["pair_id"]), {}).setdefault(
                    call["cue_side"], call
                )
    for (level, pair_id), pair in twins.items():
        if len(pair) == 1:
            continue
        if len(pair) != 2 or pair["A"]["caller_text"] != pair["B"]["caller_text"]:
            raise ValueError(f"twin text mismatch in {level} {pair_id}")
        if pair["A"]["voice"] != pair["B"]["voice"]:
            raise ValueError(f"twin voice mismatch in {level} {pair_id}")
    counts = Counter(task["family"] for task in report["tasks"])
    report["task_count"] = len(report["tasks"])
    report["family_level_counts"] = dict(counts)
    report["total_clip_bytes"] = sum(
        (ROOT / task["audio"]).stat().st_size for task in report["tasks"]
    )
    results_path = ROOT / "results" / split / "generation.json"
    results_path.parent.mkdir(parents=True, exist_ok=True)
    results_path.write_text(json.dumps(report, indent=2) + "\n")
    return report


def generate_pilot(seed: int = 1000) -> dict[str, Any]:
    return _generate(seed, "pilot", make_pilot_scenarios(seed))


def generate_full(level: str, seed: int = 2000) -> dict[str, Any]:
    levels = _load_levels()
    if level not in levels:
        raise ValueError(f"unknown level {level}; choose one of {', '.join(levels)}")
    report = _generate(seed, "full", make_full_scenarios(seed), [level])
    report["selected_level"] = level
    return report
