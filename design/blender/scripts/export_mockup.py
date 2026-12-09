# Export the D_assembly collection of enclosure-d.blend to design/mockup/megazillo.glb, the model of the 3D page
# (assembled / exploded view). The scene is rebuilt from the Fusion export (design/blender/fusion_export, written by
# design/fusion/scripts/export_mockup_parts.py) by build_enclosure_d.py. Run inside Blender, right after it:
#
#   p = r"<repo>\design\blender\scripts\export_mockup.py"
#   (<repo>: this repository as Windows sees it, e.g. its \\wsl.localhost\... path)
#   exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "export_mockup", "__file__": p})
#
# or headless: blender -b enclosure-d.blend --python export_mockup.py
#
# Groups, exploded offsets and page texts (French and English) come from design/mockup/parts.json and are written
# into the GLB (scene extras "mockup", node extras "mockup_*"). Nothing is saved in the .blend: every temporary
# change (custom properties, screen material) is undone after the export.
import bpy, hashlib, json, os, re, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
BUILD = os.path.join(HERE, "build_enclosure_d.py")
PARTS = os.path.join(REPO, "design", "mockup", "parts.json")
OUT = os.path.join(REPO, "design", "mockup", "megazillo.glb")
FUSION = [os.path.join(REPO, "design", "blender", "fusion_export", n) for n in ("parts.json", "meshes.bin.gz")]
SCREEN_IMAGE = "led_content"


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def fingerprint():
    """Inputs of the model: the Fusion export, the build script, the page settings and this exporter
    (check_mockup.py recomputes it)."""
    files = {"build": BUILD, "parts": PARTS, "export": os.path.abspath(__file__)}
    hashes = {k: sha(p) for k, p in files.items()}
    hashes["fusion"] = hashlib.sha256("".join(sha(p) for p in FUSION).encode()).hexdigest()
    hashes["all"] = hashlib.sha256("".join(hashes[k] for k in ("fusion", "build", "parts", "export")).encode()).hexdigest()
    return hashes


def base(name):
    return re.sub(r"\.\d{3}$", "", name)


def size_mm(objs):
    """Bounding box of objects, as 'width x height x depth' in mm (Blender: x, z, y)."""
    lo, hi = [1e9] * 3, [-1e9] * 3
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ __import__("mathutils").Vector(c)
            for i in range(3):
                lo[i], hi[i] = min(lo[i], w[i]), max(hi[i], w[i])
    d = [round((hi[i] - lo[i]) * 1000) for i in range(3)]
    return f"{d[0]} × {d[2]} × {d[1]}"


def classify(objs, cfg):
    """Group of each top-level object: name prefixes first (in group order), then collections."""
    groups, missing = {}, []
    for o in objs:
        name, coll = base(o.name), o.users_collection[0].name
        g = next((g for g in cfg["groups"] if any(name.startswith(p) for p in g["match"].get("prefixes", []))), None)
        g = g or next((g for g in cfg["groups"] if coll in g["match"].get("collections", [])), None)
        if g is None:
            missing.append(o.name)
            continue
        off = g.get("offset_by_collection", {}).get(coll, g.get("offset", [0, 0, 0]))
        hw = any(name.startswith(p) for p in cfg["hardware_prefixes"])
        if hw and "explode_pull" in o:       # hardware leaves its hole along its axis (build_enclosure_d.py)
            off = [a + b for a, b in zip(off, o["explode_pull"])]
        groups[o] = (g, off, hw)
    if missing:
        raise RuntimeError("objects with no group in parts.json: " + ", ".join(sorted(missing)))
    return groups


def hardware_counts(objs, cfg):
    """Screws by type ('SHCS M3×16') and inserts, counted on heads only (shanks and sockets are separate objects)."""
    screws, inserts = {}, 0
    for o in objs:
        n = base(o.name)
        if not any(n.startswith(p) for p in cfg["hardware_prefixes"]) or n.endswith(("_shank", "_socket")):
            continue
        if n.startswith("ins_"):
            inserts += 1
            continue
        m = re.match(r"(shcs|fhcs)_m(\d+)x(\d+)", n)
        if m:
            k = f"{m.group(1).upper()} M{m.group(2)}×{m.group(3)}"
            screws[k] = screws.get(k, 0) + 1
    return {"screws": dict(sorted(screws.items())), "inserts_m3": inserts}


