"""Level 17 Leader: lead a small team project to v3.1 (CareerByteCode internships).
You lead 3 practice teammates (their names and skills come from your set). Together you add tags to your Java app:
app/Tags.java (tag any saved item, find items by tag) on top of app/Store.java. Your teammates' pull requests live in lead/ and
every function here makes them again when a fresh copy (Colab) does not have them. Plain Python that runs your Java code."""
import json, os, re, shutil, subprocess, sys, tempfile
JAVA = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import shop20_data as V   # noqa: E402

FIRST = ["Asha", "Ravi", "Meena", "Karthik", "Divya", "Arjun", "Priya", "Vikram", "Nila", "Sanjay", "Kavya", "Rahul"]
SKILLS = ["store", "api", "tests", "docs"]
TASKS = [  # id, title, skill, points, waits for
    ("T1", "store: save tags for an item", "store", 3, []),
    ("T2", "api: addTag, tagsOf and find", "api", 3, ["T1"]),
    ("T3", "tests: 6 tag tests", "tests", 2, ["T2"]),
    ("T4", "docs: a Tags section in README.md", "docs", 1, ["T2"]),
    ("T5", "api: removeTag", "api", 2, ["T1"]),
    ("T6", "store: the same tag in any case", "store", 2, ["T1"]),
]
RULES = ["Small pull requests (under 150 lines)", "Every pull request has a test or says why not", "Review within one working day",
         "Kind comments: say why and suggest a fix", "Blocked for 2 hours? Say it in the standup chat", "main stays green: never merge on red"]
