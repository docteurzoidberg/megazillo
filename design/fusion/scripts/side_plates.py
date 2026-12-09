# Side plates on the Claudemetre interface (frame.py, side_interface): every plate starts from the shape of the
# generic plate and mounts on the same rabbet, window and 4 inserts.
#
# Plate frame (as in the Claudemetre): flat on XY, origin at the centre of the seating face (rabbet floor),
# visible face towards +Z, X across the frame depth (towards the wall), Y vertical.
#
# blank(ctx): generic solid plate, component side_plate, black, one occurrence on each flank.
import adsk.core, adsk.fusion, os

LIB = os.path.join(os.path.dirname(__file__), 'lib.py')
exec(compile(open(LIB, encoding='utf-8').read(), LIB, 'exec'))


def corner_edge(e, w, h):
    if not isinstance(e.geometry, adsk.core.Line3D):
        return False
    a, b = e.startVertex.geometry, e.endVertex.geometry
    if abs(a.x - b.x) > 1e-4 or abs(a.y - b.y) > 1e-4:
        return False
    return abs(abs(a.x) - w / 2) < 1e-3 and abs(abs(a.y) - h / 2) < 1e-3


def flank_origin(side):
    """Joint origin on a flank, shared by every plate: Z out of the flank, X towards the wall, at the rabbet floor."""
    root = design().rootComponent
    name = 'jo_flank_' + ('right' if side > 0 else 'left')
    jo = root.jointOrigins.itemByName(name)
    if jo:
        return jo
    inp = root.jointOrigins.createInput(adsk.fusion.JointGeometry.createByPoint(root.originConstructionPoint))
    inp.zAxisEntity = root.xConstructionAxis
    inp.xAxisEntity = root.yConstructionAxis
    inp.isFlipped = side < 0
    inp.offsetX = VI('side_y')
    inp.offsetY = VI('0 mm')
    inp.offsetZ = VI('out_w / 2 - plate_t')
    jo = root.jointOrigins.add(inp)
    jo.name = name
    return jo


def place(comp, occ, side, name):
    root = design().rootComponent
    ji = root.joints.createInput(adsk.fusion.JointGeometry.createByPoint(
        comp.originConstructionPoint.createForAssemblyContext(occ)), flank_origin(side))
    ji.setAsRigidJointMotion()
    root.joints.add(ji).name = name
    o, x, y, z = occ.transform2.getAsCoordinateSystem()
    want = P3(side * ev('out_w / 2 - plate_t'), ev('side_y'), 0)
    if o.distanceTo(want) > 1e-4 or z.x * side < 0.999 or x.y < 0.999:
        raise RuntimeError('%s misplaced: o=%s x=%s y=%s z=%s' % (
            name, [round(v * 10, 2) for v in o.asArray()], x.asArray(), y.asArray(), z.asArray()))
    return [round(c, 2) for c in y.asArray()]


def plate_screws(comp, body, face_e, name):
    """The 4 interface screws: counterbore (heads half sunk) from the plane face_e, through the plate."""
    sk = sketch(comp, offset_plane(comp, comp.xYConstructionPlane, face_e, 'plane_' + name), name)
    pts = four_points(sk, sk.originPoint, 0, 0, 'side_screw_y', 'side_screw_z')
    hf = comp.features.holeFeatures
    hi = hf.createCounterboreInput(VI('screw_d'), VI('cb_d'), VI('cb_p'))
    coll = adsk.core.ObjectCollection.create()
    for p in pts:
        coll.add(p)
    hi.setPositionBySketchPoints(coll)
    hi.setDistanceExtent(VI(face_e))
    hi.isDefaultDirection = sk.xDirection.crossProduct(sk.yDirection).z > 0
    hi.participantBodies = [body]
    h = hf.add(hi)
    h.name = name
    h.tipAngle.expression = '180 deg'
    return h


