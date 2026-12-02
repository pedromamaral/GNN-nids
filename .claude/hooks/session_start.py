"""SessionStart: mark session start and inject .mem/STATE.md."""
import time
from _common import read_input, marker, STATE_DIR, STATE_MD, has_mem, config

data = read_input()
if has_mem():
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    m = marker(data.get("session_id"))
    if data.get("source") != "resume" or not m.exists():
        m.write_text(str(time.time()))
    if STATE_MD.exists():
        budget = config()["budgets"].get("STATE.md", 40)
        lines = STATE_MD.read_text().splitlines()
        print("=== .mem/STATE.md (auto-loaded by SessionStart hook) ===")
        print("\n".join(lines[:budget + 5]))
        if len(lines) > budget:
            print(f"[warning] STATE.md has {len(lines)} lines (budget {budget}) - condense it at session end.")
        print("=== Next: read .mem/INDEX.md and only what it routes. Act alone only within the card's `contract:` block. ===")
