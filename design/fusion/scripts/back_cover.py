# Back of the Megazillo enclosure, ported from the Blender mockup (build_enclosure_d.py, style D) to the 48 mm frame.
# Seen from the wall: the frame and the back cover are cut in three at x = +-split_x (between two panels); each third
# is a module (frame section, cover piece, 2 panels screwed to the cover through standoffs).
#
# frame_bosses(ctx): 12 columns inside the frame, against the top and bottom walls, from the front band to the cover
# seat (depth - cover_t), each with an M3 heat-set insert seat opening on the cover side, screw axis cover_screw_m from
# the cover edge. Re-running it replaces the columns (and the cover screw holes, if the cover is there). x = +-split_x / 2,
# +-(split_x + 50), and 4 corner columns that follow the rounded corners (screw on the diagonal); clear of the panel
# wells, supports and side plate pillars with 10 mm borders.
#
# cover_body(ctx): component back_cover, PETG black, inset in the frame (cover_clr per side) from depth - cover_t to the
# wall, cut in three pieces (cover_gap at x = +-split_x), 12 countersunk holes for FHC M3 into the frame columns.
#
# standoffs(ctx): one well per panel corner insert (4 per panel, 24; decision of 2026-12-09, was 6): a tube from
# the cover to the panel back (band_d), joined to its cover piece, bored from the wall side for the CHC M3 head down
# to a floor of well_floor at the panel; the screw length panel_screw_l (favourite parameter) drives the floor.
#
# supports(ctx): per panel, 2 support columns with a pin into the centre bosses of the long sides, and 2 locator
# columns with a hole for the rear pins of the short sides (alignment when screwing), joined to the cover pieces.
#
# speaker_mount(ctx): the Waveshare kit's 8 ohm 5 W speaker in cover_right (2026-12-11), see SPEAKER_PARAMS: it passes
# through a window and stands spk_out beyond the wall side.
#
# Run in Fusion (MCP fusion360): exec this file with __file__ set, then call the function.
import adsk.core, adsk.fusion, os

LIB = os.path.join(os.path.dirname(__file__), 'lib.py')
exec(compile(open(LIB, encoding='utf-8').read(), LIB, 'exec'))

PARAMS = [
    ('split_x', '80 mm', 'Frame and cover: section cuts at x = +-split_x, between two panels'),
    ('boss_w', '10 mm', 'Cover columns: width along x, and 5 mm of material past the screw axis'),
    ('cover_screw_m', '7 mm', 'Back cover screws: axis to the cover edge (2026-12-09: 3.7 was too close)'),
    ('boss_gap', '4 mm', 'Frame columns: the part over the panel edges (10 mm borders) stops short of the panel backs (pins to 3 mm); the part outside the pocket goes down to the band (2026-12-09)'),
    ('cover_screw_z', 'out_h / 2 - wall - cover_clr - cover_screw_m', 'Back cover screws and frame columns: axis height'),
    ('cover_x_in', 'split_x / 2', 'Cover columns and screws: x of the pair of the middle piece (40: clear of the corner wells at 63.3 and the centre supports, 2026-12-09)'),
    ('cover_x_mid', 'split_x + 50 mm', 'Cover columns and screws: x of the inner pair of the side pieces (130: between the corner well at 96.7 and the support at 160, 2026-12-09)'),
    ('corner_col_dx', '8 mm', 'Corner columns: reach along the top and bottom walls from the corner centre (clear of the corner wells)'),
    ('corner_col_dz', '3 mm', 'Corner columns: reach along the flanks below the corner centre (clear of the side plate pillars)'),
    ('corner_col_r', 'corner_r - wall + 0.5 mm', 'Corner columns: outer arc, 0.5 mm into the rounded wall (they follow the corner, 2026-12-09)'),
    ('cover_screw_c', '( corner_r - wall - cover_clr - cover_screw_m ) / sqrt(2)', 'Corner cover screws: offset along x and z from the corner centre, on the diagonal, cover_screw_m from the rounded cover edge'),
    ('boss_hole_p', 'insert_p + 6 mm', 'Cover columns: depth of the M3 hole from the cover seat'),
    ('cover_clr', '0.3 mm', 'Back cover: clearance to the frame walls, per side'),
    ('cover_gap', '0.2 mm', 'Back cover: gap between two pieces at a section cut'),
    ('csk_d', '6.5 mm', 'Back cover: countersink of the FHC M3 heads (90 deg)'),
    ('standoff_d', '10 mm', 'Back cover: wells (hollow standoffs) to the panel inserts, outer diameter'),
    ('well_d', '6.5 mm', 'Back cover: well bore for the CHC M3 head (5.5) from the wall side'),
    ('panel_screw_l', '12 mm', 'CHC M3 into the panel insert, length under the head: drives the well floor (favourite)'),
    ('panel_screw_e', '7 mm', 'Panel screw: length in the panel insert (10.5 max, measured 2026-12-09) (favourite)'),
    ('well_floor', 'panel_screw_l - panel_screw_e', 'Back cover: well floor thickness under the screw head, at the panel back'),
    ('boss_col_d', '9.8 mm', 'Panel supports: column on the ring of the panel centre bosses (outer 9.8)'),
    ('boss_pin_d', '6.6 mm', 'Panel supports: pin into the boss hole (7.0 in the Adafruit model)'),
    ('boss_pin_l', '4 mm', 'Panel supports: pin length into the boss hole (hole at least 4 deep, 2026-12-09) (favourite)'),
    ('boss_edge_m', '7.5 mm', 'Panel bosses (received panels): centre distance from the panel edges (long and short), half the 15 mm pitch of the coupons, tried both ways; their empty bosses are symmetric (panel turned 180 deg), unlike the Adafruit model (7.2 / 7.3, middle ones 1.05 off), 2026-12-09'),
    ('pin_col_d', '7 mm', 'Panel locators: column around each rear pin of the panels'),
    ('pin_hole_d', '2.6 mm', 'Panel locators: hole for the rear pin (2 mm measured)'),
    ('pin_hole_p', '3.5 mm', 'Panel locators: hole depth (pin 2.5 measured, 3 in the model)'),
]


