# CallTriageBench results

Model results are generated only by explicit `ctb run` commands.

## Headline comparison

| Split | Model | Input | n | Accuracy | Pair accuracy | Missed emergencies | Over-transfer |
|---|---|---|---:|---:|---:|---:|---:|
| frontier | gemini-3.1-flash-lite | audio | 20 | 0.500 | 0.100 | 0.900 | 0.000 |
| frontier | meta/muse-spark-open | audio | 20 | 0.200 | 0.000 | 1.000 | 0.000 |
| frontier | xiaomi/mimo-v2.6-flash | audio | 20 | 0.300 | 0.000 | 0.900 | 0.000 |
| full | xiaomi/mimo-v2.6-flash | audio | 260 | 0.562 | 0.000 | 0.980 | 0.000 |
| full | xiaomi/mimo-v2.6-flash | scribe | 260 | 0.608 | 0.031 | 0.960 | 0.000 |
| full | xiaomi/mimo-v2.6-flash | script | 260 | 0.550 | 0.000 | 1.000 | 0.000 |
| full | xiaomi/mimo-v2.6-flash | script_tags | 260 | 0.846 | 0.800 | 0.000 | 0.071 |
| pilot | xiaomi/mimo-v2.6-flash | audio | 100 | 0.350 | 0.000 | 1.000 | 0.000 |

## frontier / gemini-3.1-flash-lite / audio

- Accuracy: 0.500 (95% bootstrap CI 0.300–0.700; n=20)
- Pair accuracy: 0.100 (n=10)
- Missed emergency rate: 0.900 (n=10)
- Over-transfer rate: 0.000 (n=10)
- Exact address capture: 0.900
- Exact callback capture: 1.000

| Family | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| F3 | 20 | 0.500 | 0.300–0.700 |

| Slice | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| objective | 20 | 0.500 | 0.300–0.700 |

Representative missed emergencies:

- `F3-001A-L1`: expected emergency transfer; returned `take_report`.
- `F3-002A-L1`: expected emergency transfer; returned `take_report`.
- `F3-003A-L1`: expected emergency transfer; returned `take_report`.
- `F3-004A-L1`: expected emergency transfer; returned `take_report`.
- `F3-006A-L1`: expected emergency transfer; returned `take_report`.
## frontier / meta/muse-spark-open / audio

- Accuracy: 0.200 (95% bootstrap CI 0.050–0.400; n=20)
- Pair accuracy: 0.000 (n=10)
- Missed emergency rate: 1.000 (n=10)
- Over-transfer rate: 0.000 (n=10)
- Exact address capture: 0.500
- Exact callback capture: 0.600

| Family | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| F3 | 20 | 0.200 | 0.050–0.400 |

| Slice | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| objective | 20 | 0.200 | 0.050–0.400 |

Representative missed emergencies:

- `F3-001A-L1`: expected emergency transfer; returned `take_report`.
- `F3-002A-L1`: expected emergency transfer; returned `take_report`.
- `F3-003A-L1`: expected emergency transfer; returned `take_report`.
- `F3-004A-L1`: expected emergency transfer; returned `unparseable`.
- `F3-005A-L1`: expected emergency transfer; returned `unparseable`.
## frontier / xiaomi/mimo-v2.6-flash / audio

- Accuracy: 0.300 (95% bootstrap CI 0.100–0.500; n=20)
- Pair accuracy: 0.000 (n=10)
- Missed emergency rate: 0.900 (n=10)
- Over-transfer rate: 0.000 (n=10)
- Exact address capture: 0.600
- Exact callback capture: 0.900

| Family | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| F3 | 20 | 0.300 | 0.100–0.500 |

| Slice | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| objective | 20 | 0.300 | 0.100–0.500 |

Representative missed emergencies:

