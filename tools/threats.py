"""Threat model (Level 11 Guardian): lists every route of your app from GET /api/docs, who can call it, what it takes in and
what could go wrong (STRIDE: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege).
Usage: python tools/threats.py  (writes project/THREATS.md)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from tools import seckit as S   # noqa: E402

TAKES = ("/api/search", "/api/range", "/api/answer", "/check")


def rows(base):
    out = []
    for m, p, k, does in S.routes(base):
        takes = m == "POST" or p in TAKES
        risk = []
        if not k:
            risk.append("I: a stranger can read it")
        if takes:
            risk.append("T: bad or hostile input")
        if m == "POST":
            risk.append("D: floods of calls")
        if k:
            risk.append("S: guessed or stolen keys")
        if p.startswith("/hooks"):
            risk.append("S: fake partner events (signed with HMAC)")
        out.append((m, p, k, takes, risk))
    return out


def write(path="project/THREATS.md"):
    p, base, key = S.start("threats")
    try:
        rs = rows(base)
    finally:
        S.stop(p)
    lines = ["# Threat model (Level 11 Guardian)", "", "Assets: the answers people saved, the API key, the partner token and the webhook secret.", "",
             "| Route | Key | Takes input | What could go wrong |", "|---|---|---|---|"]
    lines += [f"| {m} {r} | {'yes' if k else 'no'} | {'yes' if t else 'no'} | {'; '.join(x)} |" for m, r, k, t, x in rs]
    lines += ["", "## What I will check", "- Fuzz every route: bad input gets 4xx, never a crash", "- Duplicate JSON keys, injection payloads, HTML injection",
              "- Security headers, wrong-key lockout, what strangers can read", "- Secrets and config, logs, every check in CI"]
    os.makedirs(os.path.join(ROOT, os.path.dirname(path)), exist_ok=True)
    open(os.path.join(ROOT, path), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return rs


if __name__ == "__main__":
    rs = write()
    print(open(os.path.join(ROOT, "project/THREATS.md"), encoding="utf-8").read())
    print(f"threats: {len(rs)} routes, {sum(1 for r in rs if r[3])} take input, {sum(1 for r in rs if r[2])} need a key")
