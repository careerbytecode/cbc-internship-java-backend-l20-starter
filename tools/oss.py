"""Level 19 Open-source Contributor: your first open-source contribution, step by step (CareerByteCode internships).
A practice open-source project, textkit (a tiny Java text helper library), lives in oss/textkit/ with its own
CONTRIBUTING.md, issues and a maintainer who reviews your pull request. Your set decides which issue is yours. Every
function here makes the project again when a fresh copy (Colab) does not have it. Plain Python that runs your Java code."""
import json, os, re, shutil, subprocess, sys, tempfile

JAVA = True
PROJ = "oss/textkit"
LIBF = 'src/TextKit.java'     # the library
TESTF = 'test/TextKitTest.java'   # its tests
MAXLEN = 120     # CONTRIBUTING rule 4: the longest line allowed
LIB = """/**
 * textkit: tiny text helpers (MIT licence).
 * Contributions welcome: read CONTRIBUTING.md first.
 */
public final class TextKit {
    private TextKit() {
    }

    /** Lower case, letters and digits joined by single dashes. */
    public static String slugify(String text) {
        String s = text.toLowerCase(java.util.Locale.ROOT).replaceAll("[^a-z0-9]", "-");
        return s.replaceAll("^-+|-+$", "");
    }

    /** How many words are in the text. */
    public static int wordCount(String text) {
        return text.split(" ").length;
    }

    /** Cut the text to at most limit characters, ending with ... when it was cut. */
    public static String truncate(String text, int limit) {
        if (text.length() <= limit) {
            return text;
        }
        return text.substring(0, limit) + "...";
    }

    /** Every word starts with a capital letter. */
    public static String titleCase(String text) {
        StringBuilder b = new StringBuilder();
        for (String w : text.split(" ", -1)) {
            if (b.length() > 0) {
                b.append(' ');
            }
            b.append(w.isEmpty() ? w : w.substring(0, 1).toUpperCase() + w.substring(1));
        }
        return b.toString();
    }
}
"""
TESTS = """import java.util.Objects;

/** The textkit tests. Run: javac -d build src/TextKit.java test/TextKitTest.java && java -cp build TextKitTest */
public class TextKitTest {
    static int passed = 0;
    static int total = 0;

    interface Body {
        void run();
    }

    static void test(String name, Body b) {
        total++;
        try {
            b.run();
            passed++;
            System.out.println("PASS " + name);
        } catch (Throwable e) {
            System.out.println("FAIL " + name + ": " + e.getMessage());
        }
    }

    static void eq(Object got, Object want) {
        if (!Objects.equals(got, want)) {
            throw new AssertionError("got " + got + ", want " + want);
        }
    }

    static void yes(boolean ok) {
        if (!ok) {
            throw new AssertionError("not true");
        }
    }

    public static void main(String[] args) {
        test("slugify simple", () -> eq(TextKit.slugify("Hello World"), "hello-world"));
        test("slugify strip", () -> eq(TextKit.slugify("  Hi! "), "hi"));
        test("wordCount simple", () -> eq(TextKit.wordCount("one two three"), 3));
        test("wordCount one", () -> eq(TextKit.wordCount("hello"), 1));
        test("truncate short", () -> eq(TextKit.truncate("short", 10), "short"));
        test("truncate cut marked", () -> yes(TextKit.truncate("a long sentence", 6).endsWith("...")));
        test("titleCase", () -> eq(TextKit.titleCase("good first issue"), "Good First Issue"));
        test("titleCase one", () -> eq(TextKit.titleCase("x"), "X"));
        // new tests go above this line
        System.out.println("tests: " + passed + " of " + total + " pass");
    }
}
"""
CONTRIBUTING = """# Contributing to textkit

Thank you for helping! Please follow these 6 rules:

1. Ask on the issue before you start, so two people do not fix the same thing.
2. One pull request fixes one issue. Branch name: fix/<issue number>-<one word>.
3. First add a test that fails because of the bug, then fix the code.
4. Style: lines of at most 120 characters, no spaces at the end of a line, every function has a doc comment (/** ... */ just above it).
5. Commit message: `fix(<function>): <what changed>` in at most 72 characters, then `Closes #<issue>`.
6. Add one line under `## Unreleased` in CHANGELOG.md.

Be kind: see CODE_OF_CONDUCT.md.
"""
CONDUCT = "# Code of conduct\n\nBe kind, assume good intent, no insults, no harassment. Maintainers may remove comments that break this.\n"
CHANGELOG = "# Changelog\n\n## Unreleased\n\n## 1.0.0\n- slugify, wordCount, truncate, titleCase\n"
LICENSE = ("MIT License\n\nCopyright (c) 2025 textkit contributors\n\nPermission is hereby granted, free of charge, to any person obtaining a copy "
           "of this software, to deal in it without restriction. THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND.\n")