def fill(text, sizes, own_size, count, version=""):
    text = re.sub(r"\{size:(\w+)\}", lambda m: sizes[m.group(1)], text)
    return text.replace("{size}", own_size).replace("{count}", str(count)).replace("{version}", str(version))


def main():
    if os.path.basename(bpy.data.filepath) != "enclosure-d.blend":
        raise RuntimeError(f"open design/blender/enclosure-d.blend first (open file: {bpy.data.filepath or 'none'})")
    scene = bpy.context.scene
    hashes = fingerprint()
    if scene.get("build_script_sha256") != hashes["build"]:
        raise RuntimeError("the scene was not built by the current build_enclosure_d.py: run it first")
    if scene.get("fusion_export_sha256") != hashes["fusion"]:
        raise RuntimeError("the scene was built from another Fusion export: run build_enclosure_d.py again")
    version = scene.get("fusion_version", "")
    cfg = json.load(open(PARTS, encoding="utf-8"))
    asm = bpy.data.collections["D_assembly"]
    every = list(asm.all_objects)
    tops = [o for o in every if o.parent is None or o.parent not in every]
    groups = classify(tops, cfg)

    # texts: {size} and {count} filled per group, in both languages
    members = {g["id"]: [o for o, (gg, _, hw) in groups.items() if gg is g and not hw and o.type == 'MESH'] for g in cfg["groups"]}
    sizes = {k: size_mm(v) for k, v in members.items() if v}
    page_groups = []
    for g in cfg["groups"]:
        own = sizes.get(g["id"], "")
        n = len(members[g["id"]])
        page_groups.append({"id": g["id"], **{l: [fill(s, sizes, own, n) for s in g[l]] for l in ("fr", "en")}})
    info = {
        "groups": page_groups,
        "hardware": hardware_counts(every, cfg),
        "note": {l: fill(cfg["page"][l]["note"], sizes, "", 0, version) for l in ("fr", "en")},
        "fusion_version": version,
        "date": datetime.date.today().isoformat(),
        "source": hashes,
    }

    # temporary changes, undone in finally
    lit = bpy.data.objects.get("lit_surface")
    lit_mats = list(lit.data.materials) if lit else []
    screen = None
    view_layer = bpy.context.view_layer
    active = view_layer.active_layer_collection
    try:
        for o, (g, off, hw) in groups.items():
            o["mockup_group"] = g["id"]
            o["mockup_offset"] = [float(v) for v in off]
            o["mockup_hardware"] = hw
            o["mockup_edges"] = g["id"] in cfg["edges"] and not hw
        scene["mockup"] = json.dumps(info, ensure_ascii=False)

        # screen content: the image of the lit surface as an emissive texture (the scene uses a shader the glTF
        # exporter cannot translate)
        if lit and bpy.data.images.get(SCREEN_IMAGE):
            screen = bpy.data.materials.new("led_screen")
            screen.use_nodes = True
            nt = screen.node_tree
            bsdf = nt.nodes["Principled BSDF"]
            bsdf.inputs["Base Color"].default_value = (0, 0, 0, 1)
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images[SCREEN_IMAGE]
            tex.interpolation = 'Closest'
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = 1.0
            lit.data.materials.clear()
            lit.data.materials.append(screen)

        view_layer.active_layer_collection = next(lc for lc in view_layer.layer_collection.children if lc.collection == asm)
        bpy.ops.export_scene.gltf(
            filepath=OUT, export_format='GLB', use_active_collection=True, use_active_collection_with_nested=True,
            use_visible=False, export_extras=True, export_yup=True, export_apply=True, export_cameras=False,
            export_lights=False, export_materials='EXPORT', export_image_format='AUTO',
        )
    finally:
        view_layer.active_layer_collection = active
        for o in tops:
            for k in ("mockup_group", "mockup_offset", "mockup_hardware", "mockup_edges"):
                if k in o:
                    del o[k]
        if "mockup" in scene:
            del scene["mockup"]
        if lit:
            lit.data.materials.clear()
            for m in lit_mats:
                lit.data.materials.append(m)
        if screen:
            bpy.data.materials.remove(screen)

    return {
        "glb": OUT, "mb": round(os.path.getsize(OUT) / 1e6, 2), "objects": len(groups),
        "groups": {g["id"]: len(members[g["id"]]) for g in cfg["groups"]}, "sizes": sizes,
        "hardware": info["hardware"], "fingerprint": hashes["all"][:12], "fusion_version": version,
    }


result = main()
