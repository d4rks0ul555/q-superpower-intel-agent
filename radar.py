#!/usr/bin/env python3
"""Radar Narasi — modul Superpower Intel Agent Q.

Pantau topik dari mention publik yang dikumpulkan peran Pengumpul.
Format mention (JSONL, satu per baris):
  {"ts":"2026-12-29T10:00:00+08:00","source":"tiktok","author":"@x","text":"...","url":"..."}

Perintah:
  radar.py ingest <topik> <file.jsonl>
  radar.py report <topik>
Laporan: volume per hari, deteksi lonjakan vs baseline, pengamplifikasi
teratas, kemunculan pertama, kata tema terbanyak.
"""
import collections, json, pathlib, re, statistics, sys

ROOT = pathlib.Path(__file__).resolve().parent / "radar"
STOP = set("yang dan di ke dari untuk ini itu dengan tidak ada akan pada atau juga sudah karena saat jadi lebih sangat bisa para mereka kita kami saya anda dia nya lah kah pun agar supaya namun tetapi kalau jika maka oleh sebagai telah belum hanya saja masih ingin mau harus tentang antara setelah sebelum ketika dimana bagaimana kenapa siapa apa".split())

def store(topic):
    ROOT.mkdir(exist_ok=True)
    return ROOT / f"{topic}.jsonl"

def ingest(topic, path):
    rows, bad = [], 0
    for line in pathlib.Path(path).read_text().splitlines():
        line = line.strip()
        if not line: continue
        try:
            r = json.loads(line)
            assert r["ts"] and r["author"]
            rows.append(r)
        except Exception:
            bad += 1
    with open(store(topic), "a") as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"Radar '{topic}': {len(rows)} mention masuk, {bad} baris ditolak.")

def report(topic):
    p = store(topic)
    if not p.exists(): print(f"Belum ada data topik '{topic}'."); return
    rows = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
    rows.sort(key=lambda r: r["ts"])
    per_day = collections.Counter(r["ts"][:10] for r in rows)
    days = sorted(per_day)
    counts = [per_day[d] for d in days]
    print(f"# Radar Narasi: {topic}")
    print(f"Total {len(rows)} mention, {days[0]} s.d. {days[-1]}, {len(set(r['author'] for r in rows))} akun publik.")
    print("\nVolume per hari:")
    for d in days: print(f"  {d}: {per_day[d]}")
    if len(counts) >= 3:
        base = statistics.median(counts[:-1]) or 1
        last = counts[-1]
        ratio = last / base
        print(f"\nBaseline median {base}/hari, hari terakhir {last} ({ratio:.1f}x) -> "
              + ("LONJAKAN" if ratio >= 2 else "normal"))
    print("\nPengamplifikasi teratas:")
    for a, c in collections.Counter(r["author"] for r in rows).most_common(10):
        print(f"  {a}: {c}")
    first = rows[0]
    print(f"\nKemunculan pertama tercatat: {first['ts']} oleh {first['author']} ({first.get('source','?')}) {first.get('url','')}")
    words = collections.Counter()
    for r in rows:
        for w in re.findall(r"[a-zA-Z]{4,}", r.get("text", "").lower()):
            if w not in STOP: words[w] += 1
    print("\nKata tema terbanyak:", ", ".join(f"{w}({c})" for w, c in words.most_common(15)))

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "ingest": ingest(a[1], a[2])
    elif a and a[0] == "report": report(a[1])
    else: print(__doc__)
