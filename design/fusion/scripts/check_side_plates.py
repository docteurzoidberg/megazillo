# Interference check of the LP-16 side plate (side_plates.py): frame, plate, connector and hardware, for the current
# lp16_turn. Positive control: each M3 insert (outer diameter 5) overlaps its 4.2 seat in the plate.
import adsk.core, adsk.fusion


def check(ctx):
    app = adsk.core.Application.get()
    d = adsk.fusion.Design.cast(app.activeProduct)
    root = d.rootComponent
    occ = {o.name: o for o in root.occurrences}
    lp = occ['side_plate_lp16:1']
    groups = {'frame': list(occ['frame:1'].bRepBodies), 'plate': [lp.bRepBodies.item(0)]}
    for c in lp.childOccurrences:
        key = c.component.name.split('_')[0] if not c.component.name.startswith('connecteur') else 'lp16'
        groups.setdefault({'insert': 'inserts', 'vis': 'screws'}.get(key, key), []).extend(list(c.bRepBodies))
    owner = {}
    coll = adsk.core.ObjectCollection.create()
    for g, bodies in groups.items():
        for b in bodies:
            coll.add(b)
            owner[b.parentComponent.name + '/' + b.name] = g
    res = d.analyzeInterference(d.createInterferenceInput(coll))
    out = {}
    for r in res:
        a = owner.get(r.entityOne.parentComponent.name + '/' + r.entityOne.name, r.entityOne.parentComponent.name)
        b = owner.get(r.entityTwo.parentComponent.name + '/' + r.entityTwo.name, r.entityTwo.parentComponent.name)
        if a == b:
            continue
        k = ' x '.join(sorted((a, b)))
        out[k] = round(out.get(k, 0) + r.interferenceBody.volume * 1000, 2)
    mm = app.measureManager
    gaps = {}
    for g in ('plate', 'lp16', 'screws'):
        gaps['frame-' + g] = round(min(mm.measureMinimumDistance(f, b).value for f in groups['frame'] for b in groups[g]) * 10, 2)
    turn = d.userParameters.itemByName('lp16_turn').expression
    print('lp16_turn', turn, 'interference mm3', out, 'min gaps mm', gaps)