def blank(ctx):
    check_doc()
    d = design()
    root = d.rootComponent
    assert not occurrences_of('side_plate'), 'already built'
    occ = new_component('side_plate')
    occ.isGroundToParent = False
    comp = occ.component
    occ.activate()
    sk = sketch(comp, comp.xYConstructionPlane, 'plate')
    centered_rect(sk, 'plate_w', 'plate_h')
    body = extrude(comp, sk.profiles.item(0), NEW, 'plate_t + plate_proud', POS, 'plate').bodies.item(0)
    body.name = 'side_plate'
    assert body.boundingBox.minPoint.z > -1e-4, 'plate extruded the wrong way'
    w, h, t = ev('plate_w'), ev('plate_h'), ev('plate_t + plate_proud')
    fillet(comp, [e for e in body.edges if corner_edge(e, w, h)], 'plate_r', 'plate_corners')
    face = max((f for f in body.faces if isinstance(f.geometry, adsk.core.Plane) and abs(f.pointOnFace.z - t) < 1e-4),
               key=lambda f: f.area)
    fillet(comp, list([lp for lp in face.loops if lp.isOuter][0].edges), 'plate_rf', 'plate_round')
    plate_screws(comp, body, 'plate_t + plate_proud', 'plate_screws')
    body.appearance = appearance('petg_black')
    d.activateRootComponent()
    up_r = place(comp, occ, 1, 'side_plate_right')
    occ2 = root.occurrences.addExistingComponent(comp, adsk.core.Matrix3D.create())
    occ2.isGroundToParent = False
    up_l = place(comp, occ2, -1, 'side_plate_left')
    frame = occurrences_of('frame')[0].component.bRepBodies.itemByName('frame')
    frame.appearance = appearance('petg_khaki')
    print('plate', bbox_mm(body), 'faces', body.faces.count, 'plate Y right', up_r, 'left', up_l,
          'occurrences', [o.name for o in root.occurrences], 'warnings', unhealthy())


# ---------------------------------------------------------------------------------------------------------------
# LP-16 boss plate, component side_plate_lp16: port of the Claudemetre plaque_bossage (no fuse). Since 2026-12-09 the
# plate is long (plate_h 170) and the boss stays compact (boss_len 86), centred. The face carrying
# the connector is inclined by boss_angle; the LP-16 sits on the khaki corner, moved down the face by boss_offset so
# that its key clears the rail, and is held by 4 FHC M3x12 in 4 inserts. The plate keeps the generic outline, seated
# part, proud rails and 4 interface screws. The interface is symmetric about its centre, so the same plate mounts
# with the connector looking down (lp16_turn = 180 deg, the default) or up (0 deg), and on either flank.

LP16_PARAMS = [
    ('boss_angle', '30 deg', 'LP-16 plate: connector axis above the horizontal (plate frame)'),
    ('lp16_turn', '180 deg', 'LP-16 plate: turn on the flank, 180 deg = connector looking down, 0 deg = up'),
    ('boss_face', '33 mm', 'LP-16 plate: length of the inclined face'),
    ('boss_rail', 'plate_proud', 'LP-16 plate: rails standing proud of the flank, as the generic plate'),
    ('boss_offset', '1.5 mm', 'LP-16 plate: connector moved down the face so that its key clears the rail'),
    ('boss_len', '86 mm', 'LP-16 plate: length of the compact boss zone, centred on the long plate (the Claudemetre plate height)'),
    ('boss_hollow_h', 'boss_len - 2 * plate_bearing_z', 'LP-16 plate: height of the hollow under the boss (was the side window height)'),
    ('boss_foot', 'boss_len / 2 - plate_screw_m - cb_d / 2 - 1 mm', 'LP-16 plate: foot of the 45 deg slope, inside the compact boss zone'),
    ('boss_sail', 'boss_rail + boss_face * sin(boss_angle)', 'LP-16 plate: crest standing proud of the flank'),
    ('boss_crest', 'boss_foot - ( boss_sail - boss_rail )', 'LP-16 plate: crest below the centre, 45 deg slope'),
    ('boss_top', 'boss_face * cos(boss_angle) - boss_crest', 'LP-16 plate: foot of the inclined face above the centre'),
    ('boss_wall', '3 mm', 'LP-16 plate: wall under the slope'),
    ('boss_wall_face', '6 mm', 'LP-16 plate: wall under the inclined face, insert seats included'),
    ('boss_hollow_k', '( plate_t + boss_sail ) * cos(boss_angle) - boss_crest * sin(boss_angle) - boss_wall_face',
     'LP-16 plate: distance from the origin to the inner face wall'),
    ('boss_hollow_m', 'plate_t + boss_rail + boss_foot - boss_wall * sqrt(2)', 'LP-16 plate: inner line of the slope'),
    ('boss_hollow_y', '( boss_hollow_m * cos(boss_angle) - boss_hollow_k ) / ( cos(boss_angle) + sin(boss_angle) )',
     'LP-16 plate: top of the hollow below the centre'),
    ('lp16_hole', '16.5 mm', 'LP-16 plate: connector bore'),
    ('lp16_screws', '20 mm', 'LP-16 plate: pitch of the 4 connector screws'),
]


