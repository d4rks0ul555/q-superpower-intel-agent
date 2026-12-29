#!/usr/bin/env python3
"""Q Superpower Intel Agent — lapisan komando operasi intelijen Q.

Satu perintah Bos -> rencana operasi, pembagian peran multi-agent,
rantai bukti ber-hash, dan kerangka laporan BLUF. Alat nyata Q
(inteldb, watchlist, transkripsi, geolokasi, arsip) dipanggil sebagai
modul oleh peran-peran di bawah komando ini.

Perintah:
  qagent.py init-op <slug> "<pertanyaan intelijen>"
  qagent.py add-evidence <op-dir> <file-atau-url> "<catatan>"
  qagent.py verify <op-dir>
  qagent.py status <op-dir>
  qagent.py report <op-dir>
  qagent.py tools
"""
import hashlib, json, os, sys, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
OPS = ROOT / "ops"
INTEL = ROOT.parent

ROLES = [
    ("collector", "Pengumpul", "Sumber publik terindeks + permukaan langsung per platform; catat permukaan sumber sejak awal."),
    ("network", "Pemeta Jaringan", "Graf akun-konten-sumber via inteldb; klaster, akun jembatan, indikasi koordinasi dari data publik."),
    ("verifier", "Verifikator", "Cek media 4D, metadata/C2PA, konsistensi waktu-tempat; grading Admiralty tiap klaim."),
    ("redteam", "Red Team", "ACH: hipotesis bersaing, diskonfirmasi, asumsi kunci (KAC), penjelasan alternatif terkuat."),
    ("synth", "Sintesis", "Laporan BLUF, keyakinan ICD 203 (tidak dicampur PHIA), signpost pemantau, batas jujur."),
]

TOOLS = {
    "inteldb (graf Cypher)": INTEL / "bin" / "inteldb.py",
    "camoucat-fetch": INTEL / "bin" / "camoucat-fetch.py",
    "feeds": INTEL / "bin" / "feeds.py",
    "geolocate": INTEL / "bin" / "geolocate.py",
    "archive-url": INTEL / "bin" / "archive-url.sh",
    "hash-evidence": INTEL / "bin" / "hash-evidence.sh",
    "limitations log": INTEL / "limitations.md",
    "validated sources": INTEL / "sources" / "validated-sources.md",
}

def now():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec="seconds")

def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()

def op_path(name):
    p = pathlib.Path(name)
    return p if p.is_dir() else OPS / name

def init_op(slug, question):
    stamp = datetime.datetime.now().strftime("%Y%m%d")
    d = OPS / f"{stamp}-{slug}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "evidence").mkdir(exist_ok=True)
    plan = [f"# Operasi: {slug}", f"\nDibuka: {now()} WITA\n",
            f"## Pertanyaan intelijen\n{question}\n",
            "## Batas operasi\n- Permukaan sumber dinyatakan sejak awal (publik terindeks / langsung per platform).\n"
            "- Pola publik saja: asal narasi & jaringan amplifikasi, bukan identitas asli operator anonim.\n"
            "- Klaim selesai wajib bukti yang bisa dicek; keyakinan dinyatakan jujur.\n",
            "## Pembagian peran"]
    tasks = []
    for rid, name, desc in ROLES:
        plan.append(f"- **{name}** (`{rid}`): {desc}")
        tasks.append({"role": rid, "name": name, "task": desc, "status": "pending", "output": f"{rid}.md"})
        (d / f"{rid}.md").write_text(f"# {name}\n\nTugas: {desc}\n\n## Temuan\n(belum diisi)\n")
    (d / "PLAN.md").write_text("\n".join(plan) + "\n")
    (d / "tasks.json").write_text(json.dumps({"slug": slug, "question": question, "opened": now(), "tasks": tasks}, indent=2, ensure_ascii=False))
    genesis = {"ts": now(), "item": "GENESIS", "note": question, "prev": "0" * 64}
    genesis["hash"] = sha(json.dumps(genesis, sort_keys=True))
    (d / "evidence.jsonl").write_text(json.dumps(genesis, ensure_ascii=False) + "\n")
    print(f"Operasi dibuka: {d}")
    print("Peran:", ", ".join(r[1] for r in ROLES))
    return d

def add_evidence(op, item, note):
    d = op_path(op)
    lines = (d / "evidence.jsonl").read_text().strip().splitlines()
    prev = json.loads(lines[-1])["hash"]
    p = pathlib.Path(item)
    digest = hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else sha(item)
    rec = {"ts": now(), "item": item, "sha256": digest, "note": note, "prev": prev}
    rec["hash"] = sha(json.dumps(rec, sort_keys=True))
    with open(d / "evidence.jsonl", "a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"Bukti tercatat #{len(lines)} hash={rec['hash'][:16]}… item={item}")

def verify(op):
    d = op_path(op)
    prev, ok, n = "0" * 64, True, 0
    for line in (d / "evidence.jsonl").read_text().strip().splitlines():
        rec = json.loads(line); n += 1
        h = rec.pop("hash")
        if rec["prev"] != prev or sha(json.dumps(rec, sort_keys=True)) != h:
            ok = False; print(f"PUTUS di catatan {n}"); break
        prev = h
    print(f"Rantai bukti: {n} catatan, {'UTUH' if ok else 'RUSAK'}")
    return ok

def status(op):
    d = op_path(op)
    data = json.loads((d / "tasks.json").read_text())
    print(f"Operasi {data['slug']} dibuka {data['opened']}")
    print("Pertanyaan:", data["question"])
    for t in data["tasks"]:
        filled = "(belum diisi)" not in (d / t["output"]).read_text()
        print(f"- {t['name']}: {'ada temuan' if filled else 'menunggu'}")
    verify(op)

def report(op):
    d = op_path(op)
    data = json.loads((d / "tasks.json").read_text())
    ev = [json.loads(l) for l in (d / "evidence.jsonl").read_text().strip().splitlines()[1:]]
    out = [f"# Laporan: {data['slug']}", f"\n{now()} WITA\n",
           "## BLUF\n(kesimpulan utama + tingkat keyakinan ICD 203)\n",
           f"## Pertanyaan\n{data['question']}\n", "## Temuan per peran"]
    for t in data["tasks"]:
        body = (d / t["output"]).read_text().split("## Temuan", 1)[-1].strip()
        out.append(f"### {t['name']}\n{body}\n")
    out.append("## Bukti")
    out += [f"- `{e['item']}` sha256={e['sha256'][:16]}… — {e['note']}" for e in ev] or ["- (belum ada)"]
    out.append("\n## Batas & yang belum diketahui\n- \n\n## Signpost pemantau\n- \n")
    (d / "REPORT.md").write_text("\n".join(out))
    print(f"Laporan: {d / 'REPORT.md'}")

def tools():
    for name, p in TOOLS.items():
        print(f"{'OK ' if p.exists() else 'MISS'} {name}: {p}")

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    cmd = a[0]
    if cmd == "init-op": init_op(a[1], a[2])
    elif cmd == "add-evidence": add_evidence(a[1], a[2], a[3])
    elif cmd == "verify": sys.exit(0 if verify(a[1]) else 1)
    elif cmd == "status": status(a[1])
    elif cmd == "report": report(a[1])
    elif cmd == "tools": tools()
    else: print(__doc__); sys.exit(2)
