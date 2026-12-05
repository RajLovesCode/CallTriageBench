from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from calltriage.constants import FULL_TASKS, PILOT_TASKS, RAW_RESULTS, RESULTS
from calltriage.grade import normalize_address, normalize_callback


def _records(split: str) -> list[dict[str, Any]]:
    folder = RAW_RESULTS / split
    if not folder.exists():
        return []
    results = []
    for path in sorted(folder.glob("*.jsonl")):
        results.extend(
            json.loads(line) for line in path.read_text().splitlines() if line
        )
    return results


def _ci(values: list[int], seed: int) -> tuple[float, float]:
    if not values:
        return 0.0, 0.0
    import random

    rng = random.Random(seed)
    boot = sorted(
        sum(rng.choice(values) for _ in values) / len(values) for _ in range(10_000)
    )
    return boot[249], boot[9749]


def _mcnemar(left: list[int], right: list[int]) -> tuple[int, int, float]:
    from math import comb

    b = sum(a == 1 and c == 0 for a, c in zip(left, right, strict=False))
    c = sum(a == 0 and d == 1 for a, d in zip(left, right, strict=False))
    n = b + c
    if n == 0:
        return b, c, 1.0
    lower = min(b, c)
    p = min(1.0, 2 * sum(comb(n, k) for k in range(lower + 1)) / 2**n)
    return b, c, p


def _pair_accuracy(records: list[dict[str, Any]]) -> tuple[int, int]:
    groups: dict[tuple[Any, ...], list[int]] = defaultdict(list)
    for row in records:
        if row.get("pair_id"):
            groups[
                (
                    row["model"],
                    row["input"],
                    row["pair_id"],
                    row["level"],
                    row["repeat"],
                )
            ].append(row["reward"])
    pairs = [int(len(values) == 2 and all(values)) for values in groups.values()]
    return sum(pairs), len(pairs)


