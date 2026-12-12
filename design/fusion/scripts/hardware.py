# Hardware of the enclosure (2026-12-09): heat-set inserts and screws, external designs from the models folder of the
# project (Hangtife inserts, DIN 7991 / ISO 4762 screws; SHCS M3x6 and M3x12 made from an SHCS M3x16 model by
# shortening the shank). All in the root component "hardware" (at identity), each part bound by a
# rigid joint to the centre of its hole edge, so it follows the parameters:
#   cover_inserts  12 heat_insert_M3  frame columns, entry on the cover seat (y = depth - cover_t)
#   cover_screws   12 screw_FHCS_M3x12    back cover countersinks (y = depth): 4 in the cover, 4 in the insert, 4 in the
#                                      clearance hole below (no FHC M3x8 left in stock, 2026-12-09)
#   panel_screws   24 screw_SHCS_M3x12    floor of the cover wells (panel_screw_l), into the inserts of the panels
#   side_inserts    8 heat_insert_M3  frame rabbet floor (x = +-(out_w / 2 - plate_t)), 4 per side plate
#   side_screws     8 screw_SHCS_M3x6     counterbore floor of the side plates: 2 in the plate, 4 in the insert
#   speaker_screws  4 vis_FHC_M4x20       countersinks of the speaker mount (y = depth), through the columns and ears
#   speaker_nuts    4 nut_M4_DIN934       on the ears of the speaker, panel side (no washer: the nut covers the 6.5 hole);
#                                      placed by place_speaker, by transform on the screw axes (the GrabCAD model's ears
#                                      are at 38 x 93, the real ones at 36 x 91)
# The speaker groups need back_cover.speaker_mount and place_speaker first, in this order (models: fastener_models.py).
# The 4 inserts and 4 FHC M3x12 of the LP-16 socket stay in side_plate_lp16 (side_plates.py).
# Model frames: insert origin on its entry face, body towards -Z; FHC origin on the head top; CHC origin under the head.
#
# Run in Fusion (MCP fusion360), document megazillo, one group per call (each call replaces its group):
#   p = r'<repo>\design\fusion\scripts\hardware.py'
#   (<repo>: this repository as Windows sees it, e.g. its \\wsl.localhost\... path)
#   ns = {'__file__': p, '__name__': 'hardware'}; exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), ns)
#   ns['place']('cover_inserts')   # then cover_screws, panel_screws, side_inserts, side_screws
#   ns['place_wagos']()            # the 2 WAGO 221-415 in their holders, after back_cover.wago_holders (entries -x)
#   ns['place_speaker']()          # the kit's speaker in its mount, after back_cover.speaker_mount
import adsk.core, adsk.fusion, math, os

LIB = os.path.join(os.path.dirname(__file__), 'lib.py')
exec(compile(open(LIB, encoding='utf-8').read(), LIB, 'exec'))

GROUPS = {
    'cover_inserts': ('heat_insert_M3', 'brass'),
    'cover_screws': ('screw_FHCS_M3x12', 'black_oxide'),
    'panel_screws': ('screw_SHCS_M3x12', 'black_oxide'),
    'side_inserts': ('heat_insert_M3', 'brass'),
    'side_screws': ('screw_SHCS_M3x6', 'black_oxide'),
    'speaker_screws': ('vis_FHC_M4x20', 'black_oxide'),
    'speaker_nuts': ('nut_M4_DIN934', 'black_oxide'),
}


def model_file(name):
    m = app.activeDocument.dataFile.parentFolder.dataFolders.itemByName('models')
    return {m.dataFiles.item(i).name: m.dataFiles.item(i) for i in range(m.dataFiles.count)}[name]


def circles(occ, r, keep, arcs=False):
    """Circular edges (proxies) of radius r (cm) on the visible bodies of a root occurrence; keep(centre, normal).
    arcs: also the arcs of radius r (a hole edge broken by another cut), at most one per centre."""
    out = []
    for b in occ.bRepBodies:
        if not b.isLightBulbOn:
            continue
        for e in b.edges:
            g = e.geometry
            if isinstance(g, adsk.core.Circle3D) and abs(g.radius - r) < 1e-4 and keep(g.center, g.normal):
                out.append(e)
            elif arcs and isinstance(g, adsk.core.Arc3D) and abs(g.radius - r) < 1e-4 and keep(g.center, g.normal) \
                    and not any(o.geometry.center.isEqualTo(g.center) for o in out):
                out.append(e)
    return sorted(out, key=lambda e: (round(e.geometry.center.x, 2), round(e.geometry.center.z, 2)))


