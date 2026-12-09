# Megazillo enclosure frame (component "frame"), same layout as the Blender mockup
# (design/blender/scripts/build_enclosure_d.py): along y, lip 0..3 | acrylic slot 3..6.2 | panel 6.2..20.7 (solid
# front band, acrylic on the LEDs, no grid since 2026-12-09) | cavity 20.7..48 (back cover 44..48).
#
# run(ctx): new hybrid design document, user parameters, frame body (box, fillets, window, slot, pocket, cavity).
# side_interface(ctx): Claudemetre side plate interface on both flanks: rabbet, window, pillars, wall-side rib and
# 4 insert seats per flank (same interface as the side plates of the maintainer's Claudemetre project).
# The plate drives the interface: rabbet, window, pillars and inserts follow its parameters.
#
# Run in Fusion (MCP fusion360): copy this folder to %TEMP%\megazillo\scripts\, exec this file with __file__ set,
# then call run(ctx) / side_interface(ctx).
import adsk.core, adsk.fusion, os

LIB = os.path.join(os.path.dirname(__file__), 'lib.py')
exec(compile(open(LIB, encoding='utf-8').read(), LIB, 'exec'))

PARAMS = [
    ('depth', '48 mm', 'Frame: depth, front face to wall (2026-12-09: panel back 20.7 + 20 of cables + margin + 4 back cover)'),
    ('corner_r', '14 mm', 'Frame: radius of the four outer corners'),
    ('edge_r', '5 mm', 'Frame: fillet of the front outer edges (the back stays square against the wall, 2026-12-09)'),
    ('wall', '3 mm', 'Frame: wall thickness behind the front band'),
    ('lip_t', '3 mm', 'Frame: front lip in front of the acrylic'),
    ('win_w', '482 mm', 'Frame: front window width, 1 mm over the lit area'),
    ('win_h', '162 mm', 'Frame: front window height'),
    ('border', '10 mm', 'Frame: visible border, window edge to outer edge (2026-12-09, was 23)'),
    ('acr_overlap', '3 mm', 'Acrylic: overlap under the front lip, past the window (2026-12-09, was 5)'),
    ('out_w', 'win_w + 2 * border', 'Frame: outer width (502 with 10 mm borders)'),
    ('out_h', 'win_h + 2 * border', 'Frame: outer height (182 with 10 mm borders)'),
    ('acr_w', 'win_w + 2 * acr_overlap', 'Acrylic: width (488)'),
    ('acr_h', 'win_h + 2 * acr_overlap', 'Acrylic: height (168)'),
    ('acr_t', '3 mm', 'Acrylic: thickness (30 % smoked)'),
    ('acr_clear', '0.3 mm', 'Frame: acrylic slot clearance per side'),
    ('slot_t', 'acr_t + 0.2 mm', 'Frame: acrylic slot depth along y'),
    ('pocket_w', '480.4 mm', 'Frame: panel pocket width (6 panels edge to edge + 0.2 per side)'),
    ('pocket_h', '160.4 mm', 'Frame: panel pocket height'),
    ('panel_t', '14.5 mm', 'Panel depth, LED face to the back of the plastic frame (MuenLed panels received 2026-12-09, ruler)'),
    ('band_d', 'lip_t + slot_t + panel_t', 'Frame: depth of the solid front band, start of the cavity (acrylic on the LEDs, no grid since 2026-12-09)'),
    ('cover_t', '4 mm', 'Back cover thickness'),
    ('insert_d', '4.3 mm', 'M3 heat-set insert hole: Hangtife HLTI-M3-SET01 (M3 x 5 x 4); 4.3 (user rule, datasheet 4.31-4.35), at least 5 deep, walls at least 1.6 (docs/hardware/insert-m3-hangtife)'),
    ('insert_p', '6 mm', 'M3 heat-set insert seat depth: insert 4 long, blind hole at least 5 (Hangtife HLTI-M3-SET01)'),
    ('insert_p_min', '5 mm', 'M3 heat-set insert seat depth where the wall is short: the Hangtife minimum for a blind hole'),
    ('screw_d', '3.4 mm', 'M3 clearance hole'),
]

