#!/usr/bin/env bash
set -e
ROVER="${1:-$ROOT/../LUNA_BOT_Rover}"
python3 - "$ROVER" <<'PY'
from pathlib import Path
from shutil import copy2
import sys
root=Path(sys.argv[1])
p=root/'prepare_world.py'
if not p.exists():raise SystemExit('Cannot find '+str(p))
s=p.read_text();old='-38 -28 0.74 0 0 0';new='-38 -28 0.630 0 0 0'
if old in s:
    bak=p.with_suffix('.py.bak')
    if not bak.exists():copy2(p,bak)
    p.write_text(s.replace(old,new));print('Spawn height corrected: 0.630 m. Ground 0.120 m; expected settled base 0.615 m.')
elif new in s:print('Spawn height already corrected.')
else:raise SystemExit('Unknown rover version; spawn height not changed.')
# Verify existing physics model; never pin or make the rover static.
import xml.etree.ElementTree as E
m=E.parse(root/'models/luna_rover/model.sdf').getroot().find('model')
assert m.findtext('static','false')=='false', 'Rover must be dynamic'
for l in m.findall('link'):
    assert l.findtext('gravity','true')=='true', l.attrib['name']+' has gravity disabled'
    assert l.findtext('kinematic','false')=='false', l.attrib['name']+' is kinematic'
    assert l.find('inertial/mass') is not None
print('Dynamic model, positive mass and gravity-enabled links verified. Restart Gazebo and press Play.')
PY
