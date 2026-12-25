"""Level 16 Expert: tools for the Expert badge. BUGS lists 6 real bugs that slip into apps like yours; hunt() copies your repo
into a sandbox (review/expert/), plants the bugs of your set in your Java code and runs YOUR tests there, one bug at a
time, to see which bugs your tests catch; health() runs every check you built in Levels 8 to 15 at once.
Plain Python that runs your Java code. CareerByteCode Team."""
import os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
JAVA = True
SANDBOX = os.path.join(ROOT, "review", "expert")
TESTF = "tests/ExpertTest.java" if JAVA else "tests/expert_test.dart"
# (id, file, the good code, the buggy code, what goes wrong, which edge test catches it)
if JAVA:
    BUGS = [("B1", "app/Check.java", "if (n < min || n > max)", "if (n <= min || n > max)", "the smallest allowed number is refused", "test_min_is_allowed"),
            ("B2", "app/Check.java", "if (n < min || n > max)", "if (n < min || n >= max)", "the largest allowed number is refused", "test_max_is_allowed"),
            ("B3", "app/Auth.java", "if (d.size() >= limit) return false;", "if (d.size() > limit) return false;", "the rate limit lets one extra call through", "test_limit_is_exact"),
            ("B4", "app/Auth.java", "now - d.peekFirst() >= windowMs)", "now - d.peekFirst() >= windowMs / 10)", "the rate limit forgets calls after 6 seconds, not 60", "test_limit_window_is_a_minute"),
            ("B5", "app/Index.java", "for (int i = lines.size() - 1; i >= 0 && out.size() < n; i--) out.add(lines.get(i));",
             "for (int i = 0; i < lines.size() && out.size() < n; i++) out.add(lines.get(i));", "'recent' shows the oldest answers", "test_recent_is_newest_first"),
            ("B6", "app/Check.java", 'if (v == null || "".equals(v))', "if (v == null)", "an empty text is not called 'missing'", "test_empty_is_missing")]
else:
    BUGS = [("B1", "lib/check.dart", "final s = '$v'.trim();", "final s = '$v';", "a choice typed with a space is refused", "test_typed_space_is_ok"),
            ("B2", "lib/check.dart", "if (extra.isNotEmpty)", "if (extra.length > 1)", "one unknown field slips through", "test_unknown_field_is_refused"),
            ("B3", "lib/auth.dart", "if (d.length >= limit) return false;", "if (d.length > limit) return false;", "the rate limit lets one extra call through", "test_limit_is_exact"),
            ("B4", "lib/auth.dart", "d.removeWhere((t) => now - t >= windowMs);", "d.removeWhere((t) => now - t >= windowMs ~/ 10);", "the rate limit forgets calls after 6 seconds, not 60", "test_limit_window_is_a_minute"),
            ("B5", "lib/index.dart", "if (label == null) return _lines.reversed.take(n).toList();", "if (label == null) return _lines.take(n).toList();", "'recent' shows the oldest answers", "test_recent_is_newest_first"),
            ("B6", "lib/check.dart", "if (v == null || v == '')", "if (v == null)", "an empty text is not called 'missing'", "test_empty_is_missing")]
RT_LAST = 'V.app(["tests/JobsTest.java"], "JobsTest", [s])' if JAVA else 'V.app("tests/jobs_test.dart", [s])'
RT_NEW = 'V.app(["tests/ExpertTest.java"], "ExpertTest", [s])' if JAVA else 'V.app("tests/expert_test.dart", [s])'


def install(root=ROOT):
    """The test stage (tools/run_tests.py) runs the 6 edge tests from now on (once tests/ExpertTest.java is in your repo)."""
    p = os.path.join(root, "tools", "run_tests.py"); s = open(p, encoding="utf-8").read()
    if RT_NEW not in s and os.path.exists(os.path.join(root, TESTF)):
        assert RT_LAST in s, "tools/run_tests.py differs from Level 15"
        s = s.replace(RT_LAST, RT_LAST + ",\n                 " + RT_NEW, 1)   # its own line: lint allows 300 characters a line
        s = re.sub(r"for got, n in zip\(parts, \(([0-9, ]+)\)\)", lambda m: f"for got, n in zip(parts, ({m[1]}, 6))", s, count=1)
        open(p, "w", encoding="utf-8").write(s)
    return "tools/run_tests.py"