def cover_screw_points():
    """(x, z) in cm of the 12 cover screws: 8 on rectangular columns (x = +-cover_x_in, +-cover_x_mid, z = +-cover_screw_z)
    and 4 on the corner columns, on the diagonal of the rounded corners."""
    zs = ev('cover_screw_z')
    pts = [(sx * ev(e), sz * zs) for e in ('cover_x_in', 'cover_x_mid') for sx in (-1, 1) for sz in (1, -1)]
    cx, cz, c = ev('out_w / 2 - corner_r'), ev('out_h / 2 - corner_r'), ev('cover_screw_c')
    pts += [(sx * (cx + c), sz * (cz + c)) for sx in (-1, 1) for sz in (1, -1)]
    return pts


def frame_bosses(ctx):
    check_doc()
    d = design()
    set_params(PARAMS)
    root = d.rootComponent
    occ = [o for o in root.occurrences if o.component.name == 'frame'][0]
    comp = occ.component
    bodies = [b for b in comp.bRepBodies if b.name.startswith('frame')]   # one body, or the pieces (frame_split.py)
    for f in (comp.features.holeFeatures.itemByName('cover_inserts'), comp.features.extrudeFeatures.itemByName('cover_bosses'),
              comp.features.extrudeFeatures.itemByName('cover_bosses_band'), comp.sketches.itemByName('sk_cover_bosses')):
        if f:
            f.deleteMe()
    assert not [b for b in comp.bRepBodies if b.name.startswith('Body')], 'stray bodies in the frame'
    occ.activate()
    plane = comp.constructionPlanes.itemByName('plane_cover_seat') or plane_y(comp, 'depth - cover_t', 'plane_cover_seat')
    sk = sketch(comp, plane, 'cover_bosses')
    zs, hw, zw = ev('cover_screw_z'), ev('boss_w') / 2, ev('out_h / 2 - wall') + 0.05
    y = ev('depth - cover_t')
    M = lambda x, z: sk.modelToSketchSpace(P3(x, y, z))
    lines = sk.sketchCurves.sketchLines
    for e in ('cover_x_in', 'cover_x_mid'):           # rectangular columns from the top and bottom walls
        for sx in (-1, 1):
            x = sx * ev(e)
            for sz in (1, -1):
                lines.addTwoPointRectangle(M(x - hw, sz * (zs - hw)), M(x + hw, sz * zw))
    cx, cz = ev('out_w / 2 - corner_r'), ev('out_h / 2 - corner_r')
    dx, dz, r = ev('corner_col_dx'), ev('corner_col_dz'), ev('corner_col_r')
    for sx in (-1, 1):                                 # corner columns following the rounded corner
        for sz in (1, -1):
            c = (sx * cx, sz * cz)
            arc = sk.sketchCurves.sketchArcs.addByThreePoints(M(c[0] + sx * r, c[1]), M(c[0] + sx * r * 0.7071068, c[1] + sz * r * 0.7071068),
                                                              M(c[0], c[1] + sz * r))
            a0, a1 = arc.startSketchPoint, arc.endSketchPoint
            if a0.geometry.distanceTo(M(c[0] + sx * r, c[1])) > 1e-4:
                a0, a1 = a1, a0
            p_low = lines.addByTwoPoints(a0, M(c[0] + sx * r, c[1] - sz * dz)).endSketchPoint
            p_in = lines.addByTwoPoints(p_low, M(c[0] - sx * dx, c[1] - sz * dz)).endSketchPoint
            p_top = lines.addByTwoPoints(p_in, M(c[0] - sx * dx, c[1] + sz * r)).endSketchPoint
            lines.addByTwoPoints(p_top, a1)
    px, pz = ev('pocket_w') / 2, ev('pocket_h') / 2   # pocket outline: splits each column into the part over the
    lines.addTwoPointRectangle(M(-px, -pz), M(px, pz))  # panel edges and the part over the band, outside the pocket
    pts = [sk.sketchPoints.add(M(x, z)) for x, z in cover_screw_points()]
    toward_front = NEG if toward_wall(comp) == POS else POS
    if sk.profiles.count == 0:                 # profiles not computed yet after a parameter change
        sk.isComputeDeferred = True
        sk.isComputeDeferred = False
        design().computeAll()
    over, band = [], []
    for p in profiles(sk):
        if prof_area(p) > 100:                 # the pocket itself
            continue
        bb = p.boundingBox                     # sketch space: its middle back to model coordinates
        c = sk.sketchToModelSpace(adsk.core.Point3D.create((bb.minPoint.x + bb.maxPoint.x) / 2,
                                                           (bb.minPoint.y + bb.maxPoint.y) / 2, 0))
        (over if abs(c.x) < px and abs(c.z) < pz else band).append(p)
    assert len(over) == 12 and len(band) == 12, (len(over), len(band))
    extrude(comp, band, JOIN, 'depth - cover_t - band_d', toward_front, 'cover_bosses_band', bodies)
    extrude(comp, over, JOIN, 'depth - cover_t - band_d - boss_gap', toward_front, 'cover_bosses', bodies)
    hf = comp.features.holeFeatures
    hi = hf.createCounterboreInput(VI('screw_d'), VI('insert_d'), VI('insert_p'))
    coll = adsk.core.ObjectCollection.create()
    for p in pts:
        coll.add(p)
    hi.setPositionBySketchPoints(coll)
    hi.setDistanceExtent(VI('boss_hole_p'))
    n = sk.xDirection.crossProduct(sk.yDirection)
    hi.isDefaultDirection = n.y > 0          # default: opposite to the sketch normal; we drill towards the front
    hi.participantBodies = bodies
    h = hf.add(hi)
    h.name = 'cover_inserts'
    h.tipAngle.expression = '180 deg'
    d.activateRootComponent()
    if occurrences_of('back_cover'):
        cover_screws(occurrences_of('back_cover')[0])
    seats = [e for b in bodies for e in b.edges if isinstance(e.geometry, adsk.core.Circle3D)
             and abs(e.geometry.radius - ev('insert_d') / 2) < 1e-4 and abs(e.geometry.center.y - y) < 1e-4]
    print('insert seats on the cover face', len(seats), 'warnings', unhealthy())


