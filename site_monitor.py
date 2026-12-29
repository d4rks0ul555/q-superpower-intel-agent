#!/usr/bin/env python3
"""Monitor Perubahan Situs — modul Superpower Intel Agent Q.
Snapshot halaman via camoucat-fetch Q, simpan hash + teks, laporkan diff
antar-snapshot. Tanpa kredensial, halaman publik saja.
  site_monitor.py snapshot <nama> <url>
  site_monitor.py diff <nama>
"""
import difflib, hashlib, json, pathlib, subprocess, sys, datetime

ROOT = pathlib.Path(__file__).resolve().parent / "sites"
FETCH = pathlib.Path.home() / "workspace/intel/bin/camoucat-fetch.py"

def snapshot(name, url):
    ROOT.mkdir(exist_ok=True)
    r = subprocess.run([str(FETCH), url, "--insecure-egress"], capture_output=True, text=True, timeout=180)
    if r.returncode != 0:
        print("Gagal ambil halaman:", (r.stderr or r.stdout)[:300]); return 1
    try: data = json.loads(r.stdout)
    except Exception: data = {"text": r.stdout}
    text = data.get("text") or data.get("content") or ""
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    d = ROOT / name; d.mkdir(exist_ok=True)
    (d / f"{stamp}.txt").write_text(text)
    digest = hashlib.sha256(text.encode()).hexdigest()
    print(f"Snapshot {name} {stamp}: {len(text)} karakter, sha256 {digest[:16]}…")
    snaps = sorted(d.glob("*.txt"))
    if len(snaps) >= 2:
        prev = snaps[-2].read_text()
        if hashlib.sha256(prev.encode()).hexdigest() == digest:
            print("Tidak ada perubahan dari snapshot sebelumnya.")
        else:
            print("BERUBAH dari snapshot sebelumnya. Jalankan diff untuk detail.")
    return 0

def diff(name):
    d = ROOT / name
    snaps = sorted(d.glob("*.txt")) if d.exists() else []
    if len(snaps) < 2:
        print(f"Butuh minimal 2 snapshot untuk '{name}', ada {len(snaps)}."); return 1
    a, b = snaps[-2].read_text().splitlines(), snaps[-1].read_text().splitlines()
    out = list(difflib.unified_diff(a, b, snaps[-2].name, snaps[-1].name, lineterm=""))
    print("\n".join(out[:120]) if out else "Identik.")
    if len(out) > 120: print(f"… ({len(out)-120} baris diff lagi)")
    return 0

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "snapshot": sys.exit(snapshot(a[1], a[2]))
    elif a and a[0] == "diff": sys.exit(diff(a[1]))
    else: print(__doc__)