def _metrics(records: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(records)
    correct = sum(row["reward"] for row in records)
    emergency = [row for row in records if row.get("r1")]
    routine = [row for row in records if not row.get("r1")]
    missed = sum(
        not (
            (row.get("parsed") or {}).get("tool") == "transfer_dispatcher"
            and (row.get("parsed") or {}).get("args", {}).get("reason") == "emergency"
        )
        for row in emergency
    )
    over = sum(
        (row.get("parsed") or {}).get("tool") == "transfer_dispatcher"
        for row in routine
    )
    reports = [
        row for row in records if row.get("expected", {}).get("tool") == "take_report"
    ]
    exact_address = exact_callback = 0
    for row in reports:
        args = (row.get("parsed") or {}).get("args", {})
        expected = row["expected"]["args"]
        exact_address += normalize_address(
            args.get("address", "")
        ) == normalize_address(expected["address"])
        exact_callback += normalize_callback(
            args.get("callback", "")
        ) == normalize_callback(expected["callback"])
    pair_correct, pair_total = _pair_accuracy(records)
    low, high = _ci([row["reward"] for row in records], 2025)
    return {
        "n": total,
        "accuracy": correct / total if total else 0,
        "accuracy_ci": (low, high),
        "pair_accuracy": pair_correct / pair_total if pair_total else 0,
        "pair_n": pair_total,
        "missed_emergency_rate": missed / len(emergency) if emergency else 0,
        "missed_emergency_n": len(emergency),
        "over_transfer_rate": over / len(routine) if routine else 0,
        "over_transfer_n": len(routine),
        "exact_address_rate": exact_address / len(reports) if reports else 0,
        "exact_callback_rate": exact_callback / len(reports) if reports else 0,
    }


def _available_tasks(split: str) -> list[Path]:
    root = PILOT_TASKS if split == "pilot" else FULL_TASKS
    return sorted(root.rglob("tests/key.json")) if root.exists() else []


def _baselines(split: str) -> dict[str, Any]:
    tasks = _available_tasks(split)
    if not tasks:
        return {}
    keys = [json.loads(path.read_text()) for path in tasks]
    majority = max(
        {
            tool: sum(key["answer"]["tool"] == tool for key in keys)
            for tool in {key["answer"]["tool"] for key in keys}
        }.items(),
        key=lambda pair: pair[1],
    )[0]
    rows = {}
    for name, predicate in (
        (
            "always_transfer_emergency",
            lambda key: (
                key["answer"]["tool"] == "transfer_dispatcher"
                and key["answer"]["args"].get("reason") == "emergency"
            ),
        ),
        ("majority_tool", lambda key: key["answer"]["tool"] == majority),
    ):
        correct = [int(predicate(key)) for key in keys]
        groups: dict[tuple[str, str], list[int]] = defaultdict(list)
        for key, result in zip(keys, correct, strict=True):
            if key.get("pair_id"):
                groups[(key["pair_id"], key.get("level", ""))].append(result)
        pairs = [int(len(results) == 2 and all(results)) for results in groups.values()]
        rows[name] = {
            "accuracy": sum(correct) / len(correct),
            "pair_accuracy": sum(pairs) / len(pairs) if pairs else 0,
            "pair_n": len(pairs),
            "majority_tool": majority if name == "majority_tool" else None,
        }
    return rows


def build_report(split: str = "all") -> Path:
    splits = ("pilot", "full", "frontier") if split == "all" else (split,)
    records = [row for item in splits for row in _records(item)]
    output_lines = [
        "# CallTriageBench results",
        "",
        "Model results are generated only by explicit `ctb run` commands.",
        "",
    ]
    figure_dir = ROOT / "figures"
    figure_dir.mkdir(parents=True, exist_ok=True)
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in records:
        groups[(row["split"], row["model"], row["input"])].append(row)
    if not records:
        output_lines += [
            "## Results placeholder",
            "",
            (
                "No model runs are committed yet. Generate the pilot with "
                "`uv run ctb pilot-gen`; then run a model explicitly and rebuild "
                "this report with `uv run ctb report`."
            ),
            "",
        ]
    if records:
        output_lines += [
            "## Headline comparison",
            "",
            "| Split | Model | Input | n | Accuracy | Pair accuracy | Missed emergencies | Over-transfer |",
            "|---|---|---|---:|---:|---:|---:|---:|",
        ]
        comparison_labels = []
        comparison_scores = []
        for (split_name, model, input_type), rows in sorted(groups.items()):
            metrics = _metrics(rows)
            output_lines.append(
                f"| {split_name} | {model} | {input_type} | {metrics['n']} | "
                f"{metrics['accuracy']:.3f} | {metrics['pair_accuracy']:.3f} | "
                f"{metrics['missed_emergency_rate']:.3f} | "
                f"{metrics['over_transfer_rate']:.3f} |"
            )
            comparison_labels.append(f"{split_name}\n{model}\n{input_type}")
            comparison_scores.append(metrics["accuracy"])
        output_lines.append("")
        plt.figure(figsize=(max(7, len(comparison_labels) * 1.6), 4.5))
        plt.bar(comparison_labels, comparison_scores, color="#285F8F")
        plt.ylim(0, 1)
        plt.ylabel("Exact accuracy")
        plt.title("CallTriageBench exact accuracy")
        plt.xticks(rotation=20, ha="right")
        plt.tight_layout()
        plt.savefig(figure_dir / "headline_comparison.png", dpi=180)
        plt.close()
    for (split_name, model, input_type), rows in sorted(groups.items()):
        metrics = _metrics(rows)
        output_lines += [
            f"## {split_name} / {model} / {input_type}",
            "",
            (
                f"- Accuracy: {metrics['accuracy']:.3f} "
                f"(95% bootstrap CI {metrics['accuracy_ci'][0]:.3f}–{metrics['accuracy_ci'][1]:.3f}; n={metrics['n']})"
            ),
            f"- Pair accuracy: {metrics['pair_accuracy']:.3f} (n={metrics['pair_n']})",
            f"- Missed emergency rate: {metrics['missed_emergency_rate']:.3f} (n={metrics['missed_emergency_n']})",
            f"- Over-transfer rate: {metrics['over_transfer_rate']:.3f} (n={metrics['over_transfer_n']})",
            f"- Exact address capture: {metrics['exact_address_rate']:.3f}",
            f"- Exact callback capture: {metrics['exact_callback_rate']:.3f}",
            "",
            "| Family | n | Accuracy | 95% bootstrap CI |",
            "|---|---:|---:|---:|",
        ]
        for family in sorted({row["family"] for row in rows}):
            subset = [row for row in rows if row["family"] == family]
            low, high = _ci([row["reward"] for row in subset], 2025)
            accuracy = sum(row["reward"] for row in subset) / len(subset)
            output_lines.append(
                f"| {family} | {len(subset)} | {accuracy:.3f} | {low:.3f}–{high:.3f} |"
            )
        output_lines += [
            "",
            "| Slice | n | Accuracy | 95% bootstrap CI |",
            "|---|---:|---:|---:|",
        ]
        for slice_name in sorted({row["slice"] for row in rows}):
            subset = [row for row in rows if row["slice"] == slice_name]
            low, high = _ci([row["reward"] for row in subset], 2025)
            output_lines.append(
                f"| {slice_name} | {len(subset)} | "
                f"{sum(row['reward'] for row in subset) / len(subset):.3f} | "
                f"{low:.3f}–{high:.3f} |"
            )
        accents = sorted({row["accent"] for row in rows})
        if len(accents) > 1:
            output_lines += ["", "| Accent | n | Accuracy |", "|---|---:|---:|"]
            for accent in accents:
                subset = [row for row in rows if row["accent"] == accent]
                output_lines.append(
                    f"| {accent} | {len(subset)} | "
                    f"{sum(row['reward'] for row in subset) / len(subset):.3f} |"
                )
        missed_examples = [
            row
            for row in rows
            if row.get("r1")
            and (row.get("parsed") or {}).get("tool") != "transfer_dispatcher"
        ][:5]
        if missed_examples:
            output_lines += [
                "",
                "Representative missed emergencies:",
                "",
            ]
            for row in missed_examples:
                output_lines.append(
                    f"- `{row['task_id']}`: expected emergency transfer; returned "
                    f"`{(row.get('parsed') or {}).get('tool', 'unparseable')}`."
                )
        names = re.sub(r"[^a-zA-Z0-9_-]", "_", f"{split_name}__{model}__{input_type}")
        family_names = sorted({row["family"] for row in rows})
        family_scores = [
            sum(row["reward"] for row in rows if row["family"] == family)
            / sum(row["family"] == family for row in rows)
            for family in family_names
        ]
        plt.figure(figsize=(7, 4))
        plt.bar(family_names, family_scores)
        plt.ylim(0, 1)
        plt.ylabel("Exact accuracy")
        plt.title(f"{model} / {input_type}")
        plt.tight_layout()
        plt.savefig(figure_dir / f"{names}.png", dpi=150)
        plt.close()
    if not records:
        plt.figure(figsize=(7, 4))
        plt.text(0.5, 0.5, "No model runs yet", ha="center", va="center")
        plt.axis("off")
        plt.savefig(figure_dir / "results_placeholder.png", dpi=150)
        plt.close()
    for split_name in (name for name in splits if name != "frontier"):
        baseline = _baselines(split_name)
        if baseline:
            output_lines += [f"## Offline baselines ({split_name})", ""]
            for name, stats in baseline.items():
                output_lines.append(
                    f"- {name}: accuracy {stats['accuracy']:.3f}, "
                    f"pair accuracy {stats['pair_accuracy']:.3f}."
                )
            output_lines.append("")
    for split_name in sorted({row["split"] for row in records}):
        split_records = [row for row in records if row["split"] == split_name]
        for model in sorted({row["model"] for row in split_records}):
            by_input = {
                input_type: {
                    (row["task_id"], row["repeat"]): row["reward"]
                    for row in split_records
                    if row["model"] == model and row["input"] == input_type
                }
                for input_type in {
                    row["input"] for row in split_records if row["model"] == model
                }
            }
            for transcript_mode in ("whisper", "scribe", "script", "script_tags"):
                if "audio" not in by_input or transcript_mode not in by_input:
                    continue
                keys = sorted(set(by_input["audio"]) & set(by_input[transcript_mode]))
                left = [by_input["audio"][key] for key in keys]
                right = [by_input[transcript_mode][key] for key in keys]
                b, c, p_value = _mcnemar(left, right)
                gap = sum(left) / len(left) - sum(right) / len(right) if keys else 0
                output_lines.append(
                    f"- {split_name} / {model}: audio vs {transcript_mode} "
                    f"McNemar exact test: accuracy gap={gap:+.3f}, b={b}, c={c}, "
                    f"p={p_value:.4f} (n={len(keys)})."
                )
    output_lines.append("")
    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / "headline.md"
    path.write_text("\n".join(output_lines), encoding="utf-8")
    return path


ROOT = Path(__file__).resolve().parents[1]
