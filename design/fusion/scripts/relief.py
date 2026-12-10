# Relief of the enclosure (decision of 2026-12-10, concept renders and flute coupon): flutes on the frame and fins
# on the generic side plate, all driven by user parameters (favourites) to set from the flute coupon
# (flute_coupon.py, design megazillo-test-coupons).
#
# - Flutes (component frame): flute_n grooves flute_w wide and flute_d deep at flute_pitch, centred on x = 0, from the
#   wall over the top (bottom) face, the R5 front edge and the whole front border down to the window. A sketch on a
#   YZ plane at the first flute holds, for the top and the bottom border, a band between the outer contour moved
#   0.1 mm outside (fixed) and the section contour offset inwards by flute_d (offset constraint on a fixed construction
#   contour); it is cut symmetrically over flute_w through the 4 frame pieces, then patterned along x. flute_pitch
#   must divide frame_cut so that the cuts at x = +-frame_cut fall at the bottom of a flute (which also swallows the
#   V-groove). flute_x_max keeps the flutes off the R14 corners. The front lip keeps lip_t - flute_d at the bottom of
#   a flute.
# - Fins (component side_plate, so both occurrences; the right one is hidden behind side_plate_lp16): fin_n slots
#   fin_l x fin_w, fin_d deep from the visible face, at fin_pitch, centred; they stay between the 4 screws.
#
# Run in Fusion (MCP fusion360) with megazillo open:
#   p = r'<repo>\design\fusion\scripts\relief.py'
#   (<repo>: this repository as Windows sees it, e.g. its \\wsl.localhost\... path)
#   ns = {'__file__': p, '__name__': 'relief'}; exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), ns)
#   ns['run'](None)      # once; afterwards change the parameters
#   ns['probe'](None)    # depths at the flutes, the lands and the cuts
import adsk.core, adsk.fusion, math, os

LIB = os.path.join(os.path.dirname(__file__), 'lib.py')
exec(compile(open(LIB, encoding='utf-8').read(), LIB, 'exec'))

FLUTE_PARAMS = [
    ('flute_w', '4 mm', 'Flutes: width (2026-12-10: 2.5, then 4 on request; to set from the flute coupon)'),
    ('flute_d', '0.9 mm', 'Flutes: depth from the outer surface; the front lip keeps lip_t - flute_d (to set from the coupon)'),
    ('flute_pitch', '16 mm', 'Flutes: pitch along x (2026-12-10: 5, then 10, then 16 on request); must divide frame_cut so that the cuts fall in a flute'),
    ('flute_x_max', '230 mm', 'Flutes: largest flute centre, off the R14 corners'),
    ('flute_n', '2 * floor(flute_x_max / flute_pitch) + 1!', 'Flutes: count, centred on x = 0'),
]
FIN_PARAMS = [
    ('fin_w', '3 mm', 'Side plate fins: slot width'),
    ('fin_d', '1.5 mm', 'Side plate fins: slot depth from the visible face (plate plate_t + plate_proud thick)'),
    ('fin_l', '26 mm', 'Side plate fins: slot length across the frame depth'),
    ('fin_pitch', '6 mm', 'Side plate fins: pitch'),
    ('fin_n', '19!', 'Side plate fins: count, centred; keep them between the screws (side_screw_z)'),
]
FRAME_BODIES = ['frame_left', 'frame_right', 'frame_top', 'frame_bottom']
OUT = 0.01                      # cm: band margin outside the part


def find_doc(name):
    for doc in app.documents:
        if doc.name == name or doc.name.startswith(name + ' v'):
            return doc
    raise RuntimeError('document not open: ' + name)


def near(p, q, tol=1e-3):
    return abs(p.x - q.x) < tol and abs(p.y - q.y) < tol and abs(p.z - q.z) < tol


