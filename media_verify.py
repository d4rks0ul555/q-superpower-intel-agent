#!/usr/bin/env python3
"""Verifikator Media 4D — modul Superpower Intel Agent Q.
Cek file foto/video: hash, metadata ExifTool, provenance C2PA, konsistensi dasar.
  media_verify.py <file>
"""
import hashlib, json, pathlib, subprocess, sys

def run(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return r.returncode, (r.stdout + r.stderr).strip()
    except Exception as e:
        return 1, str(e)

def verify(path):
    p = pathlib.Path(path)
    if not p.is_file():
        print(f"File tidak ada: {path}"); return 1
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    print(f"# Verifikasi Media: {p.name}")
    print(f"Ukuran {p.stat().st_size} byte, SHA-256 {digest}")
    code, out = run(["exiftool", "-json", "-time:all", "-GPS*", "-Make", "-Model",
                     "-Software", "-CreateDate", "-ModifyDate", "-FileType", str(p)])
    meta = {}
    if code == 0:
        try: meta = json.loads(out)[0]
        except Exception: pass
    keys = [k for k in meta if not k.startswith("SourceFile")]
    print("\nMetadata terbaca:", ", ".join(keys) if keys else "kosong/terstrip")
    for k in keys:
        if any(s in k for s in ("Date", "GPS", "Make", "Model", "Software", "FileType")):
            print(f"  {k}: {meta[k]}")
    c2pa = pathlib.Path.home() / "workspace/intel/tools/c2patool"
    if c2pa.exists():
        code, out = run([str(c2pa), str(p)])
        print("\nC2PA:", "provenance ditemukan" if code == 0 and "manifest" in out.lower()
              else "tidak ada manifest C2PA terbaca")
    print("\nPenilaian 4D (isi manual oleh peran Verifikator):")
    print("  1. Sumber: siapa pertama mengunggah, rantai repost?")
    print("  2. Waktu: metadata vs klaim waktu kejadian konsisten?")
    print("  3. Tempat: GPS/landmark/bayangan cocok lokasi klaim?")
    print("  4. Isi: tanda edit/AI, konteks lama dipakai ulang?")
    print(f"\nCatat ke rantai bukti: qagent.py add-evidence <op> {p} \"verifikasi media sha256={digest[:16]}\"")
    return 0

if __name__ == "__main__":
    sys.exit(verify(sys.argv[1]) if len(sys.argv) > 1 else print(__doc__) or 2)
