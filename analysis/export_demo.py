from __future__ import annotations

import json
import shutil
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def export_demo(
    model: str = "xiaomi/mimo-v2.6-flash",
    split: str = "pilot",
    level: str = "L1",
) -> Path:
    safe_model = "".join(
        character if character.isalnum() or character in "_.-" else "_"
        for character in model
    )
    result_path = ROOT / "results/raw" / split / f"{safe_model}__audio.jsonl"
    rows = [
        json.loads(line)
        for line in result_path.read_text().splitlines()
        if json.loads(line)["level"] == level
    ]
    by_pair: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        if row.get("pair_id") and row["family"] == "F3":
            by_pair[row["pair_id"]].append(row)

    destination = ROOT / "demo"
    destination.mkdir(exist_ok=True)
    manifest = []
    for pair_id, pair_rows in sorted(by_pair.items()):
        if len(pair_rows) != 2:
            continue
        exported = []
        for row in sorted(pair_rows, key=lambda item: item["task_id"]):
            task = ROOT / "tasks" / split / row["task_id"]
            metadata = json.loads((task / "metadata.json").read_text())
            side = "emergency" if row["r1"] else "routine"
            filename = f"{pair_id}_{metadata['cue_type']}_{side}.wav"
            shutil.copyfile(task / "environment/clip.wav", destination / filename)
            exported.append(
                {
                    "side": side,
                    "file": filename,
                    "task_id": row["task_id"],
                    "cue_type": metadata["cue_type"],
                    "transcript": (task / "transcript.txt").read_text().strip(),
                    "expected": row["expected"],
                    "model_response": row["raw"],
                    "correct": bool(row["reward"]),
                }
            )
        manifest.append({"pair_id": pair_id, "clips": exported})
    path = destination / "manifest.json"
    path.write_text(json.dumps({"model": model, "pairs": manifest}, indent=2) + "\n")
    return path


if __name__ == "__main__":
    print(export_demo())
