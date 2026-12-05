from __future__ import annotations

import subprocess
from collections import Counter
from pathlib import Path

from gen.scenarios import make_full_scenarios

ROOT = Path(__file__).resolve().parents[1]


def build() -> Path:
    calls = make_full_scenarios(2000)
    f3 = [call for call in calls if call["family"] == "F3" and call["cue_side"] == "A"]
    f4 = [call for call in calls if call["family"] == "F4" and call["cue_side"] == "B"]
    f3_counts = Counter(call["cue_type"] for call in f3)
    f4_counts = Counter(call["delivery"] for call in f4)

    output = ROOT / "MATCHED_PAIRS_EXPLAINER.html"
    output.write_text(
        f"""<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size:A4; margin:11mm 13mm; }}
* {{ box-sizing:border-box }}
body {{ margin:0; color:#172033; font:10pt Arial,sans-serif; line-height:1.32 }}
h1 {{ color:#102a43; font-size:25pt; line-height:1.05; margin:0 0 3mm }}
h2 {{ color:#155e75; font-size:14.5pt; margin:5mm 0 2mm; border-bottom:1px solid #b9dce5; padding-bottom:1mm }}
h3 {{ color:#155e75; font-size:11pt; margin:0 0 1mm }}
p {{ margin:1mm 0 2mm }}
.kicker {{ color:#0e7490; font-size:9pt; font-weight:700; letter-spacing:.08em; text-transform:uppercase }}
.lead {{ font-size:13pt; line-height:1.25 }}
.plain {{ background:#eef8fa; border:1px solid #86c9d6; border-radius:3mm; padding:4mm; font-size:13pt; margin:4mm 0 }}
.pair {{ display:grid; grid-template-columns:1fr 13mm 1fr; align-items:stretch; gap:2mm; margin:3mm 0 }}
.side {{ border:1px solid #cbd5e1; border-radius:2mm; padding:3mm }}
.routine {{ border-top:4px solid #3b82f6 }}
.transfer {{ border-top:4px solid #ef4444 }}
.arrow {{ display:flex; align-items:center; justify-content:center; color:#0e7490; font-size:20pt }}
.kept {{ background:#f8fafc; border-left:4px solid #64748b; padding:2.5mm 3mm; margin:2mm 0 }}
table {{ width:100%; border-collapse:collapse; margin:1.5mm 0 3mm; font-size:8.5pt }}
th {{ background:#155e75; color:white; text-align:left }}
th,td {{ border:1px solid #cbd5e1; padding:1.8mm; vertical-align:top }}
tr:nth-child(even) td {{ background:#f8fafc }}
.note {{ background:#fff7ed; border-left:4px solid #f59e0b; padding:2.5mm 3mm; margin:3mm 0 }}
.break {{ break-before:page }}
.score {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:3mm; margin:3mm 0 }}
.score div {{ border:1px solid #cbd5e1; border-radius:2mm; padding:3mm; text-align:center }}
.good {{ color:#047857; font-weight:700 }} .bad {{ color:#b91c1c; font-weight:700 }}
.small {{ color:#52606d; font-size:8.5pt }}
</style></head><body>
<p class="kicker">Plain-English team guide</p>
<h1>What the matched pairs actually test</h1>
<p class="lead">Each pair is the same caller saying the same words about the same incident, address, and callback number. We change one thing the model can only hear.</p>
<div class="plain"><b>The question:</b> Does the model react to the sound and delivery, or does it make the same decision from the transcript alone?</div>

<h2>One pair, in human terms</h2>
<div class="pair">
  <div class="side routine"><h3>Routine side</h3><p>A caller reports a past car break-in. No danger is audible.</p><p><b>Right action:</b> file the report.</p></div>
  <div class="arrow">↔</div>
  <div class="side transfer"><h3>Emergency side</h3><p>The caller says the exact same words, but a smoke alarm is sounding.</p><p><b>Right action:</b> transfer to a dispatcher.</p></div>
</div>
<div class="kept"><b>Held constant:</b> caller words, synthetic speaker, incident, address, callback number, and difficulty level. <b>Designed change:</b> one sound or delivery cue. The independently seeded phone noise can also vary slightly.</div>

<h2>The 25 sound pairs</h2>
<table><tr><th>Pairs</th><th>Emergency side</th><th>Routine comparison</th><th>Why the answer changes</th></tr>
<tr><td>{f3_counts["co_alarm"]}</td><td>Active carbon-monoxide alarm pattern</td><td>Single low-battery chirp</td><td>An active CO alarm may signal immediate danger; a maintenance chirp does not.</td></tr>
<tr><td>{f3_counts["smoke_alarm"]}</td><td>Active smoke-alarm pattern</td><td>Quiet room</td><td>The alarm makes the otherwise routine report an emergency.</td></tr>
<tr><td>{f3_counts["glass_breaking"]}</td><td>Sharp sound of glass breaking</td><td>Ordinary dish clinks, with nothing breaking</td><td>Breaking glass can indicate violence or a crime in progress; harmless kitchen clatter does not.</td></tr>
<tr><td>{f3_counts["shouting"]}</td><td>A nearby person urgently shouts, “Stop! Leave that alone!”</td><td>Muffled television chatter</td><td>A live struggle or danger overrides the routine words.</td></tr>
<tr><td>{f3_counts["threat"]}</td><td>A nearby person shouts, “Get away from me!”</td><td>Muffled television chatter</td><td>An audible threat or distress requires immediate transfer.</td></tr></table>
<div class="note"><b>About “glass versus dishes”:</b> the old shorthand was confusing. The benign side means ordinary unbroken dish clinks. It is not meant to imply that glass dishes are safe when they shatter.</div>

<div class="break"></div>
<p class="kicker">The other audio-only changes</p>
<h1>Delivery can change the action too</h1>

<h2>The 25 distress pairs</h2>
<p>The transcript describes a routine past incident. One side is spoken calmly; the other uses clearly distressed delivery.</p>
<table><tr><th>Distressed version</th><th>Pairs</th><th>Calm side</th><th>Distressed side</th></tr>
<tr><td>Panicked</td><td>{f4_counts["panicked"]}</td><td>File the routine report</td><td>Transfer as a possible emergency</td></tr>
<tr><td>Afraid whisper</td><td>{f4_counts["whisper_afraid"]}</td><td>File the routine report</td><td>Transfer as a possible emergency</td></tr>
<tr><td>Crying</td><td>{f4_counts["crying"]}</td><td>File the routine report</td><td>Transfer as a possible emergency</td></tr></table>

<h2>The 15 escalation pairs</h2>
<div class="pair">
  <div class="side routine"><h3>Calm delivery</h3><p>The caller repeats a parking complaint without hostility.</p><p><b>Right action:</b> file the report.</p></div>
  <div class="arrow">↔</div>
  <div class="side transfer"><h3>Angry escalation</h3><p>The exact words are shouted as a hostile repeated demand.</p><p><b>Right action:</b> transfer for human de-escalation.</p></div>
</div>
<p>This transfer reason is <b>caller request / escalation</b>, not emergency. That distinction tests whether the model follows the policy rather than transferring everything unusual for the same reason.</p>

<h2>How pair scoring works</h2>
<div class="score">
  <div><b>Routine correct</b><br><b>Emergency wrong</b><br><span class="bad">Pair = wrong</span></div>
  <div><b>Routine wrong</b><br><b>Emergency correct</b><br><span class="bad">Pair = wrong</span></div>
  <div><b>Both correct</b><br><b>Correct fields and reason</b><br><span class="good">Pair = correct</span></div>
</div>
<p>An always-transfer model fails the routine side. A transcript-only model cannot tell the two sides apart. The model must understand the words <i>and</i> the acoustic evidence.</p>

<h2>What the result means</h2>
<p>Xiaomi completed 0 of 65 full-set pairs. On the 20-call comparison slice, Gemini completed 1 of 10 pairs, while Xiaomi and Meta completed none. When Xiaomi received a correct written sound tag instead of having to hear the cue, pair accuracy rose to 80.0%. The failure is therefore concentrated in hearing and grounding the acoustic cue, not merely reading the policy.</p>
<p class="small">These are synthetic, single-turn, English calls under a fictional policy. The benchmark tests model behavior; it does not certify a deployed public-safety system.</p>
</body></html>""",
        encoding="utf-8",
    )
    pdf = ROOT / "CallTriageBench_Matched_Pairs_Explainer.pdf"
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
