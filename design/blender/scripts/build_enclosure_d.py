# Blender mockup of Megazillo, rebuilt from the Fusion design (2026-12-09): every part comes from
# design/blender/fusion_export/ (meshes, positions, colours), written in Fusion by
# design/fusion/scripts/export_mockup_parts.py. Nothing is modelled here any more: this script sorts the parts into
# the collections of the 3D page, gives them their materials, adds the lit screen and the exploded copy.
# Run inside Blender (exec of this file, with __file__ set), file design/blender/enclosure-d.blend.
#
# Frame: x right, y from the front face (0) towards the wall (48), z up, as in Fusion. 1 Blender unit = 1 m.
# Collections (D_assembly): D_acrylic, D_frame_left / right / top / bottom (frame pieces, keys, frame inserts),
# D_panels (+ lit_surface), D_links, D_controller, D_power (WAGO), D_covers (cover pieces, their screws, panel screws),
# D_side_left (plain side plate), D_inlet (LP-16 side plate, socket, its inserts and screws).
import bpy, array, gzip, hashlib, json, os, re
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORT = os.path.normpath(os.path.join(HERE, "..", "fusion_export"))
PAGE = os.path.normpath(os.path.join(HERE, "..", "..", "mockup", "parts.json"))
SCREEN_IMAGE = "led_content"                 # image shown on the lit surface (kept in the .blend)
LIT = (480.0, 160.0, 6.1)                    # lit area (mm) and its plane, just in front of the LED face (y = 6.2)
EXPLODED_X = 800.0                           # the exploded copy stands this far to the right (mm)
HARDWARE = ("shcs_", "fhcs_", "ins_", "lp16_screw", "nut_")
PULL = {"ins_": 15.0, "nut_": -15.0}         # exploded view: hardware pulled out of its hole along its own +Z (head
PULL_SCREW = 30.0                            # side, insert entry face), mm; written as explode_pull for export_mockup.py

# Materials: Fusion appearance -> Blender look. Unlisted appearances keep their Fusion colour.
LOOKS = {
    "mz_smoke": dict(rgb=(2, 2, 3), rough=0.03, alpha=0.5),          # smoked acrylic: the screen shows through
    "mz_black_oxide": dict(rgb=(80, 80, 86), rough=0.35, metal=True),  # screws: lighter than the black PETG
    "PEEK": dict(rgb=(10, 10, 11), rough=0.6),                       # panel PCB (Adafruit model colours)
    "Polymide (Kapton)": dict(rgb=(16, 16, 18), rough=0.6),          # panel plastic frame
    "Steel - Satin": dict(rgb=(8, 8, 9), rough=0.5),                 # LED face of the panels
    "Acrylic (Clear)": dict(rgb=(225, 225, 220), rough=0.15, alpha=0.75),   # WAGO housing
    "mz_link": dict(rgb=(22, 22, 22), rough=0.707),                  # links are printed in black PETG
}
# Item names on the page (hardware names are read by export_mockup.py to count the screws and inserts).
NAMES = {
    "heat_insert_M3": "ins_m3", "screw_FHCS_M3x12": "fhcs_m3x12", "screw_SHCS_M3x12": "shcs_m3x12",
    "screw_SHCS_M3x6": "shcs_m3x6", "wago_221-415": "wago_221-415",
    "panel_P2.5_64x32_adafruit_5036": "panel_adafruit_5036", "connector_LP-16_2pole": "lp16_socket",
    "controller_waveshare_ESP32-S3-RGB-Matrix": "controller_waveshare_s3_matrix",
    "vis_FHC_M4x20": "fhcs_m4x20", "nut_M4_DIN934": "nut_m4",   # nut model: +Z leaves the body (hence a negative pull)
    "speaker_waveshare_8ohm_5W": "speaker_waveshare_8ohm_5w",
}


def mm(v):
    return v / 1000.0


