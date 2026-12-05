# Difficulty selection rule (predeclared before any pilot model run)

1. The pilot is 20 fixed calls (incidents, words and voices fixed by seed 1000) rendered at five acoustic levels L1-L5. Only acoustic parameters change between levels (see `levels.json`): safety-cue level relative to speech, background-noise SNR, phone codec and packet loss, and masking depth. Words, voices and answer keys are identical across levels.
2. Every audio-native model in the run set answers every pilot clip once at temperature 0.
3. For each level, compute the mean accuracy over audio-native models (each model weighted equally).
4. Select the LOWEST level whose mean accuracy is in [0.35, 0.80]. If no level qualifies, select the level whose mean is closest to 0.575 (ties -> lower level).
5. The full benchmark is generated with fresh seeds (2000+) at the selected level. Pilot clips are never reused in the full set.
6. The pilot outputs, per-level scores, and the selected level are written to `results/pilot/` and committed, including levels that were not selected.
