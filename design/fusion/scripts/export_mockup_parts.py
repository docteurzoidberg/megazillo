# Export of the visible parts of the megazillo design for the Blender mockup (2026-12-09): since then the Blender
# scene (design/blender/scripts/build_enclosure_d.py) is rebuilt from this export, and the 3D page from the scene.
#
# Writes design/blender/fusion_export/:
#   parts.json      design version, materials (colour, opacity, metal), meshes (offsets in meshes.bin.gz) and items
#                   (one per visible body of the enclosure's own components, one per occurrence of an external model:
#                   panels, controller, connectors, inserts, screws, WAGO), each with its world matrix (mm)
#   meshes.bin.gz   float32 positions and normals (mm, mesh frame), uint32 triangle indices, one block per material
# Meshes are shared between items of the same component (6 panels, 24 screws... one mesh each).
#
# Run in Fusion (MCP fusion360), document megazillo saved:
#   p = r'<repo>\design\fusion\scripts\export_mockup_parts.py'
#   (<repo>: this repository as Windows sees it, e.g. its \\wsl.localhost\... path)
#   ns = {'__file__': p, '__name__': 'export_mockup_parts'}; exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), ns)
#   ns['run'](None)
import adsk.core, adsk.fusion, array, gzip, json, os

LIB = os.path.join(os.path.dirname(__file__), 'lib.py')
exec(compile(open(LIB, encoding='utf-8').read(), LIB, 'exec'))

OUT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..', 'blender', 'fusion_export'))
COLOUR_IDS = ('opaque_albedo', 'metal_f0', 'transparent_color', 'glazing_transmission_color', 'surface_albedo')
SKIP_APPEARANCES = ('keepout',)              # keep-out envelopes of the controller model: not real parts


def material_of(body, mats):
    a = body.appearance
    name = a.name if a else 'default'
    if name not in mats:
        rgb, metal = (128, 128, 128), False
        if a:
            props = {p.id: p for p in a.appearanceProperties}
            metal = any(k.startswith('metal_') for k in props)
            for k in COLOUR_IDS + tuple(props):
                p = props.get(k)
                if isinstance(p, adsk.core.ColorProperty) and p.value:
                    rgb = (p.value.red, p.value.green, p.value.blue)
                    break
            r = props.get('surface_roughness')
            rough = r.value if isinstance(r, adsk.core.FloatProperty) else 0.5
        else:
            rough = 0.5
        mats[name] = {'rgb': list(rgb), 'metal': metal, 'roughness': round(rough, 3), 'opacity': 1.0}
    if body.opacity < mats[name]['opacity']:
        mats[name]['opacity'] = round(body.opacity, 3)
    return name


def tessellate(body, quality):
    calc = body.meshManager.createMeshCalculator()
    calc.setQuality(quality)
    m = calc.calculate()
    return m.nodeCoordinatesAsFloat, m.normalVectorsAsFloat, m.nodeIndices


def transform(coords, normals, mx):
    """Native mesh (cm) to the mesh frame (mm) by a Matrix3D; identity skipped."""
    if mx is None:
        return [v * 10 for v in coords], list(normals)
    a = mx.asArray()
    pc, pn = [], []
    for i in range(0, len(coords), 3):
        x, y, z = coords[i], coords[i + 1], coords[i + 2]
        pc += [(a[0] * x + a[1] * y + a[2] * z + a[3]) * 10, (a[4] * x + a[5] * y + a[6] * z + a[7]) * 10,
               (a[8] * x + a[9] * y + a[10] * z + a[11]) * 10]
        x, y, z = normals[i], normals[i + 1], normals[i + 2]
        pn += [a[0] * x + a[1] * y + a[2] * z, a[4] * x + a[5] * y + a[6] * z, a[8] * x + a[9] * y + a[10] * z]
    return pc, pn


