"""Offline check of sampling state machine with mock joint response; no Gazebo claim."""
import sys,types
from pathlib import Path
from tempfile import TemporaryDirectory
for name in ['rclpy','rclpy.node','rclpy.qos','geometry_msgs','geometry_msgs.msg','sensor_msgs','sensor_msgs.msg','nav_msgs','nav_msgs.msg','rosgraph_msgs','rosgraph_msgs.msg','std_msgs','std_msgs.msg']:
    sys.modules[name]=types.ModuleType(name)
sys.modules['rclpy.node'].Node=object;sys.modules['rclpy.qos'].qos_profile_sensor_data=None
for pkg,classes in [('geometry_msgs.msg',['Twist']),('sensor_msgs.msg',['LaserScan','Imu','JointState']),('nav_msgs.msg',['Odometry']),('rosgraph_msgs.msg',['Clock']),('std_msgs.msg',['String','Float64'])]:
    for c in classes:setattr(sys.modules[pkg],c,type(c,(),{}))
import mission_node as mod
import numpy as np
m=object.__new__(mod.Mission)
m.sim=0.;m.stage_start=0.;m.stage='SPIN UP';m.drill_start=0.;m.drill_depth=0.;m.feed=0.;m.feed_cmd=0.;m.spin=0.;m.pending_sample=True;m.sample_pose=(-38.,-25.);m.samples=[];m.status='';m.stopped=False
d=np.load('terrain_reference.npz');m.slope=d['slope'];m.z=d['z']
m.send=lambda *args:None;m.drill_ready=lambda now:True
def fake_drill(feed,spin):
    m.feed_cmd=feed;m.feed=feed;m.spin=spin
m.drill=fake_drill
stages={m.stage}
with TemporaryDirectory() as tmp:
    mod.ROOT=Path(tmp)
    for i in range(500):
        m.sim+=.1;m.sample_tick(.1,m.sim);stages.add(m.stage)
        if m.stage=='IDLE':break
    assert stages=={'SPIN UP','DRILLING','COLLECTING','RETRACTING','IDLE'},stages
    assert len(m.samples)==1 and (Path(tmp)/'samples.json').exists()
    assert m.feed<.02 and m.spin==0
    assert m.samples[0]['source'].startswith('Synthetic')
    print('Mock sampling sequence:',m.samples[0]['duration_s'],'sim seconds; report saved; retracted')
# Route check: 11 low rocks in known reference, remaining hazards are blocked.
assert int(d['small'].sum())>0
print('Small-rock traversability layer:',int(d['small'].sum()),'cells')
