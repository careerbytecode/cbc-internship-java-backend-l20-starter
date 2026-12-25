"""Level 12 Reviewer: interview 3 is about YOUR app. This reads your own code and drafts 8 answers with real facts in them
(routes, Java files, tests, versions, what each level added). Usage: python tools/walk.py  (writes project/INTERVIEW3.md).
Then say every answer out loud in your own words. CareerByteCode Team."""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
JAVA = True


def facts():
    from tools import seckit as S
    p, base, key = S.start("walk")
    try:
        rs = S.routes(base)
    finally:
        S.stop(p)
    src = sorted(glob.glob(os.path.join(ROOT, "app" if JAVA else "lib", "*.java" if JAVA else "*.dart")))
    rt = open(os.path.join(ROOT, "tools", "run_tests.py"), encoding="utf-8").read()
    counts = re.search(r"zip\(parts, \(([\d, ]+)\)\)", rt)
    tests = sum(int(x) for x in counts[1].split(",")) if counts else 0
    tests += sum(len(re.findall(r"^\s+def test_", open(p, encoding="utf-8").read(), re.M)) for p in glob.glob(os.path.join(ROOT, "tests", "test_*.py")))
    ch = open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8").read() if os.path.exists(os.path.join(ROOT, "CHANGELOG.md")) else ""
    return {"routes": len(rs), "keyed": sum(1 for r in rs if r[2]), "files": len(src), "names": [os.path.basename(p).rsplit(".", 1)[0] for p in src],
            "tests": tests, "versions": re.findall(r"^## (v[0-9.]+)", ch, re.M)}


def write(path="project/INTERVIEW3.md"):
    f = facts()
    lang = "plain Java (JDK only, its own HTTP server)" if JAVA else "plain Dart (dart:io, its own HTTP server)"
    QA = [
        ("Walk me through your app in 2 minutes.", f"It is a small web app in {lang}: {f['routes']} routes ({f['keyed']} need a key), {f['files']} source files, a JSON-lines store, and {f['tests']} tests that run on every push."),
        ("How is the code organised?", f"{'app/' if JAVA else 'lib/'} holds one file per job ({', '.join(f['names'][:6])} and more); tools/ holds the scripts I run (bench, deploy, security checks, review); tests/ holds the tests."),
        ("How did the app grow?", f"Release by release: {', '.join(f['versions'][:6]) or 'see CHANGELOG.md'}. Each release has a changelog entry and a case study on my portfolio."),
        ("Tell me about a bug you found in review.", "In a teammate's pull request a limit check used > instead of >=, so a person could save one search too many. An edge test that saves exactly LIMIT searches and then one more found it."
         + (" The same pull request compared names with ==, which never matches a typed name in Java." if JAVA else " The same pull request matched people with startsWith, so Ann got Anna's searches.")),
        ("How do you review a pull request?", "I read the description, run its tests in a sandbox, add edge tests, run my 8-rule review tool, then write kind comments: blocker, should or nit, each with why and a suggestion."),
        ("How do you know your tests are good?", "Mutation testing: I change the code on purpose (a flipped comparison, a changed number) and check that a test fails. Two survivors showed me a missing test for the limit rule."),
        ("How is the app kept safe?", "A JSON body with a key twice gets 400, typed HTML is escaped, 5 security headers, a wrong-key lockout, no inputs for strangers, and 8 security checks in GitHub Actions on every push."),
        ("What would you improve next?", "Move the JSON-lines store to a real database when there are many writers, and add a review bot that comments the rubric findings on every pull request."),
    ]
    lines = ["# Interview 3 (Level 12 Reviewer): my own app", "", "Drafted from my code by tools/walk.py. I say each answer out loud in my own words.", ""]
    for i, (q, a) in enumerate(QA, 1):
        lines += [f"## {i}. {q}", a, ""]
    os.makedirs(os.path.join(ROOT, os.path.dirname(path)), exist_ok=True)
    open(os.path.join(ROOT, path), "w", encoding="utf-8").write("\n".join(lines))
    return f, QA


if __name__ == "__main__":
    f, QA = write()
    print(open(os.path.join(ROOT, "project/INTERVIEW3.md"), encoding="utf-8").read())
