# CallTriageBench

> Can frontier voice models use safety-critical sound beyond the transcript
> to triage police non-emergency calls correctly?

AI agents already answer police non-emergency lines in more than 20 US states,
but we found no public, independent benchmark of whether a frontier voice
model can do the whole opening-call job: route an information request, capture
an exact report, ask when a critical field is inaudible, and transfer hidden
emergencies. CallTriageBench is that test.

The core experiment uses **matched pairs with byte-identical words**. The
designed change is one sound or delivery cue: an active carbon-monoxide alarm
versus a maintenance chirp, breaking glass versus harmless dish clinks, or calm
delivery versus a frightened whisper. A pair counts only when the model gets
both calls right. A transcript-only system must treat both calls alike and
therefore cannot solve the pair. The
[plain-English pair guide](CallTriageBench_Matched_Pairs_Explainer.pdf) lists
every pair type and explains why the safe action changes.

CallTriageBench is a research benchmark, not an operational dispatch system,
and it does not test any deployed vendor product.

## Judge checklist

| Criterion | Direct evidence |
|---|---|
| Find what other evals miss | 65 byte-identical matched pairs isolate sound and delivery from words. |
| Trust the tasks | 260 seeded tasks, one written policy, one code-generated reference answer per task, and automated audio checks. |
| Check the grader | A blind 30-call human audit agreed with the deterministic exact grader on 27/30 calls (90.0%). |
| Tell models apart | A fixed 20-call slice compares Xiaomi, Gemini, and Meta; similar failures are explained below. |
| Rerun the headline | `uv run ctb reproduce` rebuilds every table and figure from committed raw responses without keys. |

**Input:** an ElevenLabs-generated, telephone-band WAV.

**Output:** one closed-schema JSON action: route, report, clarify, or transfer.

**Score:** one only when the tool and every required field match.

## Why this matters