def cover_screws(occ):
    """12 countersunk holes for FHC M3 from the wall side, on the frame columns (replaces the previous ones)."""
    d = design()
    comp = occ.component
    for f in (comp.features.holeFeatures.itemByName('cover_screws'), comp.sketches.itemByName('sk_cover_screws')):
        if f:
            f.deleteMe()
    occ.activate()
    sk = sketch(comp, comp.constructionPlanes.itemByName('plane_cover_back'), 'cover_screws')
    coll = adsk.core.ObjectCollection.create()
    for x, z in cover_screw_points():
        coll.add(sk.sketchPoints.add(sk.modelToSketchSpace(P3(x, ev('depth'), z))))
    hf = comp.features.holeFeatures
    hi = hf.createCountersinkInput(VI('screw_d'), VI('csk_d'), VI('90 deg'))
    hi.setPositionBySketchPoints(coll)
    hi.setDistanceExtent(VI('cover_t + 1 mm'))
    n = sk.xDirection.crossProduct(sk.yDirection)
    hi.isDefaultDirection = n.y > 0
    hi.participantBodies = list(comp.bRepBodies)
    h = hf.add(hi)
    h.name = 'cover_screws'
    d.activateRootComponent()


def cover_body(ctx):
    check_doc()
    d = design()
    set_params(PARAMS)
    root = d.rootComponent
    assert not occurrences_of('back_cover'), 'back_cover already there'
    occ = new_component('back_cover')
    occ.isGroundToParent = True
    comp = occ.component
    occ.activate()
    plane = plane_y(comp, 'depth - cover_t', 'plane_cover')
    sk = sketch(comp, plane, 'cover')
    centered_rect(sk, 'out_w - 2 * wall - 2 * cover_clr', 'out_h - 2 * wall - 2 * cover_clr')
    body = extrude(comp, sk.profiles.item(0), NEW, 'cover_t', toward_wall(comp), 'cover').bodies.item(0)
    W, H = ev('out_w / 2 - wall - cover_clr'), ev('out_h / 2 - wall - cover_clr')
    y0, y1 = ev('depth - cover_t'), ev('depth')
    fillet(comp, [e for e, a, b in line_edges(body, 'y') if abs(abs(a[0]) - W) < 1e-4 and abs(abs(a[2]) - H) < 1e-4],
           'corner_r - wall - cover_clr', 'cover_corners')
    # three pieces
    sk = sketch(comp, plane, 'cover_cuts')
    for sx in (-1, 1):
        a = sk.modelToSketchSpace(P3(sx * ev('split_x') - ev('cover_gap') / 2, y0, -H - 0.5))
        b = sk.modelToSketchSpace(P3(sx * ev('split_x') + ev('cover_gap') / 2, y0, H + 0.5))
        sk.sketchCurves.sketchLines.addTwoPointRectangle(a, b)
    cuts = [p for p in profiles(sk) if prof_area(p) < 1.0]
    assert len(cuts) == 2, len(cuts)
    extrude(comp, cuts, CUT, 'cover_t', toward_wall(comp), 'cover_split', [body])
    bodies = sorted(comp.bRepBodies, key=lambda b: b.boundingBox.minPoint.x)
    assert len(bodies) == 3, len(bodies)
    for b, n in zip(bodies, ('cover_left', 'cover_middle', 'cover_right')):   # seen from the front
        b.name = n
        b.appearance = appearance('petg_black')
    plane_y(comp, 'depth', 'plane_cover_back')
    d.activateRootComponent()
    cover_screws(occ)
    print('cover pieces', [(b.name, bbox_mm(b)) for b in comp.bRepBodies], 'warnings', unhealthy())


