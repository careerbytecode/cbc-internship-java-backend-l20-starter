"""Level 12 Reviewer: the practice pull requests from 4 other interns, the edge tests, and the merge. The code is Java
(tools/pr_src.py holds it); a pull request here is a new version of one file (+ its tests). review/ is the sandbox: nothing in
your app changes until you merge. CareerByteCode Team."""
import difflib, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from tools import pr_src as S   # noqa: E402

JAVA = True
SAVED = "app/Saved.java" if JAVA else "lib/saved.dart"
MYSET = "app/MySet.java" if JAVA else "lib/my_set.dart"
TESTF = "tests/SavedTest.java" if JAVA else "tests/saved_test.dart"
EXPORT = "app/ExportSaved.java" if JAVA else "lib/export_saved.dart"
T_A = ["test_save_one", "test_save_counts", "test_two_lists"]
T_B = ["test_latest_newest_first", "test_page_lists"]
T_C = ["test_clear"]
EDGE = ["test_edge_limit", "test_edge_typed_name", "test_edge_people_apart", "test_edge_escape", "test_edge_clear_only_mine"]
RULE = ["test_limit_rule"]
GOOD = S.HEAD_A.replace("Saved searches: a person", "Saved searches (Level 12): merged from reviewed pull requests A, B and C. A person", 1) + S.SAVE_OK + S.LIST_OK + S.CLEAR_OK + S.END
PRS = {  # name: (author, title, base file, new file, its own tests)
    "A": ("Ravi (intern)", "Saved searches: save up to LIMIT per person", "", S.HEAD_A + S.SAVE_BAD + S.END, T_A),
    "B": ("Meera (intern)", "Saved searches: newest first + a small page", S.HEAD_A + S.SAVE_OK + S.END, S.HEAD_A + S.SAVE_OK + S.LIST_BAD + S.END, T_A + T_B),
    "C": ("Kiran (intern)", "Saved searches: clear my list", GOOD.replace(S.CLEAR_OK, ""), GOOD.replace(S.CLEAR_OK, S.CLEAR_NIT), T_A + T_B + T_C),
    "D": ("Sam (intern)", "Export saved searches to CSV", "", S.EXPORT_D, []),
}
FIXED = {"A": S.HEAD_A + S.SAVE_OK + S.END, "B": S.HEAD_A + S.SAVE_OK + S.LIST_OK + S.END, "C": GOOD}
EDGE_FOR = {"A": ["test_edge_limit", "test_edge_typed_name"], "B": ["test_edge_people_apart", "test_edge_escape"], "C": ["test_edge_clear_only_mine"]}
EDGE_SAYS = {  # what a failing edge test means, written as a kind review comment
    "test_edge_limit": "a person can save LIMIT + 1 searches (the check uses > where it needs >=)",
    "test_edge_typed_name": ("a name typed by a person never matches, so the limit never stops them (== compares objects, not text)" if JAVA
                             else "Ann gets Anna's searches counted, so Ann is refused too early (startsWith matches part of a name)"),
    "test_edge_people_apart": "one person sees another person's searches",
    "test_edge_escape": "a search typed as <script> comes back as live HTML",
    "test_edge_clear_only_mine": "clear removes other people's searches too",
}


def _env():
    env = dict(os.environ); env.pop("JAVA_TOOL_OPTIONS", None); env.pop("_JAVA_OPTIONS", None)
    return env


def diff(name):
    a, t, base, new, _ = PRS[name]
    path = EXPORT if name == "D" else SAVED
    d = list(difflib.unified_diff(base.splitlines(), new.splitlines(), "a/" + path, "b/" + path, lineterm="", n=1))
    return f"Pull request {name}: {t} (by {a})\n" + "\n".join(d)


def sandbox(name, src=None, tests=()):
    """review/<name>/: a throwaway copy with only this file + its tests, so a pull request never touches your app."""
    root = os.path.join(ROOT, "review", name)
    shutil.rmtree(root, ignore_errors=True)
    for d in ("app" if JAVA else "lib", "tests"):
        os.makedirs(os.path.join(root, d))
    w = lambda p, s: open(os.path.join(root, p), "w", encoding="utf-8").write(s)
    w(MYSET, S.MYSET); w(SAVED, PRS[name][3] if src is None else src)
    w(TESTF, S.test_file(list(PRS[name][4] or T_A) + [t for t in tests if t not in PRS[name][4]]))
    shutil.copyfile(os.path.join(ROOT, "my_set.txt"), os.path.join(root, "my_set.txt"))
    return root


