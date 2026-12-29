#!/usr/bin/env python3
"""Transkrip & Isolasi Suara — modul Superpower Intel Agent Q.
  voice_module.py transcribe <audio/video> [model] [bahasa]
  voice_module.py clean <audio> <keluar.wav>     (HarmoChrono, A/B wajib)
  voice_module.py find <audio/video> "<kata>"    (cari kata + timestamp)
Transkripsi faster-whisper offline; isolasi suara non-real-time dan bisa
memperburuk transkripsi — file asli tidak pernah dibuang, selalu A/B.
"""
import pathlib, subprocess, sys

HOME = pathlib.Path.home()
WHISPER_PY = HOME / "workspace/intel/tools/venv-whisper/bin/python"
TRANSCRIBE = HOME / "workspace/intel/bin/transcribe.py"
HARMO = HOME / "workspace/intel/tools/venv-audio/bin/harmochrono"

def transcribe(path, model="small", lang=None):
    cmd = [str(WHISPER_PY), str(TRANSCRIBE), path, model] + ([lang] if lang else [])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    print(r.stdout or r.stderr)
    return r.returncode, r.stdout

def clean(src, out):
    r = subprocess.run([str(HARMO), "clean", src, out], capture_output=True, text=True, timeout=1800)
    print((r.stdout + r.stderr).strip()[-500:])
    print("Ingat: A/B transkrip asli vs bersih sebelum dipakai.")
    return r.returncode

def find(path, word):
    code, out = transcribe(path)
    hits = [l for l in out.splitlines() if word.lower() in l.lower()]
    print(f"\nKata '{word}' ditemukan di {len(hits)} segmen:")
    for h in hits: print(" ", h)
    return 0 if hits else 1

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "transcribe": sys.exit(transcribe(a[1], *(a[2:]))[0])
    elif a and a[0] == "clean": sys.exit(clean(a[1], a[2]))
    elif a and a[0] == "find": sys.exit(find(a[1], a[2]))
    else: print(__doc__)
