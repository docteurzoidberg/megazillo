# Speaker mount coupon (2026-12-11), separate Fusion design "megazillo-test-coupons": a plate as thick as the back
# cover, carrying the mount planned for the kit's 8 ohm 5 W speaker in cover_right, to try it before reprinting
# that piece. Same frame as megazillo (y = 44 inner face of the cover, y = 48 wall side), speaker long axis along z.
# - pocket: the membrane face of the speaker (45 x 100 rectangle + POCKET_CLR per side), POCKET_P deep in the inner
#   face; at each corner a square notch (the speaker's face is notched there, under its ear), its two sides tangent to
#   the column and its inner corner rounded on the column (maintainer's sketch, 2026-12-12): straight edges of the
#   pocket 27.5 at the ends and 82.5 along the sides (maintainer: about 28 and 84);
# - 4 columns standing on the inner face, under the 4 ears; the ears sit SPK_EAR_DROP below the membrane face;
# - FHC M4 x 20 from the wall side (countersunk, flush), M4 nut on the ear, no washer: the nut (7 across flats)
#   covers the ear hole (about 6.5); M4 since 2026-12-11 (the first print had M3 holes);
# - 2 grilles of slots across the speaker, in front of the membranes, through the floor of the pocket.
# Speaker dimensions: GrabCAD model (docs/hardware/waveshare-esp32-s3-rgb-matrix/sources/README.md), corrected after
# the first coupon was tried with the speaker (maintainer's sketch of 2026-12-11): the outline is right, but its
# straight edges were too short (end 25.6, long side 80.6: the R 10 notches of the model are square notches with a
# rounded inner corner on the speaker) and the columns 2 mm too far apart on both axes (38 x 93 -> 36 x 91); ears 9.5
# below the face (ruler).
# The plate keeps the pocket and its grilles (the maintainer's choice, over the window through the cover tried the same day).
# What to judge on the print: the speaker drops into the pocket without play or forcing, the ears rest on the
# columns with the face on the floor of the pocket, the screws sit flush on the wall side, the sound through the
# slots.
# Print: wall side (y = 48) on the bed, columns up.
#
# Run in Fusion (MCP fusion360) with "megazillo-test-coupons" open (it is opened from the megazillo folder if not):
#   p = r'<repo>\design\fusion\scripts\speaker_coupon.py'
#   (<repo>: this repository as Windows sees it, e.g. its \\wsl.localhost\... path)
#   ns = {'__file__': p, '__name__': 'speaker_coupon'}; exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), ns)
#   ns['run'](None)      # build (or rebuild) the coupon
#   ns['probe'](None)    # check pocket, columns, holes and slots on the body
#   ns['export'](None)   # STL in %TEMP%\megazillo\export\speaker_coupon
import adsk.core, adsk.fusion, os, math

LIB = os.path.join(os.path.dirname(__file__), 'lib.py')
exec(compile(open(LIB, encoding='utf-8').read(), LIB, 'exec'))
FC = os.path.join(os.path.dirname(__file__), 'fit_coupons.py')
_fc = {'__file__': FC, '__name__': 'fit_coupons_lib'}
exec(compile(open(FC, encoding='utf-8').read(), FC, 'exec'), _fc)
write_stl = _fc['write_stl']

COUPON_DOC = 'megazillo-test-coupons'
PROJECT, FOLDER = "Drzoid's First Project", 'megazillo'
COMP = 'speaker_coupon'

# speaker, mm, from its centre (x across, z along)
SPK_W, SPK_L = 45.0, 100.0          # membrane face: outline
SPK_EAR_X, SPK_EAR_Z = 18.0, 45.5   # ear hole centres, column axes (36 x 91, 2 mm closer than the first coupon)
SPK_EAR_DROP = 9.5                  # ear face (membrane side) below the membrane face (ruler)
SPK_MEMB_Z = 22.5                   # membrane centres; openings 35 across
# mount, mm
COVER_Y, COVER_T = 44.0, 4.0        # inner face of the back cover, thickness (megazillo depth - cover_t, cover_t)
POCKET_P, POCKET_CLR = 2.0, 0.3     # pocket depth, clearance per side
COL_D = 8.5                         # columns
SCREW_D, CSK_D = 4.5, 9.0           # M4 clearance, 90 deg countersink of the FHC head (megazillo spk_screw_d, spk_csk_d)
SLOT_W, SLOT_PITCH, GRILLE_D = 2.0, 4.0, 32.0   # slots along x, inside a circle of GRILLE_D per membrane
MARGIN, PLATE_R = 5.0, 3.0          # plate edge around the speaker outline, plate corner radius
GAP = 1.0                           # cm, from the coupons already in the design


