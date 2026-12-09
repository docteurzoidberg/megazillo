# Envelope model of the Waveshare ESP32-S3-RGB-Matrix (SKU 34422), from the official 2D drawing
# (docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/ESP32-S3-RGB-Matrix-2D.pdf, 1:1 in PDF points) and the
# product photos (sources/ESP32-S3-RGB-Matrix-photo-*.jpg) for the parts and their footprints.
# Frame: front view of the board, x to the right, y up, origin at the bottom-left corner of the outline;
# z = 0 on the PCB back face (J1 side), front parts towards +z, J1 towards -z. All values in mm.
#
# Run in Fusion (MCP fusion360): copy this file to %TEMP%\megazillo\ and exec it, then call run(ctx).
# It creates a NEW design document; save it with doc.saveAs(NAME, <megazillo/models folder>, description, '').
# Saved 2026-11-29 as megazillo / models / controller_waveshare_ESP32-S3-RGB-Matrix in the Fusion project.
import adsk.core, adsk.fusion, math

NAME = "controller_waveshare_ESP32-S3-RGB-Matrix"
PCB_T = 1.6
NUTS = [(3.735, 3.5, "nut_5v"), (46.275, 3.5, "nut_gnd")]   # 42.54 mm apart (written); 5V / GND silkscreen
PCB_HOLE_D = 3.6          # nut spigot "M3.6*1.5" (schematic)
NUT_D, NUT_H, NUT_BORE = 5.5, 2.5, 2.5   # SMD nut "M3*5.5*2.5" on the front; M3 thread modelled as its tap drill
F = PCB_T                 # front face

# name: (x0, x1, y0, y1, z0, z1, colour); heights from the drawing (5.6 front, 8.5 back) or typical part heights
PARTS = {
    "usb_c_power": (0.21, 7.24, 27.66, 36.60, F, F + 3.26, "metal"),
    "usb_c_usb": (0.21, 7.24, 14.93, 23.87, F, F + 3.26, "metal"),
    "esp32_s3_wroom_2_pcb": (30.56, 48.56, 16.45, 41.95, F, F + 0.8, "black"),   # antenna overhangs the notch
    "esp32_s3_wroom_2_shield": (31.66, 47.46, 17.75, 34.85, F + 0.8, F + 3.1, "metal"),
    "tf_card_socket": (9.6, 24.4, 0.7, 15.5, F, F + 1.85, "metal"),
    "spk_connector_ph2": (27.1, 33.6, 0.0, 8.4, F, F + 5.6, "white"),          # tallest front part, 5.6 written
    "gpio_connector_sh4": (36.9, 42.7, 1.9, 7.5, F, F + 2.9, "white"),
    "rtc_connector_sh2": (10.3, 13.6, 38.8, 42.0, F, F + 2.9, "white"),
    "button_boot": (20.9, 23.4, 37.1, 41.6, F, F + 2.5, "black"),
    "button_reset": (26.3, 28.7, 37.1, 41.6, F, F + 2.5, "black"),
    "mic1": (0.6, 2.7, 10.3, 13.1, F, F + 1.1, "metal"),
    "mic2": (44.3, 46.4, 10.3, 13.1, F, F + 1.1, "metal"),
    # back: HUB75 input, 2 x 8 female header, 2.54 mm pitch, 8.5 mm (written); position +/- 0.3 mm
    "hub75_j1_header": (17.67 - 2.54, 17.67 + 2.54, 31.5 - 10.16, 31.5 + 10.16, -8.5, 0.0, "black"),
    # back: 2 x 74HC245 (TSSOP), QFN chips, passives: flat keep-out, about 2 mm on the drawing's side view
    "back_smd_envelope": (6.0, 48.0, 7.0, 36.0, -2.0, 0.0, "keepout"),
}
COLOURS = {"pcb": (24, 74, 160), "metal": (190, 190, 195), "black": (25, 25, 25), "white": (235, 232, 222),
           "brass": (200, 170, 100), "keepout": (120, 120, 120)}


def cm(v):
    return v / 10.0


def P(x, y, z=0.0):
    return adsk.core.Point3D.create(cm(x), cm(y), cm(z))


