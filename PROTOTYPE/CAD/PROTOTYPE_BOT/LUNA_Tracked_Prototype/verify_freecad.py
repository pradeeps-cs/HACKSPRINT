"""Reopen a saved FreeCAD assembly in a fresh FreeCAD Python process."""
import json
from pathlib import Path
import FreeCAD as App

root = Path(__file__).resolve().parent
manifest = json.loads((root/'assembly_manifest.json').read_text())
doc = App.openDocument(str(root/'LUNA_Tracked_Prototype.FCStd'))
links = [o for o in doc.Objects if o.TypeId == 'App::Link']
assert len(links) == manifest['instance_count']
assert len(doc.Rover_Assembly.Group) == len(manifest['groups'])
assert all(l.LinkedObject is not None and not l.Shape.isNull() for l in links)
motors = [l for l in links if l.Label.startswith('Top-mounted drive motor')]
assert len(motors)==4
actual = {(round(l.LinkPlacement.Base.x), round(l.LinkPlacement.Base.y),
           round(l.LinkPlacement.Base.z)) for l in motors}
expected = {(sx*525,sy*666,510) for sx in (-1,1) for sy in (-1,1)}
assert actual == expected, actual
boxes = [l.Shape.BoundBox for l in links]
extents = [
    max(getattr(b,axis+'Max') for b in boxes)-min(getattr(b,axis+'Min') for b in boxes)
    for axis in 'XYZ'
]
assert all(abs(a-b)<.1 for a,b in zip(extents,manifest['envelope'])),extents
print(f'FreeCAD reopened and verified {len(links)} visible placements in {len(manifest["groups"])} groups.')
print(f'Top-mounted drive motors: {sorted(actual)} mm.')
print('Measured extent:', *[round(v,1) for v in extents], 'mm.')