def pyz(sk, y, z):
    """Sketch point of the YZ plane for (Y, Z) of the component."""
    p = sk.modelToSketchSpace(P3(0, y, z))
    return P3(p.x, p.y, 0)


def poly(sk, pts):
    L = sk.sketchCurves.sketchLines
    ls = [L.addByTwoPoints(pts[0], pts[1])]
    for p in pts[2:]:
        ls.append(L.addByTwoPoints(ls[-1].endSketchPoint, p))
    ls.append(L.addByTwoPoints(ls[-1].endSketchPoint, ls[0].startSketchPoint))
    return ls


def dim_from_origin(sk, pt, orient, expr):
    g = pt.geometry
    sk.sketchDimensions.addDistanceDimension(sk.originPoint, pt, orient, P3(g.x / 2 + 0.3, g.y / 2 + 0.3, 0)).parameter.expression = expr


def plane_yz(comp, name):
    """Sketch on the YZ plane: model y on sketch y, model z on sketch x (HOR dimensions = z, VER = y)."""
    sk = sketch(comp, comp.yZConstructionPlane, name)
    o, y, z = sk.modelToSketchSpace(P3(0, 0, 0)), sk.modelToSketchSpace(P3(0, 1, 0)), sk.modelToSketchSpace(P3(0, 0, 1))
    assert abs(y.x - o.x) < 1e-6 and abs(z.y - o.y) < 1e-6, ('YZ plane axes', y.asArray(), z.asArray())
    return sk


def extrude_sym(comp, prof, op, width, name, bodies=None):
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(prof, op)
    inp.setSymmetricExtent(VI(width), True)
    if bodies is not None:
        inp.participantBodies = bodies
    f = ext.add(inp)
    f.name = name
    return f


def outer_edges(body):
    """Sharp top edges: around the rails, sides of the corner and the crest (not the re-entrant feet)."""
    w, h = ev('plate_w') / 2, ev('plate_h') / 2
    zr, zs = ev('plate_t + boss_rail'), ev('plate_t + boss_sail')
    out = []
    for e in body.edges:
        a, b = e.startVertex.geometry, e.endVertex.geometry
        if min(a.z, b.z) < zr - 1e-4:
            continue
        flat_side = abs(a.x - b.x) < 1e-4 and abs(abs(a.x) - w) < 1e-4
        end = abs(a.y - b.y) < 1e-4 and abs(abs(a.y) - h) < 1e-4
        crest = abs(a.z - zs) < 1e-4 and abs(b.z - zs) < 1e-4
        arc = isinstance(e.geometry, adsk.core.Arc3D)
        if flat_side or end or crest or arc:
            out.append(e)
    return out


