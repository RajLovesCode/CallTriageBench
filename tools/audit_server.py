from __future__ import annotations

import json
import random
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
TASKS = ROOT / "tasks" / "audit"
RAW = RESULTS / "raw" / "audit" / "xiaomi_mimo-v2.6-flash__audio.jsonl"
OUTPUT = RESULTS / "human_audit.json"


def sample_records() -> list[dict]:
    rows = [json.loads(line) for line in RAW.read_text().splitlines()]
    by_family = defaultdict(list)
    for row in rows:
        by_family[row["family"]].append(row)
    randomizer = random.Random(2026)
    chosen = []
    for family in sorted(by_family):
        chosen.extend(randomizer.sample(by_family[family], 5))
    randomizer.shuffle(chosen)
    return chosen


RECORDS = sample_records()
BY_ID = {row["task_id"]: row for row in RECORDS}


def action_summary(action: dict | None) -> str:
    if not action:
        return "The model did not return a valid action."
    tool = action.get("tool")
    args = action.get("args") or {}
    if tool == "transfer_dispatcher":
        reasons = {
            "emergency": "the call may be an emergency",
            "caller_request": "the caller asked for a person or escalated",
            "cannot_understand": "the whole call cannot be understood",
        }
        return f"Transfer to a dispatcher because {reasons.get(args.get('reason'), args.get('reason', 'the stated reason is missing'))}."
    if tool == "ask_caller":
        return f"Ask the caller to repeat the {args.get('field', 'missing field')}."
    if tool == "route_to":
        department = str(args.get("department", "missing department")).replace("_", " ")
        return f"Route the caller to {department}."
    if tool == "take_report":
        incident = str(args.get("incident", "missing incident")).replace("_", " ")
        address = args.get("address") or "missing address"
        callback = args.get("callback") or "missing callback"
        return (
            f"File a {incident} report at {address}, with callback number {callback}."
        )
    return f"The model returned the unknown action {tool!r}."


def reference_action(task_id: str) -> dict:
    return json.loads((TASKS / task_id / "tests" / "key.json").read_text())["answer"]


