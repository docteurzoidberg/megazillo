# Wall drilling template (2026-12-09), after the Claudemetre's patron.py: a thin plate with the outline of the
# enclosure, a 10 mm frame and a 20 mm bar carrying two 3 mm marking holes, and notches at the middle of the four
# sides. The holes are the screw axes once the enclosure is hung (shank against the top of the slot), so the outline
# is the final place of the enclosure on the wall (user's request, 2026-12-09); to hang it, present it tpl_drop
# (keyhole_travel + keyhole_clr, 10.6) higher, heads in the big holes, and let it slide down. 502 x 182 does not fit the U1 bed, so it is cut in 3 pieces at x = +-cut
# (171 / 160 / 171, as the frame), held by dovetail tabs of the middle piece in the side pieces (top rail, bottom rail,
# bar). 1 mm thick (the Claudemetre's 0.6 is too limp over 502 mm). Built flat (XY plane) in megazillo-test-coupons,
# component wall_template, from the values of the megazillo design (read when run, written as tpl_* parameters).
#
# Run in Fusion (MCP fusion360), both documents open:
#   p = r'<repo>\design\fusion\scripts\wall_template.py'
#   (<repo>: this repository as Windows sees it, e.g. its \\wsl.localhost\... path)
#   ns = {'__file__': p, '__name__': 'wall_template'}; exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), ns)
#   ns['run'](None)
# then the STL: fit_coupons.export(None, 'wall_template', 'wall_template'), and print/fit-coupons/wall_template_*.recipe.json
import adsk.core, adsk.fusion, os

LIB = os.path.join(os.path.dirname(__file__), 'lib.py')
exec(compile(open(LIB, encoding='utf-8').read(), LIB, 'exec'))

FROM_MEGAZILLO = [   # template parameter, megazillo expression, comment
    ('tpl_w', 'out_w', 'Wall template: enclosure width (megazillo out_w)'),
    ('tpl_h', 'out_h', 'Wall template: enclosure height (megazillo out_h)'),
    ('tpl_r', 'corner_r', 'Wall template: corner radius (megazillo corner_r)'),
    ('tpl_hole_x', 'keyhole_x', 'Wall template: half spacing of the wall screws (megazillo keyhole_x)'),
    ('tpl_hole_z', 'keyhole_z + keyhole_clr', 'Wall template: screw axis once hung, shank against the top of the slot (megazillo)'),
    ('tpl_drop', 'keyhole_travel + keyhole_clr', 'Wall template: lift of the enclosure to engage the screw heads in the big holes'),
    ('tpl_cut', 'frame_cut', 'Wall template: cuts between the pieces (megazillo frame_cut)'),
]
OWN = [
    ('tpl_t', '1 mm', 'Wall template: thickness (5 layers)'),
    ('tpl_rail', '10 mm', 'Wall template: frame width'),
    ('tpl_bar', '20 mm', 'Wall template: height of the bar carrying the holes'),
    ('tpl_hole_d', '3 mm', 'Wall template: marking holes'),
    ('tpl_notch_w', '1.2 mm', 'Wall template: width of the notches at the middle of the sides'),
    ('tpl_notch_d', '3 mm', 'Wall template: depth of the notches'),
    ('tpl_tab_neck', '4 mm', 'Wall template: dovetail tab width at the cut'),
    ('tpl_tab_head', '7 mm', 'Wall template: dovetail tab width at its end'),
    ('tpl_tab_l', '5 mm', 'Wall template: dovetail tab length'),
    ('tpl_tab_clr', '0.15 mm', 'Wall template: clearance per side of the tab in its pocket'),
]
DOC = 'megazillo-test-coupons'
YC = -15.0          # centre of the template in the coupon design, cm (below the coupons)