def panel_inserts(corners_only=True):
    """World centres (x, z, cm) of the panel inserts, from the panel models (brass inserts: small bodies), minus the
    insert under the controller PCB; corners_only: the 4 corner inserts of each panel (decision of 2026-12-09)."""
    root = design().rootComponent
    def walk(o, acc):
        for b in o.bRepBodies:
            acc.append(b)
        for c in o.childOccurrences:
            walk(c, acc)
    pcb = None
    for o in root.allOccurrences:
        if o.component.name.startswith('controller_waveshare'):
            acc = []
            walk(o, acc)
            pcb = [b for b in acc if b.name == 'pcb'][0].boundingBox
    out, skipped = [], []
    for o in root.allOccurrences:
        if not o.component.name.startswith('panel_P2.5'):
            continue
        acc = []
        walk(o, acc)
        lo = min(b.boundingBox.minPoint.x for b in acc)
        cx = lo + 8.0                                       # panel centre (160 wide), cm
        for b in acc:
            if b.volume * 1000 < 20:                        # inserts: 17 mm3, the bosses are 92-105
                bb = b.boundingBox
                x, z = (bb.minPoint.x + bb.maxPoint.x) / 2, (bb.minPoint.z + bb.maxPoint.z) / 2
                if corners_only and abs(x - cx) < 5.0:      # middle inserts (13.3 from the centre), corners at 63.3
                    continue
                r = (bb.maxPoint.x - bb.minPoint.x) / 2
                if pcb and pcb.minPoint.x - r < x < pcb.maxPoint.x + r and pcb.minPoint.z - r < z < pcb.maxPoint.z + r:
                    skipped.append((round(x * 10, 1), round(z * 10, 1)))
                    continue
                out.append((x, z))
    return out, skipped


def standoffs(ctx):
    check_doc()
    d = design()
    set_params(PARAMS)
    occ = occurrences_of('back_cover')[0]
    comp = occ.component
    old = [f for f in comp.features.holeFeatures if f.name in ('panel_wells', 'panel_screws')]
    old += [f for f in comp.features.extrudeFeatures if f.name.startswith('standoffs_')]
    for f in old:                                              # re-run: replace the previous wells
        f.deleteMe()
    for sk in [s for s in comp.sketches if s.name.startswith('sk_standoffs_') or s.name in ('sk_panel_wells', 'sk_panel_screws')]:
        sk.deleteMe()
    pts, skipped = panel_inserts()
    assert len(pts) == 24, (len(pts), skipped)
    occ.activate()
    plane = comp.constructionPlanes.itemByName('plane_cover')
    y0 = ev('depth - cover_t')
    toward_front = NEG if toward_wall(comp) == POS else POS
    pieces = {b.name: b for b in comp.bRepBodies}
    sx = ev('split_x')
    for name, test in (('cover_left', lambda x: x < -sx), ('cover_middle', lambda x: -sx < x < sx), ('cover_right', lambda x: x > sx)):
        sk = sketch(comp, plane, 'standoffs_' + name.split('_')[1])
        for x, z in pts:
            if test(x):
                c = sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(P3(x, y0, z)), ev('standoff_d') / 2)
                sk.sketchDimensions.addDiameterDimension(c, sk.modelToSketchSpace(P3(x + 0.5, y0, z + 0.5))).parameter.expression = 'standoff_d'
        extrude(comp, profiles(sk), JOIN, 'depth - cover_t - band_d', toward_front, 'standoffs_' + name.split('_')[1], [pieces[name]])
    sk = sketch(comp, comp.constructionPlanes.itemByName('plane_cover_back'), 'panel_wells')
    coll = adsk.core.ObjectCollection.create()
    for x, z in pts:
        coll.add(sk.sketchPoints.add(sk.modelToSketchSpace(P3(x, ev('depth'), z))))
    hf = comp.features.holeFeatures
    hi = hf.createCounterboreInput(VI('screw_d'), VI('well_d'), VI('depth - band_d - well_floor'))
    hi.setPositionBySketchPoints(coll)
    hi.setDistanceExtent(VI('depth - band_d + 1 mm'))
    n = sk.xDirection.crossProduct(sk.yDirection)
    hi.isDefaultDirection = n.y > 0
    hi.participantBodies = list(comp.bRepBodies)
    h = hf.add(hi)
    h.name = 'panel_wells'
    h.tipAngle.expression = '180 deg'
    for n in ('panel_screw_l', 'panel_screw_e'):
        d.userParameters.itemByName(n).isFavorite = True
    d.activateRootComponent()
    print('standoffs', len(pts), 'skipped (controller)', skipped, 'bodies', [b.name for b in comp.bRepBodies], 'warnings', unhealthy())


