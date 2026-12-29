#!/usr/bin/env python3
"""Meja Analisis ACH — modul Superpower Intel Agent Q.
Hipotesis bersaing dinilai dari bukti: tiap bukti diberi nilai konsistensi
per hipotesis (+1 konsisten, 0 netral, -1 tidak konsisten). Hipotesis dengan
inkonsistensi terbanyak gugur duluan (prinsip ACH Heuer), bukan yang paling
banyak dukungan.
  ach.py init <op-dir> "H1" "H2" ...
  ach.py add <op-dir> "<bukti>" <nilai per hipotesis, mis. +1,0,-1>
  ach.py score <op-dir>
"""
import json, pathlib, sys

def store(op): return pathlib.Path(op) / "ach.json"

def init(op, hyps):
    store(op).write_text(json.dumps({"hypotheses": hyps, "evidence": []}, indent=2, ensure_ascii=False))
    print(f"ACH dibuka di {op}: {len(hyps)} hipotesis")

def add(op, evidence, scores):
    data = json.loads(store(op).read_text())
    vals = [int(x) for x in scores.split(",")]
    assert len(vals) == len(data["hypotheses"]), "jumlah nilai harus sama dengan hipotesis"
    assert all(v in (-1, 0, 1) for v in vals), "nilai hanya -1, 0, +1"
    data["evidence"].append({"evidence": evidence, "scores": vals})
    store(op).write_text(json.dumps(data, indent=2, ensure_ascii=False))
    print(f"Bukti #{len(data['evidence'])} tercatat.")

def score(op):
    data = json.loads(store(op).read_text())
    print(f"# ACH — {len(data['evidence'])} bukti, {len(data['hypotheses'])} hipotesis")
    ranked = []
    for i, h in enumerate(data["hypotheses"]):
        inc = sum(1 for e in data["evidence"] if e["scores"][i] == -1)
        con = sum(1 for e in data["evidence"] if e["scores"][i] == 1)
        ranked.append((inc, -con, h, con))
    for inc, _, h, con in sorted(ranked):
        print(f"  inkonsisten {inc}, konsisten {con}: {h}")
    best = sorted(ranked)[0]
    print(f"\nHipotesis paling bertahan: {best[2]} (inkonsistensi {best[0]})")
    print("Catatan: ACH menggugurkan, bukan membuktikan. Tetap uji bukti penentu berikutnya.")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "init": init(a[1], a[2:])
    elif a and a[0] == "add": add(a[1], a[2], a[3])
    elif a and a[0] == "score": score(a[1])
    else: print(__doc__)
