from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RULES = ROOT / "rules"
TASKS = ROOT / "tasks"
PILOT_TASKS = TASKS / "pilot"
FULL_TASKS = TASKS / "full"
RESULTS = ROOT / "results"
RAW_RESULTS = RESULTS / "raw"
PILOT_RAW = RAW_RESULTS / "pilot"
FULL_RAW = RAW_RESULTS / "full"
PROMPT_PATH = RULES / "system_prompt.md"
LEVELS_PATH = RULES / "levels.json"
