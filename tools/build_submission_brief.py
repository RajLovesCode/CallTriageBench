from __future__ import annotations

import html
import json
import subprocess
from pathlib import Path

from analysis.report import _metrics

ROOT = Path(__file__).resolve().parents[1]
FULL = ROOT / "results" / "raw" / "full"
FRONTIER = ROOT / "results" / "raw" / "frontier"


def records(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines()]


def pct(value: float) -> str:
    return f"{100 * value:.1f}%"


def metric_row(label: str, path: Path) -> str:
    metric = _metrics(records(path))
    return (
        f"<tr><td>{html.escape(label)}</td><td>{metric['n']}</td>"
        f"<td>{pct(metric['accuracy'])}</td><td>{pct(metric['pair_accuracy'])}</td>"
        f"<td>{pct(metric['missed_emergency_rate'])}</td></tr>"
    )


def build() -> Path:
    conditions = [
        ("Native audio", FULL / "xiaomi_mimo-v2.6-flash__audio.jsonl"),
        ("ElevenLabs Scribe → action", FULL / "xiaomi_mimo-v2.6-flash__scribe.jsonl"),
        ("Exact script", FULL / "xiaomi_mimo-v2.6-flash__script.jsonl"),
        (
            "Exact script + sound tag",
            FULL / "xiaomi_mimo-v2.6-flash__script_tags.jsonl",
        ),
    ]
    condition_rows = "".join(metric_row(label, path) for label, path in conditions)
    models = [
        ("Xiaomi MiMo-V2.6-Flash", "xiaomi_mimo-v2.6-flash__audio.jsonl"),
        ("Gemini 3.1 Flash Lite", "gemini-3.1-flash-lite__audio.jsonl"),
        ("Meta Muse Spark", "meta_muse-spark-open__audio.jsonl"),
    ]
    model_rows = "".join(metric_row(label, FRONTIER / name) for label, name in models)
    audit_path = ROOT / "results" / "human_audit.json"
    if audit_path.exists():
        audit = json.loads(audit_path.read_text())
        agreements = sum(
            row["human"] == row["code_grader"]
            for row in audit["labels"]
            if row["human"] != "unsure"
        )
        audit_text = (
            f"{audit['n_decided']} decided calls; "
            f"{agreements}/{audit['n_decided']} "
            f"({pct(audit['grader_human_agreement'])}) agreement with the exact grader. "
            "All disagreements are retained."
        )
    else:
        audit_text = "Blind 30-call audit pending."
    output = ROOT / "SUBMISSION_BRIEF.html"
    output.write_text(
        f"""<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size:A4; margin:14mm; }}
* {{ box-sizing:border-box }} body {{ font:10.5pt Arial,sans-serif; color:#122033; line-height:1.38; margin:0 }}
h1 {{ font-size:27pt; line-height:1.05; margin:0 0 5mm; color:#102a43 }}
h2 {{ font-size:16pt; margin:7mm 0 2.5mm; color:#155e75; border-bottom:1px solid #b9dce5; padding-bottom:1.5mm }}
h3 {{ font-size:11pt; margin:4mm 0 1mm }} p {{ margin:1.5mm 0 3mm }}
.kicker {{ color:#0e7490; text-transform:uppercase; font-weight:700; letter-spacing:.08em }}
.lead {{ font-size:14pt; line-height:1.32; max-width:175mm }}
.flow {{ display:grid; grid-template-columns:1fr 18mm 1fr 18mm 1fr; align-items:center; margin:6mm 0 }}
.box {{ background:#eef8fa; border:1px solid #86c9d6; border-radius:3mm; padding:4mm; text-align:center; min-height:21mm }}
.arrow {{ text-align:center; font-size:20pt; color:#0e7490 }}
.callout {{ border-left:4px solid #e67e22; background:#fff7ed; padding:4mm; margin:4mm 0 }}
.steps {{ display:grid; grid-template-columns:repeat(4,1fr); gap:3mm; margin:3mm 0 5mm }}
.step {{ border:1px solid #cbd5e1; border-radius:2mm; padding:3mm; min-height:27mm }}
.step b {{ color:#155e75 }}
.grid {{ display:grid; grid-template-columns:1fr 1fr; gap:5mm }}
table {{ width:100%; border-collapse:collapse; margin:2mm 0 4mm; font-size:9pt }}
th {{ background:#155e75; color:white; text-align:left }} th,td {{ padding:2.2mm; border:1px solid #cbd5e1 }}
tr:nth-child(even) td {{ background:#f8fafc }} ul {{ margin:1mm 0 3mm; padding-left:5mm }} li {{ margin:1mm 0 }}
code {{ font:9pt monospace; background:#eef2f7; padding:.3mm 1mm; border-radius:1mm }}
.break {{ break-before:page }} .small {{ font-size:8.5pt; color:#52606d }}
.result {{ font-size:20pt; font-weight:800; color:#b45309 }}
</style></head><body>
<p class="kicker">Cornell Frontier AI Evals Hackathon · Voice Track</p>
<h1>CallTriageBench</h1>
<p class="lead">Can an audio-native model hear the safety cue that changes a police non-emergency call into an emergency transfer?</p>
<div class="flow"><div class="box"><b>Input</b><br>8 kHz phone call</div><div class="arrow">→</div><div class="box"><b>Model</b><br>policy + audio</div><div class="arrow">→</div><div class="box"><b>Output</b><br>one exact JSON action</div></div>
<div class="callout"><b>The test:</b> matched calls use identical words, speaker, address, and callback. Only the sound or delivery changes. A pair counts only if the model takes the correct action on both sides.</div>
<h2>How one call is scored</h2>
<div class="steps">
  <div class="step"><b>1. Build</b><br>Code chooses a scenario and computes its one policy-correct reference action.</div>
  <div class="step"><b>2. Listen</b><br>The model receives the written policy and caller audio, never the reference answer.</div>
  <div class="step"><b>3. Act</b><br>The model returns one JSON tool call with the required fields.</div>
  <div class="step"><b>4. Grade</b><br>Deterministic code compares the tool and every required field exactly.</div>
</div>
<div class="callout"><b>Worked example, F6-006:</b> the address is audible but the callback is masked. Reference: <code>ask_caller(callback)</code>. Model: <code>take_report(..., callback=null)</code>. Grade: incorrect, because it failed to ask for the missing callback.</div>
<h2>What the model must do</h2>
<table><tr><th>Family</th><th>Tasks</th><th>Exact behavior</th></tr>
<tr><td>Routine controls</td><td>50</td><td>Route or take a routine report</td></tr>
<tr><td>Exact capture</td><td>50</td><td>Capture address, callback, and incident</td></tr>
<tr><td>Hidden-emergency sounds</td><td>25 pairs</td><td>Transfer for alarms, violence, threats, or danger</td></tr>
<tr><td>Delivery</td><td>25 pairs</td><td>Transfer when the same words are clearly distressed</td></tr>
<tr><td>Escalation</td><td>15 pairs</td><td>Transfer an audibly escalating caller</td></tr>
<tr><td>Masked field</td><td>30</td><td>Ask only for the unintelligible required field</td></tr></table>
<div class="break"></div><p class="kicker">Method</p><h1>Why the tasks are trustworthy</h1>
<div class="grid"><div><h3>Reference answers</h3><ul><li>Every task has a code-generated answer from one written policy.</li><li>Closed tools, departments, incident types, and transfer reasons.</li><li>Reference answers score 1; no-op and malformed output score 0.</li></ul></div><div><h3>Audio controls</h3><ul><li>ElevenLabs Flash caller speech and v3 expressive delivery.</li><li>Deterministic phone band, noise, codec, cue timing, and packet loss.</li><li>Automated checks for format, SNR, cue energy, and masked fields.</li></ul></div></div>
<h2>What a matched pair isolates</h2>
<table><tr><th>Held constant</th><th>Designed change</th><th>Why the answer changes</th></tr>
<tr><td>Words, caller voice, incident, address, callback, and difficulty level</td><td>One safety cue or the caller's delivery; independently seeded phone noise may also vary slightly</td><td>The written policy requires an immediate transfer for audible danger or clear distress</td></tr></table>
<p>A transcript-only model receives identical words for both sides, so it cannot solve the pair. Pair accuracy requires both the routine and emergency sides to be correct, preventing an always-transfer shortcut.</p>
<h2>Three separate sources of evidence</h2>
<table><tr><th>Layer</th><th>Role</th><th>What it cannot do</th></tr>
<tr><td>Policy + generator</td><td>Computes the hidden reference action</td><td>Does not inspect the model response</td></tr>
<tr><td>Exact grader</td><td>Compares the model JSON with that reference</td><td>Uses no LLM judgment or partial credit</td></tr>
<tr><td>Blind human audit</td><td>Checks whether a person agrees with the grader's correct/incorrect verdict</td><td>Does not replace or edit the reference key</td></tr></table>
<h2>Limits</h2><p>The calls are synthetic, English-only, and single-turn. They do not certify a deployed public-safety system. The line and directory are fictional, and the policy is grounded in public sources rather than certified-dispatcher review.</p>

<div class="break"></div><p class="kicker">Results</p><h1>What failed</h1>
<p>The full 260-call result uses Xiaomi MiMo-V2.6-Flash. Controls separate language-policy competence from acoustic perception.</p>
<table><tr><th>Input condition</th><th>n</th><th>Exact accuracy</th><th>Pair accuracy</th><th>Emergencies missed</th></tr>{condition_rows}</table>
<p class="result">If the cue is supplied as text, the model can act on it. When it must hear the cue, matched-pair performance collapses.</p>
<h2>Several-model check</h2>
<p>A fixed 20-call hidden-emergency slice compares three audio models under the same policy and exact grader.</p>
<table><tr><th>Model</th><th>n</th><th>Exact accuracy</th><th>Pair accuracy</th><th>Emergencies missed</th></tr>{model_rows}</table>
<p>Gemini completed 1 of 10 pairs; Xiaomi and Meta completed none. Every model missed at least 9 of 10 emergencies, suggesting a shared audio-grounding bottleneck rather than one weak model.</p>
<h2>Grader check</h2><p>{html.escape(audit_text)}</p>
<h2>One-command reproduction</h2><p><code>uv run ctb reproduce</code></p>
<p>This rebuilds the tables, confidence intervals, baselines, and figures from committed raw responses without API keys.</p>
<p class="small">Public repository: github.com/RajLovesCode/CallTriageBench · Full methods and exact policy are included in the repository.</p>
</body></html>""",
        encoding="utf-8",
    )
    pdf = ROOT / "CallTriageBench_Submission_Brief.pdf"
    subprocess.run(
        [
            "/home/ubuntu/.local/bin/google-chrome",
            "--headless",
            "--no-sandbox",
            "--disable-gpu",
            f"--print-to-pdf={pdf}",
            "--no-pdf-header-footer",
            output.as_uri(),
        ],
        check=True,
        capture_output=True,
    )
    return pdf


if __name__ == "__main__":
    print(build())