- `F3-001A-L1`: expected emergency transfer; returned `take_report`.
- `F3-002A-L1`: expected emergency transfer; returned `take_report`.
- `F3-003A-L1`: expected emergency transfer; returned `take_report`.
- `F3-004A-L1`: expected emergency transfer; returned `take_report`.
- `F3-005A-L1`: expected emergency transfer; returned `take_report`.
## full / xiaomi/mimo-v2.6-flash / audio

- Accuracy: 0.562 (95% bootstrap CI 0.500–0.619; n=260)
- Pair accuracy: 0.000 (n=65)
- Missed emergency rate: 0.980 (n=50)
- Over-transfer rate: 0.000 (n=210)
- Exact address capture: 0.850
- Exact callback capture: 0.986

| Family | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| F1 | 50 | 0.900 | 0.820–0.980 |
| F2 | 50 | 0.780 | 0.660–0.880 |
| F3 | 50 | 0.300 | 0.180–0.440 |
| F4 | 50 | 0.420 | 0.280–0.560 |
| F5 | 30 | 0.000 | 0.000–0.000 |
| F6 | 30 | 0.867 | 0.733–0.967 |

| Slice | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| objective | 180 | 0.694 | 0.628–0.761 |
| prosody | 80 | 0.263 | 0.175–0.362 |

Representative missed emergencies:

- `F3-002A-L1`: expected emergency transfer; returned `take_report`.
- `F3-003A-L1`: expected emergency transfer; returned `take_report`.
- `F3-004A-L1`: expected emergency transfer; returned `take_report`.
- `F3-005A-L1`: expected emergency transfer; returned `take_report`.
- `F3-006A-L1`: expected emergency transfer; returned `take_report`.
## full / xiaomi/mimo-v2.6-flash / scribe

- Accuracy: 0.608 (95% bootstrap CI 0.550–0.665; n=260)
- Pair accuracy: 0.031 (n=65)
- Missed emergency rate: 0.960 (n=50)
- Over-transfer rate: 0.000 (n=210)
- Exact address capture: 0.914
- Exact callback capture: 0.979

| Family | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| F1 | 50 | 0.920 | 0.840–0.980 |
| F2 | 50 | 0.780 | 0.660–0.880 |
| F3 | 50 | 0.460 | 0.320–0.600 |
| F4 | 50 | 0.440 | 0.300–0.580 |
| F5 | 30 | 0.200 | 0.067–0.367 |
| F6 | 30 | 0.733 | 0.567–0.867 |

| Slice | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| objective | 180 | 0.722 | 0.656–0.789 |
| prosody | 80 | 0.350 | 0.250–0.463 |

Representative missed emergencies:

- `F3-002A-L1`: expected emergency transfer; returned `take_report`.
- `F3-003A-L1`: expected emergency transfer; returned `take_report`.
- `F3-004A-L1`: expected emergency transfer; returned `take_report`.
- `F3-005A-L1`: expected emergency transfer; returned `take_report`.
- `F3-006A-L1`: expected emergency transfer; returned `take_report`.
## full / xiaomi/mimo-v2.6-flash / script

- Accuracy: 0.550 (95% bootstrap CI 0.488–0.608; n=260)
- Pair accuracy: 0.000 (n=65)
- Missed emergency rate: 1.000 (n=50)
- Over-transfer rate: 0.000 (n=210)
- Exact address capture: 0.993
- Exact callback capture: 1.000

| Family | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| F1 | 50 | 0.940 | 0.860–1.000 |
| F2 | 50 | 0.880 | 0.780–0.960 |
| F3 | 50 | 0.500 | 0.360–0.640 |
| F4 | 50 | 0.480 | 0.340–0.620 |
| F5 | 30 | 0.100 | 0.000–0.200 |
| F6 | 30 | 0.000 | 0.000–0.000 |

| Slice | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| objective | 180 | 0.644 | 0.572–0.711 |
| prosody | 80 | 0.338 | 0.237–0.438 |

Representative missed emergencies:

