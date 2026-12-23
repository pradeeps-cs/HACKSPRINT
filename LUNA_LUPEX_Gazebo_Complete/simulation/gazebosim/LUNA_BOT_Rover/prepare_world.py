from pathlib import Path
from shutil import copy2
import sys,xml.etree.ElementTree as E
from math import sqrt
base,filename,out=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
# Repair only collision OBJ files that lack normals; backup unchanged original.
folder=base/'models/luna_south_pole_terrain/meshes'
for p in [folder/'terrain_collision.obj',*folder.glob('rock_*.obj'),folder/'fine_debris.obj']:
    if not p.is_file(): raise SystemExit(f'Missing mesh {p}')
    lines=p.read_text().splitlines()
    if any(s.startswith('vn ') for s in lines): continue
    backup=p.with_suffix('.obj.bak')
    if not backup.exists():copy2(p,backup)
    v=[tuple(map(float,l.split()[1:4])) for l in lines if l.startswith('v ')]
    header=[l for l in lines if not l.startswith('f ')]
    normals=[]; faces=[]
    for line in lines:
        if not line.startswith('f '):continue
        ids=[int(i.split('/')[0]) for i in line.split()[1:]]
        a,b,c=[v[i-1] for i in ids[:3]]
        x,y,z=[b[i]-a[i] for i in range(3)]
        X,Y,Z=[c[i]-a[i] for i in range(3)]
        n=(y*Z-z*Y,z*X-x*Z,x*Y-y*X);s=sqrt(sum(t*t for t in n));n=tuple(t/s for t in n) if s else (0,0,1)
        normals.append('vn '+' '.join(map(str,n)))
        faces.append('f '+' '.join(f'{i}//{len(normals)}' for i in ids))
    temp=p.with_suffix('.obj.tmp');temp.write_text('\n'.join(header+normals+faces)+'\n');temp.replace(p);print('Repaired',p.name)
tree=E.parse(base/'worlds'/filename);w=tree.getroot().find('world')
include=E.SubElement(w,'include');E.SubElement(include,'uri').text='model://luna_rover';E.SubElement(include,'name').text='luna_rover';E.SubElement(include,'pose').text='-38 -28 0.630 0 0 0'
# Viewer close to spawn, looking down at the rover rather than the full 100m terrain.
gui=w.find('gui');cam=gui.find('camera/pose') if gui is not None else None
if cam is not None:cam.text='-41.8 -32.5 3.4 0 0.42 0.87'
# World name is preserved; sensor and physics plugins already exist in original.
E.indent(tree);tree.write(out,encoding='utf-8',xml_declaration=True)
print('Ready:',out)
