from pathlib import Path
import xml.etree.ElementTree as ET
import json
import re
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/'models/luna_south_pole_terrain'
for f in [*ROOT.glob('worlds/*.sdf'),M/'model.sdf',M/'model.config',ROOT/'package.xml']:
    t=ET.parse(f); print('XML OK', f.relative_to(ROOT))
    for node in t.findall('.//uri')+t.findall('.//albedo_map'):
        assert node.text and node.text.startswith('model://'),node.text
        asset=ROOT/'models'/node.text[len('model://'):]; assert asset.exists(),asset
    if f.suffix=='.sdf' and f.parent.name=='worlds':
        world=t.getroot().find('world');assert world.findtext('gravity')=='0 0 -1.62'
        assert len(world.findall('model'))==152
for p in M.glob('meshes/*.obj'):
    vertices=0;faces=0
    for line in p.read_text().splitlines():
        if line.startswith('v '):vertices+=1
        if line.startswith('f '):
            faces+=1
            for idx in line.split()[1:]:assert 0<int(idx.split('/')[0])<=vertices,(p,idx,vertices)
    assert vertices>=4 and faces>=4;print('Mesh OK',p.name,vertices,faces)
meta=json.loads((ROOT/'terrain_metadata.json').read_text());assert len(meta['craters'])==10
assert len(list(M.glob('meshes/rock_*.obj')))==9
print('All offline validation checks passed.')