def boss_body(comp):
    sk = sketch(comp, comp.xYConstructionPlane, 'plate')
    centered_rect(sk, 'plate_w', 'plate_h')
    body = extrude(comp, sk.profiles.item(0), NEW, 'plate_t + boss_rail', POS, 'plate').bodies.item(0)
    body.name = 'side_plate_lp16'
    assert body.boundingBox.minPoint.z > -1e-4, 'plate extruded the wrong way'
    fillet(comp, [e for e in body.edges if corner_edge(e, ev('plate_w'), ev('plate_h'))], 'plate_r', 'plate_corners')
    # corner: crest at the bottom, the face looks up and out (plate frame)
    zr, zs = ev('plate_t + boss_rail'), ev('plate_t + boss_sail')
    yh, yc, yp = ev('boss_top'), -ev('boss_crest'), -ev('boss_foot')
    sk = plane_yz(comp, 'boss')
    a, b, c, dd, e = (pyz(sk, y, z) for y, z in ((yh, zr - 0.1), (yh, zr), (yc, zs), (yp, zr), (yp, zr - 0.1)))
    ab, bc, cd, de, ea = poly(sk, [a, b, c, dd, e])
    g = sk.geometricConstraints
    g.addHorizontal(ab); g.addHorizontal(de); g.addVertical(ea)
    dim_from_origin(sk, ab.startSketchPoint, HOR, 'plate_t + boss_rail - 1 mm')
    dim_from_origin(sk, ab.startSketchPoint, VER, 'boss_top')
    dim_from_origin(sk, ab.endSketchPoint, HOR, 'plate_t + boss_rail')
    dim_from_origin(sk, ea.startSketchPoint, VER, 'boss_foot')
    g.addVerticalPoints(ab.endSketchPoint, de.startSketchPoint)
    dim_from_origin(sk, bc.endSketchPoint, HOR, 'plate_t + boss_sail')
    dim_from_origin(sk, bc.endSketchPoint, VER, 'boss_crest')
    centre = sk.sketchPoints.add(pyz(sk, (yh + yc) / 2, (zr + zs) / 2))
    g.addCoincident(centre, bc)
    q = centre.geometry
    sk.sketchDimensions.addDistanceDimension(bc.endSketchPoint, centre, adsk.fusion.DimensionOrientations.AlignedDimensionOrientation,
                                             P3(q.x - 0.6, q.y - 0.6, 0)).parameter.expression = 'boss_face / 2 - boss_offset'
    extrude_sym(comp, sk.profiles.item(0), JOIN, 'plate_w', 'boss', [body])
    assert comp.bRepBodies.count == 1, comp.bRepBodies.count
    body = comp.bRepBodies.item(0)
    # hollow: window width, open at the back, not below the window
    ya, yb = ev('boss_hollow_k / sin(boss_angle)'), -ev('boss_hollow_y')
    zb, zc, yf = ev('boss_hollow_m - boss_hollow_y'), ev('boss_hollow_m - boss_hollow_h / 2'), -ev('boss_hollow_h / 2')
    sk = plane_yz(comp, 'hollow')
    pa, pb, pc, pd = poly(sk, [pyz(sk, ya, 0), pyz(sk, yb, zb), pyz(sk, yf, zc), pyz(sk, yf, 0)])
    g = sk.geometricConstraints
    g.addHorizontal(pc); g.addVertical(pd)
    g.addVerticalPoints(sk.originPoint, pa.startSketchPoint)
    dim_from_origin(sk, pa.startSketchPoint, VER, 'boss_hollow_k / sin(boss_angle)')
    dim_from_origin(sk, pb.startSketchPoint, HOR, 'boss_hollow_m - boss_hollow_y')
    dim_from_origin(sk, pb.startSketchPoint, VER, 'boss_hollow_y')
    dim_from_origin(sk, pc.startSketchPoint, HOR, 'boss_hollow_m - boss_hollow_h / 2')
    dim_from_origin(sk, pc.startSketchPoint, VER, 'boss_hollow_h / 2')
    extrude_sym(comp, sk.profiles.item(0), CUT, 'side_win_w', 'hollow', [body])
    assert comp.bRepBodies.count == 1, comp.bRepBodies.count
    body = comp.bRepBodies.item(0)
    fillet(comp, outer_edges(body), 'plate_rf', 'plate_round')
    return comp.bRepBodies.item(0), bc, centre


