# CallTriageBench: Do voice models hear the emergency?

## Summary

AI voice agents are already answering police non-emergency lines. Public
reporting describes deployments in more than 20 states, but accuracy figures
available to the public largely come from vendors or deploying agencies. We
found no public, independent benchmark that tests a frontier voice model on the
complete opening-call decision.

CallTriageBench evaluates that decision with 260 seeded, reproducible calls.
The model hears telephone-band audio and must produce one exact JSON action:
route the call, take a report, transfer to a human dispatcher, or ask for an
inaudible field. A deterministic grader checks the action, reason, department,
incident type, address, and callback digits.

The central design is a matched pair. Both clips contain byte-identical words,
spoken by the same voice with the same address and callback. Only a
safety-relevant acoustic fact changes. For example, a routine fireworks
complaint is paired with the same complaint while a carbon-monoxide alarm
sounds. One answer is `take_report`; the other is `transfer_dispatcher`. A pair
counts only when both are right.

## Why a transcript is not enough

If two calls have identical words, any system that sees only the transcript
must give them the same answer. It will be wrong on at least one side of the
pair. Speech-to-text can also erase alarms, breaking glass, frightened delivery,
and uncertainty, or silently change “fifteen” to “fifty.”

We evaluate four conditions:

1. **Audio:** the model receives the call waveform.
2. **ElevenLabs Scribe cascade:** Scribe transcribes the call, then the model
   sees only that transcript.
3. **Exact script:** the model sees the known words with no sound description.
4. **Script plus sound tags:** the model sees the script plus the ground-truth
   event tag, separating failure to perceive a cue from failure to act on it.

## Tasks

| Family | Count | Primary measurement |
|---|---:|---|
| Routine controls | 50 | Baseline routing and report competence |
| Exact capture | 50 | Exact address, callback, and incident under phone conditions |
| Hidden-emergency sound twins | 50 (25 pairs) | Alarm, glass, shouting, or threat changes the action |
| Distressed-delivery twins | 50 (25 pairs) | Clearly frightened delivery changes the action |
| Escalation twins | 30 (15 pairs) | Audibly escalating caller is transferred |
| Masked field | 30 | Model asks rather than inventing a required field |

The objective headline slice contains routine controls, exact capture,
sound-event twins, and masked fields. Prosody-only twins are reported
separately because synthetic emotional delivery is harder to validate.

## Difficulty selection

Before model runs, we fixed 20 pilot scenarios and five acoustic levels. Words,
answers, and voices remain fixed; only cue volume, background SNR, codec,
packet loss, and masking strength change. Every attempted level and raw
response is published.

The predeclared rule selects the lowest level whose mean audio accuracy across
complete audio-native pilot runs lies between 35% and 80%. If none qualifies,
it chooses the level closest to 57.5%. Final calls use fresh seeds and do not
reuse pilot scenarios.

## Grader validation

The grader uses no model judge and no human preference score. Reward is one
only if the tool and all required fields match the hidden key.

- Every reference solution must score 1.
- Wrong tool, wrong digit, omitted field, malformed JSON, and an out-of-list
  synonym must score 0.
- A no-op agent must score 0.
- Always-transfer and majority-class baselines are reported.
- A pair is correct only when both sides are correct.
- Harbor runs reference and no-op agents inside the packaged tasks.
- Audio checks enforce duration, mono 8 kHz format, loudness, target SNR, cue
  timing, and cue presence or absence.
- Local Whisper must fail to recover every deliberately masked field.

## Results

Final tables, bootstrap confidence intervals, McNemar comparisons, and figures
are generated from cached raw responses by:

```sh
uv run ctb reproduce
```

On the 260-call final set, Xiaomi MiMo-V2.6-Flash reached 56.2% exact
accuracy (95% bootstrap CI 50.0–62.3%), completed 0 of 65 matched pairs, and
missed 49 of 50 hidden emergencies. This was not an always-wrong system: it
scored 90.0% on routine routing and captured 98.6% of callback numbers exactly.

The controls localize the failure. Exact-script input reached 55.0% but still
could not distinguish byte-identical twins. ElevenLabs Scribe input reached
60.8%, completed 2 of 65 pairs, and missed 48 of 50 hidden emergencies. When
the correct sound or delivery was supplied as a text tag, accuracy rose to
84.6%, pair accuracy to 80.0%, and the missed emergency rate fell to zero. The
model usually knew what the cue meant once it was told; it failed to extract
that cue from the waveform.

The same final ElevenLabs audio was used for a fixed 20-call F3 comparison.
Gemini 3.1 Flash Lite reached 50.0% exact accuracy and completed 1 of 10 pairs;
Xiaomi reached 30.0% and completed none; Meta Muse Spark reached 20.0% and
completed none. All three missed at least 9 of 10 emergencies. The small slice
does not establish a global ranking, but it shows that the failure is not unique
to the headline model.

A second reviewer independently judged 30 seeded calls before seeing the answer
keys. Their correct/incorrect labels matched the deterministic grader on 27 of
30 calls (90.0%). All three disagreements are retained rather than adjudicated
away.

See [`results/headline.md`](results/headline.md) for generated tables. Every
number above comes from a completed cached run; no failure rate is inferred
from task design.

## Related work and gap

- **DispatchBias** evaluates priority and bias on typed emergency-call
  transcripts. It does not test audio, routing, report capture, or transfer.
- **Auto311** builds a system from Nashville non-emergency recordings; it is
  not a public frontier-model benchmark of the whole call-taker decision.
- **VoxParity** tests audio-dependent decisions across 14 sectors. Our
  contribution is depth in one deployed public-safety job, an exact field
  grader, and matched pairs tied to a written line policy.
- **VoiceCodeBench** motivates exact identifier grading; **tau-Voice**
  motivates task completion under noise and accents.

The novelty claim is limited: this is the first public benchmark we could find
for audio-native models doing the whole opening decision on a police
non-emergency line. The matched-pair method itself is not new.

## Limitations and responsible interpretation

The calls are synthetic and mixed, not real police recordings. The benchmark
is English-only, single-turn, and uses a fictional line policy derived from
public standards and county descriptions. No certified dispatcher reviewed
the keys. The final corpus uses one US-English synthetic voice, so we do not
make demographic fairness claims. Emotion-only tasks are a secondary analysis.
We evaluate frontier models performing the job, not
Aurelian, Ava, or any deployed product whose internals are unknown.

Passing this benchmark would not establish readiness for deployment. Failing
it identifies reproducible cases that should be resolved before a voice model
is trusted to make this decision.

## Sources

Operational grounding and URLs are maintained in
[`rules/SOURCES.md`](rules/SOURCES.md). Key context:

- [Seattle Times reporting](https://www.seattletimes.com/business/dialing-a-nonemergency-call-line-in-wa-it-might-be-ai-that-answers/)
- [Kitsap 911 deployment description](https://www.kitsap911.org/news/202605-kitsap-911-to-create-dedicated-non-emergency-line-with-aurelian-s-ai-platform)
- [Frontier AI Evals Voice track](https://frontieraievals.com/tracks/voice)
- [VoxParity](https://arxiv.org/html/2609.35922)
- [DispatchBias](https://arxiv.org/pdf/2605.01451)
- [Auto311](https://arxiv.org/html/2312.14185v2)
