#!/usr/bin/env python3
"""Geolokasi Foto — modul Superpower Intel Agent Q.
  geo_module.py photo <file-foto>          GPS EXIF -> alamat (bila ada)
  geo_module.py search "<nama tempat>"     nama -> koordinat OSM
  geo_module.py nearby <lat> <lon> [m]     POI sekitar titik
Tanpa GPS: nilai landmark/papan nama/bayangan manual, nyatakan keyakinan jujur.
"""
import json, pathlib, subprocess, sys

GEO = pathlib.Path.home() / "workspace/intel/bin/geolocate.py"

def photo(path):
    r = subprocess.run(["exiftool", "-json", "-GPSLatitude", "-GPSLongitude",
                        "-GPSPosition", path], capture_output=True, text=True, timeout=60)
    meta = {}
    try: meta = json.loads(r.stdout)[0]
    except Exception: pass
    lat, lon = meta.get("GPSLatitude"), meta.get("GPSLongitude")
    print(f"# Geolokasi foto: {pathlib.Path(path).name}")
    if lat is None or lon is None:
        print("Tidak ada GPS di EXIF. Lanjut manual: landmark, papan nama, bahasa")
        print("tulisan, bayangan matahari, vegetasi — lalu search kandidat tempatnya.")
        return 1
    print(f"GPS EXIF: {lat}, {lon}")
    return subprocess.run([sys.executable, str(GEO), "reverse", str(lat), str(lon)]).returncode

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "photo": sys.exit(photo(a[1]))
    elif a and a[0] in ("search", "nearby", "reverse"):
        sys.exit(subprocess.run([sys.executable, str(GEO)] + a).returncode)
    else: print(__doc__)
