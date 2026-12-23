import numpy as np
from pathlib import Path
from navigation import *
ref=np.load(Path(__file__).parent/'terrain_reference.npz')['hazard']
start=cell(-38,-28)
assert not ref[start[1],start[0]]
for target in [(-38,-25),(-38,-24),(-35,-23),(10,8)]:
    result=plan(ref,start,cell(*target))
    assert result and result[-1]==cell(*target)
assert not plan(ref,start,cell(-35,-28))
mask=np.zeros((N,N),bool);mask[100,100]=True
assert inflate(mask,2)[100,102] and not inflate(mask,2)[100,103]
assert not plan(mask,(99,99),(100,100))
print('Navigation tests passed.')