def outline(sk):
    """PCB outline: 50.01 x 42 mm, R2 corners, notch under the module antenna (top right, floor at y = 37)."""
    L, A = sk.sketchCurves.sketchLines, sk.sketchCurves.sketchArcs
    def line(a, b):
        L.addByTwoPoints(P(*a), P(*b))
    def arc(c, s, sweep):
        A.addByCenterStartSweep(P(*c), P(*s), math.radians(sweep))
    line((2, 0), (48.01, 0))
    arc((48.01, 2), (48.01, 0), 90)
    line((50.01, 2), (50.01, 35.85))
    arc((48.86, 35.85), (50.01, 35.85), 90)
    line((48.86, 37.0), (30.6, 37.0))
    line((30.6, 37.0), (30.6, 40.0))
    arc((28.6, 40.0), (30.6, 40.0), 90)
    line((28.6, 42.0), (2, 42.0))
    arc((2, 40.0), (2, 42.0), 90)
    line((0, 40.0), (0, 2))
    arc((2, 2), (0, 2), 90)
    for x, y, _ in NUTS:
        sk.sketchCurves.sketchCircles.addByCenterRadius(P(x, y), cm(PCB_HOLE_D / 2))


def appearance(design, lib, key):
    """Plain coloured copy of a Fusion library plastic, one per colour (None if the library is unavailable)."""
    name = "mz_controller_" + key
    a = design.appearances.itemByName(name)
    if a:
        return a
    base = lib.appearances.itemById("Prism-115") if lib else None
    if not base:
        return None
    a = design.appearances.addByCopy(base, name)
    for prop in a.appearanceProperties:
        if isinstance(prop, adsk.core.ColorProperty) and prop.value:
            r, g, b = COLOURS[key]
            prop.value = adsk.core.Color.create(r, g, b, 255)
            break
    return a


def run(ctx):
    app = adsk.core.Application.get()
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.ParametricDesignType
    root = design.rootComponent
    lib = app.materialLibraries.itemById("BA5EE55E-9982-449B-9D66-9F036540E140")

    sk = root.sketches.add(root.xYConstructionPlane)
    sk.name = "pcb_outline"
    outline(sk)
    prof = max(sk.profiles, key=lambda p: p.areaProperties().area)
    ext = root.features.extrudeFeatures.addSimple(
        prof, adsk.core.ValueInput.createByReal(cm(PCB_T)), adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ext.name = "pcb"
    pcb = ext.bodies.item(0)
    pcb.name = "pcb"

    tbm = adsk.fusion.TemporaryBRepManager.get()
    bf = root.features.baseFeatures.add()
    bf.name = "parts_envelope"
    bf.startEdit()
    colour_of = {}
    for name, (x0, x1, y0, y1, z0, z1, colour) in PARTS.items():
        box = adsk.core.OrientedBoundingBox3D.create(
            P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), adsk.core.Vector3D.create(1, 0, 0),
            adsk.core.Vector3D.create(0, 1, 0), cm(x1 - x0), cm(y1 - y0), cm(z1 - z0))
        root.bRepBodies.add(tbm.createBox(box), bf).name = name
        colour_of[name] = colour
    for x, y, name in NUTS:   # SMD nut: body on the front, spigot in the PCB hole, threaded bore
        body = tbm.createCylinderOrCone(P(x, y, F), cm(NUT_D / 2), P(x, y, F + NUT_H), cm(NUT_D / 2))
        spigot = tbm.createCylinderOrCone(P(x, y, F - 1.5), cm(PCB_HOLE_D / 2), P(x, y, F), cm(PCB_HOLE_D / 2))
        tbm.booleanOperation(body, spigot, adsk.fusion.BooleanTypes.UnionBooleanType)
        bore = tbm.createCylinderOrCone(P(x, y, F - 2), cm(NUT_BORE / 2), P(x, y, F + NUT_H + 1), cm(NUT_BORE / 2))
        tbm.booleanOperation(body, bore, adsk.fusion.BooleanTypes.DifferenceBooleanType)
        root.bRepBodies.add(body, bf).name = name
        colour_of[name] = "brass"
    bf.finishEdit()

    colour_of["pcb"] = "pcb"
    applied = 0
    for b in root.bRepBodies:
        a = appearance(design, lib, colour_of.get(b.name, "keepout"))
        if a:
            b.appearance = a
            applied += 1
    root.bRepBodies.itemByName("back_smd_envelope").opacity = 0.35

    # joint origin on the mating face of J1 (plugs onto the HUB75 input of a panel)
    j1 = root.bRepBodies.itemByName("hub75_j1_header")
    face = min(j1.faces, key=lambda f: f.centroid.z)
    geo = adsk.fusion.JointGeometry.createByPlanarFace(face, None, adsk.fusion.JointKeyPointTypes.CenterKeyPoint)
    jo = root.jointOrigins.add(root.jointOrigins.createInput(geo))
    jo.name = "hub75_j1"

    bb = pcb.boundingBox
    size = [round((getattr(bb.maxPoint, a) - getattr(bb.minPoint, a)) * 10, 2) for a in "xyz"]
    print("pcb", size, "bodies", root.bRepBodies.count, "appearances", applied, "joint origin",
          [round(v * 10, 2) for v in jo.geometry.origin.asArray()])