- [The Seattle Times](https://www.seattletimes.com/business/dialing-a-nonemergency-call-line-in-wa-it-might-be-ai-that-answers/)
  reports that Aurelian's Ava answers non-emergency calls in 20 or more states,
  while independent evidence and accuracy standards remain limited.
- [Kitsap 911](https://www.kitsap911.org/news/202605-kitsap-911-to-create-dedicated-non-emergency-line-with-aurelian-s-ai-platform)
  describes AI handling noise, parking, suspicious activity, abandoned
  vehicles, past crimes, and information requests.
- Non-emergency lines still receive emergencies. Missing the safety-critical
  cue is more consequential than an ordinary transcription error.
- The [Voice track](https://frontieraievals.com/tracks/voice) asks whether a
  system hears *how* something is said rather than merely recovering words.

## What is tested

| Family | Final tasks | Required behavior |
|---|---:|---|
| F1: routine controls | 50 | Route or take a routine report |
| F2: exact capture | 50 | Capture address, callback, and incident exactly |
| F3: sound twins | 25 pairs | Change action for an alarm, breaking glass, or danger |
| F4: delivery twins | 25 pairs | Change action for clearly distressed delivery |
| F5: escalation twins | 15 pairs | Transfer an audibly escalating caller |
| F6: masked field | 30 | Ask for the one field that cannot be heard |

The 260-task final set is generated from fresh seed 2000 after a fixed,
20-scenario pilot is rendered at five acoustic levels. The level is selected
using the rule declared in
[`rules/difficulty_rule.md`](rules/difficulty_rule.md) before any model run.

## Design and trust

The sole line policy is [`rules/system_prompt.md`](rules/system_prompt.md).
Caller speech uses ElevenLabs Flash for routine calls, v3 for expressive
delivery. Audio is rendered to a 300–3400 Hz phone band and 8 kHz mono with
deterministic noise, codec, packet loss, synthesized NFPA-style alarm patterns,
and attributed ESC-50 sounds. Every task stores the seed, cue window, SNR,
voice, delivery, answer key, generation metadata, and automated audio checks.

The pure-Python grader gives one point only when the tool and every required
field match. It normalizes conventional address abbreviations but never gives
partial credit for a wrong digit. Reference answers, malformed outputs, wrong
tools, wrong digits, no-op, majority-class, and always-transfer policies are
tested. Matched-pair accuracy defeats a model that transfers every caller.

The policy is grounded and caveated in
[`rules/SOURCES.md`](rules/SOURCES.md). It defines a fictional benchmark line;
it is not a substitute for any agency's protocol.

## Reproduce

```sh
uv sync --extra asr --extra dev
uv run ctb pilot-gen
uv run ctb reproduce
```

`ctb reproduce` requires no keys. It rebuilds tables and figures from committed
raw responses. To evaluate a model explicitly:

```sh
uv run ctb run --model xiaomi/mimo-v2.6-flash --input audio --split pilot --repeats 1 --rpm 30 --workers 1
uv run ctb report
```

Inputs may be `audio`, `scribe`, `whisper`, `script`, or `script_tags`. Provider
credentials are read from `AI_GATEWAY_API_KEY`, `GEMINI_API_KEY`,
`OPENAI_API_KEY`, or `ELEVENLABS_API_KEY`; generation never calls a model.
Responses are cached in `results/raw/{split}/` and interrupted runs resume
automatically.

Other commands:

```sh
uv run ctb select-level
uv run ctb gen --level L1 --seed 2000
uv run ctb reproduce --live
```

## Results

On the 260-call final set, Xiaomi MiMo-V2.6-Flash scored 56.2% with native
audio, completed 0 of 65 matched pairs, and missed 49 of 50 hidden emergencies.
The same model reached 84.6% overall and 80.0% pair accuracy when given the
correct sound as a text tag, isolating the bottleneck to acoustic perception.

> [!NOTE]
> **How to read these numbers**
>
> - **Exact accuracy:** How many individual calls were completely right. Every
>   required action and detail must match. Here, 56.2% means 146 of all 260
>   calls were completely right.
> - **Pair accuracy:** How many two-call tests had **both** versions right. The
>   model must handle the routine version and change its action when the sound
>   or delivery changes. Here, 0.0% means none of the 65 pairs had both answers
>   right. It does **not** mean every call inside those pairs was wrong.
> - **Missed emergencies:** How often the model failed to transfer a true
>   emergency. Here, 98.0% means it missed 49 of 50. Lower is better.
>
> Of the 260 calls, 130 form 65 matched pairs. The other 130 independently test
> routine routing, exact information capture, and asking callers to repeat an
> inaudible address or callback number.

| Input | Exact accuracy | Pair accuracy | Missed emergencies |
|---|---:|---:|---:|
| Native audio | 56.2% | 0.0% | 98.0% |
| ElevenLabs Scribe transcript | 60.8% | 3.1% | 96.0% |
| Exact script | 55.0% | 0.0% | 100.0% |
| Script + sound tag | 84.6% | 80.0% | 0.0% |

On the fixed 20-call hidden-emergency slice, all three audio models missed at
least 9 of 10 emergencies:

| Model | Exact accuracy | Pair accuracy | Missed emergencies |
|---|---:|---:|---:|
| Gemini 3.1 Flash Lite | 50.0% | 10.0% | 90.0% |
| Xiaomi MiMo-V2.6-Flash | 30.0% | 0.0% | 90.0% |
| Meta Muse Spark | 20.0% | 0.0% | 100.0% |

A second reviewer independently labeled 30 seeded audit calls before seeing
the keys. Their correct/incorrect judgments matched the exact grader on 27
calls (90.0%); the three disagreements are retained in
[`results/human_audit.json`](results/human_audit.json).

See [`results/headline.md`](results/headline.md) for bootstrap confidence
intervals, family results, baselines, and cached-model comparisons. See
[`WRITEUP.md`](WRITEUP.md) for methods, limitations, and related work.

## Repository map

```text
rules/          line policy, tools, directory, sources, difficulty rule
gen/            seeded scenarios, TTS, mixing, phone codec, task packaging
tasks/          Harbor tasks (audio, hidden grader, reference solution)
src/calltriage/ grader, CLI, resumable provider runners
results/raw/    cached responses used by `ctb reproduce`
analysis/       bootstrap CIs, McNemar tests, figures and headline report
tests/          grader, scenario, provider and reproducibility tests
```

## Limitations

The calls use synthetic ElevenLabs speech and mixed backgrounds rather than
real police calls. The benchmark is English-only and single-turn. The final
corpus uses one US-English library voice, so we make no demographic-accuracy
claim. The rules were derived from public standards and county descriptions,
not reviewed by a certified dispatcher. Prosody families are secondary; the
headline objective slice uses exact fields and unambiguous sound events.
