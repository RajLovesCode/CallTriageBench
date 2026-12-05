from __future__ import annotations

import inspect

from calltriage.run.runner import run_model


def test_runner_exposes_bounded_worker_count() -> None:
    parameters = inspect.signature(run_model).parameters
    assert parameters["workers"].default == 1
