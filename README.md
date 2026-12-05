# CallTriageBench

> Can frontier voice models use safety-critical sound beyond the transcript
> to triage police non-emergency calls correctly?

AI agents already answer police non-emergency lines in more than 20 US states,
but we found no public, independent benchmark of whether a frontier voice
model can do the whole opening-call job: route an information request, capture
an exact report, ask when a critical field is inaudible, and transfer hidden
emergencies. CallTriageBench is that test.

The core experiment uses **matched pairs with byte-identical words**. Only the
audio changes: a carbon-monoxide alarm versus a low-battery chirp, glass
breaking versus dishes, or a calm delivery versus a frightened whisper. A pair
counts only when the model gets both calls right. A transcript-only system
must treat both calls alike and therefore cannot solve the pair.

CallTriageBench is a research benchmark, not an operational dispatch system,
and it does not test any deployed vendor product.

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
Audio uses a 300–3400 Hz phone band, 8 kHz mono output, deterministic
noise/codec/packet-loss settings, synthesized NFPA-style alarm patterns, and
attributed ESC-50 sounds. Every task stores the seed, cue window, SNR, voice,
delivery, answer key, generation metadata, and automated audio checks.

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

Inputs may be `audio`, `whisper`, `script`, or `script_tags`. Provider
credentials are read from `AI_GATEWAY_API_KEY`, `GEMINI_API_KEY`, or
`OPENAI_API_KEY`; generation never calls a model. Responses are cached in
`results/raw/{split}/` and interrupted runs resume automatically.

Other commands:

```sh
uv run ctb select-level
uv run ctb gen --level L1 --seed 2000
uv run ctb reproduce --live
```

## Results

See [`results/headline.md`](results/headline.md) for rerunnable result tables
and [`WRITEUP.md`](WRITEUP.md) for methods, findings, limitations, and related
work.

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

The calls use synthetic speech and mixed backgrounds rather than real police
calls. The benchmark is English-only and single-turn. TTS accent labels are
voice styles, not demographic groups, so we make no demographic-accuracy
claim. The rules were derived from public standards and county descriptions,
not reviewed by a certified dispatcher. Prosody families are secondary; the
headline objective slice uses exact fields and unambiguous sound events.
