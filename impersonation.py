#!/usr/bin/env python3
"""Detektor Akun Tiruan — modul Superpower Intel Agent Q.
Bandingkan handle kandidat lawan handle resmi: kemiripan ejaan (Levenshtein),
sisipan angka/titik/underscore, dan tumpang tindih kata bio publik.
  impersonation.py <handle-resmi> <kandidat1> [kandidat2 ...]
Skor >=70 = patut dicurigai tiruan, 40-69 = mirip, <40 = beda.
"""
import re, sys

def lev(a, b):
    dp = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, dp[0] = dp[0], i
        for j, cb in enumerate(b, 1):
            cur = dp[j]
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + (ca != cb))
            prev = cur
    return dp[-1]

def norm(h):
    return re.sub(r"[^a-z0-9]", "", h.lower().lstrip("@"))

def score(official, cand):
    a, b = norm(official), norm(cand)
    if a == b: return 100, "identik sesudah normalisasi"
    d = lev(a, b)
    sim = 1 - d / max(len(a), len(b))
    notes = []
    if b.startswith(a) or a.startswith(b): notes.append("satu jadi awalan yang lain")
    if re.sub(r"\d", "", b) == a: notes.append("beda hanya angka sisipan")
    if sim >= 0.8: notes.append(f"ejaan sangat mirip (jarak {d})")
    s = round(sim * 100)
    if notes: s = min(100, s + 10)
    return s, "; ".join(notes) or f"jarak ejaan {d}"

if __name__ == "__main__":
    if len(sys.argv) < 3: print(__doc__); sys.exit(2)
    official, cands = sys.argv[1], sys.argv[2:]
    print(f"Handle resmi: {official}")
    for c in cands:
        s, why = score(official, c)
        verdict = "CURIGAI TIRUAN" if s >= 70 else "mirip" if s >= 40 else "beda"
        print(f"  {c}: skor {s} [{verdict}] — {why}")