def panel_features():
    """World (x, z) in cm of the centre bosses of the long sides and of the rear pins, per panel, minus those under
    the controller PCB. The centre bosses are placed as on the received panels: in the middle of the long side (the
    empty bosses are symmetric there), boss_edge_m from the edge; the Adafruit model has them 1.05 mm off."""
    root = design().rootComponent
    def walk(o, acc):
        for b in o.bRepBodies:
            acc.append(b)
        for c in o.childOccurrences:
            walk(c, acc)
    pcb = None
    for o in root.allOccurrences:
        if o.component.name.startswith('controller_waveshare'):
            acc = []
            walk(o, acc)
            pcb = [b for b in acc if b.name == 'pcb'][0].boundingBox
    def under_pcb(x, z, r):
        return pcb and pcb.minPoint.x - r < x < pcb.maxPoint.x + r and pcb.minPoint.z - r < z < pcb.maxPoint.z + r
    bosses, pins, skipped = [], [], []
    for o in root.allOccurrences:
        if not o.component.name.startswith('panel_P2.5'):
            continue
        acc = []
        walk(o, acc)
        cx = min(b.boundingBox.minPoint.x for b in acc) + 8.0
        cz = (min(b.boundingBox.minPoint.z for b in acc) + max(b.boundingBox.maxPoint.z for b in acc)) / 2
        ymax = max(b.boundingBox.maxPoint.y for b in acc)
        m = 4.0 - ev('boss_edge_m')                                 # panels 80 mm high
        for b in acc:
            bb = b.boundingBox
            x, z = (bb.minPoint.x + bb.maxPoint.x) / 2, (bb.minPoint.z + bb.maxPoint.z) / 2
            if 0.090 < b.volume < 0.095 and abs(x - cx) < 0.3:      # centre bosses (ring 9.8 / 7.0, 92 mm3)
                x, z = cx, cz + (m if z > cz else -m)               # where they are on the received panels
                (skipped if under_pcb(x, z, 0.49) else bosses).append((x, z))
            if b.parentComponent.name == 'Housing' and b.name == 'Body1':
                for f in b.faces:
                    if f.area < 0.05 and abs(f.pointOnFace.y - ymax) < 1e-4:   # tip of a rear pin
                        c = f.centroid
                        (skipped if under_pcb(c.x, c.z, 0.35) else pins).append((c.x, c.z))
    return bosses, pins, skipped


def supports(ctx):
    check_doc()
    d = design()
    set_params(PARAMS)
    d.userParameters.itemByName('boss_pin_l').isFavorite = True
    occ = occurrences_of('back_cover')[0]
    comp = occ.component
    old = [f for f in comp.features.extrudeFeatures if f.name.startswith(('supports_', 'locators_', 'boss_pins_', 'pin_holes'))]
    for f in old:
        f.deleteMe()
    for sk in [s for s in comp.sketches if s.name.startswith(('sk_supports_', 'sk_pins_', 'sk_pin_holes'))]:
        sk.deleteMe()
    bosses, pins, skipped = panel_features()
    assert len(bosses) == 12 and len(pins) == 12, (len(bosses), len(pins), skipped)
    occ.activate()
    plane = comp.constructionPlanes.itemByName('plane_cover')
    y0 = ev('depth - cover_t')
    toward_front = NEG if toward_wall(comp) == POS else POS
    pieces = {b.name: b for b in comp.bRepBodies}
    sx = ev('split_x')
    tests = (('left', lambda x: x < -sx), ('middle', lambda x: -sx < x < sx), ('right', lambda x: x > sx))
    for key, test in tests:
        body = pieces['cover_' + key]
        sk = sketch(comp, plane, 'supports_' + key)
        for x, z in bosses:
            if test(x):
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(P3(x, y0, z)), ev('boss_col_d') / 2)
        for x, z in pins:
            if test(x):
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(P3(x, y0, z)), ev('pin_col_d') / 2)
        extrude(comp, profiles(sk), JOIN, 'depth - cover_t - band_d', toward_front, 'supports_' + key, [body])
        sk = sketch(comp, plane, 'pins_' + key)
        for x, z in bosses:
            if test(x):
                sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(P3(x, y0, z)), ev('boss_pin_d') / 2)
        extrude(comp, profiles(sk), JOIN, 'depth - cover_t - band_d + boss_pin_l', toward_front, 'boss_pins_' + key, [body])
    panel_back = comp.constructionPlanes.itemByName('plane_panel_back') or plane_y(comp, 'band_d', 'plane_panel_back')
    sk = sketch(comp, panel_back, 'pin_holes')
    for x, z in pins:
        sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(P3(x, ev('band_d'), z)), ev('pin_hole_d') / 2)
    extrude(comp, profiles(sk), CUT, 'pin_hole_p', toward_wall(comp), 'pin_holes', list(comp.bRepBodies))
    d.activateRootComponent()
    print('supports', len(bosses), 'locators', len(pins), 'skipped', skipped, 'warnings', unhealthy())


# wago_holders(ctx): the WAGO 221-415 holders, 2 since 2026-12-09 (one per polarity: 3 Y cables for the 6 panels,
# the controller, the LP-16 Y = 5 wires each; were 4) (derived from the Fusion design "support wago 221", occurrences
# 'Support 221-415:1..2' at the root, holder frame: base z = 0, wire entry towards -y, 33.3 x 25.4 x 17.25), base
# sunk WAGO_SINK into the cover (since 2026-12-12; was on its inner face), joined to cover_right; the cover fills
# the open parts of the holder base (edges, 2 square holes); sunk deeper than the WAGO floor, it would be cut
# under the WAGO back (wago_dips). Since 2026-12-11 they are stacked vertically behind the
# bottom right panel, between its centre line and the right wells, wire entries towards -x (the panel power plugs,
# the controller): the row of 2026-12-09 (x 157 to 227, z -65.5 to -40.1) sat under the power plug of that panel,
# which is on its vertical centre line (x = 160, plug and wire bend 20 deep). Stack: x 188.2 to 213.6 (4.7 from the
# right wells), z -6.7 to -76.3 (14 under the controller); nothing else in x 185 to 214, z -79 to -4 (checked).
WAGO_W, WAGO_GAP = 3.33, 0.3                 # holder length (along z), gap between holders, cm
WAGO_N = 2                                   # holders
WAGO_XC = 20.06                              # holder origin x, cm (holder y -12.36..13.04 -> x 188.2..213.6)
WAGO_Z1 = -0.67                              # top edge of the stack, cm
WAGO_SINK = '3.35 mm'                        # holders sunk into the cover (2026-12-12, maintainer's request): the
                                             # lowest point of the WAGO floor flush with the cover's inner face
