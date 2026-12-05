# Two-minute video script

## 1. The problem

Voice AI can understand every word and still miss an emergency.

Police non-emergency lines receive routine reports, but they also hear alarms,
threats, breaking glass, and people in distress.

The transcript may look harmless. The audio may not be.

## 2. Our test

We built CallTriageBench to test that exact failure.

Our main test has 65 matched pairs. The caller says the same words in both.

One version is routine. The other adds one cue, such as a smoke alarm or a
frightened voice.

The model gets the pair right only if it handles both versions correctly.

## 3. The result

Xiaomi completed zero of 65 pairs from audio.

Then we gave it the same scripts with the sound written as a text label. It
completed 52 of 65 pairs.

So the model usually knew the safety rule. It failed when it had to hear the
evidence.

On a shared test, Gemini completed one of 10 pairs. Xiaomi and Meta completed
none.

## 4. Why the evaluation is strong

Each pair changes one cue while keeping the caller and words the same.

We also included 130 supporting calls to prove the model could handle routine
work.

Every answer comes from one policy. Code grades every required field. A human
reviewer agreed with it on 27 of 30 calls.

The full benchmark and cached results are public and reproducible.

## 5. Why it matters

AI already answers police non-emergency lines across the United States.

CallTriageBench shows a clear safety gap: recovering the words is not enough.
A voice system must also hear the danger.
