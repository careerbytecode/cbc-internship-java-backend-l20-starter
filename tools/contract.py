"""Level 13 Architect: the API contract. openapi.json must list every route your app really has (GET /api/docs of the running
server), with the version your code says. check() lists the drift; update() fixes it (a new route gets the summary from
/api/docs). Usage: python tools/contract.py. CareerByteCode Team."""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
SPEC = os.path.join(ROOT, "openapi.json")


def real():
    """{(METHOD, path): (needs key, what it does)} from your running server."""
    from tools import seckit as S
    p, base, _key = S.start("contract")
    try:
        return {(m, path): (k, does) for m, path, k, does in S.routes(base)}
    finally:
        S.stop(p)


def spec():
    return json.load(open(SPEC, encoding="utf-8")) if os.path.exists(SPEC) else {"openapi": "3.0.3", "info": {"title": "my app", "version": "0"}, "paths": {}}


def check(r=None):
    from tools.arch import version
    s = spec(); r = r if r is not None else real()
    listed = sorted((m.upper(), p) for p, ops in s["paths"].items() for m in ops)
    return {"missing": [x for x in sorted(r) if x not in listed], "extra": [x for x in listed if x not in r],
            "version": (s["info"].get("version"), version()), "routes": len(r)}


def update():
    from tools.arch import version
    s = spec(); r = real(); c = check(r)
    for m, p in c["missing"]:
        k, does = r[(m, p)]
        s["paths"].setdefault(p, {})[m.lower()] = {"summary": does, "security": [{"key": []}] if k else []}
    for m, p in c["extra"]:
        s["paths"][p].pop(m.lower(), None)
        if not s["paths"][p]:
            s["paths"].pop(p)
    s["info"]["version"] = version()
    json.dump(s, open(SPEC, "w", encoding="utf-8"), indent=1, sort_keys=True)
    return check(r)


if __name__ == "__main__":
    c = check()
    print(c)
    sys.exit(1 if c["missing"] or c["extra"] or c["version"][0] != c["version"][1] else 0)
