# Fastener models missing from the Fusion folder megazillo/models, for the speaker mount (2026-12-11), each a design
# built simply (no thread), in the frame of the other hardware models: origin at the centre of the top face, body
# towards -Z, so that hardware.py binds them by a rigid joint to the centre of a hole edge.
#   nut_M4_DIN934      hex nut M4: 7 across flats x 3.2, hole d 4 (covers the 6.5 ear holes of the speaker)
# The screws are vis_FHC_M4x20, already in the folder. screw_FHCS_M3x20, washer_M3_DIN9021 and nut_M3_DIN934 were
# saved there too on 2026-12-11 by a first M3 version (builders kept below), unused since the switch to M4.
#
# Run in Fusion (MCP fusion360), any document open (it opens a new one per model, saves it and closes it):
#   p = r'<repo>\design\fusion\scripts\fastener_models.py'
#   (<repo>: this repository as Windows sees it, e.g. its \\wsl.localhost\... path)
#   ns = {'__file__': p, '__name__': 'fastener_models'}; exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), ns)
#   ns['run'](None)      # builds and saves the models missing from megazillo/models
import adsk.core, adsk.fusion, math

app = adsk.core.Application.get()
VI = adsk.core.ValueInput.createByString
P3 = adsk.core.Point3D.create
PROJECT, FOLDER = "Drzoid's First Project", 'megazillo'


def models_folder():
    proj = [p for p in app.data.dataProjects if p.name == PROJECT][0]
    return proj.rootFolder.dataFolders.itemByName(FOLDER).dataFolders.itemByName('models')


def revolve_profile(comp, pts_rz, name):
    """Closed polyline (r, z) in cm on the XZ plane, revolved around Z."""
    sk = comp.sketches.add(comp.xZConstructionPlane)
    sk.name = 'sk_' + name
    p = [sk.modelToSketchSpace(P3(r, 0, z)) for r, z in pts_rz]
    L = sk.sketchCurves.sketchLines
    for i in range(len(p)):
        L.addByTwoPoints(p[i], p[(i + 1) % len(p)])
    axis = L.addByTwoPoints(sk.modelToSketchSpace(P3(0, 0, 0.5)), sk.modelToSketchSpace(P3(0, 0, -3)))
    axis.isConstruction = True
    rf = comp.features.revolveFeatures
    ri = rf.createInput(sk.profiles.item(0), axis, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ri.setAngleExtent(False, VI('360 deg'))
    f = rf.add(ri)
    f.name = name
    return f.bodies.item(0)


def hexagon(sk, af, z=0.0):
    r = af / 2 / math.cos(math.pi / 6)
    p = [sk.modelToSketchSpace(P3(r * math.cos(math.pi / 6 + k * math.pi / 3), r * math.sin(math.pi / 6 + k * math.pi / 3), z))
         for k in range(6)]
    for i in range(6):
        sk.sketchCurves.sketchLines.addByTwoPoints(p[i], p[(i + 1) % 6])


def build_screw(comp):
    dk, d, L = 0.6, 0.3, 2.0
    k = (dk - d) / 2                                   # 90 deg head
    body = revolve_profile(comp, [(0, 0), (dk / 2, 0), (d / 2, -k), (d / 2, -L), (0, -L)], 'screw')
    sk = comp.sketches.add(comp.xYConstructionPlane)
    sk.name = 'sk_socket'
    hexagon(sk, 0.2)
    ext = comp.features.extrudeFeatures
    ei = ext.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
    ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VI('1.3 mm')), adsk.fusion.ExtentDirections.NegativeExtentDirection)
    ei.participantBodies = [body]
    f = ext.add(ei)
    if body.boundingBox.minPoint.z > -0.19:            # cut went up: redo downwards the other way
        f.deleteMe()
        ei = ext.createInput(sk.profiles.item(0), adsk.fusion.FeatureOperations.CutFeatureOperation)
        ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VI('1.3 mm')), adsk.fusion.ExtentDirections.PositiveExtentDirection)
        ei.participantBodies = [body]
        ext.add(ei)
    body.name = 'screw_FHCS_M3x20'
    return body


def build_washer(comp):
    body = revolve_profile(comp, [(0.16, 0), (0.45, 0), (0.45, -0.08), (0.16, -0.08)], 'washer')
    body.name = 'washer_M3_DIN9021'
    return body


def build_nut(comp, af=0.55, m=0.24, d=0.3, name='nut_M3_DIN934'):
    sk = comp.sketches.add(comp.xYConstructionPlane)
    sk.name = 'sk_nut'
    hexagon(sk, af)
    sk.sketchCurves.sketchCircles.addByCenterRadius(P3(0, 0, 0), d / 2)
    prof = max([sk.profiles.item(i) for i in range(sk.profiles.count)],
               key=lambda p: p.areaProperties().area if p.profileLoops.count == 2 else -1)
    ext = comp.features.extrudeFeatures
    ei = ext.createInput(prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ei.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VI('%g mm' % (m * 10))), adsk.fusion.ExtentDirections.NegativeExtentDirection)
    body = ext.add(ei).bodies.item(0)
    if body.boundingBox.maxPoint.z > 0.01:
        mv = comp.features.moveFeatures
        coll = adsk.core.ObjectCollection.create(); coll.add(body)
        mx = adsk.core.Matrix3D.create(); mx.translation = adsk.core.Vector3D.create(0, 0, -m)
        mi = mv.createInput2(coll); mi.defineAsFreeMove(mx); mv.add(mi)
    body.name = name
    return body


MODELS = [('nut_M4_DIN934', lambda c: build_nut(c, 0.7, 0.32, 0.4, 'nut_M4_DIN934'),
           'Hex nut M4 (DIN 934) 7 x 3.2, simple model without thread, origin on the top face, body towards -Z')]


def run(ctx, only=None):
    src = app.activeDocument
    folder = models_folder()
    have = {folder.dataFiles.item(i).name for i in range(folder.dataFiles.count)}
    out = []
    for name, build, desc in MODELS:
        if (only and name not in only) or name in have:
            out.append((name, 'kept'))
            continue
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        des = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        des.designType = adsk.fusion.DesignTypes.ParametricDesignType
        body = build(des.rootComponent)
        bb = body.boundingBox
        info = [round(v * 10, 2) for v in bb.minPoint.asArray() + bb.maxPoint.asArray()]
        ok = doc.saveAs(name, folder, desc, '')
        out.append((name, info, round(body.volume * 1000, 1), 'saved' if ok else 'NOT SAVED'))
        doc.close(False)
    src.activate()
    print(out)
