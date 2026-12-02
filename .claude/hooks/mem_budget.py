"""PostToolUse(Edit|Write|MultiEdit): enforce research-memory line budgets on .mem/*.md."""
import sys
from pathlib import Path
from _common import read_input, ROOT, config

BUDGET = {"STATE.md": 40, "INDEX.md": 30, "project.md": 60, "strategy.md": 60, "avenues.md": 150,
          "conclusions.md": 60, "decisions.md": 80, "runs.md": 40, "infra.md": 100, "codebase.md": 100,
          "paper.md": 60, "LEDGER.md": 60, "card": 40}
BUDGET.update(config()["budgets"])

p = Path((read_input().get("tool_input") or {}).get("file_path", ""))
try:
    rel = p.resolve().relative_to((ROOT / ".mem").resolve())
except Exception:
    sys.exit(0)
if p.suffix != ".md" or not p.exists() or "archive" in p.name or p.name.startswith("_"):
    sys.exit(0)
limit = BUDGET.get(p.name) or (BUDGET["card"] if rel.parts[0] == "experiments" and p.name.startswith("E") else None)
n = len(p.read_text().splitlines())
if limit and n > limit:
    print(f".mem/{rel} is {n} lines (budget {limit}). Condense it now: merge duplicates, move history to "
          f"{p.stem}-archive.md (never read by default). Keep line formats grep-able.", file=sys.stderr)
    sys.exit(2)
