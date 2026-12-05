# Minimal slide copy

Use only this text on the slides. Explain the details out loud.

## Slide 1: The problem

### Can voice AI hear danger that the transcript misses?

Same words. Different sound. Different safe action.

Police non-emergency calls can still contain emergencies.

## Slide 2: The test

### 65 matched pairs

| Routine version | Danger version |
|---|---|
| Same caller and words | Same caller and words |
| No danger is audible | Alarm, threat, distress, or escalation |
| File or route the call | Transfer to a dispatcher |

**A pair is correct only when both versions are correct.**

130 supporting calls check routine routing, exact details, and missing fields.

## Slide 3: The main result

### The model knew the rule, but did not hear the danger

| What Xiaomi received | Pairs completely correct |
|---|---:|
| Audio | **0 of 65** |
| Script with the sound named in text | **52 of 65** |

**The bottleneck was acoustic understanding.**

## Slide 4: The failure appeared across models

| Audio model | Pairs correct | Emergencies missed |
|---|---:|---:|
| Gemini 3.1 Flash Lite | 1 of 10 | 9 of 10 |
| Xiaomi MiMo-V2.6-Flash | 0 of 10 | 9 of 10 |
| Meta Muse Spark | 0 of 10 | 10 of 10 |

## Slide 5: Why trust this evaluation?

- One written policy.
- Code-generated reference answers.
- Exact, deterministic scoring.
- Human and code graders agreed on 27 of 30 calls.
- Public tasks, code, and cached results.

### Recovering the words is not enough. Voice AI must hear the danger.