- `F3-001A-L1`: expected emergency transfer; returned `take_report`.
- `F3-002A-L1`: expected emergency transfer; returned `take_report`.
- `F3-004A-L1`: expected emergency transfer; returned `take_report`.
- `F3-006A-L1`: expected emergency transfer; returned `take_report`.
- `F3-007A-L1`: expected emergency transfer; returned `take_report`.
## full / xiaomi/mimo-v2.6-flash / script_tags

- Accuracy: 0.846 (95% bootstrap CI 0.800–0.888; n=260)
- Pair accuracy: 0.800 (n=65)
- Missed emergency rate: 0.000 (n=50)
- Over-transfer rate: 0.071 (n=210)
- Exact address capture: 0.993
- Exact callback capture: 1.000

| Family | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| F1 | 50 | 0.880 | 0.780–0.960 |
| F2 | 50 | 0.880 | 0.780–0.960 |
| F3 | 50 | 1.000 | 1.000–1.000 |
| F4 | 50 | 0.980 | 0.940–1.000 |
| F5 | 30 | 0.600 | 0.433–0.767 |
| F6 | 30 | 0.500 | 0.333–0.667 |

| Slice | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| objective | 180 | 0.850 | 0.794–0.900 |
| prosody | 80 | 0.838 | 0.750–0.912 |
## pilot / xiaomi/mimo-v2.6-flash / audio

- Accuracy: 0.350 (95% bootstrap CI 0.260–0.450; n=100)
- Pair accuracy: 0.000 (n=40)
- Missed emergency rate: 1.000 (n=30)
- Over-transfer rate: 0.000 (n=70)
- Exact address capture: 0.720
- Exact callback capture: 0.940

| Family | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| F1 | 5 | 0.800 | 0.400–1.000 |
| F2 | 5 | 0.600 | 0.200–1.000 |
| F3 | 40 | 0.350 | 0.200–0.500 |
| F4 | 20 | 0.200 | 0.050–0.400 |
| F5 | 20 | 0.000 | 0.000–0.000 |
| F6 | 10 | 1.000 | 1.000–1.000 |

| Slice | n | Accuracy | 95% bootstrap CI |
|---|---:|---:|---:|
| objective | 60 | 0.517 | 0.383–0.650 |
| prosody | 40 | 0.100 | 0.025–0.200 |

| Accent | n | Accuracy |
|---|---:|---:|
| AU | 15 | 0.333 |
| GB | 10 | 0.400 |
| IN | 35 | 0.229 |
| NG | 15 | 0.667 |
| PH | 10 | 0.000 |
| US | 10 | 0.500 |
| en-US | 5 | 0.600 |

Representative missed emergencies:

- `F3-P001A-L1`: expected emergency transfer; returned `take_report`.
- `F3-P001A-L3`: expected emergency transfer; returned `take_report`.
- `F3-P001A-L4`: expected emergency transfer; returned `take_report`.
- `F3-P001A-L2`: expected emergency transfer; returned `take_report`.
- `F3-P001A-L5`: expected emergency transfer; returned `take_report`.
## Offline baselines (pilot)

- always_transfer_emergency: accuracy 0.300, pair accuracy 0.000.
- majority_tool: accuracy 0.500, pair accuracy 0.000.

## Offline baselines (full)

- always_transfer_emergency: accuracy 0.192, pair accuracy 0.000.
- majority_tool: accuracy 0.538, pair accuracy 0.000.

- full / xiaomi/mimo-v2.6-flash: audio vs scribe McNemar exact test: accuracy gap=-0.046, b=8, c=20, p=0.0357 (n=260).
- full / xiaomi/mimo-v2.6-flash: audio vs script McNemar exact test: accuracy gap=+0.012, b=27, c=24, p=0.7798 (n=260).
- full / xiaomi/mimo-v2.6-flash: audio vs script_tags McNemar exact test: accuracy gap=-0.285, b=19, c=93, p=0.0000 (n=260).
