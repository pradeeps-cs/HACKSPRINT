from navigation import *
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import test_supervisor as mock
import mission_node as mod
data=np.load('terrain_reference.npz');start=cell(-38,-28);done=set()
for _ in range(8):
    r,p=nearest_unsampled(data['hazard'],data['slope'],data['small'],start,done)
    assert r and p and r not in done and region_id(*point(p[-1]))==r
    assert all(not data['hazard'][c[1],c[0]] for c in p)
    done.add(r);start=p[-1]
assert len(done)==8
assert nearest_unsampled(np.ones((N,N),bool),data['slope'],data['small'],start,done)==(None,[])
m=object.__new__(mod.Mission)
m.mode='SAMPLE';m.stage='IDLE';m.goal=None;m.region_phase='IDLE';m.region_target=None;m.region_excluded=set();m.samples=[];m.pose=(-38.,-28.,0.);m.block=data['hazard'];m.slope=data['slope'];m.small=data['small'];m.z=data['z'];m.feed=0.;m.feed_cmd=0.;m.spin=0.;m.sim=10.;m.velocity=(0.,0.);m.tilt=(0.,0.);m.ready=lambda now:True;m.drill_ready=lambda now:True;m.send=lambda *a:None
m.select_next_region(0.);first=m.region_target
assert first and m.region_phase=='NAVIGATING'
m.pose=(*m.goal,0.);m.region_phase='SETTLING';m.goal=None;m.region_settle_at=None;m.region_arrival_at=m.sim
m.settle_region(0);m.sim+=1.1;m.settle_region(0)
assert m.stage=='SPIN UP'
def fake(feed,spin):m.feed_cmd=feed;m.feed=feed;m.spin=spin
m.drill=fake
with TemporaryDirectory() as tmp:
    mod.ROOT=Path(tmp)
    for _ in range(500):
        m.sim+=.1;m.sample_tick(.1,m.sim)
        if m.stage=='IDLE':break
    assert len(m.samples)==1 and m.samples[0]['region']==first and m.region_target is None
    assert sampled_regions(m.samples)=={first}
    m.select_next_region(1)
    assert m.region_target!=first and m.region_phase=='NAVIGATING'
    # The direct drill button sends the rover through the same settle checks.
    # Use a different heading so a legacy forward offset cannot pass.
    from types import SimpleNamespace
    import json

    x, y = m.goal
    m.pose = (x,y,1.9)
    m.goal = None
    m.region_target = None
    m.region_phase = 'IDLE'
    m.velocity = (.12,0.)
    m.client = None
    m.stopped = m.clock_paused = False
    m.graph_conflict = ''
    press = SimpleNamespace(data=json.dumps({'action':'sample_here','client':'browser'}))
    m.command(press)
    assert m.region_phase == 'SETTLING' and m.goal is None and m.stage == 'IDLE'
    m.settle_region(0)
    assert m.region_settle_at is None and m.stage == 'IDLE'
    m.velocity = (0.,0.)
    m.settle_region(0)
    m.sim += 1.1
    m.settle_region(0)
    assert m.stage == 'SPIN UP' and m.sample_pose == (x,y)
    for _ in range(500):
        m.sim += .1
        m.sample_tick(.1,m.sim)
        if m.stage == 'IDLE':
            break
    assert (m.samples[-1]['x'],m.samples[-1]['y']) == (round(x,2),round(y,2))
    m.command(press)
    assert m.region_phase == 'IDLE' and m.stage == 'IDLE'
print('Region tests passed: 8 distinct safe regions, no route condition, mock arrival/drill/log/next-region cycle.')