def band(sk, x0, s):
    """Band of the top (s = 1) or bottom (s = -1) border on the sketch at x = x0 (model frame, cm)."""
    H, r = ev('out_h / 2'), ev('edge_r')
    zs, yb = ev('win_h / 2') - 0.1, ev('depth') + 0.1          # start 1 mm inside the window, end 1 mm behind the back

    def sp(y, z):
        q = sk.modelToSketchSpace(P3(x0, y, s * z))
        q.z = 0.0
        return q

    def chain(t):
        """Contour moved t outwards: line on the front face, R5 arc, line on the top face."""
        c45 = math.cos(math.radians(45))
        L, A = sk.sketchCurves.sketchLines, sk.sketchCurves.sketchArcs
        l1 = L.addByTwoPoints(sp(-t, zs), sp(-t, H - r))
        arc = A.addByThreePoints(l1.endSketchPoint, sp(r - (r + t) * c45, H - r + (r + t) * c45), sp(r, H + t))
        end = arc.endSketchPoint if not near(arc.endSketchPoint.geometry, l1.endSketchPoint.geometry) else arc.startSketchPoint
        l2 = L.addByTwoPoints(end, sp(yb, H + t))
        for c in (l1, arc, l2):
            c.isFixed = True
        return l1, arc, l2

    g = sk.geometricConstraints
    contour = chain(0.0)
    inner = None
    for expr in ('flute_d', '-flute_d'):                       # offset side: checked, not trusted
        oc = g.addOffset2(g.createOffsetInput(list(contour), VI(expr)))
        curves = list(oc.childCurves)
        pts = [p for c in curves for p in (c.startSketchPoint, c.endSketchPoint)]
        start = min(pts, key=lambda p: p.geometry.distanceTo(sp(0, zs)))
        m = sk.sketchToModelSpace(start.geometry)
        if m.y > 0:                                            # inside the part (the front face is y = 0)
            inner = curves
            break
        for c in curves:
            c.deleteMe()
    assert inner, 'offset side'
    for c in contour:
        c.isConstruction = True
    pts = [p for c in inner for p in (c.startSketchPoint, c.endSketchPoint)]
    i_start = min(pts, key=lambda p: p.geometry.distanceTo(sp(0, zs)))
    i_end = min(pts, key=lambda p: p.geometry.distanceTo(sp(yb, H)))
    o1, _, o2 = chain(OUT)
    L = sk.sketchCurves.sketchLines
    L.addByTwoPoints(o1.startSketchPoint, i_start)
    L.addByTwoPoints(o2.endSketchPoint, i_end)


def flutes(d):
    occ = occurrences_of('frame')[0]
    comp = occ.component
    assert not comp.features.itemByName('flutes'), 'flutes already built: change the parameters instead'
    bodies = [comp.bRepBodies.itemByName(n) for n in FRAME_BODIES]
    assert all(bodies), FRAME_BODIES
    occ.activate()
    n = d.userParameters.itemByName('flute_n').value
    x0 = -(n - 1) / 2 * ev('flute_pitch')
    pl = offset_plane(comp, comp.yZConstructionPlane, '-( flute_n - 1 ) / 2 * flute_pitch', 'plane_flute_0')
    assert abs(pl.geometry.origin.x - x0) < 1e-6, ('plane side', pl.geometry.origin.x, x0)
    sk = sketch(comp, pl, 'flute_bands')
    band(sk, x0, 1)
    band(sk, x0, -1)
    assert sk.profiles.count == 2, sk.profiles.count
    ext = comp.features.extrudeFeatures
    ei = ext.createInput(adsk.core.ObjectCollection.createWithArray([sk.profiles.item(0), sk.profiles.item(1)]), CUT)
    ei.setSymmetricExtent(VI('flute_w'), True)
    ei.participantBodies = bodies
    cut = ext.add(ei)
    cut.name = 'flute_0'
    rp = comp.features.rectangularPatternFeatures
    pi = rp.createInput(adsk.core.ObjectCollection.createWithArray([cut]), comp.xConstructionAxis, VI('flute_n'),
                        VI('flute_pitch'), adsk.fusion.PatternDistanceType.SpacingPatternDistanceType)
    pi.quantityTwo = VI('1')
    pi.patternComputeOption = adsk.fusion.PatternComputeOptions.AdjustPatternCompute
    rp.add(pi).name = 'flutes'
    d.activateRootComponent()
    return int(n)


