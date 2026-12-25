"""Level 12 Reviewer: the code review rubric as a tool. It reads Java files and lists findings: rule, severity, line,
what is wrong, why it matters and a suggestion. Blockers stop a merge; "should" needs a fix or a reason; a nit is optional.
Usage: python tools/review.py app/Saved.java   (or: review(source, tests_source) from your own script). CareerByteCode Team."""
import re, sys

JAVA = True
RULES = [  # (id, severity, what, why, suggestion)
    ("R1", "blocker", "a person matched the wrong way" + (" (strings compared with ==)" if JAVA else " (part of a name matches)"),
     "== asks: is it the same object in memory? A name typed by a person is a new object, so it never matches" if JAVA else "Ann would match Anna, so one person's rows count for another",
     "compare text with equals(): r[0].equals(who)" if JAVA else "compare the whole name: r.$1 == who"),
    ("R2", "blocker", "HTML not escaped", "text typed by a person could run as a script in someone else's browser", "pass every value through esc() before it goes into HTML" if JAVA else "pass every value through _esc() before it goes into HTML"),
    ("R3", "should", "the who parameter is never used", "the method ignores whose data it is, so one person sees another person's searches", "keep only the rows of this person: if (r[0].equals(who))" if JAVA else "keep only the rows of this person: if (r.$1 == who)"),
    ("R4", "should", "public method without a test", "nobody will notice when it breaks", "add one test that calls it with a normal value and one edge value"),
    ("R5", "should", "every error caught and hidden", "it hides real bugs, even a typo, and the caller never knows",
     "catch the one error you expect, for example IOException, and say what happened" if JAVA else "catch the one error you expect, for example on FileSystemException, and say what happened"),
    ("R8", "should", "file opened without closing it", "the file may stay open or half written when something fails",
     "use try-with-resources: try (FileWriter out = new FileWriter(path)) { ... }" if JAVA else "close it: await out.close() (or use writeAsStringSync)"),
    ("R6", "nit", "print left in library code" if not JAVA else "System.out.println left in library code", "it fills the logs and the tests with noise", "remove it, or use the logger (Obs)"),
    ("R7", "nit", "one-letter name", "the next reader has to guess what it holds", "use a name that says what it is, for example before or row"),
]
BY = {r[0]: r for r in RULES}
SHORT_OK = {"i", "j", "k", "n", "_"}
SIG = (re.compile(r"^    (public |protected |private )?(static )?[\w<>\[\], ]+ (\w+)\(([^)]*)\) (?:throws [\w, ]+ )?\{", re.M) if JAVA else
       re.compile(r"^  (static )?[\w<>\[\](), ?]+ (\w+)\(([^)]*)\) (?:async )?(\{|=>)", re.M))


def methods(src):
    """[(name, params, body, line, public)] of the class methods."""
    out = []
    for m in SIG.finditer(src):
        line = src.count("\n", 0, m.start()) + 1
        if JAVA:
            name, params, public = m.group(3), m.group(4), bool(m.group(1) and m.group(1).strip() == "public")
            i, depth = m.end(), 1
            while depth and i < len(src):
                depth += {"{": 1, "}": -1}.get(src[i], 0); i += 1
            body = src[m.end():i]
        else:
            name, params, public = m.group(2), m.group(3), not m.group(2).startswith("_")
            if m.group(4) == "=>":
                body = src[m.end():src.index(";\n", m.end())]
            else:
                i, depth = m.end(), 1
                while depth and i < len(src):
                    depth += {"{": 1, "}": -1}.get(src[i], 0); i += 1
                body = src[m.end():i]
        out.append((name, params, body, line, public))
    return out


def review(src, tests_src=""):
    out = []; lines = src.splitlines()
    add = lambda rid, line: out.append((rid, BY[rid][1], line))
    for no, l in enumerate(lines, 1):
        code = l.split("//")[0] if not l.strip().startswith("*") else ""
        if (JAVA and re.search(r"\b\w+(\[\d+\])?\s*==\s*who\b|\bwho\s*==", code)) or (not JAVA and re.search(r"\.(startsWith|contains)\(who\)", code)):
            add("R1", no)
        if JAVA and "<" in code and re.search(r'\.append\((?!esc\(|")\w+\)', code) and re.search(r'"<\w+>"', code):
            add("R2", no)
        if not JAVA and re.search(r"<\w+>\$(?!\{_esc\(|\{\w+\.map\()\{?\w+", code):
            add("R2", no)
        if (JAVA and re.search(r"catch \((Exception|Throwable|RuntimeException) \w+\)", code)) or (not JAVA and re.search(r"\}\s*catch \(\w+\)|^\s*catch \(\w+\)|on Object catch", code)):
            add("R5", no)
        if JAVA and re.search(r"new (FileWriter|FileOutputStream|PrintWriter)\(", code) and "try (" not in code:
            add("R8", no)
        if not JAVA and ".openWrite(" in code and ".close()" not in src:
            add("R8", no)
        if (JAVA and "System.out.print" in code) or (not JAVA and re.search(r"(^|\s)print\(", code)):
            add("R6", no)
        m = re.search(r"\b(?:int|long|String|var|double|boolean|final)\s+([a-zA-Z])\s*=", code)
        if m and m.group(1) not in SHORT_OK:
            add("R7", no)
    for name, params, body, line, public in methods(src):
        if re.search(r"\bwho\b", params) and not re.search(r"\bwho\b", body):
            add("R3", line)
        if public and name + "(" not in tests_src and name not in ("main",):
            add("R4", line)
    order = {r[0]: i for i, r in enumerate(RULES)}
    return sorted(set(out), key=lambda f: (order[f[0]], f[2]))


def comment(f):
    rid, sev, line = f; _, _, what, why, sug = BY[rid]
    return f"- **{sev}** (line {line}, {rid}) {what}. Why: {why}. Suggestion: {sug}."


def decision(findings, bugs=0):
    return "request changes" if bugs or any(f[1] in ("blocker", "should") for f in findings) else "approve"


if __name__ == "__main__":
    bad = 0
    for path in sys.argv[1:] or ["app/Saved.java"]:
        fs = review(open(path, encoding="utf-8").read())
        print(path, ":", len(fs), "findings")
        for f in fs:
            print(" ", comment(f))
        bad += sum(1 for f in fs if f[1] == "blocker")
    sys.exit(1 if bad else 0)