# The 3 pull requests and the tests, as files in lead/, and where each one goes when you merge it.
P1, P2, P3, PT = 'lead/TagStore.java', 'lead/Tags.java', 'lead/docs_tags.md', 'lead/TagsTest.java'
GOES = {P1: 'app/TagStore.java', P2: 'app/Tags.java', PT: 'tests/TagsTest.java'}
TAGSF = 'app/Tags.java'
PR1 = """import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;

/** Tags store (pull request 1 by {who}): save tags for any item in data/tags.txt (one line per item: item=tag1,tag2). */
public class TagStore {
    public static String path = "data/tags.txt";
    public static final int LIMIT = 10;

    public static Map<String, List<String>> load() {
        Map<String, List<String>> d = new TreeMap<>();
        Path p = Paths.get(path);
        if (!Files.exists(p)) {
            return d;
        }
        try {
            for (String line : Files.readAllLines(p)) {
                int eq = line.indexOf('=');
                if (eq < 0) {
                    continue;
                }
                List<String> tags = new ArrayList<>();
                for (String t : line.substring(eq + 1).split(",")) {
                    if (!t.isEmpty()) {
                        tags.add(t);
                    }
                }
                d.put(line.substring(0, eq), tags);
            }
        } catch (IOException e) {
            throw new IllegalStateException("cannot read " + path, e);
        }
        return d;
    }

    public static void save(Map<String, List<String>> d) {
        try {
            Path p = Paths.get(path);
            if (p.getParent() != null) {
                Files.createDirectories(p.getParent());
            }
            List<String> lines = new ArrayList<>();
            for (Map.Entry<String, List<String>> e : new TreeMap<>(d).entrySet()) {
                lines.add(e.getKey() + "=" + String.join(",", e.getValue()));
            }
            Path tmp = Paths.get(path + ".tmp");
            Files.write(tmp, lines);
            Files.move(tmp, p, StandardCopyOption.REPLACE_EXISTING);
        } catch (IOException e) {
            throw new IllegalStateException("cannot write " + path, e);
        }
    }

    public static String norm(String tag) {
        String t = String.valueOf(tag).strip().replace(" ", "-").replace(",", "-");
        return t.length() > 30 ? t.substring(0, 30) : t;
    }
}
"""
PR2 = """import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.List;
import java.util.Map;

/** API (pull request 2 by {who}): addTag, tagsOf, removeTag and find. */
public class Tags {
    public static List<String> addTag(Object item, String tag) {
        String t = TagStore.norm(tag);
        if (t.isEmpty()) {
            throw new IllegalArgumentException("empty tag");
        }
        Map<String, List<String>> d = TagStore.load();
        List<String> tags = d.computeIfAbsent(String.valueOf(item), k -> new ArrayList<>());
        if (!tags.contains(t)) {
            tags.add(t);
        }
        TagStore.save(d);
        return sorted(tags);
    }

    public static List<String> tagsOf(Object item) {
        return sorted(TagStore.load().getOrDefault(String.valueOf(item), List.of()));
    }

    public static List<String> removeTag(Object item, String tag) {
        Map<String, List<String>> d = TagStore.load();
        try {
            d.get(String.valueOf(item)).remove(TagStore.norm(tag));
        } catch (Exception e) {
        }
        TagStore.save(d);
        return sorted(d.getOrDefault(String.valueOf(item), List.of()));
    }

    public static List<String> find(String tag) {
        String t = TagStore.norm(tag);
        List<String> out = new ArrayList<>();
        for (Map.Entry<String, List<String>> e : TagStore.load().entrySet()) {
            if (e.getValue().contains(t)) {
                out.add(e.getKey());
            }
        }
        Collections.sort(out);
        return out;
    }

    static List<String> sorted(Collection<String> c) {
        List<String> l = new ArrayList<>(c);
        Collections.sort(l);
        return l;
    }
}
"""
PR3 = """## Tags (pull request 3 by {who})
Tag any saved item and find items by tag (app/Tags.java):

    Tags.tagAdd(7, "Urgent");     // -> [urgent]
    Tags.tagsOf(7);               // -> [urgent]
    Tags.find("urgent");          // -> [7]

Tags are the same in any case ("Urgent" = "urgent"), at most 10 per item.
"""
TESTS = """import java.nio.file.Files;
import java.util.List;
import java.util.Objects;

/** 6 tag tests (written by {who}, Level 17 team project). Run: python day-08/merge.py */
public class TagsTest {
    static int passed = 0;
    static int total = 0;

    interface Body {
        void run() throws Exception;
    }

    static void test(String name, Body b) {
        total++;
        String old = TagStore.path;
        try {
            TagStore.path = Files.createTempDirectory("tags").resolve("tags.txt").toString();
            b.run();
            passed++;
            System.out.println("PASS " + name);
        } catch (Throwable e) {
            System.out.println("FAIL " + name + ": " + e.getMessage());
        } finally {
            TagStore.path = old;
        }
    }

    static void eq(Object got, Object want) {
        if (!Objects.equals(got, want)) {
            throw new AssertionError("got " + got + ", want " + want);
        }
    }

    static void raises(Body b) throws Exception {
        try {
            b.run();
        } catch (IllegalArgumentException e) {
            return;
        }
        throw new AssertionError("no IllegalArgumentException");
    }

    public static void main(String[] args) {
        test("add and read", () -> { eq(Tags.addTag(1, "Urgent"), List.of("urgent")); eq(Tags.tagsOf(1), List.of("urgent")); });
        test("same tag in any case", () -> { Tags.addTag(1, "Python"); Tags.addTag(1, "python "); eq(Tags.tagsOf(1), List.of("python")); });
        test("find", () -> { Tags.addTag(1, "red"); Tags.addTag(2, "red"); Tags.addTag(3, "blue"); eq(Tags.find("RED"), List.of("1", "2")); });
        test("remove", () -> { Tags.addTag(1, "a"); Tags.addTag(1, "b"); eq(Tags.removeTag(1, "A"), List.of("b")); eq(Tags.removeTag(9, "x"), List.of()); });
        test("limit", () -> { for (int i = 0; i < 10; i++) { Tags.addTag(1, "t" + i); } raises(() -> Tags.addTag(1, "one-more")); });
        test("empty tag", () -> raises(() -> Tags.addTag(1, "   ")));
        System.out.println("passed=" + passed);
        System.out.println("total=" + total);
    }
}
"""
PR1_FIX = (
        'String.valueOf(tag).strip().replace(" ", "-")',
        'String.valueOf(tag).strip().toLowerCase(Locale.ROOT).replace(" ", "-")'
    )