ISSUES = [
    {"no": 11, "title": "slugify('a  b') gives 'a--b' (double dash)", "labels": ["bug", "good first issue"], "func": "slugify", "taken": False},
    {"no": 12, "title": "wordCount counts empty words when there are 2 spaces", "labels": ["bug", "good first issue"], "func": "wordCount", "taken": False},
    {"no": 13, "title": "truncate gives a text longer than the limit", "labels": ["bug", "good first issue"], "func": "truncate", "taken": False},
    {"no": 9, "title": "Add a function to count sentences", "labels": ["feature"], "func": "", "taken": False},
    {"no": 7, "title": "Translate the README to Spanish", "labels": ["docs"], "func": "", "taken": True},
    {"no": 4, "title": "Rewrite textkit in Rust", "labels": ["discussion"], "func": "", "taken": False},
]
# [issue no] -> (failing test line, buggy line, fixed line, doc comment with an example, changelog line)
FIX = {
    11: (
        '        test("slugify double space", () -> eq(TextKit.slugify("a  b"), "a-b"));   // #11\n',
        'replaceAll("[^a-z0-9]", "-");',
        'replaceAll("[^a-z0-9]+", "-");',
        '    /**\n     * Lower case, letters and digits joined by single dashes.\n     * Example: TextKit.slugify("Good  First Issue!") == "good-first-issue"\n     */',
        '- slugify: several spaces or signs in a row give one dash (#11)',
    ),
    12: (
        '        test("wordCount double space", () -> eq(TextKit.wordCount("one  two"), 2));   // #12\n',
        '        return text.split(" ").length;',
        '        return text.isBlank() ? 0 : text.strip().split("\\\\s+").length;',
        '    /**\n     * How many words are in the text.\n     * Example: TextKit.wordCount("one  two   three") == 3\n     */',
        '- wordCount: extra spaces no longer count as words (#12)',
    ),
    13: (
        '        test("truncate within limit", () -> yes(TextKit.truncate("a long sentence", 6).length() <= 6));   // #13\n',
        '        return text.substring(0, limit) + "...";',
        '        return text.substring(0, Math.max(0, limit - 3)) + "...";',
        '    /**\n     * Cut the text to at most limit characters, ending with ... when it was cut.\n     * Example: TextKit.truncate("a long sentence here", 9) == "a long..."\n     */',
        '- truncate: the result is never longer than the limit (#13)',
    ),
}
DOC_BEFORE = {
    11: '    /** Lower case, letters and digits joined by single dashes. */',
    12: '    /** How many words are in the text. */',
    13: '    /** Cut the text to at most limit characters, ending with ... when it was cut. */',
}


def my_issue(s):
    return [11, 12, 13][s % 3]


def ensure(s):
    """Makes oss/textkit again in a fresh copy (Colab): the library, its tests, CONTRIBUTING.md, issues and licence."""
    files = {LIBF: LIB, TESTF: TESTS, "CONTRIBUTING.md": CONTRIBUTING, "CODE_OF_CONDUCT.md": CONDUCT,
             "CHANGELOG.md": CHANGELOG, "LICENSE": LICENSE, "ISSUES.json": json.dumps(ISSUES, indent=1)}
    for f, body in files.items():
        p = os.path.join(PROJ, f)
        if not os.path.exists(p):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "w", encoding="utf-8").write(body)


def functions():
    """The public functions of textkit, read from its source."""
    src = open(os.path.join(PROJ, LIBF), encoding="utf-8").read()
    pat = r"^    public static \w+ (\w+)\(" if JAVA else r"^\w+ (\w+)\("
    return re.findall(pat, src, re.M)


