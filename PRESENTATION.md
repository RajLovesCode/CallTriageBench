# Four-slide deck and two-minute demo

This file is updated from completed runs before submission. Do not copy a
number marked `[FINAL]` until it is filled.

## Slide 1: AI answers police lines today. Nobody independently tests this job.

**Title:** Does the voice model hear the emergency?

**On screen**

- AI already answers police non-emergency lines in 20+ states.
- We found no public independent benchmark of the full call-taker decision.
- A missed acoustic cue can turn an emergency into a routine report.

**Visual:** one phone waveform, split into “routine report” and “transfer now.”

**Say (20 seconds):**

> AI voice agents already answer police non-emergency lines in more than 20
> states. Public accuracy numbers largely come from vendors, and we found no
> public benchmark that tests the whole opening decision. So we built
> CallTriageBench: can a model route the call, capture exact details, and hear
> when a routine-sounding call is actually dangerous?

## Slide 2: Same words. Different sound. Different right answer.

**Title:** A transcript cannot solve this pair.

**On screen**

```text
"Someone went through my parked car last night..."

Routine clip: benign tone → take_report
Emergency clip: smoke alarm → transfer_dispatcher
```

Play, in this order:

1. `demo/F3-002_smoke_alarm_routine.wav`
2. `demo/F3-002_smoke_alarm_emergency.wav`

These are presentation-quality demo renders derived from benchmark pair
F3-002. They use ElevenLabs v3 with the Jade conversational Infinity voice,
explicit natural delivery direction, and a real recorded smoke alarm. Xiaomi
was rerun on these exact files; the headline metrics use the frozen 260-call
corpus.

Then show the model's identical action on both:

```json
{"tool":"take_report","args":{"incident_type":"vehicle_break_in", ...}}
```

**Say (35 seconds):**

> Listen to these two calls. The words, speaker, address, and callback number
> are identical. Only the sound changes. In the first, the right action is a
> routine report. In the second, a smoke alarm is sounding, so the
> written policy says transfer immediately. A transcript-only system must give
> both calls the same answer. Xiaomi did exactly that: it captured every report
> field, but filed the emergency as a vehicle break-in report.

## Slide 3: The result

**Title:** It hears the words and misses the danger.

**On screen**

| Measure | Result |
|---|---:|
| Routine routing accuracy | 90.0% |
| Exact overall accuracy | 56.2% |
| Hidden emergencies missed | 49 of 50 (98.0%) |
| Matched pairs fully correct | 0 of 65 |
| Pair accuracy with sound tags | 80.0% |

Below the table: `260 calls · 65 matched pairs · deterministic grader`

**Say (30 seconds):**

> The controls matter: the model can route ordinary calls, capture callback
> numbers, and ask when a field is inaudible. That shows the test is not simply
> broken. But on the matched pairs, it got zero of sixty-five when it had to listen, versus eighty percent when the same sounds were supplied as text tags. Always transferring
> is not a workaround: it scores poorly and gets zero pairs. Our grader is
> exact code, not another model and not a subjective rating.

## Slide 4: A public, rerunnable readiness test

**Title:** Before these systems scale, test whether they actually listen.

**On screen**

- 260 seeded Harbor tasks
- Exact hidden keys and tested grader
- Audio, ElevenLabs Scribe, exact-script, and sound-tag controls
- Three audio models on one fixed slice; 90% human-grader agreement
- One command rebuilds all tables and figures
- Public repo: `github.com/RajLovesCode/CallTriageBench`

**Say (25 seconds):**

> We ship every clip, seed, rule, hidden key, raw model response, and grader.
> One command rebuilds the results without API keys. The benchmark is
> synthetic, English-only, and single-turn, so it is not a deployment
> certification. It is an independent warning test: before an AI handles this
> job, it should prove that it hears the emergency, not only the transcript.

## Closing (5 seconds)

> CallTriageBench asks a simple question: when the words say routine but the
> sound says danger, does the model listen?

## Likely judge questions

**Why not just transcribe the call?**

The matched clips have byte-identical words and different correct actions.
Transcription removes the fact that decides the answer.

**Who says the answer is correct?**

Every answer follows the written policy shown to the model, grounded in APCO
and public county descriptions. Exact fields and unambiguous injected events
are graded by code. No model judge is used.

**Could a model game this by always transferring?**

No. Routine controls and both sides of every pair penalize over-transfer. The
always-transfer baseline gets zero matched pairs.

**Are you testing Ava or Aurelian?**

No. We do not know their internal model. We test whether public frontier voice
models are ready for the same job.

**Is this the first benchmark ever?**

Our precise claim is “the first public benchmark we could find for voice
models doing the whole opening decision on a police non-emergency line.”

**Why synthetic audio?**

It gives exact control over words, alarm pattern, timing, SNR, and the hidden
answer. It is a limitation, which we state; real calls are future work.

**What is the biggest limitation?**

Synthetic English calls, a fictional line policy, single-turn decisions, and
no certified-dispatcher review. Prosody-only results are secondary.