PR2_FIX = [
        (
            '        if (!tags.contains(t)) {\n            tags.add(t);',
            '        if (!tags.contains(t)) {\n            if (tags.size() >= TagStore.LIMIT) {\n                throw new IllegalArgumentException("at most 10 tags");\n            }\n            tags.add(t);'
        ),
        (
            '        try {\n            d.get(String.valueOf(item)).remove(TagStore.norm(tag));\n        } catch (Exception e) {\n        }',
            '        List<String> tags = d.get(String.valueOf(item));\n        if (tags != null) {\n            tags.remove(TagStore.norm(tag));\n        }'
        )
    ]
PR3_FIX = (
        '    Tags.tagAdd(7, "Urgent");     // -> [urgent]',
        '    Tags.addTag(7, "Urgent");     // -> [urgent]'
    )
LIMIT_WORD = 'TagStore.LIMIT'   # in app/Tags.java once the limit is in
CATCH_ALL = 'catch (Exception e)'
def team(s):
    """Your 3 teammates for set s: name, strong skill, second skill."""
    out = []
    three = ["store", "api", "tests"]
    for k in range(3):
        out.append({"name": FIRST[(s * 5 + k * 7) % 12], "skill": three[(s + k) % 3], "also": "docs" if k == s % 3 else three[(s + k + 1) % 3]})
    return out


def assign(s):
    """Each task goes to the person whose strong skill matches, with the lowest load; nobody matches = you (the lead)."""
    people = team(s) + [{"name": "You", "skill": "lead", "also": ""}]
    load = {p["name"]: 0 for p in people}
    out = []
    for tid, title, skill, pts, deps in TASKS:
        fit = [p for p in people if p["skill"] == skill] or [p for p in people if p["also"] == skill] or people
        who = min(fit, key=lambda p: (load[p["name"]], p["name"]))
        load[who["name"]] += pts
        out.append({"id": tid, "title": title, "skill": skill, "points": pts, "waits": deps, "owner": who["name"], "match": who["skill"] == skill})
    return out, load


def blocker(s):
    """The teammate who owns T2 (the API) waits for T1 (the store) and is blocked by a failing check."""
    a, _ = assign(s)
    by = {t["id"]: t["owner"] for t in a}
    return by["T2"], by["T1"]




def prs(s):
    """The 3 pull requests of your teammates for set s (as they first sent them) + their tests."""
    a, _ = assign(s)
    by = {t["id"]: t["owner"] for t in a}
    return {P1: PR1.replace("{who}", by["T1"]), P2: PR2.replace("{who}", by["T2"]),
            P3: PR3.replace("{who}", by["T4"]), PT: TESTS.replace("{who}", by["T3"])}


def ensure(s):
    """Makes lead/ again in a fresh copy (Colab): the pull requests, the standup chat and the team log."""
    os.makedirs("lead", exist_ok=True)
    for p, body in prs(s).items():
        if not os.path.exists(p):
            open(p, "w", encoding="utf-8").write(body)
    if not os.path.exists("lead/standup.txt"):
        open("lead/standup.txt", "w", encoding="utf-8").write(standup_text(s))
    if not os.path.exists("lead/log.json"):
        open("lead/log.json", "w", encoding="utf-8").write(json.dumps(log(s), indent=1))


def standup_text(s):
    t = team(s); b, store = blocker(s)
    lines = []
    for p in t:
        if p["name"] == b:
            lines.append(f"{p['name']}: yesterday: started the API. today: addTag. blocked: the store check fails, \"Python\" and \"python\" become 2 tags (waiting for {store}).")
        else:
            lines.append(f"{p['name']}: yesterday: read the task. today: my part of the tags feature. blocked: no.")
    return "\n".join(lines) + "\n"


