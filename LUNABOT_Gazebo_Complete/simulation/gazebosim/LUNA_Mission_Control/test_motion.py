from navigation import *
import numpy as np
mask=np.zeros((N,N),bool)
# Straight path should command smooth forward motion; small yaw noise should not flip drive mode.
path=[(.5,0),(1.,0),(1.5,0),(2.,0)]
path,t=track_target(mask,(0.,0.),path)
assert t==(1.,0.)
v,w,r,e=smooth_drive((0.,0.),0.,t,(2.,0.),.25,False,(0.,0.),.1)
assert 0<v<=.0161 and w==0 and not r
# Large heading error triggers turn, then hysteresis until error is small.
v,w,r,e=smooth_drive((0,0),1.,t,(2.,0),.25,False,(v,w),.1)
assert r and v==0 and abs(w)<=.0651
v,w,r,e=smooth_drive((0,0),.5,t,(2.,0),.25,r,(v,w),.1)
assert r and v==0
v,w,r,e=smooth_drive((0,0),.2,t,(2.,0),.25,r,(v,w),.1)
assert not r and v>0
# Diagonal corner clipping prohibited.
mask[100,101]=True
assert not clear_segment(mask,(100,100),(101,101))
print('Motion controls: lookahead, rate limit, turn hysteresis and collision corner tests passed.')