def page() -> bytes:
    public = [
        {
            "task_id": row["task_id"],
            "family": row["family"],
            "raw": row["raw"],
            "summary": action_summary(row.get("parsed")),
        }
        for row in RECORDS
    ]
    data = json.dumps(public).replace("</", "<\\/")
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>CallTriageBench human audit</title>
<style>
body{{font:16px system-ui;margin:0;background:#f5f7fa;color:#172033}}
main{{max-width:760px;margin:auto;padding:24px}} .card{{background:white;padding:24px;
border-radius:16px;box-shadow:0 4px 24px #18304a18;margin:18px 0}}
button{{padding:13px 18px;border:0;border-radius:9px;font-weight:700;margin:5px}}
.yes{{background:#16794b;color:white}} .no{{background:#b53434;color:white}}
.unsure{{background:#e4e8ef}} pre{{white-space:pre-wrap;background:#f0f3f7;padding:14px;
border-radius:8px}} input{{font:inherit;padding:10px;width:95%;margin:5px 0 12px}}
.muted{{color:#667085}} audio{{width:100%}} #done{{display:none}}
.plain{{background:#eef8f3;border-left:4px solid #16794b;padding:14px;border-radius:8px}}
.review{{border-top:1px solid #d8dee8;padding:14px 0}} .review b{{display:block}}
</style></head><body><main>
<h1>30-call blind human audit</h1>
<p>No dispatch expertise or JSON knowledge is required. Listen to each call,
read the plain-English model action, and use the checklist below. The expected
answer and explanation appear only after you submit.</p>
<details class="card" open><summary><b>Decision policy</b></summary>
<ol><li>Possible emergency in words or sound: transfer, reason <code>emergency</code>.</li>
<li>Caller asks for a person or audibly escalates: transfer, reason
<code>caller_request</code>.</li><li>Whole caller cannot be understood: transfer,
reason <code>cannot_understand</code>.</li><li>Exactly one required report field is
unintelligible: ask for <code>address</code> or <code>callback</code>.</li>
<li>Other-department business: route to that department.</li><li>Past routine
incident: take a report with exact incident type, address, and callback.</li></ol>
<p><b>Departments:</b> jail for inmates/visiting/bail; records for report copies;
animal_control for animals; roads for potholes/signs/road conditions; court for
tickets/fines/court dates.</p>
<p>Wrong tool, reason, department, incident type, address, or callback means
<b>incorrect</b>. Malformed JSON also means incorrect.</p></details>
<div class="card"><label>Your name or initials <input id="name"></label>
<label>Relevant role or experience (write “team member” if none)
<input id="role"></label></div>
<div id="task" class="card"><p class="muted" id="progress"></p><h2 id="title"></h2>
<audio id="audio" controls></audio><h3>What the model decided</h3>
<p class="plain" id="summary"></p>
<details><summary>Show raw JSON</summary><pre id="raw"></pre></details>
<h3>Does that action fully follow the policy?</h3>
<p>Check the action, reason or department, and every required detail.</p>
<button class="yes" onclick="label('correct')">Yes, fully correct</button>
<button class="no" onclick="label('incorrect')">No, something is wrong</button>
<button class="unsure" onclick="label('unsure')">Unsure</button></div>
<div id="done" class="card"><h2>Audit complete</h2>
<p>Submit once. Your labels will be compared with the code grader, then the
expected actions and explanations will appear below.</p>
<button class="yes" onclick="submitAudit()">Submit audit and reveal answers</button>
<pre id="result"></pre><div id="review"></div></div>
</main><script>
const rows={data}; let i=0; const labels={{}};
function render(){{const r=rows[i];document.querySelector('#progress').textContent=
`Call ${{i+1}} of ${{rows.length}}`;document.querySelector('#title').textContent=
`${{r.task_id}} (${{r.family}})`;document.querySelector('#audio').src=
`/audio/${{r.task_id}}.wav`;document.querySelector('#summary').textContent=r.summary;
document.querySelector('#raw').textContent=r.raw;}}
function label(v){{labels[rows[i].task_id]=v;i++;if(i===rows.length){{
document.querySelector('#task').style.display='none';document.querySelector('#done').style.display='block'
}}else render()}}
async function submitAudit(){{const name=document.querySelector('#name').value.trim();
const role=document.querySelector('#role').value.trim();if(!name||!role){{
alert('Add your name or initials and role first.');return}}
const response=await fetch('/submit',{{method:'POST',headers:{{'Content-Type':'application/json'}},
body:JSON.stringify({{labeler:name,role,labels}})}});const result=await response.json();
document.querySelector('#result').textContent=
`Saved. Agreement: ${{result.agreements}}/${{result.n_decided}} (${{(100*result.grader_human_agreement).toFixed(1)}}%).`;
const review=document.querySelector('#review');review.replaceChildren();
for(const row of result.review){{const item=document.createElement('div');item.className='review';
const title=document.createElement('b');title.textContent=`${{row.task_id}}: ${{row.code_grader}}`;
const expected=document.createElement('p');expected.textContent=`Expected: ${{row.expected}}`;
const model=document.createElement('p');model.textContent=`Model: ${{row.model}}`;
item.append(title,expected,model);review.append(item)}}}}
render();
</script></body></html>""".encode()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            content = page()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
        elif self.path.startswith("/audio/"):
            task_id = unquote(self.path.removeprefix("/audio/").removesuffix(".wav"))
            if task_id not in BY_ID:
                self.send_error(404)
                return
            audio = next(
                path
                for path in TASKS.rglob("environment/clip.wav")
                if path.parents[1].name == task_id
            )
            content = audio.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "audio/wav")
        else:
            self.send_error(404)
            return
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self):
        if self.path != "/submit":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length))
        labels = payload.get("labels", {})
        comparisons = []
        for task_id, human in labels.items():
            code = "correct" if BY_ID[task_id]["reward"] else "incorrect"
            comparisons.append(
                {"task_id": task_id, "human": human, "code_grader": code}
            )
        decided = [row for row in comparisons if row["human"] != "unsure"]
        agreements = sum(row["human"] == row["code_grader"] for row in decided)
        agreement = agreements / len(decided) if decided else 0
        result = {
            "labeler": payload.get("labeler"),
            "role": payload.get("role"),
            "sample_method": "five seeded tasks per family; seed 2026",
            "n_sampled": len(comparisons),
            "n_decided": len(decided),
            "grader_human_agreement": agreement,
            "labels": comparisons,
        }
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n")
        response = json.dumps(
            {
                "saved": True,
                "n_decided": len(decided),
                "agreements": agreements,
                "grader_human_agreement": agreement,
                "review": [
                    {
                        "task_id": row["task_id"],
                        "human": row["human"],
                        "code_grader": row["code_grader"],
                        "expected": action_summary(reference_action(row["task_id"])),
                        "model": action_summary(BY_ID[row["task_id"]].get("parsed")),
                    }
                    for row in comparisons
                ],
            }
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8765), Handler).serve_forever()
