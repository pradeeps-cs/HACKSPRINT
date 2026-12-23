"""Build a self-contained FreeCAD document of part definitions and placements."""
import json
from pathlib import Path
import FreeCAD as App
import Part

root = Path(__file__).resolve().parent
manifest = json.loads((root/'assembly_manifest.json').read_text())
doc = App.newDocument('LUNA_Tracked_Prototype')
assembly = doc.addObject('App::Part','Rover_Assembly')
assembly.Label = 'LUNA rover with triangular tracks'
library = doc.addObject('App::DocumentObjectGroup','Component_Library')
library.Label = 'Component definitions'
library.Visibility = False
definitions = {}
for code, meta in manifest['parts'].items():
    part = doc.addObject('Part::Feature','Part_'+code)
    part.Label = meta['label']
    shape = Part.Shape()
    shape.read(str(root/meta['file']))
    if not shape.isValid() or not shape.Solids:
        raise ValueError(f'Invalid STEP part {code}')
    part.Shape = shape
    part.addProperty('App::PropertyString','MaterialReference','Identification')
    part.MaterialReference = meta['material']
    library.addObject(part)
    part.Visibility = False
    definitions[code] = part

for group_name, occurrences in manifest['groups'].items():
    group = doc.addObject('App::Part',group_name)
    group.Label = group_name.replace('_',' ')
    assembly.addObject(group)
    for reference in occurrences:
        part = definitions[reference['code']]
        link = doc.addObject('App::Link','Instance_'+group_name+'_'+reference['name'])
        link.setLink(part)
        link.Label = (part.Label if reference['name']!='Top_mount_motor'
                      else 'Top-mounted drive motor · '+group.Label)
        group.addObject(link)
        rotation = App.Rotation(App.Vector(*reference['axis']),reference['angle'])
        link.LinkPlacement = App.Placement(App.Vector(*reference['xyz']),rotation)
        link.Visibility = True

doc.recompute()
filename = root/'LUNA_Tracked_Prototype.FCStd'
doc.saveAs(str(filename))
print(f'FreeCAD saved {manifest["instance_count"]} linked components in {len(manifest["groups"])} top-level groups.',flush=True)