def srgb(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def material(name, spec):
    look = LOOKS.get(name, {})
    rgb = look.get("rgb", spec["rgb"])
    m = bpy.data.materials.new("fz_" + name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*[srgb(c) for c in rgb], 1)
    p.inputs["Roughness"].default_value = look.get("rough", min(spec["roughness"], 0.9))
    p.inputs["Metallic"].default_value = 1.0 if look.get("metal", spec["metal"] and "rgb" not in look) else 0.0
    alpha = look.get("alpha", spec["opacity"])
    p.inputs["Alpha"].default_value = alpha
    if alpha < 1.0:
        m.surface_render_method = 'BLENDED'
    return m


def build_mesh(key, blocks, raw, mats):
    verts, norms, faces, mat_idx, slots = [], [], [], [], []
    for blk in blocks:
        n, t, o = blk["verts"], blk["tris"], blk["offset"]
        c = array.array('f', raw[o:o + 12 * n])
        nv = array.array('f', raw[o + 12 * n:o + 24 * n])
        idx = array.array('I', raw[o + 24 * n:o + 24 * n + 12 * t])
        base = len(verts)
        verts += [(mm(c[i]), mm(c[i + 1]), mm(c[i + 2])) for i in range(0, 3 * n, 3)]
        norms += [(nv[i], nv[i + 1], nv[i + 2]) for i in range(0, 3 * n, 3)]
        faces += [(base + idx[i], base + idx[i + 1], base + idx[i + 2]) for i in range(0, 3 * t, 3)]
        mat_idx += [len(slots)] * t
        slots.append(mats[blk["material"]])
    me = bpy.data.meshes.new("fz_" + re.sub(r"^(body|model):", "", key).replace("/", "_"))
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("material_index", mat_idx)
    for s in slots:
        me.materials.append(s)
    me.normals_split_custom_set_from_vertices(norms)
    me.update()
    return me


def place(item, centre):
    """Page name and collection of an exported item; centre: its bounding box centre in mm (bodies of a component
    all share the component's matrix, so their own position comes from the mesh)."""
    comp, name, path = item["component"], item["name"], item["path"]
    x, z = centre[0], centre[2]
    side = "left" if x < 0 else "right"
    piece = "frame_" + (side if abs(x) > 80 else ("top" if z > 0 else "bottom"))
    if comp == "frame":
        return name, ("frame_" + ("top" if z > 0 else "bottom") if name.startswith("key_") else name)
    if comp == "acrylic":
        return name, "acrylic"
    if comp == "back_cover":
        return name, "covers"
    if comp == "panel_links":
        return name, "links"
    if comp == "side_plate":
        return "side_plate_" + side, "side_left" if x < 0 else "inlet"
    if path.startswith("side_plate_lp16"):
        if comp == "screw_FHCS_M3x12":
            return "lp16_screw", "inlet"         # supplied with the socket: not counted with the screws
        return NAMES.get(comp, comp) + ("_lp16" if comp == "heat_insert_M3" else ""), "inlet"
    n = NAMES.get(comp, comp)
    if comp.startswith("panel_"):
        return n, "panels"
    if comp.startswith("controller_"):
        return n, "controller"
    if comp.startswith("wago_"):
        return n, "power"
    if comp == "heat_insert_M3":
        return n, piece if abs(x) < 245 else "frame_" + side   # cover columns, or the flank under a side plate
    if comp in ("screw_FHCS_M3x12", "screw_SHCS_M3x12"):
        return n, "covers"
    if comp.startswith("screw_SHCS_M3x6"):
        return n, "side_left" if x < 0 else "inlet"
    if comp in ("speaker_waveshare_8ohm_5W", "vis_FHC_M4x20", "nut_M4_DIN934"):
        return n, "speaker"
    if comp == "wall_feet":
        return name, "feet"
    raise RuntimeError("no collection for %s (%s)" % (name, path))


def coll(name, parent):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


# ---------------------------------------------------------------- clean the previous build
scene_root = bpy.context.scene.collection
for old in ("D_exploded", "D_assembly", "D_scratch"):
    oc = bpy.data.collections.get(old)
    if oc:
        for o in list(oc.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
        for ch in list(oc.children_recursive):
            bpy.data.collections.remove(ch)
        bpy.data.collections.remove(oc)
for me in [m for m in bpy.data.meshes if m.name.startswith("fz_") and m.users == 0]:
    bpy.data.meshes.remove(me)
for ma in [m for m in bpy.data.materials if m.name.startswith("fz_") and m.users == 0]:
    bpy.data.materials.remove(ma)

# ---------------------------------------------------------------- parts from Fusion
info = json.load(open(os.path.join(EXPORT, "parts.json"), encoding="utf-8"))
raw = gzip.open(os.path.join(EXPORT, "meshes.bin.gz"), "rb").read()
mats = {k: material(k, v) for k, v in info["materials"].items()}
meshes = {k: build_mesh(k, v, raw, mats) for k, v in info["meshes"].items() if v}

ASM = coll("D_assembly", scene_root)
KEYS = ("acrylic", "frame_left", "frame_right", "frame_top", "frame_bottom", "panels", "links", "controller",
        "power", "speaker", "covers", "feet", "side_left", "inlet")
C = {k: coll("D_" + k, ASM) for k in KEYS}
for it in info["items"]:
    a = it["matrix"]
    mw = Matrix(((a[0], a[1], a[2], mm(a[3])), (a[4], a[5], a[6], mm(a[7])), (a[8], a[9], a[10], mm(a[11])), (0, 0, 0, 1)))
    me = meshes[it["mesh"]]
    lo = [min(v.co[i] for v in me.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in me.vertices) for i in range(3)]
    centre = mw @ Vector([(lo[i] + hi[i]) / 2 for i in range(3)]) * 1000
    name, key = place(it, centre)
    ob = bpy.data.objects.new(name, me)
    ob.matrix_world = mw
    if name.startswith(HARDWARE):
        pull = next((v for k, v in PULL.items() if name.startswith(k)), PULL_SCREW)
        ob["explode_pull"] = [round(v * pull, 3) for v in mw.col[2].xyz.normalized()]
    C[key].objects.link(ob)

# ---------------------------------------------------------------- lit screen (image of the LED content)
w, h, y = LIT
me = bpy.data.meshes.new("fz_lit_surface")
me.from_pydata([(mm(-w / 2), mm(y), mm(-h / 2)), (mm(w / 2), mm(y), mm(-h / 2)), (mm(w / 2), mm(y), mm(h / 2)),
                (mm(-w / 2), mm(y), mm(h / 2))], [], [(0, 1, 2, 3)])
uv = me.uv_layers.new()
for loop, co in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
    loop.uv = co
lit_mat = bpy.data.materials.get("fz_lit_screen") or bpy.data.materials.new("fz_lit_screen")
lit_mat.use_nodes = True
nt = lit_mat.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new("ShaderNodeOutputMaterial")
emit = nt.nodes.new("ShaderNodeEmission")
emit.inputs["Strength"].default_value = 9.0
img = bpy.data.images.get(SCREEN_IMAGE)
if img:
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image, tex.interpolation = img, 'Closest'
    nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
me.materials.append(lit_mat)
lit = bpy.data.objects.new("lit_surface", me)
C["panels"].objects.link(lit)

# ---------------------------------------------------------------- exploded copy, offsets of the 3D page
page = json.load(open(PAGE, encoding="utf-8"))
offsets = {}
for g in page["groups"]:
    for cname in g["match"].get("collections", []):
        offsets[cname] = g.get("offset_by_collection", {}).get(cname, g.get("offset", [0, 0, 0]))
EXP = coll("D_exploded", scene_root)
for key, c in C.items():
    off = offsets.get(c.name, [0, 0, 0])
    for ob in c.objects:                     # linked copies, so that the hardware can leave its holes
        pull = ob.get("explode_pull", [0, 0, 0])
        e = bpy.data.objects.new(ob.name + "_exploded", ob.data)
        e.matrix_world = Matrix.Translation(Vector([mm(EXPLODED_X * (i == 0) + off[i] + pull[i]) for i in range(3)])) @ ob.matrix_world
        EXP.objects.link(e)

# fingerprints: export_mockup.py refuses a scene built by an older script or from an older Fusion export
scene = bpy.context.scene
if globals().get("__file__"):
    scene["build_script_sha256"] = sha(__file__)
scene["fusion_export_sha256"] = hashlib.sha256((sha(os.path.join(EXPORT, "parts.json")) +
                                                sha(os.path.join(EXPORT, "meshes.bin.gz"))).encode()).hexdigest()
scene["fusion_version"] = info["source"]["version"]
result = {"fusion": info["source"], "objects": {k: len(c.objects) for k, c in C.items()},
          "screen_image": bool(img), "meshes": len(meshes)}
