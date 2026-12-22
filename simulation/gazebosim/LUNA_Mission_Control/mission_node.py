#!/usr/bin/env python3
"""Simulation-only LUNA mission supervisor. Fixed-reference terrain + LiDAR, ROS bridge."""
import math,time,json,base64,subprocess,random,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan,Imu,JointState,Image
from nav_msgs.msg import Odometry
from rosgraph_msgs.msg import Clock
from std_msgs.msg import String,Float64
from navigation import *
ROOT=Path(__file__).resolve().parent
AI_ROOT=ROOT.parent/'LUNA_AI'
sys.path.insert(0,str(AI_ROOT))
from luna_ai import DepthTerrainHazardModel
FEED_TARGET=.40
SPIN=12.0
def speed_request(factor):
    try:
        out=subprocess.run(['gz','service','-l'],capture_output=True,text=True,timeout=4,check=True).stdout
        names=[x.strip() for x in out.splitlines() if x.strip() in ('/world/luna_south_pole/set_physics','/world/luna_south_pole_dark/set_physics')]
        if len(names)!=1:return False,'Select exactly one lunar world'
        # Preserve gravity and timestep; never accelerate by increasing integration step size.
        req=f'max_step_size: 0.002 real_time_factor: {factor}.0 gravity {{ x: 0 y: 0 z: -1.62 }}'
        run=subprocess.run(['gz','service','-s',names[0],'--reqtype','gz.msgs.Physics','--reptype','gz.msgs.Boolean','--timeout','2500','--req',req],capture_output=True,text=True,timeout=5)
        return (True,'Simulation speed requested') if run.returncode==0 and 'data: true' in run.stdout.lower() else (False,'Gazebo rejected or did not confirm speed request')
    except (OSError,subprocess.SubprocessError):return False,'Gazebo speed service unavailable'
