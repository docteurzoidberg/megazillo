# Links between the panels (decision of 2026-12-09), component panel_links: one generic bar with 2 press-fit pins,
# pushed into the corner bosses that the back cover leaves free. The panel model gives 14.4 mm between the bosses
# across a joint (boss_pitch, used to find the pairs), but 14.4 bent the received panels: the pitch coupons gave
# 15 mm (link_pitch, 2026-12-09, tried across the row joint), so the pins sit 0.3 mm off the model bosses.
# 10 bars: 4 across each back cover cut (x = +-split_x, horizontal) and 2 vertical ones across the row joint at the
# outer edges (x = +-(outer edge - 7.2)). The closed back cover keeps them in (0.5 mm from the wells).
# The pin fit (link_pin_fit = hole - pin, negative = interference) is chosen with the fit coupons (fit_coupons.py).
#
# Run in Fusion (MCP fusion360), document megazillo:
#   p = r'<repo>\design\fusion\scripts\panel_links.py'
#   (<repo>: this repository as Windows sees it, e.g. its \\wsl.localhost\... path)
#   ns = {'__file__': p, '__name__': 'panel_links'}; exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), ns)
#   ns['run'](None)
import adsk.core, adsk.fusion, os

LIB = os.path.join(os.path.dirname(__file__), 'lib.py')
exec(compile(open(LIB, encoding='utf-8').read(), LIB, 'exec'))
COLOURS['link'] = (60, 150, 220)

LINK_PARAMS = [
    ('boss_hole_d', '7 mm', 'Panel bosses: hole diameter (Adafruit model; at least 4 mm deep, 2026-12-09)'),
    ('boss_pitch', '14.4 mm', 'Panel bosses: pitch of the corner bosses across a panel joint in the panel model (both ways)'),
    ('link_pitch', '15 mm', 'Panel links: pin pitch, from the pitch coupons (2026-12-09, 14.4 bent the received panels) (favourite)'),
    ('link_w', '8 mm', 'Panel links: bar width'),
    ('link_t', '3 mm', 'Panel links: bar thickness'),
    ('link_pin_fit', '-0.2 mm', 'Panel links: pin fit, boss hole - pin; -0.2 (press fit) chosen from the fit coupons (2026-12-09) (favourite)'),
    ('link_pin_d', 'boss_hole_d - link_pin_fit', 'Panel links: pin diameter'),
    ('link_pin_l', '4 mm', 'Panel links: pin length into the boss hole'),
    ('link_pin_ch', '0.3 mm', 'Panel links: lead-in chamfer at the pin tip'),
]