def planted(set_no):
    """The 3 bugs planted for your set."""
    return [BUGS[(set_no + k * 2) % len(BUGS)] for k in range(3)]


def _copy():
    if os.path.isdir(SANDBOX):
        shutil.rmtree(SANDBOX)
    skip = shutil.ignore_patterns("review", "data", "out", "dist", "deploy_area", ".git", "__pycache__", "*.pyc", "build", ".dart_tool", "mentee", "day-*", "test_*.py", "docs", "project")
    shutil.copytree(ROOT, SANDBOX, ignore=skip)
    install(SANDBOX)


def _plant(bug, fix=False):
    _id, f, good, bad, *_ = bug
    p = os.path.join(SANDBOX, f); s = open(p, encoding="utf-8").read()
    a, b = (bad, good) if fix else (good, bad)
    assert a in s, (bug[0], "code not found: your file differs from the earlier levels")
    open(p, "w", encoding="utf-8").write(s.replace(a, b, 1))


def run_tests(folder):
    """(passed, ran, [failing test names]) of every Java test in a folder copy of your repo (tools/run_tests.py)."""
    r = subprocess.run([sys.executable, "-B", "tools/run_tests.py"], cwd=folder, capture_output=True, text=True, timeout=900)
    o = r.stdout + r.stderr
    m = re.search(r"tests: (\d+) of (\d+) pass", o)
    ok, ran = (int(m[1]), int(m[2])) if m else (0, 1)
    return ok, ran, sorted(set(re.findall(r"^FAIL (\w+)", o, re.M)))


def hunt(set_no):
    """[(bug, caught?, failing tests)] with each planted bug alone in a fresh sandbox."""
    out = []
    for bug in planted(set_no):
        _copy(); _plant(bug)
        ok, ran, fails = run_tests(SANDBOX)
        out.append((bug, ok < ran, fails))
    return out


def fixed(set_no):
    """Plant all 3, then fix them (what you do after the hunt). Returns the sandbox test results before and after."""
    _copy()
    for bug in planted(set_no):
        _plant(bug)
    broken = run_tests(SANDBOX)
    for bug in planted(set_no):
        _plant(bug, fix=True)
    return broken, run_tests(SANDBOX)


def health():
    """[(check, ok, detail)] for every check you built in Levels 8 to 15."""
    from tools.lint import lint
    from tools.secret_scan import scan
    from tools.sec_check import run as security
    from tools.contract import check
    from tools.arch import routes
    out = []
    files, problems = lint(); out.append(("lint (Level 8)", not problems, f"{files} files, {len(problems)} problems"))
    found = scan(); out.append(("secret scan (Level 8)", not found, f"{len(found)} secrets"))
    sec = security(); out.append(("8 security checks (Level 11)", all(ok for _, ok, _ in sec), f"{sum(1 for _, ok, _ in sec if ok)} of {len(sec)}"))
    c = check(); out.append(("API contract (Level 13)", not c["missing"] and not c["extra"] and c["version"][0] == c["version"][1], f"{c['routes']} routes, drift {len(c['missing']) + len(c['extra'])}"))
    rs = routes(); out.append(("threat model covers every route (Level 11)", all(r[4] for r in rs), f"{len(rs)} routes"))
    r = subprocess.run([sys.executable, "tools/run_tests.py"], cwd=ROOT, capture_output=True, text=True, timeout=900)
    m = re.search(r"tests: (\d+) of (\d+) pass", r.stdout)
    out.append(("every test (Levels 5 to 16)", r.returncode == 0, f"{m[1]} of {m[2]}" if m else "no result"))
    return out


def releases():
    """[(version, title)] from CHANGELOG.md, oldest first."""
    s = open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read() if os.path.exists(os.path.join(ROOT, "CHANGELOG.md")) else ""
    return list(reversed(re.findall(r"^## v([0-9.]+) \(([^)]*)\)", s, re.M)))
