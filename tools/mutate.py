"""Level 12 Reviewer: mutation testing. Makes small wrong copies of a Java file (a flipped comparison, a changed number,
true for false, a missing escape, return 0) and runs the tests on each. A good test suite fails on every one ("caught").
A mutant that survives = a gap in the tests. Usage: python tools/mutate.py. CareerByteCode Team."""
import os, re, shutil, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from tools import prs as P   # noqa: E402

FLIP = {">=": ">", ">": ">=", "<=": "<", "<": "<=", "==": "!=", "!=": "=="}
ESC = "esc(" if P.JAVA else "_esc("


def _mask(src):
    """The source with strings and comments blanked out (same length), so only real code is mutated."""
    out = list(src); i = 0; n = len(src)
    while i < n:
        c = src[i]
        if src.startswith("//", i) or src.startswith("/*", i):
            end = src.find("\n", i) if src.startswith("//", i) else src.find("*/", i) + 2
            end = n if end < 0 else end
            for k in range(i, end):
                out[k] = " " if src[k] != "\n" else "\n"
            i = end
        elif c in "\"'":
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == "\\" else 1
            for k in range(i, min(j + 1, n)):
                out[k] = " "
            i = j + 1
        else:
            i += 1
    return "".join(out)


def sites(src):
    """[(kind, start, end, replacement)] for every place a small mistake could hide."""
    m = _mask(src); out = []
    for x in re.finditer(r"(?<=\s)(>=|<=|==|!=|>|<)(?=\s)", m):
        out.append(("compare", x.start(), x.end(), FLIP[x.group(1)]))
    for x in re.finditer(r"(?<![\w$\[.])\d+(?![\w.])", m):
        out.append(("number", x.start(), x.end(), str(int(x.group()) + 1)))
    for x in re.finditer(r"\b(true|false)\b", m):
        out.append(("bool", x.start(), x.end(), "false" if x.group() == "true" else "true"))
    for x in re.finditer(r"(?<=[({])" + re.escape(ESC), src):   # a call (also inside a Dart string), not the method itself
        out.append(("escape", x.start(), x.end(), "("))
    for x in re.finditer(r"return (\w+ - [\w.]+\(?\)?);", m):
        out.append(("return", x.start(1), x.end(1), "0"))
    return sorted(out, key=lambda s: s[1])


def mutants(src):
    """Yield (what, line, mutated source), one change at a time."""
    for kind, a, b, new in sites(src):
        yield kind, src.count("\n", 0, a) + 1, src[:a] + new + src[b:]


def run(path=None):
    """Runs the Saved tests on every mutant of your Saved file, in a throwaway copy. Returns [(kind, line, caught)]."""
    path = path or P.SAVED
    orig = open(os.path.join(ROOT, path), encoding="utf-8").read(); res = []
    tmp = tempfile.mkdtemp(prefix="mut-")
    try:
        for d in ("app" if P.JAVA else "lib", "tests"):
            os.makedirs(os.path.join(tmp, d))
        for f in (P.MYSET, P.TESTF, "my_set.txt"):
            shutil.copyfile(os.path.join(ROOT, f), os.path.join(tmp, f))
        for kind, line, src in mutants(orig):
            open(os.path.join(tmp, P.SAVED), "w", encoding="utf-8").write(src)
            ok, ran, bad = P.run_tests(tmp)
            res.append((kind, line, not (ran and ok == ran)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return res


if __name__ == "__main__":
    r = run()
    for kind, line, caught in r:
        print(("caught   " if caught else "SURVIVED ") + f"line {line}: {kind}")
    print(f"{sum(c for _, _, c in r)} of {len(r)} mutants caught")
