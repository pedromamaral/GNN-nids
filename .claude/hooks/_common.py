"""Shared helpers for the research-harness hooks. Project rules live in .claude/harness.json."""
import json, os, sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
STATE_DIR = ROOT / ".claude" / ".state"
STATE_MD = ROOT / ".mem" / "STATE.md"

DEFAULTS = {
    "append_only": [],                       # globs: may be created, never edited (e.g. preregistrations)
    "generated": [".mem/results/*.json"],    # globs: written by scripts only, never by hand
    "extra_deny": [],                        # [{"pattern": regex, "why": text}] extra Bash rules
    "skip_dirs": ["results", "runs", "data", "wandb", "checkpoints", "outputs"],
    "budgets": {},                           # {"STATE.md": 40, ...} overrides
}


def config():
    cfg = dict(DEFAULTS)
    try:
        cfg.update(json.loads((ROOT / ".claude" / "harness.json").read_text()))
    except Exception:
        pass
    return cfg


def read_input():
    try:
        return json.load(sys.stdin)
    except Exception:
        return {}


def has_mem():
    return (ROOT / ".mem").is_dir()


def marker(session_id):
    return STATE_DIR / f"session-{session_id or 'unknown'}.start"


def rel(path):
    p = Path(path)
    try:
        return str(p.resolve().relative_to(ROOT.resolve()))
    except Exception:
        return str(p)


def deny_pretool(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason}}))
    sys.exit(0)