def collect(comp, mx, mats, blocks, quality):
    """Visible bodies of a component and its sub-occurrences, in the frame of comp (mx: comp -> mesh frame)."""
    for b in comp.bRepBodies:
        if not b.isLightBulbOn:
            continue
        mat = material_of(b, mats)
        if any(s in mat for s in SKIP_APPEARANCES):
            continue
        c, n, idx = tessellate(b, quality)
        c, n = transform(c, n, mx)
        blk = blocks.setdefault(mat, ([], [], []))
        base = len(blk[0]) // 3
        blk[0].extend(c)
        blk[1].extend(n)
        blk[2].extend(i + base for i in idx)
    for o in comp.occurrences:
        if not o.isLightBulbOn:
            continue
        m = o.transform2.copy()
        if mx is not None:
            m.transformBy(mx)
        collect(o.component, m, mats, blocks, quality)


def matrix_mm(m):
    a = list(m.asArray())
    for i in (3, 7, 11):
        a[i] *= 10
    return [round(v, 6) for v in a]


def run(ctx):
    check_doc()
    doc = app.activeDocument
    d = design()
    os.makedirs(OUT, exist_ok=True)
    mats, meshes, items = {}, {}, []
    data = bytearray()
    fine = adsk.fusion.TriangleMeshQualityOptions.NormalQualityTriangleMesh
    coarse = adsk.fusion.TriangleMeshQualityOptions.LowQualityTriangleMesh

    def add_mesh(key, blocks):
        out = []
        for mat, (c, n, idx) in blocks.items():
            if not idx:
                continue
            rec = {'material': mat, 'offset': len(data), 'verts': len(c) // 3, 'tris': len(idx) // 3}
            data.extend(array.array('f', c).tobytes())
            data.extend(array.array('f', n).tobytes())
            data.extend(array.array('I', idx).tobytes())
            out.append(rec)
        meshes[key] = out

    def model(occ, path):
        """One item for a whole occurrence of an external model; mesh shared per component."""
        key = 'model:' + occ.component.name
        if key not in meshes:
            blocks = {}
            collect(occ.component, None, mats, blocks, coarse)
            add_mesh(key, blocks)
        if meshes[key]:
            items.append({'name': occ.name, 'component': occ.component.name, 'path': path, 'mesh': key,
                          'matrix': matrix_mm(occ.transform2)})

    def own(occ):
        """One item per visible body of a component of the enclosure; external models below it as models."""
        for b in occ.component.bRepBodies:
            if not b.isLightBulbOn:
                continue
            key = 'body:%s/%s' % (occ.component.name, b.name)
            blocks = {}
            mat = material_of(b, mats)
            c, n, idx = tessellate(b, fine)
            c, n = transform(c, n, None)
            blocks[mat] = (c, n, idx)
            add_mesh(key, blocks)
            items.append({'name': b.name, 'component': occ.component.name, 'path': occ.name, 'mesh': key,
                          'matrix': matrix_mm(occ.transform2)})
        for ch in occ.childOccurrences:
            if ch.isLightBulbOn:
                walk(ch, occ.name + '/' + ch.name)

    def walk(occ, path):
        if occ.isReferencedComponent or occ.component.name.startswith(('controller_', 'wago_')):
            model(occ, path)
        elif occ.component.bRepBodies.count:
            own(occ)
        else:
            for ch in occ.childOccurrences:
                if ch.isLightBulbOn:
                    walk(ch, path + '/' + ch.name)

    for occ in d.rootComponent.occurrences:
        if occ.isLightBulbOn:
            walk(occ, occ.name)

    with gzip.open(os.path.join(OUT, 'meshes.bin.gz'), 'wb', compresslevel=6) as f:
        f.write(bytes(data))
    info = {'source': {'document': doc.name, 'version': doc.dataFile.versionNumber, 'modified': doc.isModified},
            'units': 'mm, Fusion frame: x right, y from the front face towards the wall, z up',
            'materials': mats, 'meshes': meshes, 'items': items}
    json.dump(info, open(os.path.join(OUT, 'parts.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    tris = {k: sum(r['tris'] for r in v) for k, v in meshes.items()}
    print('export v%d%s: %d items, %d meshes, %d materials, %.1f MB raw' % (
        doc.dataFile.versionNumber, ' (modified)' if doc.isModified else '', len(items), len(meshes), len(mats),
        len(data) / 1e6))
    print('heaviest', sorted(tris.items(), key=lambda kv: -kv[1])[:6])
