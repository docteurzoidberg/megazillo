# README renders of the Megazillo enclosure (2026-12-10): a separate scene "readme_render" that links the collections
# built by build_enclosure_d.py (D_assembly, D_exploded), adds a wall, lights, a world and the cameras, and renders
# with EEVEE. Nothing is modelled and the main scene is untouched; the .blend is not saved (the render scene is
# removed at the end unless KEEP is set).
#
# Run in the open Blender (MCP blender), enclosure-d.blend built by build_enclosure_d.py:
#   p = r"<repo>\design\blender\scripts\render_readme.py"
#   ns = {"__name__": "render_readme", "__file__": p}; exec(compile(open(p, encoding="utf-8").read(), p, "exec"), ns)
#   (<repo>: this repository as Windows sees it, e.g. its \\wsl.localhost\... path)
# Writes design/blender/renders/hero.png and exploded.png (PNG, not in git); the README images in docs/images/ are
# made from them (see design/mockup/README.md).
import os

import bpy
from mathutils import Vector

SCENE = "readme_render"
KEEP = globals().get("KEEP", False)       # keep the render scene to look at it
RES = globals().get("RES", (1800, 900))  # 2:1, shown at full README width
SAMPLES = globals().get("SAMPLES", 64)
ONLY = globals().get("ONLY")              # one shot name, or None for all

# Fusion frame, in metres: x to the right, y towards the wall, z up; front face at y = 0, back at y = 0.048.
SHOTS = {
    # hung on a wall, three-quarter view from the left, a little below eye level
    "hero": {"collection": "D_assembly", "wall": True, "target": (0.0, 0.02, 0.0),
             "camera": (-0.55, -1.05, 0.14), "lens": 72},
    # exploded copy (x + 0.8), three-quarter view from the front left and above
    "exploded": {"collection": "D_exploded", "wall": False, "target": (0.80, 0.16, -0.01),
                 "camera": (0.10, -1.00, 0.42), "lens": 50, "world": (0.06, 0.062, 0.055)},
}

WALL_Y = 0.0485
WALL_RGB = (0.10, 0.10, 0.095)          # dark grey plaster
WORLD_RGB = (0.022, 0.023, 0.020)       # dark backdrop of the 3D page


def out_dir():
    here = os.path.dirname(os.path.abspath(__file__))
    d = os.path.join(os.path.dirname(here), "renders")
    os.makedirs(d, exist_ok=True)
    return d


def material(name, rgb, rough):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def add_light(sc, name, kind, loc, target, energy, size, rgb=(1, 1, 1)):
    data = bpy.data.lights.new(name, kind)
    data.energy = energy
    data.color = rgb
    if kind == "AREA":
        data.shape = "DISK"
        data.size = size
    ob = bpy.data.objects.new(name, data)
    sc.collection.objects.link(ob)
    ob.location = loc
    aim(ob, target)
    return ob