WAGO_FLOOR_MIN = 0.336                       # holder frame, cm: lowest point of the WAGO floor, at the back stop
WAGO_DIP_Y, WAGO_DIP_X = (0.656, 0.911), 1.505   # holder frame, cm: strip of the floor below WAGO_SINK (the cover
                                             # would fill it): cut from the cover, a box over the 15 deg wedge


def wago_holders(ctx):
    check_doc()
    d = design()
    root = d.rootComponent
    occs = sorted([o for o in root.occurrences if o.component.name.startswith('Support 221-415')], key=lambda o: o.name)
    assert len(occs) >= WAGO_N, [o.name for o in occs]
    cov = occurrences_of('back_cover')[0]
    for f in list(cov.component.features.combineFeatures):
        if f.name == 'wago_holders_join':
            f.deleteMe()
    f = cov.component.features.extrudeFeatures.itemByName('wago_dips')
    if f:
        f.deleteMe()
    s = cov.component.sketches.itemByName('sk_wago_dips')
    if s:
        s.deleteMe()
    for o in occs[WAGO_N:]:
        o.deleteMe()
    occs = occs[:WAGO_N]
    for o in occs:
        o.isGrounded = False
    sink = ev(WAGO_SINK)
    y0 = ev('depth - cover_t') + sink
    for i, o in enumerate(occs):
        m = adsk.core.Matrix3D.create()
        z = WAGO_Z1 - WAGO_W / 2 - i * (WAGO_W + WAGO_GAP)
        m.setWithCoordinateSystem(P3(WAGO_XC, y0, z), adsk.core.Vector3D.create(0, 0, -1),   # holder x (poles) -> -z
                                  adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, -1, 0))  # entries (-y) -> -x
        o.transform2 = m
    d.snapshots.add()
    target = [b for b in cov.bRepBodies if b.name == 'cover_right'][0]
    tools = adsk.core.ObjectCollection.create()
    for o in occs:
        for b in o.bRepBodies:
            tools.add(b)
    ci = cov.component.features.combineFeatures.createInput(target, tools)
    ci.operation = JOIN
    ci.isKeepToolBodies = True
    cov.component.features.combineFeatures.add(ci).name = 'wago_holders_join'
    if sink > WAGO_FLOOR_MIN:                 # the cover would fill the bottom of the WAGO floor: cut it
        comp = cov.component
        cov.activate()
        wall = toward_wall(comp)
        sk = sketch(comp, comp.constructionPlanes.itemByName('plane_cover'), 'wago_dips')
        yi = ev('depth - cover_t')
        for i in range(WAGO_N):
            z = WAGO_Z1 - WAGO_W / 2 - i * (WAGO_W + WAGO_GAP)
            sk.sketchCurves.sketchLines.addTwoPointRectangle(
                sk.modelToSketchSpace(P3(WAGO_XC + WAGO_DIP_Y[0], yi, z - WAGO_DIP_X)),
                sk.modelToSketchSpace(P3(WAGO_XC + WAGO_DIP_Y[1], yi, z + WAGO_DIP_X)))
        extrude(comp, profiles(sk), CUT, '%g mm' % ((sink - WAGO_FLOOR_MIN) * 10 + 0.1), wall, 'wago_dips', [target])
        d.activateRootComponent()
    for o in occs:
        o.isLightBulbOn = False
    print('wago holders', [(o.name, [round(v * 10, 2) for v in o.transform2.translation.asArray()]) for o in occs],
          'warnings', unhealthy())


KEYHOLE_PARAMS = [
    ('keyhole_head_d', '8 mm', 'Keyholes: head diameter of the wall screw (as the Claudemetre, wood screw not measured) (favourite)'),
    ('keyhole_shank_d', '4 mm', 'Keyholes: screw diameter just under the head (favourite)'),
    ('keyhole_clr', '0.3 mm', 'Keyholes: clearance per side, head in the big hole and shank in the slot'),
    ('keyhole_overlap', '2 mm', 'Keyholes: bearing of the head on the cover beyond the big hole, enclosure hung'),
    ('keyhole_x', '180 mm', 'Keyholes: half spacing of the wall screws (360), between the connectors of the top panels'),
    ('keyhole_z', '60 mm', 'Keyholes: height of the top of the slot (centre of its round end), screws above the centre of mass'),
    ('keyhole_travel', 'keyhole_head_d + keyhole_clr + keyhole_overlap', 'Keyholes: drop of the enclosure, big hole centre to slot end'),
]