def targets(group):
    """(edge, +Z of the part) for each part of the group."""
    root = design().rootComponent
    occ = lambda name: [o for o in root.occurrences if o.name == name][0]
    Y = adsk.core.Vector3D.create(0, 1, 0)
    sx = lambda e: adsk.core.Vector3D.create(1 if e.geometry.center.x > 0 else -1, 0, 0)
    if group == 'cover_inserts':
        es = circles(occ('frame:1'), ev('insert_d') / 2,
                     lambda c, n: abs(c.y - ev('depth - cover_t')) < 1e-4 and abs(n.y) > 0.99)
        return [(e, Y) for e in es], 12
    if group == 'cover_screws':
        bc = os.path.join(os.path.dirname(__file__), 'back_cover.py')
        ns = {'__file__': bc, '__name__': 'back_cover'}
        exec(compile(open(bc, encoding='utf-8').read(), bc, 'exec'), ns)
        pts = ns['cover_screw_points']()
        near = lambda c: any(abs(c.x - x) < 1e-3 and abs(c.z - z) < 1e-3 for x, z in pts)
        es = circles(occ('back_cover:1'), ev('csk_d') / 2, lambda c, n: abs(c.y - ev('depth')) < 1e-4 and near(c))
        return [(e, Y) for e in es], 12
    if group == 'panel_screws':
        es = circles(occ('back_cover:1'), ev('well_d') / 2, lambda c, n: abs(c.y - ev('band_d + well_floor')) < 1e-4)
        return [(e, Y) for e in es], 24
    if group == 'side_inserts':
        es = circles(occ('frame:1'), ev('insert_d') / 2,
                     lambda c, n: abs(abs(c.x) - ev('out_w / 2 - plate_t')) < 1e-4 and abs(n.x) > 0.99)
        return [(e, sx(e)) for e in es], 8
    if group == 'side_screws':
        es = []
        for name in ('side_plate:2', 'side_plate_lp16:1'):      # side_plate:1 is the hidden right plate
            floor = {}                                           # per hole, the inner circle: counterbore floor
            for e in circles(occ(name), ev('cb_d') / 2, lambda c, n: abs(n.x) > 0.99):
                k = (round(e.geometry.center.y, 3), round(e.geometry.center.z, 3))
                if k not in floor or abs(e.geometry.center.x) < abs(floor[k].geometry.center.x):
                    floor[k] = e
            es += list(floor.values())
        return [(e, sx(e)) for e in es], 8
    if group == 'speaker_screws':
        pts = [(ev('spk_x') + a * ev('spk_ear_x'), ev('spk_z') + b * ev('spk_ear_z')) for a in (-1, 1) for b in (-1, 1)]
        near = lambda c: any(abs(c.x - x) < 1e-3 and abs(c.z - z) < 1e-3 for x, z in pts)
        # the countersinks (9) cut 0.25 into the window, whose notches are tangent to the columns (8.5): arcs
        es = circles(occ('back_cover:1'), ev('spk_csk_d') / 2, lambda c, n: abs(c.y - ev('depth')) < 1e-4 and near(c), arcs=True)
        return [(e, Y) for e in es], 4
    raise KeyError(group)


def hardware_occurrence():
    root = design().rootComponent
    for o in root.occurrences:
        if o.component.name == 'hardware':
            return o
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = 'hardware'
    return occ