def build_bar(comp, plane, p1, p2, bar_dir, pin_dir, name, pin_d_e='link_pin_d', label=None):
    """One bar on plane, pins centred on the model points p1 and p2 (same plane), bar extruded towards bar_dir,
    pins towards pin_dir, tip chamfer; label: text engraved on the outer face (opposite the pins)."""
    sk = sketch(comp, plane, name)
    a, b = sk.modelToSketchSpace(p1), sk.modelToSketchSpace(p2)
    r = ev('link_w') / 2
    sk.sketchCurves.sketchLines.addTwoPointRectangle(P3(min(a.x, b.x) - r, min(a.y, b.y) - r, 0),
                                                     P3(max(a.x, b.x) + r, max(a.y, b.y) + r, 0))
    bar = extrude(comp, sk.profiles.item(0), NEW, 'link_t', bar_dir, name)
    body = bar.bodies.item(0)
    body.name = name
    body.appearance = appearance('link')
    sk = sketch(comp, plane, name + '_pins')
    for p in (a, b):
        sk.sketchCurves.sketchCircles.addByCenterRadius(p, ev(pin_d_e) / 2)
    pins = extrude(comp, profiles(sk), JOIN, 'link_pin_l', pin_dir, name + '_pins', [body])
    tips = adsk.core.ObjectCollection.create()
    for f in pins.endFaces:
        for e in f.edges:
            tips.add(e)
    ci = comp.features.chamferFeatures.createInput2()
    ci.chamferEdgeSets.addEqualDistanceChamferEdgeSet(tips, VI('link_pin_ch'), False)
    comp.features.chamferFeatures.add(ci).name = name + '_lead_in'
    if label:
        face = bar.endFaces.item(0)
        sk = comp.sketches.add(face)
        sk.name = 'sk_' + name + '_label'
        c = sk.modelToSketchSpace(face.centroid)
        ti = sk.sketchTexts.createInput2(label, 0.3)
        ti.setAsMultiLine(P3(c.x - 0.8, c.y - 0.25, 0), P3(c.x + 0.8, c.y + 0.25, 0),
                          adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                          adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        txt = sk.sketchTexts.add(ti)
        extrude(comp, txt, CUT, '0.4 mm', NEG, name + '_label', [body])
    return body


def corner_bosses():
    """World (x, z) in cm of the corner bosses of all panels (ring 9.8 / 7.0, within 12 mm of a panel side)."""
    root = design().rootComponent
    def walk(o, acc):
        for b in o.bRepBodies:
            acc.append(b)
        for c in o.childOccurrences:
            walk(c, acc)
    out = []
    for o in root.allOccurrences:
        if not o.component.name.startswith('panel_P2.5'):
            continue
        acc = []
        walk(o, acc)
        x0 = min(b.boundingBox.minPoint.x for b in acc)
        for b in acc:
            bb = b.boundingBox
            x, z = (bb.minPoint.x + bb.maxPoint.x) / 2, (bb.minPoint.z + bb.maxPoint.z) / 2
            if 0.090 < b.volume < 0.095 and (abs(x - x0) < 1.2 or abs(x - (x0 + 16.0)) < 1.2):
                out.append((x, z))
    return out


def link_pairs(bosses):
    """Pairs of corner bosses to tie: across the cuts (same z, 14.4 apart) and at the outer edges across the rows."""
    s, pitch, pairs = ev('split_x'), ev('boss_pitch'), []
    for sx in (-s, s):
        near = [(x, z) for x, z in bosses if abs(x - sx) < 2.0]
        for z in sorted(set(round(z, 2) for _, z in near)):
            pr = sorted(x for x, zz in near if abs(zz - z) < 0.02)
            if len(pr) == 2 and abs(pr[1] - pr[0] - pitch) < 0.02:
                pairs.append(((pr[0], z), (pr[1], z)))
    xo = s + 16.0 - 0.72                                      # outer edge (240) - 7.2
    for sx in (-1, 1):
        col = sorted(z for x, z in bosses if abs(x - sx * xo) < 0.3 and abs(z) < 1.5)
        if len(col) == 2 and abs(col[1] - col[0] - pitch) < 0.02:
            pairs.append(((sx * xo, col[0]), (sx * xo, col[1])))
    return pairs


def run(ctx):
    check_doc()
    d = design()
    set_params(LINK_PARAMS)
    d.userParameters.itemByName('link_pin_fit').isFavorite = True
    d.userParameters.itemByName('link_pitch').isFavorite = True
    for name in ('link_proposals', 'panel_links'):
        for o in occurrences_of(name):
            o.deleteMe()
    pairs = link_pairs(corner_bosses())
    assert len(pairs) == 10, len(pairs)
    occ = new_component('panel_links')
    occ.isGroundToParent = True
    comp = occ.component
    occ.activate()
    plane = plane_y(comp, 'band_d', 'plane_links')
    y0 = ev('band_d')
    front = NEG if toward_wall(comp) == POS else POS
    h, m = ev('link_pitch') / 2, ev('boss_edge_m')
    for i, ((x1, z1), (x2, z2)) in enumerate(pairs):
        mx, mz, ux, uz = (x1 + x2) / 2, (z1 + z2) / 2, (x2 - x1) / ev('boss_pitch'), (z2 - z1) / ev('boss_pitch')
        if abs(uz) < 0.5:                                     # across a cut: boss_edge_m from the long edge (received
            e = min((0.0, 8.0, -8.0), key=lambda v: abs(v - mz))   # panels; the model has 7.2 / 7.3)
            mz = e + (m if mz > e else -m)
        else:                                                 # across the row joint: boss_edge_m from the short edge
            e = min((-24.0, -8.0, 8.0, 24.0), key=lambda v: abs(v - mx))
            mx = e + (m if mx > e else -m)
        build_bar(comp, plane, P3(mx - h * ux, y0, mz - h * uz), P3(mx + h * ux, y0, mz + h * uz), toward_wall(comp),
                  front, 'link_%02d' % (i + 1))
    d.activateRootComponent()
    print('bars', comp.bRepBodies.count, 'pin d', round(ev('link_pin_d') * 10, 2), 'warnings', unhealthy())