SIDE_PARAMS = [
    ('plate_h', 'out_h - 2 * corner_r - 10 mm', 'Side plate: height, nearly the whole flat flank (144 with 10 mm borders), 2026-12-09'),
    ('plate_w', '32 mm', 'Side plate: width, across the frame depth'),
    ('plate_t', '3 mm', 'Side plate: thickness seated in the rabbet'),
    ('plate_proud', '1 mm', 'Side plate: standing proud of the flank'),
    ('plate_r', '3 mm', 'Side plate: corner radius'),
    ('plate_rf', '0.5 mm', 'Side plate: fillet of the visible face edge'),
    ('plate_fit', '0.15 mm', 'Side plate: rabbet clearance per side'),
    ('plate_screw_m', '4 mm', 'Side plate: screw centres from the plate edges'),
    ('plate_bearing', '4 mm', 'Side plate: bearing on each side of the window, across the depth'),
    ('plate_bearing_z', '9 mm', 'Side plate: bearing above and below the window (pillars)'),
    ('cb_d', '6 mm', 'Side plate: counterbore of the CHC M3x6 heads'),
    ('cb_p', '2 mm', 'Side plate: counterbore depth (head half sunk)'),
    ('side_y', '(edge_r + depth) / 2', 'Side window and plates: centre, middle of the flat part of the flank (front fillet edge_r to the square back)'),
    ('side_win_w', 'plate_w - 2 * plate_bearing', 'Side window: width across the depth'),
    ('side_win_h', 'plate_h - 2 * plate_bearing_z', 'Side window: height, from pillar to pillar'),
    ('side_screw_y', 'plate_w / 2 - plate_screw_m', 'Side plate: half pitch of the screws across the depth'),
    ('side_screw_z', 'plate_h / 2 - plate_screw_m', 'Side plate: half pitch of the screws, vertical'),
    ('side_hole_p', 'insert_p + 1 mm', 'Frame: depth of the side plate insert holes (insert seat, then 1 mm for the screw tip)'),
    ('side_pillar_d', 'side_hole_p + 1 mm', 'Frame: pillar depth under the rabbet floor (blind insert holes)'),
    ('side_rib_t', '3 mm', 'Frame: thickness of the wall-side rib under the plate'),
    ('side_win_d', 'out_w / 2 - pocket_w / 2', 'Side window: cut depth from the flank, through the front band down to the panel pocket (room for the connector wires)'),
    ('side_pillar_m', '1.2 mm', 'Frame: pillars and rib overlap the wall beyond the rabbet (no edge-only contact); 1.2 so that they stop before the back cover'),
]


def frame_comp():
    root = design().rootComponent
    occ = [o for o in root.occurrences if o.component.name == 'frame'][0]
    return occ, occ.component


def corner_edges(body, axis, hx, hz, k0, k1):
    """Straight edges parallel to axis at the four corners (+-hx, +-hz in the two other axes), cm."""
    i = 'xyz'.index(axis)
    o = [j for j in range(3) if j != i]
    out = []
    for e, a, b in line_edges(body, axis):
        if abs(abs(a[o[0]]) - hx) < 1e-4 and abs(abs(a[o[1]]) - hz) < 1e-4 and k0 - 1e-4 <= min(a[i], b[i]) and max(a[i], b[i]) <= k1 + 1e-4:
            out.append(e)
    return out


