#!/usr/bin/env python3
"""Sentimen & Framing — modul Superpower Intel Agent Q.
Skor nada teks Indonesia/Inggris dari leksikon lokal (offline, tanpa API).
  sentiment.py <file-teks>   (satu teks per baris, atau JSONL mention radar)
Keluaran: distribusi positif/negatif/netral + kata pemicu terbanyak.
Catatan jujur: leksikon sederhana, bukan model ML; untuk arah kasar narasi.
"""
import collections, json, pathlib, re, sys

POS = set("bagus baik hebat sukses lancar aman nyaman senang bangga untung naik tumbuh pulih ramai laris indah bersih tertib damai sejahtera maju unggul menang juara terima kasih astungkara berkah rezeki good great success safe happy growth profit recovery".split())
NEG = set("buruk gagal sepi turun rugi bahaya takut marah kecewa kotor macet banjir sampah mahal susah miskin kriminal curang bohong hoaks provokasi benci perang mati rusak hancur kosong bangkrut bad fail empty decline danger angry corrupt hoax hate".split())

def score_text(t):
    words = re.findall(r"[a-zA-Z]+", t.lower())
    pos = [w for w in words if w in POS]
    neg = [w for w in words if w in NEG]
    return pos, neg

def main(path):
    lines = pathlib.Path(path).read_text().splitlines()
    texts = []
    for l in lines:
        l = l.strip()
        if not l: continue
        try: texts.append(json.loads(l).get("text", ""))
        except Exception: texts.append(l)
    dist = collections.Counter(); triggers = collections.Counter()
    for t in texts:
        pos, neg = score_text(t)
        triggers.update(pos); triggers.update(neg)
        dist["positif" if len(pos) > len(neg) else "negatif" if len(neg) > len(pos) else "netral"] += 1
    total = sum(dist.values()) or 1
    print(f"# Sentimen: {pathlib.Path(path).name} ({total} teks)")
    for k in ("positif", "negatif", "netral"):
        print(f"  {k}: {dist[k]} ({dist[k]/total:.0%})")
    print("Kata pemicu terbanyak:", ", ".join(f"{w}({c})" for w, c in triggers.most_common(12)) or "-")

if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    main(sys.argv[1])
