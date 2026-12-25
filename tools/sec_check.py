"""Security check (Level 11 Guardian): 8 checks against your real server, one line each. CI runs it on every push
(.github/workflows/security.yml); exit 1 = a hole, the push goes red. Usage: python tools/sec_check.py"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from tools import seckit as S   # noqa: E402


def run():
    """Returns [(check, ok, detail)]."""
    p, base, key = S.start("sec")
    try:
        bad = S.fuzz(base, key, 300)
        dup = S.dupkeys(base, key)
        sent, took, risky = S.inject(base, key)
        hs, live = S.html(base)
        miss, cache = S.headers(base)
        pub, leak, keysees = S.strangers(base, key)
        errs, traced, lines, keyed = S.logs(base, key, "sec")
        got, same, other = S.lockout(base, key)   # last: it locks one practice address out
    finally:
        S.stop(p)
    return [("fuzz: no server errors", not bad, f"{len(bad)} of 300"),
            ("a key twice is refused", not any(t for _, t in dup), f"{sum(t for _, t in dup)} of {len(dup)} accepted"),
            ("injection payloads refused", not took and not risky, f"{took} of {sent} accepted, {risky} risky CSV cells"),
            ("typed HTML comes back as text", not live, f"{live} of {hs} live"),
            ("5 security headers, API not cached", not miss and cache == "no-store", "missing: " + (", ".join(miss) or "none")),
            ("strangers see no inputs", not leak and keysees, f"{len(leak)} of {pub} public routes show inputs"),
            ("no key in logs, no stack trace in answers", not traced and not keyed, f"{traced} traces, {keyed} of {lines} log lines with a key"),
            ("10 wrong keys = that address waits", got[9] == 401 and got[10] == 429 and same == 429 and other == 200, f"11th = {got[10]}, another address = {other}")]


if __name__ == "__main__":
    res = run()
    for name, ok, detail in res:
        print(("OK   " if ok else "HOLE ") + f"{name} ({detail})")
    good = sum(1 for _, ok, _ in res if ok)
    print(f"security: {good} of {len(res)} checks OK")
    sys.exit(0 if good == len(res) else 1)