def boss_holes(comp, body, line, centre):
    """Plane of the inclined face, connector bore and insert seats, all from sketch points."""
    cpi = comp.constructionPlanes.createInput()
    cpi.setByAngle(line, VI('90 deg'), comp.yZConstructionPlane)
    plane = comp.constructionPlanes.add(cpi)
    plane.name = 'plane_inclined_face'
    sk = sketch(comp, plane, 'face')
    ctr = sk.project(centre).item(0)
    c = ctr.geometry
    pts = four_points(sk, ctr, c.x, c.y, 'lp16_screws / 2', 'lp16_screws / 2')
    inward = sk.xDirection.crossProduct(sk.yDirection).z > 0
    hf = comp.features.holeFeatures

    def drill(hi, points, name):
        coll = adsk.core.ObjectCollection.create()
        for p in points:
            coll.add(p)
        hi.setPositionBySketchPoints(coll)
        hi.setDistanceExtent(VI('boss_wall_face + 1 mm'))
        hi.isDefaultDirection = inward
        hi.participantBodies = [body]
        h = hf.add(hi)
        h.name = name
        h.tipAngle.expression = '180 deg'
    drill(hf.createCounterboreInput(VI('screw_d'), VI('insert_d'), VI('insert_p_min')), pts, 'lp16_inserts')   # wall of 6
    drill(hf.createSimpleInput(VI('lp16_hole')), [ctr], 'lp16_bore')
    return sk


def axes_local():
    """Normal of the inclined face and direction up the face (towards the foot), in the plate frame."""
    a = design().unitsManager.evaluateExpression('boss_angle', 'rad')
    import math
    return adsk.core.Vector3D.create(0, math.sin(a), math.cos(a)), adsk.core.Vector3D.create(0, math.cos(a), -math.sin(a))


def model_file(name):
    dst = app.activeDocument.dataFile.parentFolder.dataFolders.itemByName('models')
    return {dst.dataFiles.item(i).name: dst.dataFiles.item(i) for i in range(dst.dataFiles.count)}[name]


def fit_connector(occ, comp, face_sketch):
    """LP-16 inserted in the plate component: flange on the inclined face, key up the face (towards the foot).
    Model frame: origin at the centre of the back face of the flange, +Z towards the plug, +Y towards the key."""
    # joints at the root with proxies (a joint inside the sub-component is refused); the parts stay in the plate
    # component and the joints keep driving them when the plate moves (checked on the Claudemetre)
    root = design().rootComponent
    ctr = [p for p in face_sketch.sketchPoints if p.isReference][0].createForAssemblyContext(occ)
    sub = comp.occurrences.addByInsert(model_file('connector_LP-16_2pole'), adsk.core.Matrix3D.create(), True)
    sub.isGroundToParent = False
    lp = sub.createForAssemblyContext(occ)
    n, u = axes_local()
    want = ctr.worldGeometry
    for flip in (False, True):
        for ang in ('0 deg', '90 deg', '180 deg', '270 deg'):
            ji = root.joints.createInput(
                adsk.fusion.JointGeometry.createByPoint(sub.component.originConstructionPoint.createForAssemblyContext(lp)),
                adsk.fusion.JointGeometry.createByPoint(ctr))
            ji.setAsRigidJointMotion()
            ji.isFlipped = flip
            ji.angle = VI(ang)
            j = root.joints.add(ji)
            j.name = 'lp16_on_face'
            o, x, y, z = lp.transform2.getAsCoordinateSystem()
            if o.distanceTo(want) < 1e-3 and z.dotProduct(n) > 0.999 and y.dotProduct(u) > 0.999:
                for bd in lp.bRepBodies:   # the STEP carries its own colours
                    bd.appearance = appearance('black_oxide')
                return lp, (flip, ang)
            j.deleteMe()
    raise RuntimeError('no pose fits the LP-16')


