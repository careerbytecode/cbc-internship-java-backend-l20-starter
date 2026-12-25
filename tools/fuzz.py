"""Fuzz test (Level 11 Guardian): sends hundreds of wrong, strange and broken requests to every route of your real server and
counts the server errors (500 or no answer). It also sends bodies with a key twice ({"qty":2,"qty":900}): an app that quietly
keeps one of them can be tricked, because a proxy or a log in front of it may read the other one.
Practice data only. Usage: python tools/fuzz.py [how many] (default 300)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from tools import seckit as S   # noqa: E402


def run(n=300):
    """Returns (requests sent, server errors, [(route, duplicate keys accepted)])."""
    p, base, key = S.start("fuzz")
    try:
        return n, S.fuzz(base, key, n), S.dupkeys(base, key)
    finally:
        S.stop(p)


if __name__ == "__main__":
    n, bad, dup = run(int(sys.argv[1]) if len(sys.argv) > 1 else 300)
    for m, p, what in bad[:10]:
        print(f"server error from {m} {p}: {what}")
    for route, took in dup:
        print(f"{route}: a key twice is {'ACCEPTED (one value quietly dropped)' if took else 'refused (400)'}")
    print(f"fuzz: {n} bad requests, {len(bad)} server errors, {sum(t for _, t in dup)} of {len(dup)} duplicate-key bodies accepted")
    sys.exit(1 if bad else 0)