def find_doc(name):
    for doc in app.documents:
        if doc.name == name or doc.name.startswith(name + ' v'):
            return doc
    return None


def open_coupons():
    doc = find_doc(COUPON_DOC)
    if doc:
        return doc
    proj = [p for p in app.data.dataProjects if p.name == PROJECT][0]
    folder = proj.rootFolder.dataFolders.itemByName(FOLDER)
    df = [f for f in folder.dataFiles if f.name == COUPON_DOC][0]
    return app.documents.open(df, True)


def mm(v):
    return v / 10.0


def run(ctx):
    doc = open_coupons()
    doc.activate()
    d = design()
    root = d.rootComponent
    for o in occurrences_of(COMP):
        o.deleteMe()
    others = [b.boundingBox.maxPoint.x for o in root.allOccurrences if o.component.name != 'wall_feet_tools'
              for b in o.bRepBodies] + \
             [b.boundingBox.maxPoint.x for b in root.bRepBodies]
    x0 = (max(others) if others else 0.0) + GAP + mm(SPK_W / 2 + MARGIN)     # cm, coupon centre
    occ = new_component(COMP)
    comp = occ.component
    occ.activate()
    wall, front = toward_wall(comp), (NEG if toward_wall(comp) == POS else POS)
    y_in, y_out = mm(COVER_Y), mm(COVER_Y + COVER_T)
    pl_in = plane_y(comp, '%g mm' % COVER_Y, 'pl_spk_inner')
    pl_floor = plane_y(comp, '%g mm' % (COVER_Y + POCKET_P), 'pl_spk_pocket_floor')
    pl_out = plane_y(comp, '%g mm' % (COVER_Y + COVER_T), 'pl_spk_wall_side')

    # plate
    sk = sketch(comp, pl_in, 'spk_plate')
    hw, hl = mm(SPK_W / 2 + MARGIN), mm(SPK_L / 2 + MARGIN)
    sk.sketchCurves.sketchLines.addTwoPointRectangle(sk.modelToSketchSpace(P3(x0 - hw, y_in, -hl)),
                                                     sk.modelToSketchSpace(P3(x0 + hw, y_in, hl)))
    plate = extrude(comp, sk.profiles.item(0), NEW, '%g mm' % COVER_T, wall, 'spk_plate').bodies.item(0)
    plate.name = 'speaker_coupon'
    fillet(comp, [e for e, a, b in line_edges(plate, 'y')], '%g mm' % PLATE_R, 'spk_plate_corners')

    # columns, standing on the inner face towards the front
    pts = [(x0 + sx * mm(SPK_EAR_X), sz * mm(SPK_EAR_Z)) for sx in (-1, 1) for sz in (-1, 1)]
    sk = sketch(comp, pl_in, 'spk_columns')
    for x, z in pts:
        sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(P3(x, y_in, z)), mm(COL_D / 2))
    extrude(comp, profiles(sk), JOIN, '%g mm' % (SPK_EAR_DROP - POCKET_P), front, 'spk_columns', [plate])

    # pocket: membrane face outline + clearance
    sk = sketch(comp, pl_in, 'spk_pocket')
    # each corner: a square notch, sides tangent to the column, inner corner on the column (arc centred on it)
    a, l = SPK_W / 2 + POCKET_CLR, SPK_L / 2 + POCKET_CLR
    xc, zc, r = SPK_EAR_X, SPK_EAR_Z, COL_D / 2
    S = lambda x, z: sk.modelToSketchSpace(P3(x0 + mm(x), y_in, mm(z)))
    k = 1 / math.sqrt(2)

    def corner(sx, sz):        # path from the long edge to the short edge, around the notch
        return [('L', (sx * a, sz * (zc - r))), ('L', (sx * xc, sz * (zc - r))),
                ('A', (sx * (xc - r * k), sz * (zc - r * k)), (sx * (xc - r), sz * zc)), ('L', (sx * (xc - r), sz * l))]

    def reverse(path):         # same corner, from the short edge to the long edge
        p1, p2, p3, p4 = [s[-1] for s in path]
        return [('L', p4), ('L', p3), ('A', path[2][1], p2), ('L', p1)]

    c1, c2, c3, c4 = corner(1, 1), corner(-1, 1), corner(-1, -1), corner(1, -1)
    path = c1[1:] + reverse(c2) + c3 + reverse(c4) + [c1[0]]       # closed: ends where it starts
    L, A = sk.sketchCurves.sketchLines, sk.sketchCurves.sketchArcs
    first = cur = None
    start = c1[0][1]
    for j, s in enumerate(path):
        end = s[-1]
        p_from = cur if cur is not None else S(*start)
        last = j == len(path) - 1
        p_to = first if last else S(*end)
        if s[0] == 'L':
            e = L.addByTwoPoints(p_from, p_to)
            sp, ep = e.startSketchPoint, e.endSketchPoint
        else:
            e = A.addByThreePoints(p_from, S(*s[1]), p_to)
            sp, ep = e.startSketchPoint, e.endSketchPoint
            if sp.geometry.distanceTo(S(*end)) < ep.geometry.distanceTo(S(*end)):
                sp, ep = ep, sp
        if first is None:
            first = sp
        cur = ep
    pocket_prof = max(profiles(sk), key=prof_area)
    extrude(comp, pocket_prof, CUT, '%g mm' % POCKET_P, wall, 'spk_pocket', [plate])

    # grilles: slots along x through the floor of the pocket
    sk = sketch(comp, pl_floor, 'spk_grilles')
    R = mm(GRILLE_D / 2)
    n_slots = 0
    for zc in (-mm(SPK_MEMB_Z), mm(SPK_MEMB_Z)):
        k = 0
        while True:
            o = mm(SLOT_PITCH / 2 + k * SLOT_PITCH)                 # slot centre offset from the membrane centre
            edge = o + mm(SLOT_W / 2)
            if edge >= R:
                break
            half = math.sqrt(R * R - edge * edge)
            for s in (-1, 1):
                z = zc + s * o
                sk.sketchCurves.sketchLines.addTwoPointRectangle(
                    sk.modelToSketchSpace(P3(x0 - half, mm(COVER_Y + POCKET_P), z - mm(SLOT_W / 2))),
                    sk.modelToSketchSpace(P3(x0 + half, mm(COVER_Y + POCKET_P), z + mm(SLOT_W / 2))))
                n_slots += 1
            k += 1
    extrude(comp, profiles(sk), CUT, '%g mm' % (COVER_T - POCKET_P + 0.5), wall, 'spk_grilles', [plate])

    # screws: countersunk from the wall side, through plate and column
    sk = sketch(comp, pl_out, 'spk_screws')
    coll = adsk.core.ObjectCollection.create()
    for x, z in pts:
        coll.add(sk.sketchPoints.add(sk.modelToSketchSpace(P3(x, y_out, z))))
    hf = comp.features.holeFeatures
    hi = hf.createCountersinkInput(VI('%g mm' % SCREW_D), VI('%g mm' % CSK_D), VI('90 deg'))
    hi.setPositionBySketchPoints(coll)
    hi.setDistanceExtent(VI('%g mm' % (COVER_T + SPK_EAR_DROP - POCKET_P + 1)))
    n = sk.xDirection.crossProduct(sk.yDirection)
    hi.isDefaultDirection = n.y > 0
    hi.participantBodies = [plate]
    hf.add(hi).name = 'spk_screws'

    a_ = appearance('petg_black')
    if a_:
        plate.appearance = a_
    d.activateRootComponent()
    print('speaker coupon at x0 = %.1f mm, slots %d, bodies %d, volume %.1f cm3, bbox %s, warnings %s'
          % (x0 * 10, n_slots, comp.bRepBodies.count, plate.volume, bbox_mm(plate), unhealthy()))


