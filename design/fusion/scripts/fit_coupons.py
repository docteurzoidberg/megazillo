# Fit coupons of the panel link bars (2026-12-09), separate Fusion design "megazillo-test-coupons": 5 copies of the
# link bar of panel_links.py, each with another pin fit (boss hole - pin, mm): -0.2 -0.1 0 +0.1 +0.2, engraved on
# the outer face. Push them into the corner bosses of two neighbouring panels and keep the fit that holds firmly
# without forcing the panels apart; then set link_pin_fit in megazillo.
# Print: outer (engraved) face on the bed, pins up (round pins).
#
# Run in Fusion (MCP fusion360) with megazillo-test-coupons active, or with no such document (it creates an unsaved one):
#   p = r'<repo>\design\fusion\scripts\fit_coupons.py'
#   (<repo>: this repository as Windows sees it, e.g. its \\wsl.localhost\... path)
#   ns = {'__file__': p, '__name__': 'fit_coupons'}; exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), ns)
#   ns['run'](None)      # build (or rebuild) the coupons
#   ns['export'](None)   # STL of each coupon in %TEMP%\megazillo\export\fit_coupons (+ fit_coupons.json)
#   ns['run_pitch'](None); ns['export'](None, 'link_pitch_coupons', 'pitch_coupons')   # pitch series, same way
#
# Pitch coupons (2026-12-09): with the +0.2 fit the 14.4 pitch of the model bends the panels (real pitch larger,
# about 15 by eye): 5 bars with pitches 14.6 to 15.4, pin fit -0.2 press fit (link_pin_d), pitch engraved.
#   (both series validated; their print files are no longer kept in print/)
import adsk.core, adsk.fusion, os, json, struct

PL = os.path.join(os.path.dirname(__file__), 'panel_links.py')
exec(compile(open(PL, encoding='utf-8').read(), PL, 'exec'))

COUPON_DOC = 'megazillo-test-coupons'
FITS = ['-0.2', '-0.1', '0', '+0.1', '+0.2']
PITCHES = ['14.6', '14.8', '15.0', '15.2', '15.4']
GAP = 0.5                                                     # between coupons, cm


def run(ctx):
    doc = app.activeDocument
    if not (doc.name.startswith(COUPON_DOC) or (doc.name.startswith('Untitled') and not doc.isSaved)):
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    d = design()
    d.designType = adsk.fusion.DesignTypes.ParametricDesignType
    root = d.rootComponent
    for o in occurrences_of('link_fit_coupons'):
        o.deleteMe()
    set_params(LINK_PARAMS)
    for f in FITS:
        set_params([('fit_' + f.replace('+', 'p').replace('-', 'm').replace('.', '_'), f + ' mm',
                     'Fit coupon: boss hole - pin')])
    occ = new_component('link_fit_coupons')
    comp = occ.component
    occ.activate()
    pitch, w = ev('link_pitch'), ev('link_w')
    for i, f in enumerate(FITS):
        key = f.replace('+', 'p').replace('-', 'm').replace('.', '_')
        y = i * (w + GAP)
        build_bar(comp, comp.xYConstructionPlane, P3(0, y, 0), P3(pitch, y, 0), NEG, POS, 'coupon_fit_' + key,
                  'boss_hole_d - fit_' + key, f)
    d.activateRootComponent()
    print('doc', app.activeDocument.name, 'coupons', comp.bRepBodies.count,
          'pins', [round(ev('boss_hole_d - fit_' + f.replace('+', 'p').replace('-', 'm').replace('.', '_')) * 10, 2) for f in FITS],
          'warnings', unhealthy())


def run_pitch(ctx):
    doc = app.activeDocument
    assert doc.name.startswith(COUPON_DOC), doc.name
    d = design()
    for o in occurrences_of('link_pitch_coupons'):
        o.deleteMe()
    set_params(LINK_PARAMS)
    occ = new_component('link_pitch_coupons')
    comp = occ.component
    occ.activate()
    w = ev('link_w')
    x0 = 4.0                                                  # to the right of the fit coupons, cm
    for i, pt in enumerate(PITCHES):
        y = i * (w + GAP)
        build_bar(comp, comp.xYConstructionPlane, P3(x0, y, 0), P3(x0 + float(pt) / 10, y, 0), NEG, POS,
                  'coupon_pitch_' + pt.replace('.', '_'), 'link_pin_d', pt)
    d.activateRootComponent()
    print('pitch coupons', comp.bRepBodies.count, 'pin d', round(ev('link_pin_d') * 10, 2), 'warnings', unhealthy())


def write_stl(path, coords, idx, title):
    n = len(idx) // 3
    with open(path, 'wb') as f:
        f.write(title.encode('ascii').ljust(80, b' ')[:80])
        f.write(struct.pack('<I', n))
        for t in range(n):
            p = [[v * 10 for v in coords[3 * idx[3 * t + k]:3 * idx[3 * t + k] + 3]] for k in range(3)]
            u = [p[1][i] - p[0][i] for i in range(3)]
            w = [p[2][i] - p[0][i] for i in range(3)]
            nrm = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
            ln = sum(c * c for c in nrm) ** 0.5 or 1.0
            f.write(struct.pack('<3f', *[c / ln for c in nrm]))
            for q in p:
                f.write(struct.pack('<3f', *q))
            f.write(b'\0\0')


def run_final(ctx):
    """The link bar of the final assembly (pitch link_pitch, pins link_pin_d), flat with the pins up, no label: printed
    12 times on one plate (print/fit-coupons/links_final.recipe.json)."""
    doc = app.activeDocument
    assert doc.name.startswith(COUPON_DOC), doc.name
    d = design()
    for o in occurrences_of('link_final'):
        o.deleteMe()
    set_params(LINK_PARAMS)
    occ = new_component('link_final')
    comp = occ.component
    occ.activate()
    y = -3.0                                                  # below the other coupons, cm
    build_bar(comp, comp.xYConstructionPlane, P3(0, y, 0), P3(ev('link_pitch'), y, 0), NEG, POS, 'link_final')
    d.activateRootComponent()
    print('final bar: pitch', round(ev('link_pitch') * 10, 2), 'pin d', round(ev('link_pin_d') * 10, 2), 'warnings', unhealthy())


def export(ctx, component='link_fit_coupons', folder='fit_coupons'):
    doc = app.activeDocument
    assert doc.name.startswith(COUPON_DOC), doc.name
    out = os.path.join(os.environ['TEMP'], 'megazillo', 'export', folder)
    os.makedirs(out, exist_ok=True)
    comp = occurrences_of(component)[0].component
    info = {'version': doc.dataFile.latestVersionNumber, 'modified': doc.isModified, 'coupons': {}}
    for b in comp.bRepBodies:
        mc = b.meshManager.createMeshCalculator()
        mc.setQuality(adsk.fusion.TriangleMeshQualityOptions.HighQualityTriangleMesh)
        m = mc.calculate()
        write_stl(os.path.join(out, b.name + '.stl'), m.nodeCoordinatesAsDouble, m.nodeIndices, 'megazillo ' + b.name + ' (mm)')
        info['coupons'][b.name] = {'stl': b.name + '.stl', 'volume': round(b.volume * 1000, 2), 'triangles': m.triangleCount}
    with open(os.path.join(out, folder + '.json'), 'w', encoding='utf-8') as f:
        json.dump(info, f, indent=1)
    print(out, {n: (c['triangles'], c['volume']) for n, c in info['coupons'].items()}, 'version', info['version'], 'modified', info['modified'])
