from __future__ import annotations

import argparse
import json
import os
from collections import defaultdict
from typing import Any

from calltriage.constants import PILOT_RAW, PILOT_TASKS, RESULTS
from calltriage.run.runner import run_model


def _read_level_results(model: str | None) -> tuple[dict[str, list[int]], list[str]]:
    if not PILOT_RAW.exists():
        raise FileNotFoundError("No pilot audio results exist under results/raw/pilot.")
    files = sorted(PILOT_RAW.glob("*__audio.jsonl"))
    if model:
        safe = "".join(
            char if char.isalnum() or char in "_.-" else "_" for char in model
        )
        files = [path for path in files if path.name.startswith(f"{safe}__")]
    models = {path.name.split("__", 1)[0] for path in files}
    if not files:
        raise FileNotFoundError("No audio-native pilot results found.")
    scores: dict[str, list[int]] = defaultdict(list)
    for path in files:
        for line in path.read_text().splitlines():
            record = json.loads(line)
            scores[record["level"]].append(int(record["reward"]))
    return scores, sorted(models)


def select_level(model: str | None = None) -> dict[str, Any]:
    scores, models = _read_level_results(model)
    means = {level: sum(values) / len(values) for level, values in scores.items()}
    qualifying = [level for level, score in means.items() if 0.35 <= score <= 0.80]
    selected = (
        min(qualifying, key=lambda level: int(level[1:]))
        if qualifying
        else min(means, key=lambda level: (abs(means[level] - 0.575), int(level[1:])))
    )
    result = {
        "models": models,
        "mean_audio_accuracy": means,
        "selected_level": selected,
    }
    output = RESULTS / "pilot" / "selection.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return result


def _reproduce(live: bool) -> None:
    if live:
        if len(list(PILOT_TASKS.rglob("task.toml"))) != 100:
            from gen.build import generate_pilot

            generate_pilot()
        models = [
            model.strip()
            for model in os.getenv("CTB_MODELS", "").split(",")
            if model.strip()
        ]
        if not models:
            raise RuntimeError(
                "`ctb reproduce --live` needs CTB_MODELS and provider API keys. "
                "Without --live, only committed raw results are used."
            )
        for model in models:
            for input_type in ("audio", "whisper", "script", "script_tags"):
                run_model(model, input_type, "pilot", repeats=1)
    from analysis.report import build_report

    print(build_report("all"))


def main() -> None:
    parser = argparse.ArgumentParser(prog="ctb")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("pilot-gen", help="generate the fixed 20-call pilot at L1-L5")
    gen = commands.add_parser("gen", help="generate the 260-call full set at one level")
    gen.add_argument("--level", required=True, choices=("L1", "L2", "L3", "L4", "L5"))
    gen.add_argument("--seed", type=int, default=2000)
    run = commands.add_parser(
        "run", help="run a model on generated audio or transcripts"
    )
    run.add_argument("--model", required=True)
    run.add_argument(
        "--input",
        required=True,
        choices=("audio", "whisper", "scribe", "script", "script_tags"),
    )
    run.add_argument(
        "--split", required=True, choices=("pilot", "full", "frontier", "audit")
    )
    run.add_argument("--repeats", type=int, default=1)
    run.add_argument("--rpm", type=float, default=60)
    run.add_argument("--workers", type=int, default=1)
    select = commands.add_parser("select-level", help="apply the authored pilot rule")
    select.add_argument("--model")
    report = commands.add_parser("report", help="build headline report and figures")
    report.add_argument("--split", choices=("pilot", "full", "all"), default="all")
    reproduce = commands.add_parser(
        "reproduce", help="rebuild analysis; --live reruns models"
    )
    reproduce.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if args.command == "pilot-gen":
        from gen.build import generate_pilot

        result = generate_pilot(seed=1000)
        print(
            f"Generated {result['task_count']} clips ({result['total_clip_bytes']} bytes)."
        )
    elif args.command == "gen":
        from gen.build import generate_full

        result = generate_full(args.level, args.seed)
        print(
            f"Generated {result['task_count']} clips ({result['total_clip_bytes']} bytes)."
        )
    elif args.command == "run":
        if args.repeats < 1 or args.rpm <= 0 or args.workers < 1:
            parser.error(
                "--repeats and --workers must be positive; --rpm must be greater than zero"
            )
        print(
            run_model(
                args.model,
                args.input,
                args.split,
                args.repeats,
                args.rpm,
                args.workers,
            )
        )
    elif args.command == "select-level":
        select_level(args.model)
    elif args.command == "report":
        from analysis.report import build_report

        print(build_report(args.split))
    else:
        _reproduce(args.live)


if __name__ == "__main__":
    main()