class Mission(Node):
    def __init__(self):
        super().__init__('luna_mission_control')
        d=np.load(ROOT/'terrain_reference.npz');self.terrain=d['hazard'].astype(bool);self.small=d['small'].astype(bool);self.z=d['z'];self.slope=d['slope']
        self.live=np.zeros((N,N),np.int8);self.seen=np.zeros((N,N),bool);self.block=self.terrain.copy()
        self.publisher=self.create_publisher(Twist,'/cmd_vel',10);self.feed_pub=self.create_publisher(Float64,'/luna/drill/feed_cmd',10);self.spin_pub=self.create_publisher(Float64,'/luna/drill/spin_cmd',10)
        self.state_pub=self.create_publisher(String,'/luna/ui/state',10);self.map_pub=self.create_publisher(String,'/luna/ui/map',10)
        for typ,topic,cb in [(Odometry,'/odom',self.odom),(LaserScan,'/scan',self.scan),(Imu,'/imu',self.imu),(JointState,'/joint_states',self.joints),(Clock,'/clock',self.clock)]:
            self.create_subscription(typ,topic,cb,qos_profile_sensor_data)
        self.create_subscription(Image,'/terrain/depth',self.depth,qos_profile_sensor_data)
        self.create_subscription(String,'/luna/ui/command',self.command,10)
        self.mode='MANUAL';self.status='Waiting for sensors';self.client=None;self.heartbeat=-1e9;self.manual=(0.,0.);self.manual_at=-1e9
        self.pose=None;self.initial=None;self.odom_at=self.scan_at=self.imu_at=self.joint_at=-1e9
        self.velocity=(0.,0.);self.tilt=(0.,0.);self.front=self.rear=None;self.goal=None;self.path=[];self.route=[];self.revisions=0;self.last_plan=-1e9;self.blocked_since=None;self.last_scan_map=-1e9;self.stopped=False;self.speed=.25;self.samples=[]
        self.feed=None;self.spin=None;self.susp={};self.feed_cmd=0.;self.stage='IDLE';self.stage_start=0.;self.drill_start=0.;self.drill_depth=0.;self.sample_pose=None;self.pending_sample=False
        self.sim=None;self.prev_sim=None;self.rtf=0.;self.clock_mark=None;self.last_clock_wall=-1e9;self.factor=1;self.speed_status='1× target';self.speed_future=None;self.speed_pending=None;self.worker=ThreadPoolExecutor(max_workers=1)
        self.create_timer(.1,self.tick);self.create_timer(.25,self.publish_state);self.create_timer(1.,self.publish_map)
        self.region_target=None;self.region_phase='IDLE';self.region_settle_at=None;self.region_arrival_at=None;self.region_excluded=set();self.last_progress_wall=-1e9;self.clock_paused=False;self.drive_cmd=(0.,0.);self.rotating=False;self.graph_check_at=-1e9;self.graph_conflict='';self.motion_begin=None;self.last_motion_pose=None;self.stall_since=None
        self.depth_ai=DepthTerrainHazardModel();self.depth_at=-1e9
        self.depth_report={'hazard_score':0.,'safe_to_drive':True,'label':'WAITING','features':{}}
        if (ROOT/'samples.json').exists():
            self.samples=json.loads((ROOT/'samples.json').read_text())
            if not isinstance(self.samples,list):raise ValueError('Invalid samples.json; restore backup before launch')
            for sample in self.samples:sample['region']=region_id(float(sample['x']),float(sample['y']))
        self.get_logger().info('Region sampling ready — start at original lunar spawn.')
    def clock(self,m):
        now=time.monotonic();t=m.clock.sec+m.clock.nanosec*1e-9
        if self.sim is not None and t+0.05<self.sim:self.halt('Simulation reset — restart mission node',True);self.initial=None
        if self.sim is None or t>self.sim+1e-9:self.last_progress_wall=now
        self.sim=t;self.last_clock_wall=now
        if self.clock_mark is None:self.clock_mark=(now,t)
        elif now-self.clock_mark[0]>=1.0:
            dt=now-self.clock_mark[0];self.rtf=max(0.,(t-self.clock_mark[1])/dt);self.clock_mark=(now,t)
    def odom(self,m):
        p=m.pose.pose.position;q=m.pose.pose.orientation;_,_,yaw=angles((q.x,q.y,q.z,q.w))
        if self.initial is None:self.initial=(p.x,p.y,yaw)
        ox,oy,oa=self.initial;dx=p.x-ox;dy=p.y-oy
        self.pose=(-38+math.cos(oa)*dx+math.sin(oa)*dy,-28-math.sin(oa)*dx+math.cos(oa)*dy,wrap(yaw-oa))
        self.velocity=(m.twist.twist.linear.x,m.twist.twist.angular.z);self.odom_at=time.monotonic()
    def imu(self,m):
        q=m.orientation;r,p,_=angles((q.x,q.y,q.z,q.w));self.tilt=(math.degrees(r),math.degrees(p));self.imu_at=time.monotonic()
    def joints(self,m):
        for i,name in enumerate(m.name):
            n=name.split('::')[-1]
            if i<len(m.position):
                p=float(m.position[i])
                if n=='drill_feed_joint':self.feed=p;self.joint_at=time.monotonic()
                if n.endswith('_suspension_joint'):self.susp[n]=round(p*1000,1)
            if n=='drill_spin_joint' and i<len(m.velocity):self.spin=float(m.velocity[i])
    def depth(self,m):
        encoding=m.encoding.lower()
        if encoding=='32fc1':
            dtype=np.dtype('>f4' if m.is_bigendian else '<f4')
        elif encoding=='16uc1':
            dtype=np.dtype('>u2' if m.is_bigendian else '<u2')
        elif encoding=='8uc1':
            dtype=np.dtype('u1')
        else:
            self.get_logger().error('Unsupported depth encoding: '+m.encoding);return
        values=np.frombuffer(m.data,dtype=dtype)
        if values.size!=m.width*m.height:
            self.get_logger().error('Depth image size mismatch');return
        depth=values.reshape(m.height,m.width).astype(float)
        if encoding=='16uc1':depth/=1000.
        elif encoding=='8uc1':depth/=100.
        try:
            self.depth_report=self.depth_ai.predict(depth)
        except (RuntimeError,ValueError) as exc:
            self.get_logger().error('Depth AI inference failed: '+str(exc));return
        self.depth_at=time.monotonic()
    def scan(self,m):
        now=time.monotonic();self.scan_at=now
        rs=np.asarray(m.ranges,dtype=float);a=m.angle_min+np.arange(len(rs))*m.angle_increment
        valid=np.isfinite(rs)&(rs>=m.range_min)&(rs<=m.range_max)
        if self.pose is None:return
        x,y,yaw=self.pose;sx=x+.37*math.cos(yaw);sy=y+.37*math.sin(yaw);start=cell(sx,sy)
        # Only suppress endpoints that match the known small-rock reference mask.
        skip=np.zeros(len(rs),bool)
        for i in np.flatnonzero(valid):
            c=cell(sx+rs[i]*math.cos(yaw+a[i]),sy+rs[i]*math.sin(yaw+a[i]))
            if inside(c) and self.small[c[1],c[0]] and not self.terrain[c[1],c[0]]:skip[i]=True
        def near(mask):
            v=rs[valid&mask&~skip];return float(v.min()) if len(v) else None
        self.front=near(np.abs(a)<.65);self.rear=near(np.abs(a)>math.pi-.65)
        if now-self.last_scan_map<.25:return
        self.last_scan_map=now;free=set();hits=set()
        for i in range(0,len(rs),3):
            val=rs[i]
            if np.isnan(val) or val<m.range_min:continue
            hit=bool(valid[i] and val<m.range_max-.05 and not skip[i]);dist=min(float(val),float(m.range_max),25.) if np.isfinite(val) else min(m.range_max,25.)
            end=cell(sx+dist*math.cos(yaw+a[i]),sy+dist*math.sin(yaw+a[i]));traj=list(line(start,end));free.update(p for p in traj[:-1] if inside(p))
            if hit and inside(end):hits.add(end)
        for ix,iy in free-hits:self.seen[iy,ix]=True;self.live[iy,ix]=max(-6,self.live[iy,ix]-1)
        for ix,iy in hits:self.seen[iy,ix]=True;self.live[iy,ix]=min(12,self.live[iy,ix]+2)
        self.block=self.terrain|inflate(self.live>=6,2)
    def ready(self,now):return self.pose is not None and max(now-self.odom_at,now-self.scan_at,now-self.imu_at,now-self.last_clock_wall)<1.5
    def drill_ready(self,now):return self.feed is not None and now-self.joint_at<1.5
    def send(self,v=0.,w=0.):
        m=Twist();m.linear.x=float(v);m.angular.z=float(w);self.publisher.publish(m);self.drive_cmd=(float(v),float(w))
    def drill(self,feed,spin):
        self.feed_cmd=float(max(0.,min(.52,feed)));self.feed_pub.publish(Float64(data=self.feed_cmd));self.spin_pub.publish(Float64(data=float(spin)))
    def set_stage(self,s):
        self.stage=s;self.stage_start=self.sim or 0.
    def halt(self,reason,abort_drill=False):
        self.manual=(0.,0.);self.manual_at=-1e9;self.goal=None;self.path=[];self.route=[];self.blocked_since=None;self.region_target=None;self.region_phase='IDLE';self.region_settle_at=None;self.region_arrival_at=None;self.status=reason;self.rotating=False;self.stall_since=None;self.send()
        if abort_drill and self.stage!='IDLE':
            self.pending_sample=False;self.set_stage('ABORT_RETRACT')
    def compute(self,now):
        self.last_plan=now
        if not self.goal or self.pose is None:return False
        p=plan(self.block,cell(*self.pose[:2]),cell(*self.goal))
        if not p:return False
        self.route=[point(c) for c in p];self.path=self.route[1:];self.revisions+=1;self.blocked_since=None;self.rotating=False;self.stall_since=None;return True
    def select_next_region(self,now):
        if self.mode!='SAMPLE' or self.stage!='IDLE' or self.goal or self.region_phase!='IDLE':return
        if not self.ready(now) or not self.drill_ready(now) or self.feed>.025:
            self.status='Waiting for sensors and retracted drill';return
        rid,p=nearest_unsampled(self.block,self.slope,self.small,cell(*self.pose[:2]),sampled_regions(self.samples),self.region_excluded)
        if not p:self.status='No reachable unsampled safe region';return
        self.region_target=rid;self.region_phase='NAVIGATING';self.rotating=False;self.stall_since=None;self.goal=point(p[-1]);self.route=[point(c) for c in p];self.path=self.route[1:];self.revisions=1;self.last_plan=now;self.blocked_since=None;self.speed=.25
        self.status='Navigating to unsampled '+rid
    def start_region_drill(self,now):
        x,y,yaw=self.pose;site=(x+.52*math.cos(yaw),y+.52*math.sin(yaw));c=cell(*site)
        if not inside(c) or self.block[c[1],c[0]] or self.small[c[1],c[0]] or self.slope[c[1],c[0]]>10 or region_id(*site)!=self.region_target or self.region_target in sampled_regions(self.samples):
            rid=self.region_target;self.region_excluded.add(rid);self.halt('Site unsafe or outside '+rid+' — press Take next sample');return
        self.sample_pose=site;self.pending_sample=True;self.drill_depth=0.;self.drill_start=self.sim or 0.;self.region_phase='DRILLING';self.set_stage('SPIN UP');self.status='Starting drill in '+self.region_target;self.send()
    def settle_region(self,now):
        self.send()
        if self.region_arrival_at is not None and (self.sim or 0.)-self.region_arrival_at>12:
            rid=self.region_target;self.region_excluded.add(rid);self.halt('Could not settle at '+rid+' — choose next sample');return
        if abs(self.velocity[0])>.03 or abs(self.velocity[1])>.05 or max(map(abs,self.tilt))>10 or not self.drill_ready(now):
            self.region_settle_at=None;self.status='Waiting for stationary, level rover';return
        if self.region_settle_at is None:self.region_settle_at=self.sim or 0.
        elif (self.sim or 0.)-self.region_settle_at>=1.:self.start_region_drill(now)
    def command(self,m):
        try:
            d=json.loads(m.data);act=d['action'];client=str(d.get('client',''));now=time.monotonic()
            if not client:return
            if act=='stop':
                self.stopped=True;self.halt('Emergency stop latched');self.pending_sample=False;self.set_stage('ESTOP');self.drill(self.feed if self.feed is not None else self.feed_cmd,0);return
            if self.client not in (None,client) and now-self.heartbeat<2.:return
            self.client=client;self.heartbeat=now
            if act=='heartbeat':return
            if act=='factor':
                f=int(d['factor'])
                if f not in (1,2,4) or self.speed_future:return
                self.speed_pending=f;self.speed_status=f'Requesting {f}×';self.speed_future=self.worker.submit(speed_request,f);return
            if act=='reset':
                self.stopped=False;self.halt('Reset — retracting drill' if self.feed is not None and self.feed>.02 else 'Ready')
                self.set_stage('ABORT_RETRACT' if self.feed is not None and self.feed>.02 else 'IDLE');return
            if self.stopped:return
            if act=='cancel':self.halt('Operation cancelled',True);return
            if act=='mode':
                if self.stage!='IDLE' or self.feed is None or self.feed>.025:self.status='Retract drill before changing mode';return
                self.mode=d.get('mode') if d.get('mode') in ('MANUAL','AUTO','SAMPLE') else 'MANUAL'
                self.halt({'MANUAL':'Manual ready','AUTO':'Select destination','SAMPLE':'Ready for drilling'}[self.mode]);return
            if act in ('manual','goal','sample','sample_next') and (self.clock_paused or self.graph_conflict):
                self.status='Motion disabled while simulator is paused or graph conflicts';return
            if act=='manual' and self.mode=='MANUAL' and self.stage=='IDLE':
                v,w=float(d['linear']),float(d['angular'])
                if math.isfinite(v) and math.isfinite(w):self.manual=(max(-.45,min(.45,v)),max(-.65,min(.65,w)));self.manual_at=now;self.status='Manual drive' if v or w else 'Manual ready'
            elif act=='goal' and self.mode=='AUTO' and self.stage=='IDLE':
                if not self.ready(now):self.halt('Sensors not ready');return
                x,y,speed=float(d['x']),float(d['y']),float(d.get('speed',.25))
                if not all(math.isfinite(z) for z in (x,y,speed)) or not inside(cell(x,y)):return
                self.goal=point(cell(x,y));self.speed=max(.08,min(.35,speed));self.revisions=0
                if not self.compute(now):self.halt('No safe route — choose another location');return
                self.status='Following planned route'
            elif act in ('sample','sample_next') and self.mode=='SAMPLE':
                self.select_next_region(now)
        except (KeyError,TypeError,ValueError,OverflowError):self.get_logger().warning('Invalid UI command ignored')
    def record(self):
        x,y=self.sample_pose;c=cell(x,y);h=float(self.z[c[1],c[0]]);rng=random.Random(round(x*2)*10007+round(y*2))
        # Demonstration dataset; NOT a model of measured lunar ice.
        ice=max(0.,min(5.,(max(0.,-h)*.38)+rng.uniform(0,.65)))
        sample={'id':len(self.samples)+1,'x':round(x,2),'y':round(y,2),'kind':'Regolith (synthetic)','time':time.strftime('%H:%M:%S'),'feed_mm':round(self.drill_depth*1000),'estimated_depth_cm':round(max(0.,self.drill_depth-.23)*100,1),'mass_g':round(rng.uniform(14,32),1),'ice_wt_pct':round(ice,2),'temperature_k':round(95+rng.uniform(-9,14)+max(0.,h)*4,1),'slope_deg':round(float(self.slope[c[1],c[0]]),1),'elevation_m':round(h,2),'duration_s':round((self.sim or 0.)-self.drill_start,1),'source':'Synthetic demo values • no physical assay'}
        sample['region']=region_id(x,y)
        self.samples.append(sample)
        # Atomic update; existing collected regions survive a node restart.
        try:
            tmp=ROOT/'samples.json.tmp';tmp.write_text(json.dumps(self.samples,indent=2));tmp.replace(ROOT/'samples.json')
        except OSError:
            self.samples.pop();self.pending_sample=False;self.get_logger().error('Sample log could not be saved');return False
        self.pending_sample=False;return True
    def sample_tick(self,dt,now):
        self.send()
        elapsed=(self.sim or 0.)-self.stage_start
        if self.stage=='ESTOP':self.drill(self.feed if self.feed is not None else self.feed_cmd,0);return
        if not self.drill_ready(now):
            self.drill(self.feed_cmd,0);self.pending_sample=False;self.status='Drill feedback lost — stopped';return
        if self.stage=='SPIN UP':
            self.drill(0,SPIN);self.status='Spinning drill motor'
            if elapsed>=1.2 and self.spin is not None and abs(self.spin)>3:self.set_stage('DRILLING')
            elif elapsed>6:self.pending_sample=False;self.set_stage('ABORT_RETRACT')
        elif self.stage=='DRILLING':
            self.drill(min(FEED_TARGET,self.feed_cmd+.07*dt),SPIN);self.drill_depth=max(self.drill_depth,self.feed or 0.);self.status='Drilling into simulated regolith'
            if self.feed>=FEED_TARGET-.025:self.set_stage('COLLECTING')
            elif elapsed>14:self.pending_sample=False;self.set_stage('ABORT_RETRACT')
        elif self.stage=='COLLECTING':
            self.drill(FEED_TARGET,SPIN);self.status='Collecting synthetic sample'
            if elapsed>=2.5:self.set_stage('RETRACTING')
        elif self.stage in ('RETRACTING','ABORT_RETRACT'):
            self.drill(max(0.,self.feed_cmd-.10*dt),SPIN*.4 if self.stage=='RETRACTING' and self.feed>.10 else 0.);self.status='Retracting drill'
            if self.feed<.018 and self.feed_cmd<.02:
                self.drill(0,0)
                if self.pending_sample:self.status='Sample recorded (synthetic)' if self.record() else 'Sample could not be saved'
                else:self.status='Drill retracted; ready'
                self.set_stage('IDLE');self.region_phase='IDLE';self.region_target=None;self.region_settle_at=None;self.region_arrival_at=None
            elif elapsed>18:self.drill(self.feed,0);self.pending_sample=False;self.stopped=True;self.set_stage('ESTOP');self.status='Drill retract timeout — inspect mechanism'
    def tick(self):
        now=time.monotonic();dt=0. if self.sim is None or self.prev_sim is None else max(0.,min(.5,self.sim-self.prev_sim));self.prev_sim=self.sim
        if self.speed_future and self.speed_future.done():
            ok,msg=self.speed_future.result()
            if ok:self.factor=self.speed_pending
            self.speed_status=msg;self.speed_future=None;self.speed_pending=None
        if self.stopped:self.send();self.drill(self.feed if self.feed is not None else self.feed_cmd,0);return
        if now-self.graph_check_at>=1.0:
            self.graph_check_at=now
            bad=[topic for topic in ('/cmd_vel','/odom','/clock') if self.count_publishers(topic)>1]
            self.graph_conflict=', '.join(bad)
        if self.graph_conflict:
            self.halt('Multiple ROS publishers: '+self.graph_conflict,True);self.drill(self.feed if self.feed is not None else self.feed_cmd,0);return
        if self.sim is not None and now-self.last_progress_wall>.65:
            self.clock_paused=True;self.send();self.drill(self.feed if self.feed is not None else self.feed_cmd,0);self.manual=(0.,0.);self.manual_at=-1e9;self.rotating=False
            if now-self.heartbeat>1.2 and (self.goal or self.region_phase!='IDLE' or self.stage!='IDLE'):self.halt('Control link lost while paused',True)
            else:self.status='Gazebo paused or simulation clock stalled — holding'
            return
        if self.clock_paused:
            self.clock_paused=False;self.send();self.rotating=False;self.blocked_since=None;self.stall_since=None
        if now-self.heartbeat>1.2 or not self.ready(now) or max(map(abs,self.tilt))>25:
            if self.goal or self.region_phase!='IDLE' or self.manual!=(0.,0.) or self.stage not in ('IDLE','ABORT_RETRACT'):
                self.halt('Motion halted — control link, sensor or tilt check',True)
            if self.stage=='ABORT_RETRACT':self.sample_tick(dt,now)
            else:self.send();self.drill(0,0)
            return
        if self.stage!='IDLE':self.sample_tick(dt,now);return
        self.drill(0,0)
        if not self.drill_ready(now) or self.feed>.025:
            self.send();self.status='Waiting for retracted drill feedback';return
        if self.mode=='MANUAL':
            v,w=self.manual if now-self.manual_at<.45 else (0.,0.)
            if (v>0 and self.front is not None and self.front<1.) or (v<0 and self.rear is not None and self.rear<1.45):v=0.;self.status='Obstacle — translation halted'
            self.send(v,w);return
        if self.mode=='SAMPLE' and self.region_phase=='SETTLING':
            self.settle_region(now);return
        if self.mode not in ('AUTO','SAMPLE') or not self.goal:self.send();return
        x,y,yaw=self.pose
        if math.dist((x,y),self.goal)<.4:
            if self.mode=='SAMPLE' and self.region_phase=='NAVIGATING':
                self.goal=None;self.path=[];self.route=[];self.send();self.region_phase='SETTLING';self.region_settle_at=None;self.region_arrival_at=self.sim or 0.;self.status='Arrived at '+self.region_target+' — stopping before drilling'
            else:self.halt('Waypoint reached — select Sample mode')
            return
        # Advance monotonically along saved route, then steer toward a safe lookahead.
        self.path,target=track_target(self.block,(x,y),self.path)
        if target is None:self.halt('Route unavailable');return
        ahead=self.path[:7]
        live_block=any(self.block[c[1],c[0]] for p in ahead for c in [cell(*p)] if inside(c))
        deviation=min(math.dist((x,y),p) for p in self.path[:10])>1.40
        err=wrap(math.atan2(target[1]-y,target[0]-x)-yaw)
        direct=self.front is not None and self.front<1.0 and abs(err)<.65
        # Three wall seconds of evidence and a six-second minimum replan interval.
        if live_block or deviation or direct:
            if self.blocked_since is None:self.blocked_since=now
            self.send();self.status='Checking persistent obstacle'
            if now-self.blocked_since>=2.5 and now-self.last_plan>=6:
                if not self.compute(now):
                    if self.region_target:self.region_excluded.add(self.region_target)
                    self.halt('No safe detour — press Take next sample' if self.mode=='SAMPLE' else 'No safe detour — choose another goal');return
                self.status='Route replanned after persistent obstacle'
            return
        self.blocked_since=None
        v,w,self.rotating,err=smooth_drive((x,y),yaw,target,self.goal,self.speed,self.rotating,self.drive_cmd,dt)
        self.send(v,w);self.status='Navigating to '+self.region_target if self.region_target else 'Following planned route'
        # Abort instead of driving indefinitely if command is active but odometry shows no progress.
        if v>.08:
            if self.last_motion_pose is None or math.dist((x,y),self.last_motion_pose)>.12:self.last_motion_pose=(x,y);self.stall_since=self.sim
            elif self.stall_since is not None and self.sim-self.stall_since>12:
                self.halt('Rover not progressing — inspect wheel contact or obstacle');return
        else:self.last_motion_pose=None;self.stall_since=None
    def publish_state(self):
        now=time.monotonic()
        d={'mode':self.mode,'status':self.status,'ready':self.ready(now) and self.drill_ready(now) and not self.clock_paused and not self.graph_conflict,'estop':self.stopped,'pose':list(self.pose) if self.pose else None,'velocity':list(self.velocity),'tilt':list(self.tilt),'front':self.front,'rear':self.rear,'goal':self.goal,'path':self.path,'route':self.route,'revisions':self.revisions,'samples':self.samples,'sampling':self.stage!='IDLE','drill':{'stage':self.stage,'feed_mm':round((self.feed or 0)*1000,1),'rpm':round(abs(self.spin or 0)*60/(2*math.pi),1),'target_mm':FEED_TARGET*1000,'suspension':self.susp,'feedback':self.drill_ready(now)},'factor':self.factor,'actual_rtf':round(self.rtf if now-self.last_clock_wall<1.5 else 0.,2),'speed_status':self.speed_status,'sensors':{'odom':now-self.odom_at<1.5,'lidar':now-self.scan_at<1.5,'imu':now-self.imu_at<1.5,'depth':now-self.depth_at<1.5},'ai':{'depth':self.depth_report,'depth_fresh':now-self.depth_at<1.5}}
        d['paused']=self.clock_paused;d['graph_conflict']=self.graph_conflict
        d['regions']={'size':REGION_SIZE,'total':REGION_COUNT**2,'sampled':sorted(sampled_regions(self.samples)),'target':self.region_target,'phase':self.region_phase,'excluded':sorted(self.region_excluded)}
        self.state_pub.publish(String(data=json.dumps(d,allow_nan=False)))
    def publish_map(self):
        arr=np.zeros((N,N),np.uint8);arr[self.seen]=1;arr[self.live>=6]=2;arr[self.terrain]=3;arr[self.small]=4
        self.map_pub.publish(String(data=json.dumps({'width':N,'height':N,'resolution':RES,'origin':[ORIGIN,ORIGIN],'data':base64.b64encode(arr.tobytes()).decode()})))
def main():
    rclpy.init();n=Mission()
    try:rclpy.spin(n)
    except KeyboardInterrupt:pass
    finally:
        if rclpy.ok():n.send();n.drill(n.feed or 0.,0);n.destroy_node();rclpy.shutdown()
        n.worker.shutdown(wait=False)
if __name__=='__main__':main()
