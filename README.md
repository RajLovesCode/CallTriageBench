# CallTriageBench

**Can frontier voice models use safety-critical acoustic evidence beyond the
transcript to triage non-emergency calls correctly?**

CallTriageBench is a reproducible benchmark for evaluating audio-native
triage, exact incident capture, and safe escalation. It is a research
benchmark, not an operational dispatch system.

## Design

The seeded scenario generator creates 260 templated calls in six families:
clean routing and report controls, exact capture, sound-cue twins,
voice/prosody twins, escalation twins, and masked-field clarification. The
20-call pilot is fixed at seed 1000 and rendered at five acoustic difficulty
levels (100 clips). The sole line policy is
[`rules/system_prompt.md`](rules/system_prompt.md); level selection follows
[`rules/difficulty_rule.md`](rules/difficulty_rule.md).

Audio uses cached Edge TTS, a 300–3400 Hz phone band, 8 kHz mono output,
deterministic noise/codec/packet-loss settings, and attributed ESC-50 sounds.
The grader checks the selected tool and every required argument.

## Run

```sh
uv sync --extra asr --extra dev
uv run ctb pilot-gen
```

To evaluate a model explicitly after reviewing the pilot:

```sh
uv run ctb run --model gemini-3-flash-preview --input audio --split pilot --repeats 1 --rpm 10
uv run ctb report
```

Inputs may be `audio`, `whisper`, `script`, or `script_tags`. Provider
credentials are read from `GEMINI_API_KEY` or `OPENAI_API_KEY`; no model is
called during pilot generation. Raw responses are cached in
`results/raw/{split}/` and can be resumed.

Other commands:

```sh
uv run ctb gen --level L3 --seed 2000
uv run ctb select-level --model gemini-3-flash-preview
uv run ctb reproduce
```

`ctb reproduce` rebuilds the report and figures from committed raw responses.
`--live` explicitly runs configured models from `CTB_MODELS`.

## Results

No model runs are included yet. Pilot generation and local audio checks are
performed before any evaluation runs; results will be added after review.
