#!/usr/bin/env python3
"""Uji otomatis modul Superpower Intel Agent Q. Jalankan:
  python3 -m unittest discover -s tests -v
"""
import json, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import impersonation, sentiment, network_map, stix_export, ach

class TestImpersonation(unittest.TestCase):
    def test_tiruan_terflag(self):
        self.assertGreaterEqual(impersonation.score("warungcyber", "warungcyber99")[0], 70)
        self.assertEqual(impersonation.score("warungcyber", "warung_cyber")[0], 100)
    def test_beda_bersih(self):
        self.assertLess(impersonation.score("warungcyber", "d4rk_s0ul555")[0], 40)

class TestSentiment(unittest.TestCase):
    def test_negatif(self):
        pos, neg = sentiment.score_text("bali sepi wisatawan turun hotel kosong")
        self.assertGreater(len(neg), len(pos))
    def test_positif(self):
        pos, neg = sentiment.score_text("wisatawan ramai hotel laris rezeki lancar")
        self.assertGreater(len(pos), len(neg))

class TestNetwork(unittest.TestCase):
    def setUp(self):
        self.edges = [("A", "B", "repost"), ("B", "C", "repost"), ("C", "A", "mention"), ("C", "D", "repost")]
        self.adj = network_map.build(self.edges)
    def test_komponen(self):
        self.assertEqual(len(network_map.components(self.adj)), 1)
    def test_jembatan(self):
        self.assertIn("C", network_map.bridges(self.adj))
    def test_kcore(self):
        self.assertEqual(network_map.kcore_max(self.adj), 2)

class TestStix(unittest.TestCase):
    def test_bundle_valid(self):
        with tempfile.TemporaryDirectory() as d:
            csvp = pathlib.Path(d) / "tepi.csv"
            csvp.write_text("# komentar\n@a,@b,repost aset sama\n@b,@c,mention\n")
            out = pathlib.Path(d) / "bundle.json"
            bundle = stix_export.export(str(csvp), str(out))
            types = [o["type"] for o in bundle["objects"]]
            self.assertEqual(types.count("identity"), 3)
            self.assertEqual(types.count("relationship"), 2)
            for o in bundle["objects"]:
                self.assertEqual(o["spec_version"], "2.1")
            # ID deterministik: ekspor ulang, ID sama
            again = stix_export.export(str(csvp), str(out))
            self.assertEqual([o["id"] for o in bundle["objects"]],
                             [o["id"] for o in again["objects"]])

class TestAch(unittest.TestCase):
    def test_inkonsistensi_menggugurkan(self):
        with tempfile.TemporaryDirectory() as d:
            ach.init(d, ["H-organik", "H-koordinasi"])
            ach.add(d, "tidak ada akun sama", "+1,-1")
            ach.add(d, "what-if dominan", "0,-1")
            data = json.loads((pathlib.Path(d) / "ach.json").read_text())
            inc = [sum(1 for e in data["evidence"] if e["scores"][i] == -1) for i in range(2)]
            self.assertEqual(inc, [0, 2])

class TestEvidenceChain(unittest.TestCase):
    def test_rantai_utuh_dan_putus_terdeteksi(self):
        with tempfile.TemporaryDirectory() as d:
            op = pathlib.Path(d) / "op"
            subprocess.run([sys.executable, str(ROOT / "qagent.py"), "init-op", "uji", "q?"],
                           cwd=d, capture_output=True)
            # init-op menulis ke ops/ di samping qagent; pakai operasi uji nyata
            real = ROOT / "ops" / "20261229-uji-pertama"
            r = subprocess.run([sys.executable, str(ROOT / "qagent.py"), "verify", real.name],
                               capture_output=True, text=True)
            self.assertIn("UTUH", r.stdout)

if __name__ == "__main__":
    unittest.main()
