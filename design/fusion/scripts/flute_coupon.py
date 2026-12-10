# Flute coupon (2026-12-10), separate Fusion design "megazillo-test-coupons": a slice of the top frame border around
# the cut x = -80 (end of frame_left, end of frame_top), copied from the design "megazillo" with its flutes
# (relief.py): 3 flutes at flute_pitch, the cut at the bottom of the middle one; the slice is as wide as the pitch
# needs (at least 26 mm, for the key pockets). The flutes are those of megazillo, so the coupon follows its
# parameters: rerun run after changing them.
# What to judge on the print: the front lip (lip_t - flute_d left at the bottom of a flute), the flutes on the
# rounded edge and their spacing, and how well the cut hides once the two pieces are joined by a key.
# Keys: 6 dovetail keys, numbered 1 to 6 on their back face, each with another fit (clearance per side in the pocket,
# mm): 1 = 0.20, 2 = 0.15, 3 = 0.10 (key_fit of megazillo v20), 4 = 0.05, 5 = 0, 6 = -0.05. Built like frame_split.py
# (bow tie of the pocket shrunk by 2 x fit in length, height and neck, depth key_d - fit). Push them in turn into
# the pockets across the cut of the coupon and keep the one that goes in with a light press; then set key_fit.
#
# Run in Fusion (MCP fusion360) with "megazillo" active and "megazillo-test-coupons" open:
#   p = r'<repo>\design\fusion\scripts\flute_coupon.py'
#   (<repo>: this repository as Windows sees it, e.g. its \\wsl.localhost\... path)
#   ns = {'__file__': p, '__name__': 'flute_coupon'}; exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), ns)
#   ns['run'](None)      # build (or rebuild) the coupon in megazillo-test-coupons
#   ns['export'](None)   # STL of each piece in %TEMP%\megazillo\export\flute_coupon (+ flute_coupon.json)
import adsk.core, adsk.fusion, os

LIB = os.path.join(os.path.dirname(__file__), 'lib.py')
exec(compile(open(LIB, encoding='utf-8').read(), LIB, 'exec'))
FC = os.path.join(os.path.dirname(__file__), 'fit_coupons.py')
_fc = {'__file__': FC, '__name__': 'fit_coupons_lib'}
exec(compile(open(FC, encoding='utf-8').read(), FC, 'exec'), _fc)
write_stl = _fc['write_stl']

SOURCE_DOC = 'megazillo'
COUPON_DOC = 'megazillo-test-coupons'
COMP = 'flute_coupon'
SOURCES = ['frame_left', 'frame_top']
KEY_FITS = [0.20, 0.15, 0.10, 0.05, 0.0, -0.05]   # mm per side, keys numbered 1 to 6
KEY_PARAMS = ['band_d', 'key_l', 'key_h', 'key_neck', 'key_d', 'key_z']
KEY_X0, KEY_DX = 3.0, 3.0      # cm: keys in a row to the right of the coupon
SLICE_Z = (7.0, 9.25)           # cm, the top border
OLD_PARAMS = ['flute_w', 'flute_d', 'flute_pitch', 'flute_n']   # of the first coupon, which cut its own flutes


def find_doc(name):
    for doc in app.documents:
        if doc.name == name or doc.name.startswith(name + ' v'):
            return doc
    raise RuntimeError('document not open: ' + name)


def slices():
    src = find_doc(SOURCE_DOC)
    src.activate()
    root = design().rootComponent
    tbm = adsk.fusion.TemporaryBRepManager.get()
    cut = ev('frame_cut')
    half = max(1.3, ev('flute_pitch') + ev('flute_w') / 2 + 0.15)    # 3 flutes, a land at each end
    cz = (SLICE_Z[0] + SLICE_Z[1]) / 2
    box = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        P3(-cut, 2.4, cz), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
        2 * half, 6.0, SLICE_Z[1] - SLICE_Z[0]))
    move = adsk.core.Matrix3D.create()
    move.translation = adsk.core.Vector3D.create(cut, 0, 0)          # the cut at x = 0
    out = {}
    for o in root.allOccurrences:
        for b in o.bRepBodies:
            if b.name in SOURCES and b.name not in out:
                t = tbm.copy(b)
                tbm.booleanOperation(t, tbm.copy(box), adsk.fusion.BooleanTypes.IntersectionBooleanType)
                tbm.transform(t, move)
                out[b.name] = t
    assert sorted(out) == sorted(SOURCES), sorted(out)
    kp = {n: design().userParameters.itemByName(n).value for n in KEY_PARAMS}    # cm
    info = {'pitch': round(ev('flute_pitch') * 10, 2), 'width': round(2 * half * 10, 2)}
    return out, kp, src.dataFile.latestVersionNumber, info