def run(ctx):
    names = [d.name for d in app.documents]
    assert not any(n == DOC_NAME or n.startswith(DOC_NAME + ' v') for n in names), names
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    d = design()
    d.designType = adsk.fusion.DesignTypes.ParametricDesignType
    d.designIntent = getattr(adsk.fusion, 'DesignIntentTypes').HybridDesignIntentType if hasattr(adsk.fusion, 'DesignIntentTypes') else 2
    d.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    set_params(PARAMS)
    occ = new_component('frame')
    comp = occ.component
    occ.activate()

    sk = sketch(comp, comp.xZConstructionPlane, 'outline')
    centered_rect(sk, 'out_w', 'out_h')
    body = extrude(comp, sk.profiles.item(0), NEW, 'depth', toward_wall(comp), 'box').bodies.item(0)
    body.name = 'frame'
    assert body.boundingBox.minPoint.y > -1e-4, 'box extruded the wrong way'
    W, H, D = ev('out_w') / 2, ev('out_h') / 2, ev('depth')
    fillet(comp, corner_edges(body, 'y', W, H, 0, D), 'corner_r', 'corners')
    front = [f for f in body.faces if isinstance(f.geometry, adsk.core.Plane)
             and abs(abs(f.geometry.normal.y) - 1) < 1e-6 and abs(f.pointOnFace.y) < 1e-4][0]
    fillet(comp, list([lp for lp in front.loops if lp.isOuter][0].edges), 'edge_r', 'edges')   # front only

    sk = sketch(comp, comp.xZConstructionPlane, 'window')
    centered_rect(sk, 'win_w', 'win_h')
    extrude(comp, sk.profiles.item(0), CUT, 'lip_t', toward_wall(comp), 'window', [body])
    sk = sketch(comp, plane_y(comp, 'lip_t', 'plane_slot'), 'acrylic_slot')
    centered_rect(sk, 'acr_w + 2 * acr_clear', 'acr_h + 2 * acr_clear')
    extrude(comp, sk.profiles.item(0), CUT, 'slot_t', toward_wall(comp), 'acrylic_slot', [body])
    sk = sketch(comp, plane_y(comp, 'lip_t + slot_t', 'plane_pocket'), 'pocket')
    centered_rect(sk, 'pocket_w', 'pocket_h')
    extrude(comp, sk.profiles.item(0), CUT, 'depth - lip_t - slot_t', toward_wall(comp), 'pocket', [body])
    sk = sketch(comp, plane_y(comp, 'band_d', 'plane_cavity'), 'cavity')
    centered_rect(sk, 'out_w - 2 * wall', 'out_h - 2 * wall')
    # rounded tool (corner_r - wall), so that the cavity follows the outer corners; cut by a combine
    tool = extrude(comp, sk.profiles.item(0), NEW, 'depth - band_d + 1 mm', toward_wall(comp), 'cavity_tool').bodies.item(0)
    tool.name = 'cavity_tool'
    fillet(comp, corner_edges(tool, 'y', W - ev('wall'), H - ev('wall'), ev('band_d'), D + 0.1), 'corner_r - wall', 'cavity_corners')
    tools = adsk.core.ObjectCollection.create()
    tools.add(tool)
    ci = comp.features.combineFeatures.createInput(body, tools)
    ci.operation = adsk.fusion.FeatureOperations.CutFeatureOperation
    ci.isKeepToolBodies = False
    comp.features.combineFeatures.add(ci).name = 'cavity'
    d.activateRootComponent()
    print('frame', bbox_mm(body), 'faces', body.faces.count, 'bodies', comp.bRepBodies.count,
          'vol cm3', round(body.volume, 1), 'warnings', unhealthy())


def flank_sketch(comp, plane, name):
    """Sketch on a plane parallel to YZ: model z on sketch x (sign sz), model y on sketch y (sign sy)."""
    sk = sketch(comp, plane, name)
    xp = plane.geometry.origin.x
    o, py, pz = (sk.modelToSketchSpace(P3(xp, a, b)) for a, b in ((0, 0), (1, 0), (0, 1)))
    assert abs(o.x) < 1e-6 and abs(o.y) < 1e-6, ('origin', o.asArray())
    assert abs(py.x - o.x) < 1e-6 and abs(pz.y - o.y) < 1e-6, ('axes', py.asArray(), pz.asArray())
    sy = 1 if py.y > o.y else -1
    nx = sk.xDirection.crossProduct(sk.yDirection).x
    return sk, sy, (NEG if nx > 0 else POS), nx


