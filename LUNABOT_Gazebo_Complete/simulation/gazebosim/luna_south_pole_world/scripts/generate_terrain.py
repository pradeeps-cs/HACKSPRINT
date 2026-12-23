#!/usr/bin/env python3
"""Deterministic synthetic lunar analog, not a measured lunar DEM."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import ConvexHull
from PIL import Image
import xml.etree.ElementTree as ET
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource
from matplotlib.patches import Circle

ROOT=Path(__file__).resolve().parents[1]
M=ROOT/'models/luna_south_pole_terrain'; P=M/'meshes'; W=ROOT/'worlds'
P.mkdir(parents=True,exist_ok=True); W.mkdir(exist_ok=True)
RNG=np.random.default_rng(221226); step=.5
axis=np.linspace(-50,50,201); X,Y=np.meshgrid(axis,axis)

def noise(sigma,amp):
    n=gaussian_filter(RNG.standard_normal(X.shape),sigma); return amp*n/max(n.std(),1e-9)
Z=noise(14,.42)+noise(5,.12)+noise(1.2,.045)
craters=[(10,8,23,7.1,1.7),(-26,26,6.4,1.8,.65),(33,-29,6.8,2.1,.7),(-10,-20,3.6,.9,.35),(31,32,4.4,1.0,.4),(-37,-7,3.8,.8,.35),(-4,39,2.8,.65,.28),(27,-6,2.7,.62,.25),(-21,-38,4.2,1.0,.4),(43,5,2.6,.7,.25)]
# Interior bowl and raised ejecta rim. Flat-ish central floor, steep walls and a defined crest.
for cx,cy,rad,depth,rim in craters:
    dx=X-cx; dy=Y-cy; theta=np.arctan2(dy,dx)
    q=np.hypot(dx,dy)/(rad*(1+.035*np.sin(3*theta)+.025*np.cos(7*theta)))
    bowl=-depth*np.maximum(0,1-q**4)**1.7
    ring=rim*np.exp(-((q-1.0)/.15)**2)
    Z+=bowl+ring
# West approach descent: graded corridor at y=8, smoothly blends into crater floor.
# Smooth falloff prevents a vertical cut on either side; not certified traversable.
center_y=8; start_x=-36; end_x=3
ramp=-6.8*np.clip((X-start_x)/(end_x-start_x),0,1)
wy=np.exp(-((Y-center_y)/4.5)**6)
wx=np.clip((X+39)/5,0,1)*np.clip((8-X)/5,0,1)
w=wy*wx; Z=Z*(1-w)+ramp*w
# Stable flat deployment pad with feathered shoulders.
sx,sy=-38,-28
pad=np.hypot(X-sx,Y-sy); mask=1-np.clip((pad-3)/2,0,1); Z=Z*(1-mask)+0.12*mask

def sample(x,y):
    u=np.clip((x+50)/step,0,200-1e-8); v=np.clip((y+50)/step,0,200-1e-8)
    i,j=int(u),int(v); a,b=u-i,v-j
    return float((1-a)*(1-b)*Z[j,i]+a*(1-b)*Z[j,i+1]+(1-a)*b*Z[j+1,i]+a*b*Z[j+1,i+1])

# Multi-scale grayscale regolith texture; procedural, tileless UV on whole terrain.
size=1024
texture=np.full((size,size),112.,dtype=float)
for sigma,amp in [(26,8),(7,6),(1.1,7),(.25,4)]:
    n=gaussian_filter(RNG.standard_normal((size,size)),sigma)
    texture+=amp*n/max(n.std(),1e-9)
texture=np.clip(texture,54,171).astype(np.uint8)
Image.fromarray(np.stack([texture,texture,texture],axis=2),'RGB').save(P/'regolith.png')
(P/'terrain.mtl').write_text('newmtl regolith\nKa 0.12 0.12 0.12\nKd 0.7 0.7 0.7\nKs 0.0 0.0 0.0\nNs 1\nmap_Kd regolith.png\n')
# Visual and collision OBJ share the exact triangles. Collision omits materials and UV.
gy,gx=np.gradient(Z,step,step); norm=np.stack([-gx,-gy,np.ones_like(Z)],axis=-1);norm/=np.linalg.norm(norm,axis=2,keepdims=True)
N=len(axis)
with (P/'terrain.obj').open('w') as f,(P/'terrain_collision.obj').open('w') as c:
    f.write('mtllib terrain.mtl\no lunar_regolith\nusemtl regolith\n'); c.write('o lunar_collision\n')
    for j,y in enumerate(axis):
        for i,x in enumerate(axis):
            line=f'v {x:.3f} {y:.3f} {Z[j,i]:.5f}\n';f.write(line);c.write(line)
    for j in range(N):
        for i in range(N): f.write(f'vt {i/(N-1):.6f} {j/(N-1):.6f}\n')
    for j in range(N):
        for i in range(N): f.write('vn %.6f %.6f %.6f\n'%tuple(norm[j,i]))
    for j in range(N-1):
        for i in range(N-1):
            a=j*N+i+1;b=a+1;d=a+N;e=d+1
            for face in [(a,b,e),(a,e,d)]:
                f.write('f '+' '.join(f'{k}/{k}/{k}' for k in face)+'\n');c.write('f '+' '.join(map(str,face))+'\n')
# Irregular, convex angular rocks; every mesh centered with approximate unit dimensions.
rock_meshes=[]
for k in range(9):
    vec=RNG.normal(size=(32,3));vec/=np.linalg.norm(vec,axis=1,keepdims=True);vec*=RNG.uniform(.35,.61,(32,1)); vec=np.vstack([vec,[[0,0,-.5],[0,0,.48]]]);vec[:,2]/=max(abs(vec[:,2]))*2
    hull=ConvexHull(vec); faces=[]
    for tri,equation in zip(hull.simplices,hull.equations):
        a,b,c=vec[tri];tri=tri if np.dot(np.cross(b-a,c-a),equation[:3])>0 else tri[[0,2,1]];faces.append(tuple(tri+1))
    name=f'rock_{k:02}.obj';rock_meshes.append((name,vec,faces));
    with (P/name).open('w') as f:
        f.write('o fractured_boulder\n');f.writelines('v %.6f %.6f %.6f\n'%tuple(v) for v in vec);f.writelines('f %d %d %d\n'%tri for tri in faces)
# Random fixed obstacles, excluding deployment pad and a central strip of crater access.
rocks=[]
def blocked(x,y): return np.hypot(x-sx,y-sy)<6 or (-39<x<5 and abs(y-center_y)<2.4)
for i in range(145):
    while True:
        x,y=RNG.uniform(-47,47,2)
        if not blocked(x,y): break
    s=RNG.uniform(.26,1.4) if i<115 else RNG.uniform(1.4,3.1)
    if i<12: s=RNG.uniform(.20,.45)
    h=s*RNG.uniform(.50,.95); sy_=s*RNG.uniform(.7,1.25); yaw=RNG.uniform(0,6.283)
    rocks.append(dict(x=float(x),y=float(y),z=sample(x,y)+h*.32,sx=float(s),sy=float(sy_),sz=float(h),yaw=float(yaw),mesh=i%9))
# A few deliberate obstacles around the departure route, leave the spawn pad clear.
for x,y,s,h in [(-30,-20,1.1,.9),(-31,-11,1.5,1.1),(-24,-7,1.3,.75),(-16,-4,1.7,1.0),(-8,12,1.2,.8),(4,1,1.8,1.2),(17,10,1.6,1.1)]:
    rocks.append(dict(x=x,y=y,z=sample(x,y)+h*.32,sx=s,sy=s*.9,sz=h,yaw=.7,mesh=len(rocks)%9))
# Fine pulverized rock/debris is a single lightweight visual-only mesh (not dynamic dust).
with (P/'fine_debris.obj').open('w') as f:
    f.write('o fine_regolith_fragments\n');idx=0
    for i in range(1400):
        x,y=RNG.uniform(-48.5,48.5,2)
        if np.hypot(x-sx,y-sy)<3: continue
        r=RNG.uniform(.025,.14);h=RNG.uniform(.025,.09);z=sample(x,y)-.015
        points=[(x-r,y-r*.6,z),(x+r,y-r*.6,z),(x+r*.3,y+r,z),(x,y,z+h)]
        for p in points:f.write('v %.5f %.5f %.5f\n'%p)
        for a,b,c in [(1,3,2),(1,2,4),(2,3,4),(3,1,4)]: f.write(f'f {idx+a} {idx+b} {idx+c}\n')
        idx+=4
uri='model://luna_south_pole_terrain/meshes/'
def geom(name,scale=None):return f'<geometry><mesh><uri>{uri}{name}</uri>'+('' if scale is None else '<scale>'+' '.join(f'{v:.5f}' for v in scale)+'</scale>')+'</mesh></geometry>'
def mat(c):return f'<material><ambient>{c} {c} {c} 1</ambient><diffuse>{c} {c} {c} 1</diffuse><specular>0.02 0.02 0.02 1</specular></material>'
friction='<surface><friction><ode><mu>0.8</mu><mu2>0.8</mu2></ode></friction></surface>'
terrain=f'''<?xml version="1.0"?>
<sdf version="1.9"><model name="luna_south_pole_terrain"><static>true</static><link name="surface">
<collision name="regolith_collision">{geom('terrain_collision.obj')}{friction}</collision>
<visual name="regolith_visual">{geom('terrain.obj')}<material><ambient>0.45 0.45 0.45 1</ambient><diffuse>0.78 0.78 0.78 1</diffuse><specular>0 0 0 1</specular><pbr><metal><albedo_map>{uri}regolith.png</albedo_map><roughness>0.95</roughness><metalness>0.0</metalness></metal></pbr></material></visual>
<visual name="fine_debris">{geom('fine_debris.obj')}{mat(.35)}</visual>
</link></model></sdf>'''
(M/'model.sdf').write_text(terrain);(M/'model.config').write_text('<?xml version="1.0"?><model><name>Luna South Pole Terrain</name><version>1.0</version><sdf version="1.9">model.sdf</sdf><description>Synthetic lunar regolith and crater collision mesh.</description></model>')
rock_models=[]
for i,r in enumerate(rocks):
    g=geom(rock_meshes[r['mesh']][0],(r['sx'],r['sy'],r['sz'])); shade=float(RNG.uniform(.23,.49))
    rock_models.append(f'<model name="boulder_{i:03}"><static>true</static><pose>{r["x"]:.5f} {r["y"]:.5f} {r["z"]:.5f} 0 0 {r["yaw"]:.5f}</pose><link name="rock"><collision name="collision">{g}{friction}</collision><visual name="visual">{g}{mat(round(shade,3))}</visual></link></model>')
plugins='''<plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/><plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/><plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/><plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors"><render_engine>ogre2</render_engine></plugin><plugin filename="gz-sim-imu-system" name="gz::sim::systems::Imu"/>'''
for dark in [False,True]:
    name='luna_south_pole_dark' if dark else 'luna_south_pole'
    ambient='0 0 0 1' if dark else '0.035 0.035 0.035 1'
    sun='' if dark else '''<light name="low_angle_sun" type="directional"><cast_shadows>true</cast_shadows><pose>0 0 50 0 0 0</pose><diffuse>0.9 0.9 0.9 1</diffuse><specular>0.08 0.08 0.08 1</specular><direction>-0.9835 -0.1734 -0.05234</direction></light>'''
    content=f'''<?xml version="1.0"?>
<!-- Synthetic, meter-scale lunar south-pole analog. No rover is included. -->
<sdf version="1.9"><world name="{name}"><gravity>0 0 -1.62</gravity><magnetic_field>0 0 0</magnetic_field><physics name="lunar_physics" type="ignored"><max_step_size>0.002</max_step_size><real_time_factor>1.0</real_time_factor></physics>{plugins}
<scene><ambient>{ambient}</ambient><background>0 0 0 1</background><shadows>true</shadows><grid>false</grid></scene>{sun}
<gui fullscreen="false"><camera name="overview"><pose>0 -105 80 0 0.65 1.57</pose></camera></gui>
<include><uri>model://luna_south_pole_terrain</uri></include>
{''.join(rock_models)}
</world></sdf>'''
    (W/f'{name}.sdf').write_text(content);ET.fromstring(content)
# Export exact sample metadata for spawn / later mapping validation.
waypoints={'spawn_pad':[-38,-28,sample(-38,-28)],'approach':[-35,8,sample(-35,8)],'mid_descent':[-16,8,sample(-16,8)],'crater_floor':[10,8,sample(10,8)],'rim_reference':[10,31,sample(10,31)]}
np.savez_compressed(ROOT/'terrain_ground_truth.npz',x=axis,y=axis,z=Z)
(ROOT/'terrain_metadata.json').write_text(json.dumps({'extent_m':100,'grid_spacing_m':step,'gravity_m_s2':1.62,'craters':[dict(x=x,y=y,nominal_diameter_m=2*r,nominal_depth_m=d,rim_height_m=h) for x,y,r,d,h in craters], 'rocks':len(rocks),'waypoints_xyz_ground_m':waypoints,'note':'Synthetic terrain; waypoint ground heights are not safe navigation paths. Add rover base clearance.'},indent=2))
# Technical hillshade preview, derived from exact mesh (not a Gazebo screenshot).
fig,ax=plt.subplots(figsize=(10,8),facecolor='#10131a');ax.set_facecolor('#10131a');ls=LightSource(azdeg=95,altdeg=15);shade=ls.shade(Z,cmap=plt.cm.gray,vert_exag=1,dx=step,dy=step,blend_mode='overlay');ax.imshow(shade,extent=[-50,50,-50,50],origin='lower');
for r in rocks:ax.add_patch(Circle((r['x'],r['y']),r['sx']*.35,fc='#444449',ec='#89898a',lw=.25))
ax.plot([-35,3],[8,8],'--',color='#66d6ee',lw=1.5,label='Graded approach (test before traversal)');ax.scatter(sx,sy,c='#79e0b0',s=80,edgecolor='white',label='Rover spawn pad');ax.annotate('Main crater\n46 m nominal diameter',(10,8),color='white',ha='center',va='center',fontsize=11);ax.set(xlabel='Gazebo X (m)',ylabel='Gazebo Y (m)',title='LUNA BOT • Synthetic south-pole terrain');ax.tick_params(colors='white');ax.xaxis.label.set_color('white');ax.yaxis.label.set_color('white');ax.title.set_color('white');ax.legend(facecolor='#202631',labelcolor='white',loc='lower right',fontsize=8);fig.tight_layout();fig.savefig(ROOT/'terrain_preview.png',dpi=130);plt.close(fig)
print('Generated',len(rocks),'collidable boulders;',len(craters),'craters; terrain range',float(Z.min()),float(Z.max()));print('Waypoints:',waypoints)