def _run(cmd, cwd):
    env = dict(os.environ); env.pop("JAVA_TOOL_OPTIONS", None); env.pop("_JAVA_OPTIONS", None)
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=300, env=env)


def _tool(name):
    exe = shutil.which(name)
    if not exe:
        sys.exit(f"No {'JDK' if JAVA else 'Dart SDK'} found: open the repo in GitHub Codespaces, then run again.")
    return exe


def _program(main_src, main_name):
    """Compiles and runs textkit with one extra main file (the tests or the doc examples). Returns its output lines."""
    if JAVA:
        out = tempfile.mkdtemp(prefix="textkit-")
        try:
            extra = os.path.join(out, main_name + ".java")
            open(extra, "w", encoding="utf-8").write(main_src)
            c = _run([_tool("javac"), "--release", "17", "-encoding", "UTF-8", "-d", out, LIBF, extra], PROJ)
            if c.returncode:
                print(c.stderr.strip()); sys.exit("textkit does not compile: fix the line named above, then run again.")
            return _run([_tool("java"), "-cp", out, main_name], PROJ).stdout.splitlines()
        finally:
            shutil.rmtree(out, ignore_errors=True)
    extra = os.path.join(PROJ, "test", main_name + ".dart")
    open(extra, "w", encoding="utf-8").write(main_src)
    try:
        r = _run([_tool("dart"), "--disable-analytics", "run", os.path.relpath(extra, PROJ)], PROJ)
        if r.returncode:
            print(r.stdout.strip()); print(r.stderr.strip()); sys.exit("textkit stopped with an error: fix the line named above, then run again.")
        return r.stdout.splitlines()
    finally:
        if main_name != "textkit_test":
            os.remove(extra)


def run_tests():
    """[passed, ran] of the textkit tests."""
    src = open(os.path.join(PROJ, TESTF), encoding="utf-8").read()
    got = _program(src, "TextKitTest" if JAVA else "textkit_test")
    m = re.search(r"tests: (\d+) of (\d+) pass", "\n".join(got))
    return (int(m[1]), int(m[2])) if m else (0, 0)


def edit(path, old, new):
    p = os.path.join(PROJ, path)
    t = open(p, encoding="utf-8").read()
    if old in t:
        open(p, "w", encoding="utf-8").write(t.replace(old, new, 1))
        return True
    return False


MARK = "    // new tests go above this line\n" if JAVA else "  // new tests go above this line\n"


def add_test(s):
    """Step 3 of CONTRIBUTING: the test that fails because of the bug (added once)."""
    ensure(s)
    t = FIX[my_issue(s)][0]
    p = os.path.join(PROJ, TESTF)
    body = open(p, encoding="utf-8").read()
    if t not in body:
        open(p, "w", encoding="utf-8").write(body.replace(MARK, t + MARK, 1))


def apply_fix(s):
    add_test(s)
    _, bad, good, _, _ = FIX[my_issue(s)]
    edit(LIBF, bad, good)


def lint():
    """CONTRIBUTING rule 4: [(file, line, problem)]."""
    out = []
    for f in (LIBF, TESTF):
        lines = open(os.path.join(PROJ, f), encoding="utf-8").read().split("\n")
        for i, l in enumerate(lines, 1):
            if len(l) > MAXLEN:
                out.append((f, i, f"longer than {MAXLEN} characters"))
            if l != l.rstrip():
                out.append((f, i, "spaces at the end"))
        if f == LIBF:
            for i, l in enumerate(lines):
                fn = l.startswith("    public static ") if JAVA else re.match(r"^\w+ \w+\(", l)
                doc = i > 0 and (lines[i - 1].strip().endswith("*/") if JAVA else lines[i - 1].startswith("///"))
                if fn and not doc:
                    out.append((f, i + 1, "no doc comment"))
    return out


def commit_message(s):
    no = my_issue(s); func = [i["func"] for i in ISSUES if i["no"] == no][0]
    what = {11: "join signs and spaces with one dash", 12: "ignore extra spaces between words", 13: "keep the result within the limit"}[no]
    return f"fix({func}): {what}", f"Closes #{no}"


def check_commit(subject, footer):
    return [("type(scope): text", bool(re.match(r"^fix\([A-Za-z_]+\): \S", subject))), ("at most 72 characters", len(subject) <= 72),
            ("closes the issue", re.fullmatch(r"Closes #\d+", footer) is not None), ("no full stop at the end", not subject.endswith("."))]


