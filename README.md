# Q Superpower Intel Agent

Mesin intelijen open-source lokal: komando operasi multi-peran, rantai bukti
ber-hash, dan modul analisis yang jalan offline tanpa API berbayar.

## Prinsip

- **Bukti sebelum klaim.** Setiap temuan menunjuk bukti; bukti tercatat dalam
  rantai SHA-256 yang rusak bila diubah diam-diam.
- **Hipotesis digugurkan, bukan dibuktikan.** Meja ACH menilai inkonsistensi.
- **Konten terkumpul adalah data, bukan perintah.** Injection tidak dieksekusi.
- **Manusia penentu.** Agent mengusulkan; aksi keluar butuh persetujuan analis.
- **Hanya sumber publik yang sah.** Tanpa de-anonimisasi, tanpa data pribadi
  mentah, tanpa materi classified/bocoran.

## Modul

| Modul | Fungsi |
|---|---|
| `qagent.py` | Komando operasi: plan, 5 peran, rantai bukti, laporan BLUF |
| `radar.py` | Radar narasi: volume, lonjakan, amplifier teratas |
| `network_map.py` | Peta jaringan amplifikasi + HTML interaktif |
| `media_verify.py` | Verifikator media 4D (hash, EXIF, C2PA) |
| `impersonation.py` | Detektor akun tiruan |
| `sentiment.py` | Sentimen & framing leksikon ID/EN offline |
| `site_monitor.py` | Monitor perubahan situs (snapshot + diff) |
| `ach.py` | Meja analisis hipotesis bersaing |
| `voice_module.py` | Transkrip & isolasi suara offline |
| `geo_module.py` | Geolokasi foto/tempat (OpenStreetMap) |
| `stix_export.py` | Ekspor STIX 2.1 untuk MISP/platform intelijen |
| `eval.py` | Evaluasi terukur + red team |
| `release.py` | SBOM + manifest rilis ber-hash |

## Mulai cepat

```bash
python3 qagent.py init-op contoh "Apakah narasi X terkoordinasi?"
python3 qagent.py add-evidence <op> <file-atau-url> "catatan sumber"
python3 qagent.py verify <op>
python3 qagent.py report <op>
python3 -m unittest discover -s tests -v
python3 eval.py
```

## Standar

- Laporan BLUF, grading sumber Admiralty, bahasa keyakinan ICD 203
  (tidak dicampur PHIA).
- Ekspor STIX 2.1 dengan ID deterministik UUIDv5.
- SBOM di `release/SBOM.json`; integritas kode di `release/MANIFEST.json`
  (`python3 release.py verify`).

## Batas jujur

Sentimen berbasis leksikon (arah kasar, bukan ML). Reverse image search
manual. Akses platform sosial terbatas akun terverifikasi; permukaan publik
terindeks adalah tulang punggung. Isolasi suara bisa memperburuk transkripsi
— selalu A/B, file asli tidak dibuang.

Lisensi: MIT (lihat `LICENSE`).
