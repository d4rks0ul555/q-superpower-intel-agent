#!/usr/bin/env python3
"""Ekspor STIX 2.1 — interoperabilitas mesin intelijen Q.
CSV tepi publik (sumber,tujuan,relasi) -> STIX Bundle JSON:
identity per simpul, relationship per tepi, ID deterministik UUIDv5.
  stix_export.py <tepi.csv> <keluar.json>
"""
import csv, json, pathlib, sys, uuid, datetime

NS = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")

def sid(kind, name):
    return f"{kind}--{uuid.uuid5(NS, kind + ':' + name)}"

def export(csv_path, out_path):
    edges = []
    for row in csv.reader(open(csv_path)):
        if not row or row[0].strip().startswith("#") or len(row) < 2: continue
        edges.append((row[0].strip(), row[1].strip(), row[2].strip() if len(row) > 2 else "related-to"))
    nodes = sorted({s for s, _, _ in edges} | {t for _, t, _ in edges})
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    objects = [{"type": "identity", "spec_version": "2.1", "id": sid("identity", n),
                "created": now, "modified": now, "name": n,
                "identity_class": "unknown"} for n in nodes]
    for s, t, r in edges:
        objects.append({"type": "relationship", "spec_version": "2.1",
                        "id": sid("relationship", f"{s}|{r}|{t}"),
                        "created": now, "modified": now,
                        "relationship_type": "related-to",
                        "description": r,
                        "source_ref": sid("identity", s),
                        "target_ref": sid("identity", t)})
    bundle = {"type": "bundle", "id": sid("bundle", str(csv_path)), "objects": objects}
    pathlib.Path(out_path).write_text(json.dumps(bundle, indent=2, ensure_ascii=False))
    print(f"STIX 2.1: {len(nodes)} identity, {len(edges)} relationship -> {out_path}")
    return bundle

if __name__ == "__main__":
    if len(sys.argv) < 3: print(__doc__); sys.exit(2)
    export(sys.argv[1], sys.argv[2])
