# CallTriageBench

**Can an AI hear danger that is missing from the transcript?**

CallTriageBench tests voice models on police non-emergency calls. The caller's
words may describe a routine report, while the audio contains a smoke alarm,
breaking glass, a threat, distress, or an escalating caller. The model must
hear that cue and change its action.

## The main result

The headline test uses **65 matched pairs**. Each pair has:

1. The same ElevenLabs caller voice saying the same words.
2. A routine version and a danger or escalation version.
3. A correct score only when the model gets **both** versions right.

| What Xiaomi received | Matched pairs completely correct |
|---|---:|
| The audio | **0 of 65 (0%)** |
| The script with the sound written as a text tag | **52 of 65 (80%)** |

**What this means:** the model usually knew what to do when the sound was
described in writing. It failed when it had to hear that evidence in the audio.
The main weakness was acoustic understanding, not the written policy.

### Example

| Routine version | Emergency version |
|---|---|
| A caller reports a past car break-in. Nothing dangerous is audible. **Correct action: file the report.** | The caller says the exact same words, but a smoke alarm is sounding. **Correct action: transfer to a dispatcher.** |

Getting only one side right is not enough. An always-file system fails the
emergency side, and an always-transfer system fails the routine side.

The pairs cover alarms, breaking glass, threats, frightened or panicked
delivery, crying, and angry escalation.

## Built with ElevenLabs

ElevenLabs is used in every call, not just the demo.

| ElevenLabs model | What we used it for | Calls |
|---|---|---:|
| Flash v2.5 | Calm caller speech | 220 of 260 |
| v3 | Panic, fear, crying, and angry escalation | 40 of 260 |
| Scribe v2 | Transcript baseline: can the words alone catch the danger? | 260 of 260 |

**Why it matters:** ElevenLabs lets us keep the caller and the words the same
while changing only the tone or background sound. Running Scribe on every call
shows what a transcript keeps (the words) and what it loses (the alarm or the
fear in the voice).

## Why this matters

AI systems already answer police non-emergency lines in
[more than 20 US states](https://www.seattletimes.com/business/dialing-a-nonemergency-call-line-in-wa-it-might-be-ai-that-answers/).
These lines still receive emergencies. A transcript can capture every word and
still omit the alarm, threat, or distress that should change the response.

CallTriageBench measures that specific failure instead of treating voice as
text with extra steps.

## What is in the benchmark

There are **260 calls**:

| Calls | Purpose |
|---|---|
| 130 calls in 65 matched pairs | Test whether sound or delivery changes the model's action |
| 130 supporting calls | Test routine routing, exact details, and asking callers to repeat an inaudible field |

The supporting calls matter because they show that a low pair score is not
simply total model failure. With native audio, Xiaomi correctly handled 45 of
50 routine controls, 39 of 50 exact-capture calls, and 26 of 30 masked-field
calls.

## Supporting results

### Full 260-call Xiaomi run

| Measure | Plain-English meaning | Result |
|---|---|---:|
| Exact accuracy | Calls where the action and every required detail were right | 146 of 260 (56.2%) |
| Pair accuracy | Matched pairs where both versions were right | 0 of 65 (0%) |
| Missed emergencies | True emergencies that were not transferred | 49 of 50 (98%) |

Zero pair accuracy does **not** mean every individual call in the pairs was
wrong. It means no pair had both sides correct.

### Three-model check

On the same fixed set of 10 hidden-emergency pairs:

| Audio model | Pairs completely correct | Emergencies missed |
|---|---:|---:|
| Gemini 3.1 Flash Lite | 1 of 10 | 9 of 10 |
| Xiaomi MiMo-V2.6-Flash | 0 of 10 | 9 of 10 |
| Meta Muse Spark | 0 of 10 | 10 of 10 |

The failure appeared across all three tested models.

## How the evaluation works

**Input:** one telephone-band WAV call.

**Output:** one action: route the call, file a report, ask for a missing field,
or transfer to a dispatcher.

**Scoring:** the action and every required field must match the reference
answer. There is no partial credit.

The reference answers come from one written
[line policy](rules/system_prompt.md). The generator creates each answer from
that policy before any model runs. A second reviewer independently checked 30
calls; their judgments agreed with the code grader on 27 of 30 (90%).

## Reproduce it

```sh
uv sync --extra asr --extra dev
uv run ctb reproduce
```

This rebuilds the tables and figures from the committed raw model responses
without API keys. The 260 calls use seed 2000, and every task stores its audio
settings, expected answer, and validation checks.

For the full methodology and evidence:

- [`results/headline.md`](results/headline.md): detailed results and confidence intervals.
- [`WRITEUP.md`](WRITEUP.md): methods, related work, and limitations.
- [`rules/SOURCES.md`](rules/SOURCES.md): sources behind the fictional line policy.
- [`VIDEO_SCRIPT.md`](VIDEO_SCRIPT.md): simple two-minute presentation script.
- [`SLIDE_COPY.md`](SLIDE_COPY.md): minimal slide text and tables.

## Limitations

This is a research benchmark, not a deployed dispatch system. It uses
synthetic, single-turn, English calls under a fictional policy. It does not
test a deployed vendor or establish demographic fairness. The rules use public
sources but were not reviewed by a certified dispatcher.