def place(group):
    check_doc()
    root = design().rootComponent
    model, look = GROUPS[group]
    hw = hardware_occurrence()
    # replace the group: joints first, then their parts
    for j in [j for j in root.allJoints if j.name.startswith(group + '_')]:   # joints between two hardware parts land in hardware
        o = j.occurrenceOne
        j.deleteMe()
        if o and (o.nativeObject or o).sourceComponent == hw.component:   # the part of the joint (its component
            (o.nativeObject or o).deleteMe()                                # may keep the source design's name)
    pairs, want = targets(group)
    assert len(pairs) == want, (group, len(pairs), want)
    df = model_file(model)
    look = appearance(look)
    for i, (edge, n) in enumerate(pairs):
        native = hw.component.occurrences.addByInsert(df, adsk.core.Matrix3D.create(), True)
        native.isGroundToParent = False
        sub = native.createForAssemblyContext(hw)
        sub.appearance = look
        name = '%s_%02d' % (group, i + 1)

        def joint(flip):
            ji = root.joints.createInput(
                adsk.fusion.JointGeometry.createByPoint(native.component.originConstructionPoint.createForAssemblyContext(sub)),
                adsk.fusion.JointGeometry.createByCurve(edge, adsk.fusion.JointKeyPointTypes.CenterKeyPoint))
            ji.setAsRigidJointMotion()
            ji.isFlipped = flip
            j = root.joints.add(ji)
            j.name = name
            return j
        j = joint(False)
        p, x, y, z = sub.transform2.getAsCoordinateSystem()
        if z.dotProduct(n) < 0:
            j.deleteMe()
            j = joint(True)
            p, x, y, z = sub.transform2.getAsCoordinateSystem()
        if p.distanceTo(edge.geometry.center) > 1e-4 or z.dotProduct(n) < 0.999:
            raise RuntimeError('%s misplaced: %s %s' % (name, p.asArray(), z.asArray()))
    n = len([j for j in root.allJoints if j.name.startswith(group + '_')])
    print(group, model, 'placed', n, 'hardware parts', hw.component.occurrences.count, 'warnings', unhealthy())


# WAGO 221-415 lever connectors (2026-12-09), one in each holder of the back cover ('Support 221-415:n', placed by
# back_cover.wago_holders). Model wago_221-415 (GrabCAD, R vdhelm): x 0..29.7 across the 5 poles, y 0..18.1 from the
# wire entries (lever tips) to the back, z 0..8.1 from the base. Holder frame: pocket floor tilted 15 deg, normal
# (0, 0.259, 0.966), back stop at the edge (0, 8.93, 3.36) mm, wire entries towards -y. The WAGO back goes against the
# stop, its base on the floor, centred across the pocket (30.1 wide). Placed by transform, not joints: re-run after
# wago_holders.
WAGO_BACK_EDGE = (0.0, 0.893, 0.336)         # holder frame, cm
WAGO_SIZE = (2.97, 1.81)                     # model width and depth, cm


def place_wagos():
    d = design()
    root = d.rootComponent
    hw = [o for o in root.occurrences if o.component.name == 'hardware'][0]
    for o in list(hw.component.occurrences):
        if o.component.name.startswith('wago_221-415'):
            o.deleteMe()
    holders = sorted([o for o in root.occurrences if o.component.name.startswith('Support 221-415')], key=lambda o: o.name)
    c, s = math.cos(math.radians(15)), math.sin(math.radians(15))
    local = adsk.core.Matrix3D.create()      # model frame -> holder frame
    local.setWithCoordinateSystem(P3(*WAGO_BACK_EDGE), adsk.core.Vector3D.create(1, 0, 0),
                                  adsk.core.Vector3D.create(0, c, -s), adsk.core.Vector3D.create(0, s, c))
    shift = adsk.core.Matrix3D.create()      # model back-bottom-centre to the origin
    shift.translation = adsk.core.Vector3D.create(-WAGO_SIZE[0] / 2, -WAGO_SIZE[1], 0)
    f = model_file('wago_221-415')
    placed = []
    for h in holders:
        m = shift.copy()
        m.transformBy(local)
        m.transformBy(h.transform2)
        o = hw.component.occurrences.addByInsert(f, m, True).createForAssemblyContext(hw)
        o.transform2 = m                     # hardware sits at identity: its frame is the root frame
        placed.append(o)
    if d.snapshots.hasPendingSnapshot:
        d.snapshots.add()
    cover = [b for o in root.occurrences if o.component.name == 'back_cover' for b in o.bRepBodies if b.name == 'cover_right'][0]
    tbm = adsk.fusion.TemporaryBRepManager.get()
    res = []
    for o in placed:
        bs = []
        def walk(x):
            bs.extend(x.bRepBodies)
            for ch in x.childOccurrences:
                walk(ch)
        walk(o)
        inter = 0.0
        for b in bs:
            t = tbm.copy(b)
            tbm.booleanOperation(t, tbm.copy(cover), adsk.fusion.BooleanTypes.IntersectionBooleanType)
            inter += t.volume
        lev = [b for b in bs if b.name.startswith('Hebel')]
        house = [b for b in bs if not b.name.startswith('Hebel')][0]
        mid = lambda b, a: (getattr(b.boundingBox.minPoint, a) + getattr(b.boundingBox.maxPoint, a)) / 2
        off = [(sum(mid(b, a) for b in lev) / len(lev) - mid(house, a)) * 10 for a in ('x', 'z')]
        res.append((o.name, [round(v * 10, 1) for v in o.transform2.translation.asArray()],
                    'overlap mm3 %.1f' % (inter * 1000),
                    'levers %+.1f mm in x, %+.1f mm in z from the housing centre (towards the wire entries)' % tuple(off)))
    print('wagos', res)


