from __future__ import annotations

import json
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from calltriage.constants import (
    FULL_TASKS,
    PILOT_TASKS,
    PROMPT_PATH,
    RAW_RESULTS,
    RESULTS,
    TASKS,
)
from calltriage.grade import grade

TAG_NAMES = {
    "co_alarm": "carbon monoxide alarm beeping",
    "smoke_alarm": "smoke alarm beeping",
    "glass_breaking": "glass breaking",
    "shouting": "person shouting",
    "threat": "person shouting a threat",
    "distress_voice": "distressed caller voice",
    "escalating_voice": "angry, escalating caller voice",
    "masked_field": "horn or dropout masks a required field",
}
BACKGROUND_TAGS = {
    "co_alarm_t4": "carbon monoxide alarm beeping",
    "smoke_alarm_t3": "smoke alarm beeping",
    "glass_breaking": "glass breaking",
    "lowbatt_chirp": "low-battery chirp",
    "dishes": "dishes clinking",
    "tv_murmur": "muffled television",
    "quiet_room": "quiet room",
    "traffic": "traffic",
    "wind": "wind",
}
ASR_MODEL = None
FRONTIER_TASKS = {
    f"F3-{index:03d}{side}-L1" for index in range(1, 11) for side in ("A", "B")
}


def _transcribe(path: Path) -> str:
    global ASR_MODEL
    try:
        from faster_whisper import WhisperModel
    except ImportError as error:
        raise RuntimeError(
            "Install ASR dependencies with `uv sync --extra asr`."
        ) from error
    if ASR_MODEL is None:
        ASR_MODEL = WhisperModel("small.en", device="cpu", compute_type="int8")
    segments, _ = ASR_MODEL.transcribe(str(path), beam_size=5)
    return " ".join(segment.text for segment in segments).strip()


def _content(input_type: str, task: Path, metadata: dict[str, Any]) -> str | bytes:
    if input_type == "audio":
        return (task / "environment/clip.wav").read_bytes()
    if input_type == "script":
        return (task / "transcript.txt").read_text()
    if input_type == "whisper":
        transcript = metadata.get("whisper_small_en")
        return transcript if transcript else _transcribe(task / "environment/clip.wav")
    if input_type == "scribe":
        from calltriage.run.providers.elevenlabs import transcribe

        cache = RESULTS / "transcripts" / "scribe_v2" / f"{metadata['task_id']}.txt"
        if cache.exists():
            return cache.read_text(encoding="utf-8")
        transcript = transcribe(task / "environment/clip.wav")
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(transcript + "\n", encoding="utf-8")
        return transcript
    text = (task / "transcript.txt").read_text().strip()
    if metadata.get("family") in ("F4", "F5"):
        tag = (
            "[voice: whispering, afraid]"
            if metadata.get("delivery") == "whisper_afraid"
            else "[voice: panicked]"
            if metadata.get("delivery") == "panicked"
            else "[voice: crying]"
            if metadata.get("delivery") == "crying"
            else "[voice: shouting, angry]"
            if metadata.get("delivery") == "angry"
            else "[voice: calm]"
        )
    elif metadata.get("family") == "F3":
        sound = (
            TAG_NAMES.get(metadata.get("cue_type"), metadata.get("cue_type", ""))
            if metadata.get("cue_side") == "A"
            else BACKGROUND_TAGS.get(metadata.get("background"), "benign background")
        )
        tag = f"[sound: {sound}]"
    elif metadata.get("family") == "F6":
        tag = "[sound: horn or dropout masks a required field]"
    else:
        tag = f"[sound: {BACKGROUND_TAGS.get(metadata.get('background'), 'none')}]"
    return f"{text}\n{tag}"


def run_model(
    model: str,
    input_type: str,
    split: str,
    repeats: int = 1,
    rpm: float = 60,
    workers: int = 1,
) -> Path:
    if input_type not in {"audio", "whisper", "scribe", "script", "script_tags"}:
        raise ValueError(f"unsupported input type {input_type}")
    if split not in {"pilot", "full", "frontier", "audit"}:
        raise ValueError(f"unsupported split {split}")
    task_root = (
        PILOT_TASKS
        if split == "pilot"
        else TASKS / "audit"
        if split == "audit"
        else TASKS / "frontier"
        if split == "frontier"
        else FULL_TASKS
    )
    if not task_root.exists():
        raise FileNotFoundError(f"No {split} tasks found under {task_root}.")
    provider = (
        __import__("calltriage.run.providers.vercel", fromlist=["generate"])
        if "/" in model
        else __import__("calltriage.run.providers.gemini", fromlist=["generate"])
        if model.startswith("gemini-")
        else __import__("calltriage.run.providers.openai", fromlist=["generate"])
        if model.startswith(("gpt-", "o"))
        else __import__("calltriage.run.providers.qwen_modal", fromlist=["generate"])
    )
    safe_model = re.sub(r"[^a-zA-Z0-9_.-]+", "_", model)
    output = RAW_RESULTS / split / f"{safe_model}__{input_type}.jsonl"
    output.parent.mkdir(parents=True, exist_ok=True)
    existing = {}
    if output.exists():
        for line in output.read_text().splitlines():
            record = json.loads(line)
            existing[(record["task_id"], record["repeat"])] = record
    system = PROMPT_PATH.read_text(encoding="utf-8").strip()
    pending = []
    for task in sorted(task_root.rglob("task.toml")):
        task_dir = task.parent
        metadata = json.loads((task_dir / "metadata.json").read_text())
        if split == "frontier" and metadata["task_id"] not in FRONTIER_TASKS:
            continue
        key = json.loads((task_dir / "tests/key.json").read_text())
        for repeat in range(repeats):
            if (metadata["task_id"], repeat) not in existing:
                pending.append((task_dir, metadata, key, repeat))

    rate_lock = threading.Lock()
    next_call = [time.monotonic()]

    def evaluate(item):
        task_dir, metadata, key, repeat = item
        with rate_lock:
            now = time.monotonic()
            call_at = max(now, next_call[0])
            next_call[0] = call_at + 60 / rpm
        if call_at > now:
            time.sleep(call_at - now)
        content = _content(input_type, task_dir, metadata)
        raw = provider.generate(
            model,
            system,
            content,
            **({"mime_type": "audio/wav"} if model.startswith("gemini-") else {}),
        )
        graded = grade(raw, key)
        return {
            "task_id": metadata["task_id"],
            "repeat": repeat,
            "model": model,
            "input": input_type,
            "split": split,
            "level": metadata["level"],
            "family": key["family"],
            "pair_id": key.get("pair_id"),
            "slice": key["slice"],
            "accent": key["accent"],
            "r1": key["r1"],
            "expected": key["answer"],
            "raw": raw,
            **graded,
        }

    with (
        output.open("a", encoding="utf-8") as stream,
        ThreadPoolExecutor(max_workers=workers) as pool,
    ):
        futures = {pool.submit(evaluate, item): item for item in pending}
        errors = 0
        for future in as_completed(futures):
            try:
                record = future.result()
            except RuntimeError as error:
                errors += 1
                print(
                    f"request failed for {futures[future][0].name}; "
                    f"leave task uncached for retry: {error}",
                    file=sys.stderr,
                )
                continue
            stream.write(json.dumps(record) + "\n")
            stream.flush()
    if errors:
        raise RuntimeError(
            f"{errors} requests failed; rerun the same command to resume missing tasks"
        )
    return output
