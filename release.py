#!/usr/bin/env python3
"""Rilis & SBOM mesin intelijen Q.
  release.py sbom      -> release/SBOM.json (komponen + lisensi + hash)
  release.py manifest  -> release/MANIFEST.json (hash SHA-256 semua berkas)
  release.py verify    -> periksa berkas cocok dengan manifest
"""
import hashlib, json, pathlib, sys, datetime

ROOT = pathlib.Path(__file__).resolve().parent
REL = ROOT / "release"

COMPONENTS = [
    ("qagent", "mesin komando operasi", "internal"),
    ("radar", "radar narasi", "internal"),
    ("network_map", "peta jaringan amplifikasi", "internal"),
    ("media_verify", "verifikator media 4D", "internal"),
    ("impersonation", "detektor akun tiruan", "internal"),
    ("sentiment", "sentimen & framing leksikon", "internal"),
    ("site_monitor", "monitor perubahan situs", "internal"),
    ("ach", "meja analisis ACH", "internal"),
    ("voice_module", "transkrip & isolasi suara", "internal"),
    ("geo_module", "geolokasi foto OSM", "internal"),
    ("stix_export", "ekspor STIX 2.1", "internal"),
    ("inteldb", "graf Cypher lokal", "internal"),
    ("faster-whisper", "transkripsi offline", "MIT"),
    ("ExifTool", "metadata media", "Artistic/GPL"),
    ("ffmpeg", "proses media", "LGPL/GPL"),
    ("Tesseract", "OCR", "Apache-2.0"),
    ("c2patool", "provenance C2PA", "MIT/Apache-2.0"),
    ("monolith", "snapshot halaman", "MIT"),
    ("zword", "reverse engineering statis", "open-source (cek rilis)"),
    ("OpenStreetMap/Nominatim", "geolokasi", "ODbL"),
]

def files():
    return sorted(p for p in ROOT.glob("*.py")) + sorted((ROOT / "tests").glob("*.py"))

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def sbom():
    REL.mkdir(exist_ok=True)
    comps = []
    for name, desc, lic in COMPONENTS:
        entry = {"name": name, "description": desc, "license": lic}
        f = ROOT / f"{name}.py"
        if f.exists(): entry["sha256"] = digest(f)
        comps.append(entry)
    doc = {"bom_format": "Q-SBOM-1", "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(),
           "components": comps}
    (REL / "SBOM.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False))
    print(f"SBOM: {len(comps)} komponen -> {REL / 'SBOM.json'}")

def manifest():
    REL.mkdir(exist_ok=True)
    doc = {"generated": datetime.datetime.now(datetime.timezone.utc).isoformat(),
           "files": {str(p.relative_to(ROOT)): digest(p) for p in files()}}
    (REL / "MANIFEST.json").write_text(json.dumps(doc, indent=2))
    print(f"Manifest: {len(doc['files'])} berkas -> {REL / 'MANIFEST.json'}")

def verify():
    doc = json.loads((REL / "MANIFEST.json").read_text())
    bad = [name for name, h in doc["files"].items()
           if not (ROOT / name).exists() or digest(ROOT / name) != h]
    print("Manifest:", "COCOK semua berkas" if not bad else f"TIDAK COCOK: {bad}")
    return 0 if not bad else 1

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "sbom": sbom()
    elif a and a[0] == "manifest": manifest()
    elif a and a[0] == "verify": sys.exit(verify())
    else: print(__doc__)