def keyholes(ctx):
    """2 keyholes through the side cover pieces (2026-12-09, as the Claudemetre's accroche.py): the wood screw heads
    enter the big holes, the enclosure drops by keyhole_travel, the shank rises in the slot and the head stays behind
    the cover, in the cavity (path checked free of modelled parts, 15 mm deep). Straight cuts, printed face down."""
    check_doc()
    d = design()
    set_params(KEYHOLE_PARAMS)
    for n in ('keyhole_head_d', 'keyhole_shank_d'):
        d.userParameters.itemByName(n).isFavorite = True
    occ = occurrences_of('back_cover')[0]
    comp = occ.component
    for f in (comp.features.extrudeFeatures.itemByName('keyholes'), comp.sketches.itemByName('sk_keyholes')):
        if f:
            f.deleteMe()
    occ.activate()
    sk = sketch(comp, comp.constructionPlanes.itemByName('plane_cover_back'), 'keyholes')
    y = ev('depth')
    M = lambda x, z: sk.modelToSketchSpace(P3(x, y, z))
    zt, zb = ev('keyhole_z'), ev('keyhole_z - keyhole_travel')
    rt, r = ev('keyhole_head_d / 2 + keyhole_clr'), ev('keyhole_shank_d / 2 + keyhole_clr')
    L = sk.sketchCurves.sketchLines
    for sx in (-1, 1):
        x = sx * ev('keyhole_x')
        sk.sketchCurves.sketchCircles.addByCenterRadius(M(x, zb), rt)
        left = L.addByTwoPoints(M(x - r, zb), M(x - r, zt))
        right = L.addByTwoPoints(M(x + r, zt), M(x + r, zb))
        L.addByTwoPoints(right.endSketchPoint, left.startSketchPoint)
        sk.sketchCurves.sketchArcs.addByThreePoints(left.endSketchPoint, M(x, zt + r), right.startSketchPoint)
    toward_front = NEG if toward_wall(comp) == POS else POS
    pieces = [b for b in comp.bRepBodies if b.name in ('cover_left', 'cover_right')]
    extrude(comp, profiles(sk), CUT, 'cover_t', toward_front, 'keyholes', pieces)
    d.activateRootComponent()
    print('keyholes: x +-%.1f, slot top z %.1f, big hole z %.1f' % (ev('keyhole_x') * 10, zt * 10, zb * 10),
          'volumes', [(b.name, round(b.volume * 1000)) for b in pieces], 'warnings', unhealthy())


SPEAKER_PARAMS = [
    ('spk_x', '128.4 mm', 'Speaker: centre x, between the left wells of the right panels (96.7, d 10) and the middle supports (160, d 9.8), 4.2 to each'),
    ('spk_z', '-23 mm', 'Speaker: centre z, long axis vertical; 2.7 above the frame column at x 130 (2026-12-11, place chosen by the user)'),
    ('spk_w', '45 mm', 'Speaker (GrabCAD model, ruler checked): membrane face width'),
    ('spk_l', '100 mm', 'Speaker: membrane face length'),
    ('spk_ear_x', '18 mm', 'Speaker: ear hole centres and columns, half spacing across (36; the GrabCAD model has 38, the coupon of 2026-12-11 showed 2 mm too much)'),
    ('spk_ear_z', '45.5 mm', 'Speaker: ear hole centres and columns, half spacing along (91; model 93)'),
    ('spk_ear_drop', '9.5 mm', 'Speaker: ear face below the membrane face (ruler; model 10)'),
    ('spk_memb_z', '22.5 mm', 'Speaker: membrane centres from the speaker centre, along'),
    ('spk_out', '0 mm', 'Speaker: membrane face beyond the wall side of the cover, through a window (the HUB75 plugs stand 8 mm off the panel backs, 2026-12-11): 0 = flush (user choice, 1.7 mm into the measured plug height, to be tried); 3 would clear the plugs but needs 6 mm to the wall'),
    ('spk_clr', '0.3 mm', 'Speaker: window clearance per side (45.6 x 100.6: right on the coupon of 2026-12-12)'),
    ('spk_col_d', '8.5 mm', 'Speaker: columns under the ears; the window notches are tangent to them and rounded on them'),
    ('spk_screw_d', '4.5 mm', 'Speaker: M4 clearance hole (FHC M4 from the wall side, M4 nut on the ear, no washer: the nut covers the 6.5 ear hole; 2026-12-11)'),
    ('spk_csk_d', '9 mm', 'Speaker: countersink of the FHC M4 heads (ISO 10642 head up to 8.96; 8.5 cut into the model head), 90 deg'),
]


