# Front stack of the Megazillo design: acrylic and the 6 panels, to see the space they take.
# Along y: lip 0..3 | acrylic 3..6 (slot to 6.2) | panel LED face at 6.2, on the acrylic (no grid since 2026-12-09).
#
# Components: acrylic (one body), panels (6 occurrences of the Adafruit 5036 model from models/: same outline and
# inserts as the MuenLed panels, back at 14.5 and the 2 rear pins to 17.5; connectors not modelled). The bottom row is turned 180 deg about the depth
# axis (serpentine chain: top-left OUT -> bottom-left IN, short ribbons; decision of 2026-12-09).
# Panel model frame: origin at a corner, x 0..160, y 0..80, LED face at z = 0, back (inserts) at z = 17.5.
# Top row placed as in Blender (rotation -90 deg about X): model x -> x, model y -> -z, model z -> +y (towards the
# wall); bottom row: model x -> -x, model y -> +z.
import adsk.core, adsk.fusion, os

LIB = os.path.join(os.path.dirname(__file__), 'lib.py')
exec(compile(open(LIB, encoding='utf-8').read(), LIB, 'exec'))

PANEL_W, PANEL_H = 160.0, 80.0
CENTRES = [(cx, cz) for cz in (40.0, -40.0) for cx in (-160.0, 0.0, 160.0)]   # top row first, left to right


def matrix(cx, cz, y0, w=PANEL_W, h=PANEL_H, turned=False):
    """Model frame of a 160 x 80 corner-origin part to its place (mm in, cm out); turned: 180 deg about y."""
    V = adsk.core.Vector3D.create
    m = adsk.core.Matrix3D.create()
    if turned:
        m.setWithCoordinateSystem(P3((cx + w / 2) / 10, y0 / 10, (cz - h / 2) / 10), V(-1, 0, 0), V(0, 0, 1), V(0, 1, 0))
    else:
        m.setWithCoordinateSystem(P3((cx - w / 2) / 10, y0 / 10, (cz + h / 2) / 10), V(1, 0, 0), V(0, 0, -1), V(0, 1, 0))
    return m


def assembly(name):
    occ = new_component(name)
    occ.isGroundToParent = True
    return occ, occ.component


def place_front(ctx):
    check_doc()
    d = design()
    root = d.rootComponent
    for n in ('acrylic', 'panels'):
        assert not occurrences_of(n), n + ' already there'
    for o in list(root.occurrences):          # probe insert left by the orientation check
        if o.component.name.startswith('panel_P2.5'):
            o.deleteMe()

    # acrylic: one body in the slot, smoked
    occ, comp = assembly('acrylic')
    occ.activate()
    sk = sketch(comp, plane_y(comp, 'lip_t', 'plane_acrylic'), 'acrylic')
    centered_rect(sk, 'acr_w', 'acr_h')
    body = extrude(comp, sk.profiles.item(0), NEW, 'acr_t', toward_wall(comp), 'acrylic').bodies.item(0)
    body.name = 'acrylic_smoked_30'
    body.appearance = appearance('smoke')
    body.opacity = 0.88                      # black rather than grey, 2026-12-09 (was 0.45)
    body.appearance.appearanceProperties.itemById('surface_roughness').value = 0.05   # glossy: the matte plastic
    #                                                     (0.71) looked grey
    d.activateRootComponent()

    # panels: external model, 6 occurrences
    p_occ, p_comp = assembly('panels')
    models = app.activeDocument.dataFile.parentFolder.dataFolders.itemByName('models')
    df = [models.dataFiles.item(i) for i in range(models.dataFiles.count)
          if models.dataFiles.item(i).name.startswith('panel_P2.5_64x32_adafruit_5036')][0]
    y0 = ev('lip_t + slot_t') * 10
    for cx, cz in CENTRES:
        o = p_comp.occurrences.addByInsert(df, matrix(cx, cz, y0, turned=cz < 0), True)
        o.isGroundToParent = True

    def span(occs):
        lo, hi = [1e9] * 3, [-1e9] * 3
        def walk(o):
            for b in o.bRepBodies:
                bb = b.boundingBox
                for i in range(3):
                    lo[i] = min(lo[i], bb.minPoint.asArray()[i]); hi[i] = max(hi[i], bb.maxPoint.asArray()[i])
            for c in o.childOccurrences:
                walk(c)
        for o in occs:
            walk(o)
        return [round(v * 10, 2) for v in lo], [round(v * 10, 2) for v in hi]
    print('acrylic', bbox_mm(body), 'panels', span([p_occ]), 'count', p_comp.occurrences.count,
          'warnings', unhealthy())


# Controller: Waveshare ESP32-S3-RGB-Matrix (models/controller_waveshare_ESP32-S3-RGB-Matrix) plugged on the HUB75
# input of the top-right panel (seen from the front). Board frame: front view x right, y up, origin bottom-left,
# z = 0 on the PCB back (J1 side). Seen from the back of the display: board x -> world -x, board y -> world +z,
# board z -> world +y. Position from the user's close-up photo (2026-12-09, sources/muenled-received-back-controller-
# closeup.png, +-1 mm): board origin at back-view (22.5, 7.7) of the panel (back-view bx = 240 - x, by = z): bottom
# edge level with the bottom insert row, the GND nut over part of the bottom middle insert, the corner insert free.
# Modelled flat, PCB back on the panel back (14.5) + 0.1; the real board is slightly lifted by the panel rim.
# Checked: no interference with the panels, the frame, the acrylic or the side plates.
CTRL_BX0, CTRL_BY0, CTRL_PCB_BACK = 22.5, 7.7, 14.6


def place_controller(ctx):
    check_doc()
    d = design()
    root = d.rootComponent
    assert not [o for o in root.occurrences if o.component.name.startswith('controller_waveshare')]
    models = app.activeDocument.dataFile.parentFolder.dataFolders.itemByName('models')
    df = [models.dataFiles.item(i) for i in range(models.dataFiles.count)
          if models.dataFiles.item(i).name.startswith('controller_waveshare')][0]
    V = adsk.core.Vector3D.create
    y = ev('lip_t + slot_t') * 10 + CTRL_PCB_BACK
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(P3((240 - CTRL_BX0) / 10, y / 10, CTRL_BY0 / 10), V(-1, 0, 0), V(0, 0, 1), V(0, 1, 0))
    o = root.occurrences.addByInsert(df, m, True)
    o.isGroundToParent = False
    if d.snapshots.hasPendingSnapshot:
        d.snapshots.add()
    print('controller', o.name, [round(v * 10, 1) for v in o.transform2.translation.asArray()])
