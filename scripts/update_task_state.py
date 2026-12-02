#!/usr/bin/env python3
"""Refresh the task state's lastUpdated timestamp in UTC."""

import json
from datetime import datetime, timezone
from pathlib import Path

STATE_FILE = Path(__file__).resolve().parent.parent / "STATE.json"


def main() -> None:
    state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    current_task = state.get("currentTask")
    if not isinstance(current_task, dict):
        raise ValueError("STATE.json must contain a currentTask object")
    current_task["lastUpdated"] = (
        datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    )
    STATE_FILE.write_text(
        json.dumps(state, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
