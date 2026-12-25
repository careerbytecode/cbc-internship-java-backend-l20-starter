"""Level 13 Architect: facts about your own app for the design note, read from the code and from your running server (routes,
speed budgets, modules, who uses whom, the data files). Your app stays Java; this file only reads and runs it.
Usage: from tools.arch import ... (the day scripts call it). CareerByteCode Team."""
import glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
JAVA = True
CORE = "app/Core.java" if JAVA else "lib/core.dart"
VERGET = r'VERSION = "([0-9.]+)"' if JAVA else r"version = '([0-9.]+)'"
CALLS_PER_USER = 20      # calls a person makes on a busy day (your guess: write why in DESIGN.md)
PEAK = 3                 # the busiest hour is 3 times the average hour
UPTIME = 99.5            # percent of the month the app must answer
ORDER = ["Requirements", "Capacity", "Architecture", "Data model", "Decisions", "Slow work: the job queue", "Failure modes", "SLO and error budget", "API contract", "Review"]


def version():
    """The version your code says (app/Core.java)."""
    return re.search(VERGET, open(os.path.join(ROOT, CORE), encoding="utf-8").read())[1]


def routes():
    """[(method, path, needs key, takes input, risks)] from your running server (GET /api/docs), the Level 11 threat model rows."""
    from tools import seckit as S
    from tools.threats import rows
    p, base, _key = S.start("arch")
    try:
        return rows(base)
    finally:
        S.stop(p)


def budgets():
    from tools.bench import BUDGETS
    return dict(BUDGETS)


def modules():
    if JAVA:
        return sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, "app", "*.java")))
    return sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, "lib", "*.dart")))


def _code(path):
    """The source without comments and text in quotes, so a word in a comment is not a link."""
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"/\*.*?\*/", " ", s, flags=re.S)
    s = re.sub(r"//[^\n]*", " ", s)
    return re.sub(r'"(?:\\.|[^"\\\n])*"', '""', s) if JAVA else s


def imports():
    """[(from module, to module)]: Java = one class names another class; Dart = an import 'x.dart' between lib files."""
    mods = modules(); out = set()
    for m in mods:
        if JAVA:
            code = _code(os.path.join(ROOT, "app", m + ".java"))
            out |= {(m, o) for o in mods if o != m and re.search(r"\b" + re.escape(o) + r"\b", code)}
        else:
            code = _code(os.path.join(ROOT, "lib", m + ".dart"))
            out |= {(m, o) for o in re.findall(r"import\s+'(\w+)\.dart'", code) if o in mods and o != m}
    return sorted(out)


def entry():
    """The module the server starts from, and the modules it uses."""
    if JAVA:
        return "Serve", sorted(b for a, b in imports() if a == "Serve")
    code = _code(os.path.join(ROOT, "bin", "serve.dart")) if os.path.exists(os.path.join(ROOT, "bin", "serve.dart")) else ""
    return "serve", sorted(set(re.findall(r"import\s+'\.\./lib/(\w+)\.dart'", code)))


def demo(mode, set_no=1, folder="data/arch"):
    """Run the job queue demo (app/Jobs.java or tools/jobs_demo.dart). Returns {key: value} of its output (and the lines)."""
    os.chdir(ROOT)
    from shop20_data import app, kv
    lines = app([], "Jobs", [set_no, mode, folder]) if JAVA else app("tools/jobs_demo.dart", [set_no, mode, folder])
    return kv(lines), lines


def _answers():
    """The practice answers your server measures with (Level 10 perfkit): one JSON line per answer."""
    from tools import perfkit as P
    P.ensure()
    return os.path.join(P.PERF, "answers.jsonl")


JOB_FIELDS = ["id", "kind", "payload", "key", "state", "tries", "run_at", "error"]   # one line per job (the queue, day 6)


def schema(set_no=1):
    """[(file, fields, how it is found)] of the data your app keeps: one JSON line per answer and one per job."""
    with open(_answers(), encoding="utf-8") as f:
        ans = json.loads(f.readline())
    return [("data/answers.jsonl", list(ans), "the label index in memory (Level 10), newest first"),
            ("data/jobs.jsonl", JOB_FIELDS, "read whole: the worker takes the oldest due job (day 6)"),
            ("data/hooks.jsonl", ["eid", "kind"], "read whole: each partner event id is kept once (Level 7)")]


def row_bytes(set_no=1):
    """Average size in bytes of one saved answer line, from the practice answers."""
    sizes = [len(l.encode("utf-8")) for l in open(_answers(), encoding="utf-8") if l.strip()]
    return round(sum(sizes) / len(sizes))


def capacity(users, set_no=1):
    b = budgets(); avg_ms = sum(b.values()) / len(b)
    per_day = users * CALLS_PER_USER
    peak_per_s = per_day / 86400 * PEAK
    one_server = 2 * 1000 / avg_ms                  # 2 workers, each answers one call at a time within the average budget
    max_users = int(one_server / PEAK * 86400 / CALLS_PER_USER)
    mb_year = per_day * 365 * row_bytes(set_no) / 1_000_000
    return {"per_day": per_day, "peak_per_s": peak_per_s, "one_server_per_s": one_server, "max_users": max_users, "mb_year": mb_year}


def section(path, title, body):
    """Write (or replace) one '## title' section of a markdown file; sections stay in ORDER. Use ### inside a body."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    secs = {}
    for part in old.split("\n## ")[1:]:
        t, _, b = part.partition("\n")
        secs[t] = b.strip()
    secs[title] = body.strip()
    keys = sorted(secs, key=lambda t: ORDER.index(t) if t in ORDER else 99)
    open(path, "w", encoding="utf-8").write("# Design note (Level 13 Architect)\n\n" + "".join(f"## {t}\n{secs[t]}\n\n" for t in keys))