def speaker_mount(ctx):
    """The kit's speaker in cover_right, membranes towards the wall (decision of 2026-12-11; shape tried on the
    speaker_coupon.py coupon, v9 of 2026-12-12, which fits): a window through the cover in the shape of the membrane
    face (45 x 100 + spk_clr, a square notch at each corner, under the ear, its sides tangent to the column and its
    inner corner rounded on it: straight edges 27.5 and 82.5), the speaker passing
    through it to spk_out beyond the wall side (the HUB75 plugs of the panels stand 8 mm off their backs), 4 columns
    under the ears (spk_ear_drop from the membrane face), FHC M4 from the wall
    side (countersunk, spk_csk_d) with M4 nuts on the ears. Sketches in model coordinates from the
    parameters: re-run after changing them (it replaces its features)."""
    import math
    check_doc()
    d = design()
    set_params(SPEAKER_PARAMS)
    occ = occurrences_of('back_cover')[0]
    comp = occ.component
    names = ('spk_columns', 'spk_pocket', 'spk_grilles', 'spk_window')
    for n in names:
        f = comp.features.extrudeFeatures.itemByName(n)
        if f:
            f.deleteMe()
    f = comp.features.holeFeatures.itemByName('spk_screws')
    if f:
        f.deleteMe()
    for n in ('sk_spk_columns', 'sk_spk_pocket', 'sk_spk_grilles', 'sk_spk_window', 'sk_spk_screws'):
        s = comp.sketches.itemByName(n)
        if s:
            s.deleteMe()
    pl = comp.constructionPlanes.itemByName('plane_spk_floor')
    if pl:
        pl.deleteMe()
    for n in ('spk_pocket_p', 'spk_slot_w', 'spk_slot_pitch', 'spk_grille_d',     # pocket version (2026-12-11, v30 to v32)
              'spk_notch_r', 'spk_clr_l'):                                         # R 10 notches (v30 to v34)
        p = d.userParameters.itemByName(n)
        if p and not p.dependentParameters.count:
            p.deleteMe()
    occ.activate()
    body = [b for b in comp.bRepBodies if b.name == 'cover_right'][0]
    wall = toward_wall(comp)
    front = NEG if wall == POS else POS
    pl_in, pl_out = comp.constructionPlanes.itemByName('plane_cover'), comp.constructionPlanes.itemByName('plane_cover_back')
    y_in, y_out = ev('depth - cover_t'), ev('depth')
    x0, z0 = ev('spk_x'), ev('spk_z')
    pts = [(x0 + sx * ev('spk_ear_x'), z0 + sz * ev('spk_ear_z')) for sx in (-1, 1) for sz in (-1, 1)]

    sk = sketch(comp, pl_in, 'spk_columns')
    for x, z in pts:
        sk.sketchCurves.sketchCircles.addByCenterRadius(sk.modelToSketchSpace(P3(x, y_in, z)), ev('spk_col_d') / 2)
    extrude(comp, profiles(sk), JOIN, 'spk_ear_drop - cover_t - spk_out', front, 'spk_columns', [body])

    sk = sketch(comp, pl_in, 'spk_window')
    a, l = ev('spk_w / 2 + spk_clr'), ev('spk_l / 2 + spk_clr')
    xc, zc, r = ev('spk_ear_x'), ev('spk_ear_z'), ev('spk_col_d') / 2
    S = lambda x, z: sk.modelToSketchSpace(P3(x0 + x, y_in, z0 + z))
    k = 1 / math.sqrt(2)

    def corner(sx, sz):        # from the long edge to the short edge, around the notch of this corner
        return [('L', (sx * a, sz * (zc - r))), ('L', (sx * xc, sz * (zc - r))),
                ('A', (sx * (xc - r * k), sz * (zc - r * k)), (sx * (xc - r), sz * zc)), ('L', (sx * (xc - r), sz * l))]

    def reverse(path):         # the same, from the short edge to the long edge
        p1, p2, p3, p4 = [s[-1] for s in path]
        return [('L', p4), ('L', p3), ('A', path[2][1], p2), ('L', p1)]

    c1, c2, c3, c4 = corner(1, 1), corner(-1, 1), corner(-1, -1), corner(1, -1)
    path = c1[1:] + reverse(c2) + c3 + reverse(c4) + [c1[0]]       # closed: ends where it starts
    first = cur = None
    for i, s in enumerate(path):
        end = s[-1]
        p_from = cur if cur is not None else S(*c1[0][1])
        p_to = first if i == len(path) - 1 else S(*end)
        if s[0] == 'L':
            e = sk.sketchCurves.sketchLines.addByTwoPoints(p_from, p_to)
            sp, ep = e.startSketchPoint, e.endSketchPoint
        else:
            e = sk.sketchCurves.sketchArcs.addByThreePoints(p_from, S(*s[1]), p_to)
            sp, ep = e.startSketchPoint, e.endSketchPoint
            if sp.geometry.distanceTo(S(*end)) < ep.geometry.distanceTo(S(*end)):
                sp, ep = ep, sp
        if first is None:
            first = sp
        cur = ep
    extrude(comp, max(profiles(sk), key=prof_area), CUT, 'cover_t', wall, 'spk_window', [body])

    sk = sketch(comp, pl_out, 'spk_screws')
    coll = adsk.core.ObjectCollection.create()
    for x, z in pts:
        coll.add(sk.sketchPoints.add(sk.modelToSketchSpace(P3(x, y_out, z))))
    hf = comp.features.holeFeatures
    hi = hf.createCountersinkInput(VI('spk_screw_d'), VI('spk_csk_d'), VI('90 deg'))
    hi.setPositionBySketchPoints(coll)
    hi.setDistanceExtent(VI('spk_ear_drop - spk_out + 1 mm'))
    n = sk.xDirection.crossProduct(sk.yDirection)
    hi.isDefaultDirection = n.y > 0
    hi.participantBodies = [body]
    hf.add(hi).name = 'spk_screws'
    d.activateRootComponent()
    print('speaker mount at x %.1f z %.1f: cover_right %.1f cm3, bodies %d, warnings %s'
          % (x0 * 10, z0 * 10, body.volume, comp.bRepBodies.count, unhealthy()))