def bind(occ, comp, df, edge, n, name, look, offset=None):
    """A hardware part bound to the centre of a circular edge, its +Z coming out of the hole."""
    root = design().rootComponent
    native = comp.occurrences.addByInsert(df, adsk.core.Matrix3D.create(), True)
    native.isGroundToParent = False
    sub = native.createForAssemblyContext(occ)
    sub.appearance = look

    def joint(flip):
        ji = root.joints.createInput(
            adsk.fusion.JointGeometry.createByPoint(native.component.originConstructionPoint.createForAssemblyContext(sub)),
            adsk.fusion.JointGeometry.createByCurve(edge, adsk.fusion.JointKeyPointTypes.CenterKeyPoint))
        ji.setAsRigidJointMotion()
        ji.isFlipped = flip
        if offset:
            ji.offset = VI(offset)
        j = root.joints.add(ji)
        j.name = name
        return j
    j = joint(False)
    p, x, y, z = sub.transform2.getAsCoordinateSystem()
    if z.dotProduct(n) < 0:
        j.deleteMe()
        j = joint(True)
        p, x, y, z = sub.transform2.getAsCoordinateSystem()
    gap = abs(j.offset.value) if offset else 0
    if abs(p.distanceTo(edge.geometry.center) - gap) > 1e-4 or z.dotProduct(n) < 0.999:
        raise RuntimeError('%s misplaced: %s %s' % (name, p.asArray(), z.asArray()))
    return sub


def connector_hardware(occ, comp, body, lp):
    n, _ = axes_local()

    def height(e):
        return e.geometry.center.asVector().dotProduct(n)

    def circles(bd, r):
        out = [e for e in bd.edges if isinstance(e.geometry, adsk.core.Circle3D) and abs(e.geometry.radius - r) < 1e-4
               and abs(abs(e.geometry.normal.dotProduct(n)) - 1) < 1e-4]
        top = max(height(e) for e in out)
        return [e for e in out if abs(height(e) - top) < 1e-3]

    seats = circles(body.createForAssemblyContext(occ), ev('insert_d') / 2)
    flange = max(lp.bRepBodies, key=lambda b: b.volume)
    csinks = circles(flange, 0.3)
    assert len(seats) == 4 and len(csinks) == 4, (len(seats), len(csinks))
    for i, e in enumerate(seats):
        bind(occ, comp, model_file('heat_insert_M3'), e, n, 'lp16_insert_%d' % (i + 1), appearance('brass'))
    for i, e in enumerate(csinks):
        # the head stands proud of the flange: the model has a 0.2 mm cylindrical rim that the countersink lacks
        bind(occ, comp, model_file('screw_FHCS_M3x12'), e, n, 'lp16_screw_%d' % (i + 1), appearance('black_oxide'), '-0.2 mm')


def lp16(ctx):
    check_doc()
    d = design()
    root = d.rootComponent
    assert not occurrences_of('side_plate_lp16'), 'already built'
    set_params(LP16_PARAMS)
    occ = new_component('side_plate_lp16')
    occ.isGroundToParent = False
    comp = occ.component
    occ.activate()
    body, line, centre = boss_body(comp)
    face = boss_holes(comp, body, line, centre)
    body = comp.bRepBodies.itemByName('side_plate_lp16')
    plate_screws(comp, body, 'plate_t + boss_rail', 'plate_screws')
    body = comp.bRepBodies.itemByName('side_plate_lp16')
    body.appearance = appearance('petg_khaki')
    d.activateRootComponent()
    # hardware while the only occurrence of the component is at the identity (see the Fusion skill notes)
    lp, pose = fit_connector(occ, comp, face)
    connector_hardware(occ, comp, body, lp)
    ji = root.joints.createInput(adsk.fusion.JointGeometry.createByPoint(
        comp.originConstructionPoint.createForAssemblyContext(occ)), flank_origin(1))
    ji.setAsRigidJointMotion()
    j = root.joints.add(ji)
    j.name = 'side_plate_lp16_right'
    j.angle.expression = 'lp16_turn'
    occurrences_of('side_plate')[0].isLightBulbOn = False   # generic right plate kept, hidden
    print('plate', bbox_mm(body), 'faces', body.faces.count, 'LP-16 pose', pose, 'parts', comp.occurrences.count,
          'warnings', unhealthy())