def branch_word(func):
    """wordCount -> word-count (branch names are lower case with dashes)."""
    return re.sub(r"(?<!^)(?=[A-Z])", "-", func).lower()


def maintainer_review(s):
    """What the maintainer asks for after reading your pull request (from the files as they are now)."""
    no = my_issue(s); asks = []
    lib = open(os.path.join(PROJ, LIBF), encoding="utf-8").read()
    if "Example: " not in lib:
        asks.append("Please add a short example to the doc comment (Example: ...), so the fix is documented.")
    ch = open(os.path.join(PROJ, "CHANGELOG.md"), encoding="utf-8").read()
    if f"(#{no})" not in ch:
        asks.append("Please add a line under ## Unreleased in CHANGELOG.md (rule 6).")
    return asks


def answer_review(s):
    no = my_issue(s)
    if FIX[no][3] not in open(os.path.join(PROJ, LIBF), encoding="utf-8").read():   # once: the new comment starts like the old one
        edit(LIBF, DOC_BEFORE[no], FIX[no][3])
    if FIX[no][4] not in open(os.path.join(PROJ, "CHANGELOG.md"), encoding="utf-8").read():
        edit("CHANGELOG.md", "## Unreleased\n", "## Unreleased\n" + FIX[no][4] + "\n")


def examples():
    """Every 'Example: call == result' line in the doc comments of textkit."""
    src = open(os.path.join(PROJ, LIBF), encoding="utf-8").read()
    return [m.strip() for m in re.findall(r"Example: (.+ == .+)$", src, re.M)]


def doctest_run():
    """Runs every doc example as a check (docs that run). Returns (passed, failed)."""
    ex = examples()
    if not ex:
        return 0, 0
    if JAVA:
        body = "".join(f"        System.out.println(java.util.Objects.equals({a}, {b}));\n" for a, b in (e.split(" == ", 1) for e in ex))
        got = _program("public class DocCheck {\n    public static void main(String[] args) {\n" + body + "    }\n}\n", "DocCheck")
    else:
        body = "".join(f"  print({a} == {b});\n" for a, b in (e.split(" == ", 1) for e in ex))
        got = _program("import '../lib/textkit.dart';\n\nvoid main() {\n" + body + "}\n", "doc_check")
    passed = sum(1 for g in got if g.strip() == "true")
    return passed, len(ex) - passed


def outside_packages():
    """Code your app uses from outside: Python packages of the tools + Java packages of the app."""
    import ast
    std = set(sys.stdlib_module_names)
    own = {"app", "tools", "tests", "partner", "site", "migrations", "deploy", "team", "lib", "bin"} | {f[:-3] for f in os.listdir(".") if f.endswith(".py")}
    out = set()
    for root, ds, fs in os.walk("."):
        ds[:] = [d for d in ds if d not in ("oss", ".git", "__pycache__", "build", ".dart_tool") and not d.startswith("day-")]
        for f in fs:
            p = os.path.join(root, f)
            src = open(p, encoding="utf-8", errors="ignore").read()
            if f.endswith(".py"):
                for n in ast.walk(ast.parse(src)):
                    mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module] if isinstance(n, ast.ImportFrom) and n.module and not n.level else []
                    out |= {m.split(".")[0] for m in mods if m.split(".")[0] not in std and m.split(".")[0] not in own}
            elif JAVA and f.endswith(".java"):
                out |= {m for m in re.findall(r"^import (?:static )?([\w.]+)\.\w+;", src, re.M) if not m.startswith(("java.", "javax."))}
            elif not JAVA and f.endswith(".dart"):
                out |= {m for m in re.findall(r"^import 'package:(\w+)/", src, re.M)}
    return sorted(out)


GOOD_FIRST = [("Has a CONTRIBUTING file", "the project tells you how to help"), ("Issues labelled good first issue", "maintainers want newcomers"),
              ("A commit in the last 30 days", "someone will see your pull request"), ("Maintainers answer issues within a week", "you will not wait for months"),
              ("Tests run in CI", "you can prove your fix works"), ("A licence file (MIT, Apache 2.0, BSD)", "you may use and share the code")]
