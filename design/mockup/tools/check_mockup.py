#!/usr/bin/env python3
"""Is design/mockup/megazillo.glb up to date with the design? Exit 0 if yes, 1 if not (message on stderr).

The GLB carries the SHA-256 of its inputs (scene extras "mockup" -> source), written by export_mockup.py: the Fusion
export (design/blender/fusion_export), build_enclosure_d.py, parts.json and export_mockup.py. This script recomputes
them, without Blender. It does not see a Fusion design changed since the last export (export_mockup_parts.py).
Usage: python3 design/mockup/tools/check_mockup.py [--quiet]
"""
import hashlib
import json
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
GLB = REPO / "design/mockup/megazillo.glb"
INPUTS = {
    "build": REPO / "design/blender/scripts/build_enclosure_d.py",
    "parts": REPO / "design/mockup/parts.json",
    "export": REPO / "design/blender/scripts/export_mockup.py",
}
FUSION = [REPO / "design/blender/fusion_export" / n for n in ("parts.json", "meshes.bin.gz")]


def model_source():
    with GLB.open("rb") as f:
        f.seek(12)
        n, kind = struct.unpack("<II", f.read(8))
        assert kind == 0x4E4F534A, "first GLB chunk is not JSON"
        gltf = json.loads(f.read(n))
    return json.loads(gltf["scenes"][0]["extras"]["mockup"])["source"]


def main():
    quiet = "--quiet" in sys.argv
    if not GLB.exists():
        print("megazillo.glb is missing: run export_mockup.py in Blender (skill update-mockup)", file=sys.stderr)
        return 1
    source = model_source()
    stale = [INPUTS[k].name for k, p in INPUTS.items() if hashlib.sha256(p.read_bytes()).hexdigest() != source.get(k)]
    fusion = hashlib.sha256("".join(hashlib.sha256(p.read_bytes()).hexdigest() for p in FUSION).encode()).hexdigest()
    if fusion != source.get("fusion"):
        stale.append("the Fusion export")
    if stale:
        names = ", ".join(stale)
        print(f"megazillo.glb is out of date ({names} changed since the export): rebuild the scene and run "
              "export_mockup.py in Blender (skill update-mockup)", file=sys.stderr)
        return 1
    if not quiet:
        print(f"megazillo.glb up to date (fingerprint {source['all'][:12]})")
    return 0


sys.exit(main())