def aim(ob, target):
    d = Vector(target) - Vector(ob.location)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def build(shot):
    old = bpy.data.scenes.get(SCENE)
    if old:
        bpy.data.scenes.remove(old)
    sc = bpy.data.scenes.new(SCENE)
    s = SHOTS[shot]
    sc.collection.children.link(bpy.data.collections[s["collection"]])

    r = sc.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y = RES
    r.resolution_percentage = 100
    r.film_transparent = False
    sc.eevee.taa_render_samples = SAMPLES
    sc.eevee.use_raytracing = True
    sc.eevee.use_shadows = True
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"

    w = bpy.data.worlds.get("readme_world") or bpy.data.worlds.new("readme_world")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*s.get("world", WORLD_RGB), 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    sc.world = w

    tx = s["target"]
    if s["wall"]:
        mesh = bpy.data.meshes.new("readme_wall")
        mesh.from_pydata([(-1.5, WALL_Y, -0.8), (1.5, WALL_Y, -0.8), (1.5, WALL_Y, 0.8), (-1.5, WALL_Y, 0.8)], [],
                         [(0, 1, 2, 3)])
        wall = bpy.data.objects.new("readme_wall", mesh)
        sc.collection.objects.link(wall)
        wall.data.materials.append(material("readme_wall", WALL_RGB, 0.9))
        # grazing key light from the upper left, along the wall
        add_light(sc, "key", "AREA", (-0.75, -0.25, 0.6), tx, 25, 0.4, (1.0, 0.93, 0.82))
        add_light(sc, "fill", "AREA", (-0.6, -0.9, -0.35), tx, 6, 0.8, (0.85, 0.9, 1.0))
        add_light(sc, "top", "AREA", (0.15, -0.12, 0.7), (0.15, 0.04, -0.4), 12, 0.5)
    else:
        add_light(sc, "key", "AREA", (0.2, -0.45, 0.85), tx, 70, 0.5, (1.0, 0.93, 0.82))
        add_light(sc, "fill", "AREA", (-0.2, -0.9, -0.3), tx, 10, 0.8, (0.85, 0.9, 1.0))
        add_light(sc, "rim", "AREA", (1.3, 0.8, 0.6), tx, 70, 0.8)

    cam_data = bpy.data.cameras.new("readme_cam")
    cam_data.lens = s["lens"]
    cam = bpy.data.objects.new("readme_cam", cam_data)
    sc.collection.objects.link(cam)
    cam.location = s["camera"]
    aim(cam, tx)
    sc.camera = cam
    return sc


def render(shot):
    sc = build(shot)
    win = bpy.context.window
    prev = win.scene
    win.scene = sc
    path = os.path.join(out_dir(), shot + ".png")
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True, scene=sc.name)
    win.scene = prev
    if not KEEP:
        bpy.data.scenes.remove(sc)
    return path


LED_MATERIAL = "fz_lit_screen"          # emission + led_content image, built by build_enclosure_d.py
LED_GRID = (192, 64)                    # one LED per image pixel, 2.5 mm pitch both ways
LED_DOT = (0.30, 0.42)                  # dot edge, in pixel pitches from its centre: full below, dark above


def led_dots():
    """Turn the screen into round LEDs for the renders: the image colour times a dot mask (one dot per pixel).
    Returns the nodes added, for led_dots_off(); the GLB export never sees them."""
    m = bpy.data.materials[LED_MATERIAL]
    nt = m.node_tree
    img = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeTexImage")
    emi = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeEmission")
    new = []

    def node(kind, **props):
        n = nt.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        new.append(n)
        return n

    uv = node("ShaderNodeTexCoord")
    scale = node("ShaderNodeVectorMath", operation="MULTIPLY")
    scale.inputs[1].default_value = (*LED_GRID, 1)
    frac = node("ShaderNodeVectorMath", operation="FRACTION")
    centre = node("ShaderNodeVectorMath", operation="SUBTRACT")
    centre.inputs[1].default_value = (0.5, 0.5, 0)
    dist = node("ShaderNodeVectorMath", operation="LENGTH")
    mask = node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    mask.inputs["From Min"].default_value, mask.inputs["From Max"].default_value = LED_DOT
    mask.inputs["To Min"].default_value, mask.inputs["To Max"].default_value = 1.0, 0.0
    mul = node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(uv.outputs["UV"], scale.inputs[0])
    nt.links.new(scale.outputs[0], frac.inputs[0])
    nt.links.new(frac.outputs[0], centre.inputs[0])
    nt.links.new(centre.outputs[0], dist.inputs[0])
    nt.links.new(dist.outputs["Value"], mask.inputs["Value"])
    nt.links.new(img.outputs["Color"], mul.inputs[6])
    nt.links.new(mask.outputs["Result"], mul.inputs[7])
    nt.links.new(mul.outputs[2], emi.inputs["Color"])
    return m, img, emi, new


def led_dots_off(state):
    m, img, emi, new = state
    for n in new:
        m.node_tree.nodes.remove(n)
    m.node_tree.links.new(img.outputs["Color"], emi.inputs["Color"])


_state = led_dots()
try:
    result = {shot: render(shot) for shot in SHOTS if ONLY in (None, shot)}
finally:
    led_dots_off(_state)
