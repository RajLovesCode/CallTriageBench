from functools import lru_cache

from calltriage.constants import PROMPT_PATH


@lru_cache(maxsize=1)
def load_system_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8").strip()
