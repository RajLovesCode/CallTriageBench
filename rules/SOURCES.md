# Rule sources

The policy wording in [`system_prompt.md`](system_prompt.md) is authored for
this benchmark. These public standards and county descriptions ground the
operational categories; they are not represented as a substitute for local
agency policy or dispatcher review.

| Rule | Grounding |
| --- | --- |
| R1 — immediate safety, violence, and caller distress | APCO 3.103.3, *Public Safety Telecommunicator* (immediate safety concerns); APCO ANS 1.120.1-2021, *Crisis Intervention and Call Handling* (crisis call handling and de-escalation). The benchmark treats audible danger and clear distress as emergency transfer cues. |
| R2 — request for a person / escalation | Yadkin County 911 reporting callers who repeat “operator” until transferred; APCO ANS 1.120.1-2021 for crisis handling and de-escalation. Escalating anger without an explicit request is the benchmark's operationalization of the line policy. |
| R3 — caller cannot be understood | APCO 3.103.3 and KPI 1.118.1 emphasize obtaining and verifying the incident location and reporting party's telephone number. The `cannot_understand` transfer threshold is a benchmark rule, not a quoted APCO protocol. |
| R4 — other department | Grand Traverse County's reported jail-call redirection; Yadkin's description of information calls; Kitsap 911's non-emergency line description; and San Diego County Sheriff's public non-emergency line description. Department categories are the fictional directory in `directory.json`. |
| R5 — routine past incidents | Kitsap 911 describes its non-emergency service for noise complaints, parking, abandoned vehicles, and past crimes. Grand Traverse County and Yadkin County provide additional public examples of non-emergency line use. |
| R6 — report capture | APCO 3.103.3 says to obtain and verify the incident location and telephone number of the reporting party; APCO KPI 1.118.1 covers call-taking performance measures. Exact normalization and the closed incident list are benchmark grading choices. |

## References

- APCO 3.103.3-2025, *Public Safety Telecommunicator*:
  <https://www.apcointl.org/~documents/standard/31032-2015-public-safety-telecommunicator/?layout=file>
- APCO KPI 1.118.1-2020, *Key Performance Indicators for Public Safety Communications Personnel*:
  <https://www.apcointl.org/~documents/standard/11181-2020-kpi-personnel/?layout=file>
- APCO ANS 1.120.1-2021, *Crisis Intervention and Call Handling*:
  <https://www.apcointl.org/~documents/standard/11201-2021-cit-and-call-handling/?layout=file>
- Kitsap 911, *Dedicated non-emergency line with Aurelian's AI platform*:
  <https://www.kitsap911.org/news/202605-kitsap-911-to-create-dedicated-non-emergency-line-with-aurelian-s-ai-platform>
- Yadkin County 911, WFDD, *Yadkin County 911 AI assistant Ava*:
  <https://www.wfdd.org/health-safety/2026-10-19/yadkin-county-911-ai-assistant-ava>
- Grand Traverse County 911, 9&10 News, *AI system hits stride after rocky start*:
  <https://www.9and10news.com/2026/03/18/grand-traverse-county-911s-ai-system-hits-stride-after-rocky-start/>
- San Diego County Sheriff's Office:
  <https://www.sdsheriff.gov/>

The supplied `brief.html` and `scope.html` cite San Diego Sheriff but contain no
San Diego URL. The department homepage above is provided as a general
reference; no specific San Diego service detail is used to determine an
answer key.