def run(ctx):
    bodies, kp, version, info = slices()
    doc = find_doc(COUPON_DOC)
    doc.activate()
    d = design()
    root = d.rootComponent
    for o in occurrences_of(COMP):
        o.deleteMe()
    for name in OLD_PARAMS:
        p = d.userParameters.itemByName(name)
        if p:
            p.deleteMe()
    set_params([(n, '%.4f mm' % (kp[n] * 10), 'Copied from megazillo v%d' % version) for n in KEY_PARAMS])
    occ = new_component(COMP)
    comp = occ.component
    occ.activate()

    bf = comp.features.baseFeatures.add()
    bf.name = 'frame_slices_v%d' % version
    bf.startEdit()
    for name in SOURCES:
        comp.bRepBodies.add(bodies[name], bf)
    bf.finishEdit()
    for name, b in zip(SOURCES, comp.bRepBodies):      # same order as added; names set after finishEdit
        b.name = 'coupon_' + name
    build_keys(comp)
    d.activateRootComponent()
    print('coupon from megazillo v%d (+ unsaved changes if any):' % version, info,
          {b.name: round(b.volume * 1000, 2) for b in comp.bRepBodies}, 'warnings', unhealthy())


def bow(sk, x, y, z, l, h, neck):
    pts = [(-l / 2, -h / 2), (-l / 2, h / 2), (0, neck / 2), (l / 2, h / 2), (l / 2, -h / 2), (0, -neck / 2)]
    p = [sk.modelToSketchSpace(P3(x + a, y, z + b)) for a, b in pts]
    for i in range(len(p)):
        sk.sketchCurves.sketchLines.addByTwoPoints(p[i], p[(i + 1) % len(p)])


def build_keys(comp):
    yb, kz = ev('band_d'), ev('key_z')
    l, h, n = ev('key_l'), ev('key_h'), ev('key_neck')
    pl = plane_y(comp, 'band_d', 'pl_key_back')
    toward_front = NEG if toward_wall(comp) == POS else POS
    for i, f_mm in enumerate(KEY_FITS):
        k, f = i + 1, f_mm / 10
        x = KEY_X0 + i * KEY_DX
        sk = sketch(comp, pl, 'key_%d' % k)
        bow(sk, x, yb, kz, l - 2 * f, h - 2 * f, n - 2 * f)
        key = extrude(comp, sk.profiles.item(0), NEW, '%.3f mm' % ((ev('key_d') - f) * 10), toward_front, 'key_%d' % k)
        body = key.bodies.item(0)
        body.name = 'coupon_key_%d' % k
        face = key.startFaces.item(0)                       # back face, on top when printed
        sk = comp.sketches.add(face)
        sk.name = 'sk_key_%d_label' % k
        c = sk.modelToSketchSpace(P3(x - l / 4, yb, kz))
        ti = sk.sketchTexts.createInput2(str(k), 0.24)
        ti.setAsMultiLine(P3(c.x - 0.15, c.y - 0.15, 0), P3(c.x + 0.15, c.y + 0.15, 0),
                          adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                          adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        txt = sk.sketchTexts.add(ti)
        txt.isVerticalFlip = True       # the face sketch has its x reversed: mirror left-right to read it from outside
        extrude(comp, txt, CUT, '0.3 mm', NEG, 'key_%d_label' % k, [body])


def probe(ctx=None):
    """Depth of the front face and of the top face at the flute centres and between them (mm)."""
    d = design()
    comp = occurrences_of(COMP)[0].component
    root = d.rootComponent
    res = {}
    for x in (-16, -8, 0, 0.4, 8, 16, 18):
        hf = root.findBRepUsingRay(P3(x / 10, -1, 8.35), adsk.core.Vector3D.create(0, 1, 0),
                                   adsk.fusion.BRepEntityTypes.BRepFaceEntityType, -1, False)
        ht = root.findBRepUsingRay(P3(x / 10, 2.0, 10.0), adsk.core.Vector3D.create(0, 0, -1),
                                   adsk.fusion.BRepEntityTypes.BRepFaceEntityType, -1, False)
        res[x] = (hf.count and round(hf.item(0).pointOnFace.y * 10, 2), ht.count and round(ht.item(0).pointOnFace.z * 10, 2))
    print('x: (front y, top z)', res)


def export(ctx):
    doc = app.activeDocument
    assert doc.name.startswith(COUPON_DOC), doc.name
    out = os.path.join(os.environ['TEMP'], 'megazillo', 'export', 'flute_coupon')
    os.makedirs(out, exist_ok=True)
    comp = occurrences_of(COMP)[0].component
    info = {}
    for b in comp.bRepBodies:
        mc = b.meshManager.createMeshCalculator()
        mc.setQuality(adsk.fusion.TriangleMeshQualityOptions.HighQualityTriangleMesh)
        m = mc.calculate()
        write_stl(os.path.join(out, b.name + '.stl'), m.nodeCoordinatesAsDouble, m.nodeIndices, 'megazillo ' + b.name + ' (mm)')
        info[b.name] = (m.triangleCount, round(b.volume * 1000, 2))
    print(out, info)