def run_tests(root, names=None, saved=None, testf=None):
    """Compile and run the Saved tests in root (or only the named ones). Returns (passed, ran, names of the failing tests)."""
    saved = saved or SAVED; testf = testf or TESTF
    if JAVA:
        build = os.path.join(root, "build", "saved"); shutil.rmtree(build, ignore_errors=True); os.makedirs(build)
        c = subprocess.run(["javac", "-nowarn", "-encoding", "UTF-8", "-d", build, saved, MYSET, testf], cwd=root, capture_output=True, text=True, env=_env())
        if c.returncode != 0:
            return 0, 0, ["(does not compile)"]
        cmd = ["java", "-cp", build, "SavedTest"]
    else:
        cmd = [shutil.which("dart") or "dart", testf]
    r = subprocess.run(cmd + ["1"] + list(names or []), cwd=root, capture_output=True, text=True, env=_env(), timeout=120)
    o = r.stdout
    kv = dict(l.split("=", 1) for l in o.splitlines() if re.match(r"^(passed|total)=\d+$", l))
    if "total" not in kv:
        return 0, 0, ["(does not run)"]
    return int(kv["passed"]), int(kv["total"]), re.findall(r"^FAIL (\w+)", o, re.M)


def merge(rule_test=None):
    """Put the reviewed, fixed feature into your app: the Saved file, your set file and the tests (11; 12 after the mutation test day).
    The test stage (tools/run_tests.py) runs them from now on."""
    tf = os.path.join(ROOT, TESTF)
    if rule_test is None:
        rule_test = os.path.exists(tf) and "test_limit_rule" in open(tf, encoding="utf-8").read()
    want = {SAVED: GOOD, MYSET: S.MYSET, TESTF: S.test_file(T_A + T_B + T_C + EDGE + (RULE if rule_test else []))}
    for p, s in want.items():
        full = os.path.join(ROOT, p)
        if not os.path.exists(full) or open(full, encoding="utf-8").read() != s:
            open(full, "w", encoding="utf-8").write(s)
    rt = os.path.join(ROOT, "tools", "run_tests.py"); s = open(rt, encoding="utf-8").read()
    if "SavedTest" not in s and "saved_test" not in s:
        if JAVA:
            s = s.replace('V.app(["tests/SecurityTest.java"], "SecurityTest", [s])]', 'V.app(["tests/SecurityTest.java"], "SecurityTest", [s]), V.app(["tests/SavedTest.java"], "SavedTest", [s])]')
        else:
            s = s.replace('V.app("tests/security_test.dart", [s])]', 'V.app("tests/security_test.dart", [s]), V.app("tests/saved_test.dart", [s])]')
        s = s.replace("(12, 4, 6, 4, 6)", "(12, 4, 6, 4, 6, 12)")
        assert "SavedTest" in s or "saved_test" in s
        open(rt, "w", encoding="utf-8").write(s)
    return list(want) + ["tools/run_tests.py"]


def review_pr(name, write=True):
    """Review one pull request: the rubric findings, the edge tests in a sandbox, kind comments and a decision.
    Writes (or rewrites) its section in project/REVIEWS.md. Returns (findings, failing edge tests, decision)."""
    from tools.review import review, comment, decision
    author, title, base, new, tests = PRS[name]
    fs = review(new, S.test_file(tests) if tests else "")
    fails = []
    if name in EDGE_FOR:
        root = sandbox(name, tests=EDGE_FOR[name])   # the edge tests that fit this pull request's methods
        _, _, fails = run_tests(root, EDGE_FOR[name])
        fails = sorted(set(fails))
    dec = decision(fs, len(fails))
    lines = [f"## Pull request {name}: {title} (by {author})", ""]
    lines += [comment(f) for f in fs]
    lines += [f"- **bug** (edge test {t}) {EDGE_SAYS.get(t, t)}. Why: the tests in the pull request do not try this case. Suggestion: add this test to the pull request and make it pass." for t in fails]
    if not fs and not fails:
        lines += ["- **praise** Clear, small and tested. Why: easy to review and easy to undo. Suggestion: keep pull requests this size."]
    lines += ["", f"Decision: {dec}", ""]
    if write:
        os.makedirs(os.path.join(ROOT, "project"), exist_ok=True)
        path = os.path.join(ROOT, "project", "REVIEWS.md")
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else "# My code reviews (Level 12 Reviewer)\n\n"
        parts = re.split(r"(?m)^(?=## Pull request )", old)
        keep = [p for p in parts[1:] if not p.startswith(f"## Pull request {name}:")]
        body = parts[0] + "".join(sorted(keep + ["\n".join(lines) + "\n"]))
        open(path, "w", encoding="utf-8").write(body)
    return fs, fails, dec


def say(name, fs, fails, dec):
    sev = lambda s: sum(1 for f in fs if f[1] == s)
    return f"PR {name} review: {sev('blocker')} blockers, {sev('should')} should, {sev('nit')} nits, {len(fails)} edge tests fail -> {dec}"