def side_interface(ctx):
    check_doc()
    d = design()
    set_params(SIDE_PARAMS)
    occ, comp = frame_comp()
    body = comp.bRepBodies.itemByName('frame')
    occ.activate()
    outer = offset_plane(comp, comp.yZConstructionPlane, 'out_w / 2', 'plane_flank')
    seat = offset_plane(comp, comp.yZConstructionPlane, 'out_w / 2 - plate_t', 'plane_rabbet_floor')
    cy = lambda sy: sy * ev('side_y')
    feats = []

    # pillars above and below the window, and the wall-side rib under the plate (from the outer face, inwards)
    hw, hh = 'plate_w / 2 + plate_fit', 'plate_h / 2 + plate_fit'
    pw, ph = hw + ' + side_pillar_m', hh + ' + side_pillar_m'
    pillar_w = ph + ' - side_win_h / 2'
    for k, sx in (('top', -1), ('bottom', 1)):
        sk, sy, inward, _ = flank_sketch(comp, outer, 'pillar_' + k)
        cu = -sx * (ev('side_win_h') / 2 + ev(pillar_w) / 2)
        rect(sk, pillar_w, '2 * ( %s )' % pw, 'side_win_h / 2', 'side_y - ( %s )' % pw, sx=sx, sz=-sy, cx=cu, cz=cy(sy))
        feats.append(extrude(comp, sk.profiles.item(0), JOIN, 'plate_t + side_pillar_d', inward, 'pillar_' + k, [body]))
    sk, sy, inward, _ = flank_sketch(comp, outer, 'rib')
    rib_h = pw + ' - side_win_w / 2'
    rect(sk, 'side_win_h', rib_h, 'side_win_h / 2', 'side_y + side_win_w / 2', sx=-1, sz=-sy,
         cx=0, cz=sy * (ev('side_y + side_win_w / 2') + ev(rib_h) / 2))
    feats.append(extrude(comp, sk.profiles.item(0), JOIN, 'plate_t + side_rib_t', inward, 'rib', [body]))

    # rabbet (rounded corners) and window
    sk, sy, inward, _ = flank_sketch(comp, outer, 'rabbet')
    rect(sk, '2 * ( %s )' % hh, '2 * ( %s )' % hw, hh, 'side_y - ( %s )' % hw, sx=-1, sz=-sy, cx=0, cz=cy(sy))
    feats.append(extrude(comp, sk.profiles.item(0), CUT, 'plate_t', inward, 'rabbet', [body]))
    X = ev('out_w') / 2
    rab = []
    for e, a, b in line_edges(body, 'x'):
        if abs(abs(a[1] - ev('side_y')) - ev(hw)) < 1e-4 and abs(abs(a[2]) - ev(hh)) < 1e-4 and max(a[0], b[0]) > X - 1e-4:
            rab.append(e)
    assert len(rab) == 4, len(rab)
    feats.append(fillet(comp, rab, 'plate_r + plate_fit', 'rabbet_corners'))
    sk, sy, inward, _ = flank_sketch(comp, outer, 'side_window')
    rect(sk, 'side_win_h', 'side_win_w', 'side_win_h / 2', 'side_y - side_win_w / 2', sx=-1, sz=-sy, cx=0, cz=cy(sy))
    feats.append(extrude(comp, sk.profiles.item(0), CUT, 'side_win_d', inward, 'side_window', [body]))

    # 4 insert seats from the rabbet floor
    sk, sy, inward, nx = flank_sketch(comp, seat, 'side_inserts')
    ctr = sk.sketchPoints.add(P3(0, cy(sy), 0))
    sk.sketchDimensions.addDistanceDimension(sk.originPoint, ctr, VER, P3(0.4, cy(sy) / 2, 0)).parameter.expression = 'side_y'
    sk.geometricConstraints.addVerticalPoints(sk.originPoint, ctr)
    pts = four_points(sk, ctr, 0, cy(sy), 'side_screw_z', 'side_screw_y')
    hf = comp.features.holeFeatures
    hi = hf.createCounterboreInput(VI('screw_d'), VI('insert_d'), VI('insert_p'))
    coll = adsk.core.ObjectCollection.create()
    for p in pts:
        coll.add(p)
    hi.setPositionBySketchPoints(coll)
    hi.setDistanceExtent(VI('side_hole_p'))
    hi.isDefaultDirection = nx > 0            # default: opposite to the sketch normal
    hi.participantBodies = [body]
    h = hf.add(hi)
    h.name = 'side_inserts'
    h.tipAngle.expression = '180 deg'
    feats.append(h)

    mirror(comp, feats, comp.yZConstructionPlane, 'side_interface_mirror')
    body = comp.bRepBodies.itemByName('frame')
    body.isLightBulbOn = True
    d.activateRootComponent()
    seats = [e for e in body.edges if isinstance(e.geometry, adsk.core.Circle3D)
             and abs(e.geometry.radius - ev('insert_d') / 2) < 1e-4 and abs(abs(e.geometry.center.x) - (X - ev('plate_t'))) < 1e-4]
    print('bodies', comp.bRepBodies.count, 'faces', body.faces.count, 'insert seats', len(seats),
          'vol cm3', round(body.volume, 1), 'warnings', unhealthy())
