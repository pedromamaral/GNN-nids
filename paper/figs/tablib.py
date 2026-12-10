"""Output helpers for the LaTeX tables (booktabs). Numbers come only from .mem/results/*.json through figlib."""
from figlib import OUT, flat, load, mean, run, st  # noqa: F401

SEEDS = range(42, 47)
DASH = "--"


def f3(x, sign=False):
    s = f"{x:+.3f}" if sign else f"{x:.3f}"
    if float(s) == 0:
        s = s.replace("-", "").replace("+", "")
    return s.replace("-", "$-$").replace("+", "$+$")


def pm(v):
    """mean (sd) over seeds; a single value is marked with a dagger."""
    if v is None:
        return DASH
    if isinstance(v, tuple):
        return f"{f3(v[0])} ({f3(v[1])})"
    if len(v) == 1:
        return f3(v[0]) + r"$^\dagger$"
    return f"{f3(mean(v))} ({f3(st.stdev(v))})"


def rng(v, sign=False):
    return f"[{f3(min(v), sign)}, {f3(max(v), sign)}]"


def write(name, caption, spec, head, body, star=True):
    env = "table*" if star else "table"
    lines = [rf"\begin{{{env}}}[t]", r"\centering\small", rf"\caption{{{caption}}}", rf"\label{{tab:{name.split('_', 1)[1]}}}",
             rf"\begin{{tabular}}{{{spec}}}", r"\toprule", *head, r"\midrule", *body, r"\bottomrule", r"\end{tabular}", rf"\end{{{env}}}", ""]
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.tex").write_text("\n".join(lines))
    print(OUT / f"{name}.tex")


def row(*cells):
    return " & ".join(cells) + r" \\"


def block(title, n):
    return rf"\multicolumn{{{n}}}{{l}}{{\textit{{{title}}}}} \\"