# Speaker of the Waveshare kit (2026-12-11), model speaker_waveshare_8ohm_5W (GrabCAD, see the board's specs.md): origin at
# the centre of the body, x across (45), y along (100), z through (21), membrane face at z = +10.5. Placed by transform
# (as the WAGOs), membranes towards the wall, spk_out beyond the cover (back_cover.speaker_mount): model x -> -x,
# y -> z, z -> y. Re-run after speaker_mount. Prints the overlap with every other visible body: the model differs from
# the real speaker (ears at 38 x 93 and R 10 corner notches, the real one: 36 x 91 and square notches, coupon of
# 2026-12-12), so its body meets the columns and its ears the screws; nothing else is expected. The 4 M4 nuts go on the
# screw axes, on the panel side of the ears (SPK_EAR_T thick), by transform.
SPK_FACE = 1.05                              # membrane face from the model origin, cm
SPK_EAR_T = 0.2                              # ear thickness in the model, cm


def place_speaker():
    d = design()
    root = d.rootComponent
    hw = hardware_occurrence()
    for j in [j for j in root.allJoints if j.name.startswith('speaker_nuts_')]:   # nuts placed by joints up to v34
        j.deleteMe()
    for o in list(hw.component.occurrences):
        if o.component.name.startswith(('speaker_waveshare', 'nut_M4_DIN934')):
            o.deleteMe()
    m = adsk.core.Matrix3D.create()
    m.setWithCoordinateSystem(P3(ev('spk_x'), ev('depth + spk_out') - SPK_FACE, ev('spk_z')),
                              adsk.core.Vector3D.create(-1, 0, 0), adsk.core.Vector3D.create(0, 0, 1),
                              adsk.core.Vector3D.create(0, 1, 0))
    o = hw.component.occurrences.addByInsert(model_file('speaker_waveshare_8ohm_5W'), m, True).createForAssemblyContext(hw)
    o.transform2 = m
    if d.snapshots.hasPendingSnapshot:
        d.snapshots.add()
    spk = list(o.bRepBodies)
    tbm = adsk.fusion.TemporaryBRepManager.get()
    sb = spk[0].boundingBox
    over = []
    def walk(occ):
        for b in occ.bRepBodies:
            yield occ, b
        for ch in occ.childOccurrences:
            yield from walk(ch)
    for top in root.occurrences:
        for oc, b in walk(top):
            if not b.isVisible or b in spk or oc.fullPathName.startswith(o.fullPathName):
                continue
            if not sb.intersects(b.boundingBox):
                continue
            t = tbm.copy(spk[0])
            tbm.booleanOperation(t, tbm.copy(b), adsk.fusion.BooleanTypes.IntersectionBooleanType)
            if t.volume > 1e-6:
                over.append((oc.fullPathName + '/' + b.name, round(t.volume * 1000, 2)))
    bb = [round(v * 10, 1) for v in sb.minPoint.asArray() + sb.maxPoint.asArray()]
    print('speaker', o.name, 'bbox', bb, 'overlaps mm3', over or 'none')
    nut = model_file(GROUPS['speaker_nuts'][0])
    look = appearance(GROUPS['speaker_nuts'][1])
    y = ev('depth + spk_out - spk_ear_drop') - SPK_EAR_T       # panel side of the ears; nut body towards -y
    for a in (-1, 1):
        for b in (-1, 1):
            m = adsk.core.Matrix3D.create()
            m.setWithCoordinateSystem(P3(ev('spk_x') + a * ev('spk_ear_x'), y, ev('spk_z') + b * ev('spk_ear_z')),
                                      adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 0, -1),
                                      adsk.core.Vector3D.create(0, 1, 0))
            n = hw.component.occurrences.addByInsert(nut, m, True).createForAssemblyContext(hw)
            n.transform2 = m
            n.appearance = look
    if d.snapshots.hasPendingSnapshot:
        d.snapshots.add()
    nuts = [x for x in hw.childOccurrences if x.component.name.startswith('nut_M4_DIN934')]
    print('speaker nuts', len(nuts), [[round(v * 10, 1) for v in x.boundingBox.minPoint.asArray() + x.boundingBox.maxPoint.asArray()] for x in nuts[:1]])