def _run(cmd, cwd):
    env = dict(os.environ); env.pop("JAVA_TOOL_OPTIONS", None); env.pop("_JAVA_OPTIONS", None)
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=180, env=env)
    if r.returncode != 0:
        print(r.stdout.strip()); print(r.stderr.strip())
        sys.exit("The store code did not run: fix the line named above, then run again.")
    return r.stdout.split()


def store_checks(src):
    """3 quick checks of the store part (pull request 1), run in a scratch folder with your Java compiler."""
    d = tempfile.mkdtemp(prefix="store-")
    try:
        if JAVA:
            open(os.path.join(d, "TagStore.java"), "w", encoding="utf-8").write(src)
            open(os.path.join(d, "NormCheck.java"), "w", encoding="utf-8").write(
                "public class NormCheck {\n    public static void main(String[] a) {\n"
                "        System.out.println(TagStore.norm(\"Python \").equals(TagStore.norm(\"python\")));\n"
                "        System.out.println(TagStore.norm(\"big sale\").equals(\"big-sale\"));\n"
                "        System.out.println(TagStore.norm(\"x\".repeat(50)).length() == 30);\n    }\n}\n")
            if not shutil.which("javac"):
                sys.exit("No JDK found: open the repo in GitHub Codespaces or install JDK 17+, then run again.")
            _run(["javac", "--release", "17", "-encoding", "UTF-8", "-d", "out", "TagStore.java", "NormCheck.java"], d)
            got = _run(["java", "-cp", "out", "NormCheck"], d)
        else:
            open(os.path.join(d, "tag_store.dart"), "w", encoding="utf-8").write(src)
            open(os.path.join(d, "norm_check.dart"), "w", encoding="utf-8").write(
                "import 'tag_store.dart';\n\nvoid main() {\n  print(norm('Python ') == norm('python'));\n"
                "  print(norm('big sale') == 'big-sale');\n  print(norm('x' * 50).length == 30);\n}\n")
            exe = shutil.which("dart")
            if not exe:
                sys.exit("No Dart SDK found: open the repo in GitHub Codespaces or install Dart (https://dart.dev/get-dart), then run again.")
            got = _run([exe, "--disable-analytics", "run", "norm_check.dart"], d)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    names = ["same tag in any case", "spaces become -", "at most 30 letters"]
    return [(n, g == "true") for n, g in zip(names, got)]


def review_texts(p1, p2, p3):
    """Your review of the 3 pull requests from their text: (file, comments, decision)."""
    out = []
    c1 = [] if all(ok for _, ok in store_checks(p1)) else ["norm(): 'Python' and 'python' become 2 tags; add toLowerCase() so a tag is the same in any case."]
    out.append((P1, c1, "approve" if not c1 else "request changes"))
    c2 = []
    if LIMIT_WORD not in p2:
        c2.append(f"addTag(): no limit, one item could get 1000 tags; stop at {LIMIT_WORD} (10) with an error.")
    if CATCH_ALL in p2:
        c2.append(f"removeTag(): an empty {CATCH_ALL} hides every error; check for a missing item instead.")
    out.append((P2, c2, "approve" if not c2 else "request changes"))
    c3 = ["The example calls tagAdd(), the function is addTag(); a reader who copies it gets an error."] if "tagAdd(" in p3 else []
    out.append((P3, c3, "approve" if not c3 else "request changes"))
    return out


def unblock(s):
    """Day 6: the store fix you made with its author (a fresh copy makes it again)."""
    ensure(s)
    t = open(P1, encoding="utf-8").read()
    if PR1_FIX[0] in t:
        open(P1, "w", encoding="utf-8").write(t.replace(*PR1_FIX))


