#!/bin/sh
set -eu
TEST_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
python - "$TEST_DIR/key.json" "$TEST_DIR" <<'PY'
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[2])
from grade import grade
key = json.loads(Path(sys.argv[1]).read_text())
answer_path = Path('/app/response.json')
raw = answer_path.read_text() if answer_path.exists() else ''
result = grade(raw, key)
Path('/logs/verifier').mkdir(parents=True, exist_ok=True)
Path('/logs/verifier/reward.txt').write_text(str(result['reward']))
PY
