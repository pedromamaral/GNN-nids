"""PreToolUse(Bash): deny destructive or shared-server-risky commands; they need the researcher."""
import re
from _common import read_input, deny_pretool, config

RULES = [
    (r"\bdocker\s+(container\s+)?rm\b|\bdocker\s+rmi\b|\bdocker\s+\w*\s*prune\b",
     "removing containers/images (results or checkpoints may live there)"),
    (r"\bdocker\s+(container\s+)?(stop|kill)\b", "stopping containers (could be someone else's job on a shared server)"),
    (r"\b(pkill|killall)\b|\bkill\s+-9\b|\bscancel\b", "killing processes or jobs on shared machines"),
    (r"\brm\s+(-\w*\s+)*-\w*[rRf]", "recursive/forced rm"),
    (r"\brm\b[^;&|\n]*\b(results|runs|\.mem|paper|data|checkpoints?)/", "deleting results, runs, memory, paper or data files"),
    (r"\brsync\b[^;&|\n]*--delete", "rsync --delete (can wipe fetched results)"),
    (r"\bgit\s+push\b[^;&|\n]*(--force|\s-f\b)", "force push"),
    (r"\bgit\s+reset\s+--hard\b|\bgit\s+clean\s+-\w*f|\bgit\s+checkout\s+--\s|\bgit\s+restore\b", "discarding work in git"),
]


def strip_text_heredocs(c):
    """Drop heredoc bodies that only write text (cat > f <<EOF, python - <<EOF); keep those fed to a shell or ssh."""
    out, lines, i = [], c.split("\n"), 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        m = re.search(r"<<-?\s*['\"]?(\w+)['\"]?", line)
        if m:
            executes = re.search(r"\b(bash|sh|zsh|ssh)\b[^<]*<<", line)
            j = i + 1
            while j < len(lines) and lines[j].strip() != m.group(1):
                if executes:
                    out.append(lines[j])
                j += 1
            i = j
            continue
        i += 1
    return "\n".join(out)


cmd = strip_text_heredocs((read_input().get("tool_input") or {}).get("command", ""))
rules = RULES + [(r["pattern"], r.get("why", "project rule")) for r in config()["extra_deny"]]
for pattern, what in rules:
    if re.search(pattern, cmd):
        deny_pretool(f"Blocked by project hook: {what}. This needs the researcher. "
                     "Write the exact command and why into .mem/STATE.md under 'Open for Pedro' and continue with other work, "
                     "or ask in the conversation. Do not retry it in another form.")