def fins(d):
    occ = occurrences_of('side_plate')[0]
    comp = occ.component
    assert not comp.features.itemByName('fins'), 'fins already built: change the parameters instead'
    body = comp.bRepBodies.itemByName('side_plate')
    v0 = body.volume
    occ.activate()
    pl = comp.constructionPlanes.itemByName('plane_plate_screws')          # visible face, plate_t + plate_proud
    assert pl and abs(pl.geometry.origin.z - ev('plate_t + plate_proud')) < 1e-6, 'visible face plane'
    sk = sketch(comp, pl, 'fin_slot')
    y0 = -(d.userParameters.itemByName('fin_n').value - 1) / 2 * ev('fin_pitch')
    rect(sk, 'fin_l', 'fin_w', '( fin_l ) / 2', '( fin_n - 1 ) / 2 * fin_pitch + fin_w / 2', -1, -1, 0.0, y0)
    cut = extrude(comp, sk.profiles.item(0), CUT, 'fin_d', NEG, 'fin_0', [body])
    rp = comp.features.rectangularPatternFeatures
    pi = rp.createInput(adsk.core.ObjectCollection.createWithArray([cut]), comp.yConstructionAxis, VI('fin_n'),
                        VI('fin_pitch'), adsk.fusion.PatternDistanceType.SpacingPatternDistanceType)
    pi.quantityTwo = VI('1')
    pi.patternComputeOption = adsk.fusion.PatternComputeOptions.AdjustPatternCompute
    rp.add(pi).name = 'fins'
    d.activateRootComponent()
    removed = (v0 - comp.bRepBodies.itemByName('side_plate').volume) * 1000
    expected = d.userParameters.itemByName('fin_n').value * ev('fin_l') * ev('fin_w') * ev('fin_d') * 1000
    assert abs(removed - expected) < 1.0, ('fins volume', removed, expected)
    return round(removed, 1)


def run(ctx):
    find_doc(DOC_NAME).activate()
    check_doc()
    d = design()
    set_params(FLUTE_PARAMS + FIN_PARAMS)
    for name, _, _ in FLUTE_PARAMS + FIN_PARAMS:
        d.userParameters.itemByName(name).isFavorite = True
    n = flutes(d)
    removed = fins(d)
    print('flutes', n, 'fins removed mm3', removed, 'warnings', unhealthy())


def probe(ctx=None):
    """Front face depth (y at z = +-83.5) and top / bottom face height (z at y = 20) along x, mm."""
    root = design().rootComponent
    res = {}
    for x in (0, 2.5, 5, -77.5, -80, 80, 228, 230, 232.5, 235):
        row = []
        for s in (1, -1):
            hf = root.findBRepUsingRay(P3(x / 10, -1, s * 8.35), adsk.core.Vector3D.create(0, 1, 0),
                                       adsk.fusion.BRepEntityTypes.BRepFaceEntityType, -1, False)
            ht = root.findBRepUsingRay(P3(x / 10, 2.0, s * 10.0), adsk.core.Vector3D.create(0, 0, -s),
                                       adsk.fusion.BRepEntityTypes.BRepFaceEntityType, -1, False)
            row.append((hf.count and round(hf.item(0).pointOnFace.y * 10, 2),
                        ht.count and round(abs(ht.item(0).pointOnFace.z) * 10, 2)))
        res[x] = row
    print('x: [(top front y, top z), (bottom front y, bottom |z|)]', res)