def review(s):
    """Your review of the 3 pull requests as they are now in lead/."""
    ensure(s)
    r = lambda f: open(f, encoding="utf-8").read()
    return review_texts(r(P1), r(P2), r(P3))


def first_review(s):
    """The review you wrote on day 7 (after the day 6 unblock), the same on every copy."""
    p = prs(s)
    return review_texts(p[P1].replace(*PR1_FIX), p[P2], p[P3])


def fix_prs(s):
    """The authors push their fixes after your review (the same fixes every real team would make)."""
    ensure(s)
    for p, pairs in ((P1, [PR1_FIX]), (P2, PR2_FIX), (P3, [PR3_FIX])):
        t = open(p, encoding="utf-8").read()
        for a, b in pairs:
            t = t.replace(a, b)
        open(p, "w", encoding="utf-8").write(t)


def merge(s):
    """Merges in the order the tasks wait for each other: store, api, docs, then the tests. Returns the order."""
    fix_prs(s)
    for src, dst in GOES.items():
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
    readme = open("README.md", encoding="utf-8").read() if os.path.exists("README.md") else ""
    if "## Tags" not in readme:
        open("README.md", "w", encoding="utf-8").write(readme.rstrip() + "\n\n" + open(P3, encoding="utf-8").read())
    return ["store", "api", "docs"]


def run_tags_tests(s=None):
    """(passed, ran, output) of the 6 tag tests, run with your Java app code."""
    if s is None:
        try:
            s = int(open("my_set.txt").read().strip())
        except (OSError, ValueError):
            s = 1
    got = V.app(["tests/TagsTest.java"], "TagsTest", [s])
    passed = sum(1 for l in got if l.startswith("PASS"))
    ran = passed + sum(1 for l in got if l.startswith("FAIL"))
    return passed, ran, "\n".join(got)


def risks(s):
    a, load = assign(s)
    top = max(load, key=lambda k: (load[k], k)); b, store = blocker(s)
    return [(f"{store} owns the store (T1) and 4 tasks wait for it", store, "T1 first; pair on it on day 1 if it slips"),
            (f"{top} has the most points ({load[top]})", top, "move one small task if they fall behind"),
            ("Only one person knows the store code", "You", "the code tour in docs/ONBOARDING.md + a second reviewer"),
            ("A merge on a red build breaks main for everyone", "You", "rule 6: never merge on red; CI must pass first")]


def burndown(s):
    """Day by day: each person does up to 3 points a day, a task starts only when the task it waits for is done."""
    a, _ = assign(s)
    left = {t["id"]: t["points"] for t in a}; done = set(); days = []
    total = sum(left.values()); rest = total
    for day in range(1, 11):
        cap = {}
        finished = []
        for t in a:
            if t["id"] in done or any(w not in done for w in t["waits"]):
                continue
            c = cap.get(t["owner"], 3)
            use = min(c, left[t["id"]])
            left[t["id"]] -= use; cap[t["owner"]] = c - use; rest -= use
            if left[t["id"]] == 0:
                finished.append(t["id"])
        done.update(finished)
        days.append(rest)
        if rest == 0:
            break
    return total, days


def log(s):
    """The team log of the 3 pull requests: hours from the start of the week (opened, first review, merged)."""
    out = []
    for k, name in enumerate(["store", "api", "docs"]):
        o = 2 + k * 9 + (s % 3); r = o + 2 + ((s + k) % 5); m = r + 3 + ((s * 2 + k) % 4)
        out.append({"pr": name, "opened": o, "first_review": r, "merged": m})
    return out


def median(xs):
    xs = sorted(xs); n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def onboarding_steps():
    return [("Read the README", "README.md"), ("See what changed in each level", "CHANGELOG.md"), ("Start the app", "app/Serve.java"),
            ("The routes", "openapi.json"), ("Where data is kept", "app/Store.java"), ("The tags feature", "app/Tags.java"),
            ("Run the tag tests", "tests/TagsTest.java"), ("The security rules", "SECURITY.md")]
