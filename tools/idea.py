"""Level 15 Innovator: your own idea, built into your app. People get an answer from your app but cannot see what would
change it. The idea: "Try other values" (what-if): keep the input, change ONE field to other values, and show which answers
change; without a field, rank the fields by how often they change the answer. The feature itself is Java (app/FWhatIf.java);
this file talks to your running server like a user. CareerByteCode Team."""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
JAVA = True
FEATURE = "app/FWhatIf.java"
NAMES = ["Asha", "Ravi", "Meena", "Arjun", "Divya", "Karthik", "Priya", "Sanjay", "Lakshmi", "Vikram"]
PAINS = [("what", "I got an answer, but I do not know what to change to get a better one"),
         ("why", "I want to know which part of my input matters most"),
         ("compare", "I want to compare two inputs side by side"),
         ("save", "I want to save answers I like"),
         ("share", "I want to send my answer to a friend")]
# (idea, pain it solves, reach = people a month out of 1000, impact 1-3, confidence 0.5-1, effort in days)
IDEAS = [("Try other values (what-if)", "what", 600, 3, 0.8, 3), ("Which field matters most (explain)", "why", 500, 2, 0.8, 2),
         ("Compare two inputs", "compare", 300, 2, 0.7, 3), ("Saved answers", "save", 250, 1, 0.9, 2),
         ("Share link", "share", 200, 1, 0.9, 1), ("Answer in Tamil and Hindi", "lang", 400, 2, 0.5, 8)]


def personas(set_no):
    """5 people who use your app (their pains differ per set, the 'what' pain shows up 3 or 4 times)."""
    out = []
    for k in range(5):
        name = NAMES[(set_no + k * 3) % len(NAMES)]
        pains = ["what"] if (k + set_no) % 5 != 0 or k == 0 else []
        pains.append(PAINS[1 + (set_no + k) % 4][0])
        out.append((name, pains))
    return out


def rice(reach, impact, conf, effort):
    return round(reach * impact * conf / effort)


def scored():
    return sorted(((rice(r, i, c, e), n, p) for n, p, r, i, c, e in IDEAS), reverse=True)


def title():
    s = open(os.path.join(ROOT, "app/Core.java"), encoding="utf-8").read()
    return re.search(r'TITLE = "([^"]+)"' if JAVA else r"title = '([^']+)'", s)[1]


def fields():
    """The input fields of your app, in the order app/Core.java lists them."""
    s = open(os.path.join(ROOT, "app/Core.java"), encoding="utf-8").read()
    return re.findall(r'FIELDS\.put\("(\w+)"' if JAVA else r"^\s+'(\w+)': \{'type'", s, re.M)


def pick_field(set_no):
    """The field your set explores first."""
    fs = fields()
    return fs[set_no % len(fs)]


def practice(n=50):
    """n real answers of your app (the practice data your server measures with): [(input, output)]."""
    from tools import perfkit as P
    P.ensure()
    out = []
    with open(os.path.join(P.PERF, "answers.jsonl"), encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line); out.append((r["input"], r["output"]))
            if len(out) >= n:
                break
    return out


def values_for(field, n=5, base=None, rows=200):
    """n values of one field that real people used (the practice answers), spread out, not the one you have."""
    seen = []
    for x, _o in practice(rows):
        v = x.get(field)
        if v is not None and v != base and v not in seen:
            seen.append(v)
    if seen and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in seen):
        seen.sort()
    if len(seen) > n:
        seen = [seen[round(i * (len(seen) - 1) / (n - 1))] for i in range(n)]
    return seen[:n]


class Server:
    """Your real server on a copy of the practice data: with Server() as s: s.post(path, body)."""
    def __enter__(self):
        from tools import seckit as S
        self.S = S; self.p, self.base, self.key = S.start("idea")
        return self

    def __exit__(self, *a):
        self.S.stop(self.p)

    def post(self, path, body, key=True):
        st, text, _h = self.S.call(self.base, "POST", path, body if isinstance(body, str) else json.dumps(body), self.key if key else None)
        try:
            return st, json.loads(text)
        except ValueError:
            return st, text


def proto(s, x, field, n=5):
    """The prototype (before the feature exists): the same input with other values of one field, all in ONE call to
    POST /api/batch. Returns (answer now, [(value, answer, changed)])."""
    vals = values_for(field, n, base=x.get(field))
    st, r = s.post("/api/batch", [x] + [{**x, field: v} for v in vals])
    assert st == 200, (st, r)
    base = r["results"][0]
    tries = [(v, o, o.get("label") != base.get("label")) for v, o in zip(vals, r["results"][1:])]
    return base, tries


def install():
    """Put the feature in the app's route list once (app/V2.java): your own idea becomes route 17."""
    p = os.path.join(ROOT, "app/V2.java"); s = open(p, encoding="utf-8").read()
    if 'FWhatIf' not in s:
        for a, b in [('new FReady());', 'new FReady(), new FWhatIf());   // v2.9: your own idea (Level 15)')]:
            assert a in s, a
            s = s.replace(a, b, 1)
        open(p, "w", encoding="utf-8").write(s)
    return "app/V2.java"


def whatif(s, x, field, limit=5):
    """The feature: POST /api/whatif. Returns (status, answer now, [(value, answer, changed)])."""
    st, r = s.post("/api/whatif", {"input": x, "field": field, "limit": limit})
    if st != 200:
        return st, None, []
    return st, r["answer"], [(t["value"], t["answer"], t["changed"]) for t in r["tries"]]


def explain(s, x, limit=5):
    """[(field, changes, tries)] from POST /api/whatif without a field: the field that changes the answer most first."""
    st, r = s.post("/api/whatif", {"input": x, "limit": limit})
    return [(t["field"], t["changes"], t["tries"]) for t in r["rank"]] if st == 200 else []


def bad_bodies(x, f):
    """50 bad requests for POST /api/whatif: broken JSON, wrong types, missing parts, bad limits."""
    BAD = ["", "null", "[]", "{", "1", '"x"', json.dumps({"field": f}), json.dumps({"input": {}, "field": f}), json.dumps({"input": x, "field": 5}),
           json.dumps({"input": x, "field": f, "limit": 0}), json.dumps({"input": x, "field": f, "limit": 11}), json.dumps({"input": x, "field": f, "limit": "5"}),
           json.dumps({"input": x, "field": f, "limit": True}), json.dumps({"input": [x], "field": f}), json.dumps({"input": x, "field": [f]})]
    return [BAD[k % len(BAD)] if k < len(BAD) * 2 else json.dumps({"input": {kk: [v] for kk, v in x.items()}, "field": f}) for k in range(50)]


def bad_run(s, x, f):
    """(4xx answers, server errors) for the 50 bad bodies."""
    codes = [s.post("/api/whatif", b)[0] for b in bad_bodies(x, f)]
    return sum(1 for c in codes if 400 <= c < 500), sum(1 for c in codes if c >= 500 or c == 0)
