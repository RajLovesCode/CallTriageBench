from __future__ import annotations

import os


def generate(*args, **kwargs) -> str:
    if not os.environ.get("MODAL_TOKEN_ID") or not os.environ.get("MODAL_TOKEN_SECRET"):
        raise RuntimeError("Qwen Omni requires MODAL_TOKEN_ID and MODAL_TOKEN_SECRET.")
    raise NotImplementedError("Configure a Modal Qwen Omni deployment before use.")
