"""Your security fixes as small, repeatable edits (Level 11 Guardian). Each one checks first, so running it twice changes
nothing, and a fresh copy of your repo gets every fix again. Usage: python tools/harden.py (applies all 3)."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _edit(rel, test, old, new):
    p = os.path.join(ROOT, rel); s = open(p, encoding="utf-8").read()
    if test in s:
        return False
    assert old in s, f"{rel}: the line to change was not found"
    open(p, "w", encoding="utf-8").write(s.replace(old, new, 1))
    return True


def dupkeys():
    """Day 3: a body with the same key twice is refused (400) instead of quietly keeping the last one (app/Json.java)."""
    return _edit("app/Json.java", "duplicate key", "ws(); String k = string(); ws(); expect(':'); m.put(k, value()); ws();",
                 "ws(); String k = string(); ws(); expect(':');\n"
                 "                if (m.containsKey(k)) throw new IllegalArgumentException(\"duplicate key \" + k);   // v2.5: never keep the last one quietly\n"
                 "                m.put(k, value()); ws();")


def secure():
    """Day 6: app/Secure.java on every answer: 5 headers, the wrong-key lockout, no inputs for strangers."""
    a = _edit("app/Web.java", "Secure.headers(ex)", '            ex.getResponseHeaders().set("X-Content-Type-Options", "nosniff");\n',
              '            ex.getResponseHeaders().set("X-Content-Type-Options", "nosniff");\n            Secure.headers(ex);   // v2.5: security headers on every answer\n')
    b = _edit("app/Web.java", "Secure.gate(ex, keyHash)", "        String m = ex.getRequestMethod(), p = ex.getRequestURI().getPath();\n",
              "        String m = ex.getRequestMethod(), p = ex.getRequestURI().getPath();\n"
              "        Reply locked = Secure.gate(ex, keyHash);   // v2.5: 10 wrong keys from one address = that address waits\n        if (locked != null) return locked;\n")
    c = _edit("app/Web.java", "Secure.noInputs(store.recent(10))", "Page.html(Core.TITLE, Core.FIELDS, store.recent(10))", "Page.html(Core.TITLE, Core.FIELDS, Secure.noInputs(store.recent(10)))")
    d = _edit("app/V2.java", "Secure.forStrangers", "        return f.handle(store, query(ex.getRequestURI().getRawQuery()), headers, body);\n",
              "        return Secure.forStrangers(f, ex, keyHash, f.handle(store, query(ex.getRequestURI().getRawQuery()), headers, body));   // v2.5: no inputs for strangers\n")
    return any((a, b, c, d))


def config():
    """Day 9: .env.example lists names only (no values), so nobody copies a real value into git."""
    p = os.path.join(ROOT, ".env.example"); lines = open(p, encoding="utf-8").read().splitlines()
    new = [l.split("=", 1)[0] + "=" if "=" in l and not l.startswith("#") else l for l in lines]
    if new == lines:
        return False
    open(p, "w", encoding="utf-8").write("\n".join(new) + "\n")
    return True


STEPS = {"dupkeys": dupkeys, "secure": secure, "config": config}


def apply(*names):
    """Applies the named fixes (all if none; secure only once app/Secure.java is in). Returns the names that changed a file now."""
    names = names or tuple(n for n in STEPS if n != "secure" or os.path.exists(os.path.join(ROOT, "app/Secure.java")))
    return [n for n in names if STEPS[n]()]


if __name__ == "__main__":
    done = apply()
    print("changed now:", ", ".join(done) or "nothing (all fixes were already in)")
    ready = sum(1 for n in STEPS if n != "secure" or os.path.exists(os.path.join(ROOT, "app/Secure.java")))
    print(f"harden: {ready} of {len(STEPS)} security fixes in")