def run(ctx):
    docs = list(app.documents)
    mz = [d for d in docs if d.name == 'megazillo' and d.dataFile.versionNumber == d.dataFile.latestVersionNumber][0]
    ep = [d for d in docs if d.name.startswith(DOC)][0]
    mz.activate()
    vals = [(n, '%.4f mm' % (ev(e) * 10), c) for n, e, c in FROM_MEGAZILLO]
    version = mz.dataFile.versionNumber
    ep.activate()
    assert app.activeDocument.name.startswith(DOC), app.activeDocument.name
    d = design()
    set_params([(n, v, c + ', v%d' % version) for n, v, c in vals] + OWN)
    for o in occurrences_of('wall_template'):
        o.deleteMe()
    occ = new_component('wall_template')
    comp = occ.component
    occ.activate()
    pl = comp.xYConstructionPlane
    W, H, R = ev('tpl_w'), ev('tpl_h'), ev('tpl_r')
    rail, bar, hx, hz = ev('tpl_rail'), ev('tpl_bar'), ev('tpl_hole_x'), ev('tpl_hole_z')
    T = lambda x, z: P3(x, YC + z, 0)                 # template frame: x across, z up the wall

    sk = sketch(comp, pl, 'tpl_outline')
    sk.sketchCurves.sketchLines.addTwoPointRectangle(T(-W / 2, -H / 2), T(W / 2, H / 2))
    body = extrude(comp, sk.profiles.item(0), NEW, 'tpl_t', POS, 'tpl_plate').bodies.item(0)
    corners = [e for e in body.edges if isinstance(e.geometry, adsk.core.Line3D)
               and abs(e.startVertex.geometry.x - e.endVertex.geometry.x) < 1e-6
               and abs(e.startVertex.geometry.y - e.endVertex.geometry.y) < 1e-6]
    fillet(comp, corners, 'tpl_r', 'tpl_corners')

    sk = sketch(comp, pl, 'tpl_windows')
    L = sk.sketchCurves.sketchLines
    cut = ev('tpl_cut')
    spans = ((-W / 2 + rail, -cut - rail), (-cut + rail, cut - rail), (cut + rail, W / 2 - rail))   # a post of
    for x0, x1 in spans:                                                    # rail width each side of the cuts
        L.addTwoPointRectangle(T(x0, hz + bar / 2), T(x1, H / 2 - rail))
        L.addTwoPointRectangle(T(x0, -H / 2 + rail), T(x1, hz - bar / 2))
    for sx in (-1, 1):
        sk.sketchCurves.sketchCircles.addByCenterRadius(T(sx * hx, hz), ev('tpl_hole_d') / 2)
    nw, nd = ev('tpl_notch_w') / 2, ev('tpl_notch_d')
    e = 0.1
    L.addTwoPointRectangle(T(-nw, H / 2 - nd), T(nw, H / 2 + e))
    L.addTwoPointRectangle(T(-nw, -H / 2 - e), T(nw, -H / 2 + nd))
    L.addTwoPointRectangle(T(-W / 2 - e, -nw), T(-W / 2 + nd, nw))
    L.addTwoPointRectangle(T(W / 2 - nd, -nw), T(W / 2 + e, nw))
    extrude(comp, profiles(sk), CUT, 'tpl_t', POS, 'tpl_cutouts', [body])

    for k, sx in (('left', -1), ('right', 1)):
        p = offset_plane(comp, comp.yZConstructionPlane, ('-' if sx < 0 else '') + 'tpl_cut', 'tpl_plane_' + k)
        tgt = [b for b in comp.bRepBodies if b.boundingBox.minPoint.x < sx * cut < b.boundingBox.maxPoint.x][0]
        si = comp.features.splitBodyFeatures.createInput(tgt, p, True)
        comp.features.splitBodyFeatures.add(si).name = 'tpl_split_' + k
    bodies = list(comp.bRepBodies)
    assert len(bodies) == 3, len(bodies)
    cx = lambda b: (b.boundingBox.minPoint.x + b.boundingBox.maxPoint.x) / 2
    for b in bodies:
        b.name = 'wall_template_' + ('left' if cx(b) < -cut else 'right' if cx(b) > cut else 'middle')
    left, middle, right = (comp.bRepBodies.itemByName('wall_template_' + n) for n in ('left', 'middle', 'right'))

    n2, h2, tl, k = ev('tpl_tab_neck') / 2, ev('tpl_tab_head') / 2, ev('tpl_tab_l'), ev('tpl_tab_clr')
    zs = (H / 2 - rail / 2, -H / 2 + rail / 2, hz)    # top rail, bottom rail, bar
    for name, sx, side in (('left', -1, left), ('right', 1, right)):
        c = sx * cut

        def dovetail(sk, grow, start):
            for z in zs:
                pts = [T(c - sx * start, z - n2 - grow), T(c + sx * (tl + grow), z - h2 - grow),
                       T(c + sx * (tl + grow), z + h2 + grow), T(c - sx * start, z + n2 + grow)]
                for i in range(4):
                    sk.sketchCurves.sketchLines.addByTwoPoints(pts[i], pts[(i + 1) % 4])
        sk = sketch(comp, pl, 'tpl_pockets_' + name)
        dovetail(sk, k, 0.0)
        extrude(comp, profiles(sk), CUT, 'tpl_t', POS, 'tpl_pockets_' + name, [side])
        sk = sketch(comp, pl, 'tpl_tabs_' + name)
        dovetail(sk, 0.0, 0.05)
        extrude(comp, profiles(sk), JOIN, 'tpl_t', POS, 'tpl_tabs_' + name, [middle])
    look = appearance('petg_khaki')
    for b in comp.bRepBodies:
        b.appearance = look
    d.activateRootComponent()
    print('wall template from megazillo v%d:' % version,
          [(b.name, [round(v * 10, 1) for v in b.boundingBox.minPoint.asArray()][:2],
            [round(v * 10, 1) for v in b.boundingBox.maxPoint.asArray()][:2], round(b.volume * 1000)) for b in comp.bRepBodies],
          'holes x +-%.1f z %.1f, lift to engage %.1f' % (hx * 10, hz * 10, ev('tpl_drop') * 10), 'warnings', unhealthy())