def probe(ctx=None):
    """Depths along rays from the front (towards the wall) at the pocket, the columns, the holes and a slot."""
    d = design()
    occ = occurrences_of(COMP)[0]
    body = occ.bRepBodies.item(0)
    bb = body.boundingBox
    x0 = (bb.minPoint.x + bb.maxPoint.x) / 2
    root = d.rootComponent

    def hits(x, z):
        pts = adsk.core.ObjectCollection.create()
        root.findBRepUsingRay(P3(x, 0, z), adsk.core.Vector3D.create(0, 1, 0),
                              adsk.fusion.BRepEntityTypes.BRepFaceEntityType, -1, False, pts)
        return sorted(round(p.y * 10, 2) for p in pts)
    res = {
        'centre (pocket floor 46, back 48)': hits(x0, 0),
        'plate edge (44, 48)': hits(x0 + mm(SPK_W / 2 + MARGIN - 1), 0),
        'column wall (36.5, 48)': hits(x0 + mm(SPK_EAR_X + COL_D / 2 - 0.5), mm(SPK_EAR_Z)),
        'screw axis (none)': hits(x0 + mm(SPK_EAR_X), mm(SPK_EAR_Z)),
        'slot centre (none)': hits(x0, mm(SPK_MEMB_Z + SLOT_PITCH / 2)),
        'between slots (46, 48)': hits(x0, mm(SPK_MEMB_Z)),
        'notch, outside pocket (44, 48)': hits(x0 + mm(SPK_W / 2 - 1), mm(SPK_L / 2 - 1)),
        'pocket at the end of the short edge (46, 48)': hits(x0 + mm(SPK_EAR_X - COL_D / 2 - 0.3), mm(SPK_L / 2)),
        'notch beside the short edge (44, 48)': hits(x0 + mm(SPK_EAR_X - COL_D / 2 + 0.3), mm(SPK_L / 2)),
        'pocket at the end of the long edge (46, 48)': hits(x0 + mm(SPK_W / 2), mm(SPK_EAR_Z - COL_D / 2 - 0.3)),
        'notch beside the long edge (44, 48)': hits(x0 + mm(SPK_W / 2), mm(SPK_EAR_Z - COL_D / 2 + 0.3)),
        'pocket at the rounded corner (46, 48)': hits(x0 + mm(SPK_EAR_X - COL_D / 2 * 0.707 - 0.3), mm(SPK_EAR_Z - COL_D / 2 * 0.707 - 0.3)),
        'corner beyond the column (44, 48)': hits(x0 + mm(SPK_W / 2), mm(SPK_L / 2)),
    }
    cyl = sorted({(round(f.geometry.origin.x * 10 - x0 * 10, 2), round(f.geometry.origin.z * 10, 2), round(f.geometry.radius * 20, 2))
                  for f in body.faces if isinstance(f.geometry, adsk.core.Cylinder)})
    for k, v in res.items():
        print(k, v)
    print('cylinders (dx, z, d):', cyl)


def export(ctx):
    doc = app.activeDocument
    assert doc.name.startswith(COUPON_DOC), doc.name
    out = os.path.join(os.environ['TEMP'], 'megazillo', 'export', 'speaker_coupon')
    os.makedirs(out, exist_ok=True)
    body = occurrences_of(COMP)[0].component.bRepBodies.item(0)
    mc = body.meshManager.createMeshCalculator()
    mc.setQuality(adsk.fusion.TriangleMeshQualityOptions.HighQualityTriangleMesh)
    m = mc.calculate()
    write_stl(os.path.join(out, body.name + '.stl'), m.nodeCoordinatesAsDouble, m.nodeIndices, 'megazillo ' + body.name + ' (mm)')
    print(out, m.triangleCount, round(body.volume * 1000, 2))
