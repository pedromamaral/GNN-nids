"""Stop: if the session changed project files, require .mem/STATE.md to be updated before stopping."""
import json, os, sys
from _common import read_input, marker, ROOT, STATE_MD, has_mem, config

data = read_input()
if data.get("stop_hook_active") or not has_mem():
    sys.exit(0)  # reminded once already, or not a research-memory repo
m = marker(data.get("session_id"))
if not m.exists():
    sys.exit(0)
t0 = m.stat().st_mtime

SKIP = {".git", ".venv", "venv", ".claude", "__pycache__", ".pytest_cache", "node_modules"} | set(config()["skip_dirs"])
changed = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in SKIP]
    for f in filenames:
        fp = os.path.join(dirpath, f)
        if fp == str(STATE_MD) or f == ".DS_Store":
            continue
        try:
            if os.path.getmtime(fp) > t0:
                changed.append(os.path.relpath(fp, ROOT))
        except OSError:
            pass
    if len(changed) > 20:
        break

if changed and not (STATE_MD.exists() and STATE_MD.stat().st_mtime > t0):
    print(json.dumps({"decision": "block", "reason":
        f"This session changed {len(changed)} file(s) (e.g. {', '.join(changed[:3])}) but .mem/STATE.md was not updated. "
        "Run the research-memory `state` step now: overwrite STATE.md (phase, active runs, latest results, open for Pedro, "
        "EXACT next step, files to read next), then stop."}))
