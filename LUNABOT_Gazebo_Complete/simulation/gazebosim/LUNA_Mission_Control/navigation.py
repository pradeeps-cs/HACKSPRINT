"""Pure grid navigation for the simulator. No ROS dependency in this module."""
import math,heapq
import numpy as np
RES=.5
N=201
ORIGIN=-50.
def cell(x,y):
    return round((x-ORIGIN)/RES),round((y-ORIGIN)/RES)
def point(c):
    return ORIGIN+c[0]*RES, ORIGIN+c[1]*RES
def inside(a):return 0<=a[0]<N and 0<=a[1]<N
def line(a,b):
    x,y=a; x1,y1=b; dx=abs(x1-x); dy=-abs(y1-y);sx=1 if x<x1 else -1;sy=1 if y<y1 else -1;e=dx+dy
    while True:
        yield x,y
        if x==x1 and y==y1:break
        e2=2*e
        if e2>=dy:e+=dy;x+=sx
        if e2<=dx:e+=dx;y+=sy
def inflate(mask,r=2):
    out=mask.copy()
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            if dx*dx+dy*dy>r*r:continue
            ay=max(0,-dy);by=min(N,N-dy);ax=max(0,-dx);bx=min(N,N-dx)
            out[ay+dy:by+dy,ax+dx:bx+dx] |= mask[ay:by,ax:bx]
    return out
def plan(blocked,start,goal):
    if not inside(start) or not inside(goal) or blocked[goal[1],goal[0]]:return []
    # Start may be in inflated clearance due to a newly sensed object. Do not drive through it.
    if blocked[start[1],start[0]]:return []
    pq=[(math.dist(start,goal),0.,start)];cost={start:0.};parent={}
    dirs=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
    while pq:
        _,g,a=heapq.heappop(pq)
        if g>cost[a]+1e-8:continue
        if a==goal:
            p=[a]
            while a!=start:a=parent[a];p.append(a)
            p.reverse()
            # Keep corners only, with diagonal corner cutting prohibited in search.
            return p
        for dx,dy in dirs:
            b=(a[0]+dx,a[1]+dy)
            if not inside(b) or blocked[b[1],b[0]]:continue
            if dx and dy and (blocked[a[1],b[0]] or blocked[b[1],a[0]]):continue
            ng=g+math.hypot(dx,dy)
            if ng+1e-8<cost.get(b,float('inf')):
                cost[b]=ng;parent[b]=a;heapq.heappush(pq,(ng+math.dist(b,goal),ng,b))
    return []
def wrap(a):return math.atan2(math.sin(a),math.cos(a))
def angles(q):
    x,y,z,w=q
    return (math.atan2(2*(w*x+y*z),1-2*(x*x+y*y)),math.asin(max(-1,min(1,2*(w*y-z*x)))),math.atan2(2*(w*z+x*y),1-2*(y*y+z*z)))

# 100m x 100m reference area divided into 20 x 20 regions of 5m x 5m.
REGION_SIZE=5.
REGION_COUNT=20
def region_id(x,y):
    if not (-50<=x<=50 and -50<=y<=50):return None
    col=min(19,int((x+50)//5)); row=min(19,int((y+50)//5))
    return f'R{row+1:02d}-{col+1:02d}'
def region_bounds(r):
    row,col=map(int,r[1:].split('-'))
    return -50+(col-1)*5,-50+(row-1)*5,5,5
def sampled_regions(samples):
    return {rid for s in samples if (rid:=region_id(float(s['x']),float(s['y']))) is not None}
def nearest_unsampled(blocked,slope,small,start,done,excluded=()):
    """One Dijkstra search: select nearest safe candidate by drive-path length.
    The candidate centre is at least 1.1 m from region boundaries, allowing
    for the front drill mount and arrival tolerance; entire adjacent drill
    footprint must be level and clear. Return region ID and exact cell route.
    """
    if not inside(start) or blocked[start[1],start[0]]:return None,[]
    flags=set(done)|set(excluded)
    dangerous=inflate(blocked|(slope>10)|small,2)
    xx,yy=np.meshgrid(np.arange(N),np.arange(N))
    x=ORIGIN+xx*RES;y=ORIGIN+yy*RES
    rx=(x+50)%REGION_SIZE;ry=(y+50)%REGION_SIZE
    candidate=~dangerous&(rx>=1.1)&(rx<=3.9)&(ry>=1.1)&(ry<=3.9)
    for rid in flags:
        bx,by,w,h=region_bounds(rid)
        candidate&=~((x>=bx)&(x<bx+w)&(y>=by)&(y<by+h))
    if not candidate.any():return None,[]
    pq=[(0.,start)];best={start:0.};parent={}
    dirs=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
    while pq:
        dist,a=heapq.heappop(pq)
        if dist>best[a]+1e-8:continue
        if candidate[a[1],a[0]]:
            rid=region_id(*point(a));path=[a]
            while a!=start:a=parent[a];path.append(a)
            return rid,path[::-1]
        for dx,dy in dirs:
            b=a[0]+dx,a[1]+dy
            if not inside(b) or blocked[b[1],b[0]]:continue
            if dx and dy and (blocked[a[1],b[0]] or blocked[b[1],a[0]]):continue
            nd=dist+math.hypot(dx,dy)
            if nd+1e-8<best.get(b,float('inf')):
                best[b]=nd;parent[b]=a;heapq.heappush(pq,(nd,b))
    return None,[]

def clear_segment(blocked,a,b):
    """Conservative grid visibility including both cells at diagonal corners."""
    if not inside(a) or not inside(b):return False
    prev=a
    for c in line(a,b):
        if not inside(c) or blocked[c[1],c[0]]:return False
        if c[0]!=prev[0] and c[1]!=prev[1] and (blocked[prev[1],c[0]] or blocked[c[1],prev[0]]):return False
        prev=c
    return True

def track_target(blocked,xy,path,lookahead=1.0):
    """Monotonic path progress and bounded, obstacle-checked lookahead."""
    p=list(path)
    if not p:return p,None
    # Move the index forward once a waypoint is reached or a nearby later one
    # has clearly become closer. Never go backward to old route waypoints.
    while len(p)>1 and math.dist(xy,p[0])<.40:p.pop(0)
    for i in range(min(3,len(p)-1),0,-1):
        if math.dist(xy,p[i])+.17<math.dist(xy,p[0]) and clear_segment(blocked,cell(*xy),cell(*p[i])):
            p=p[i:];break
    target=p[0]
    for q in p[1:5]:
        if math.dist(xy,q)>lookahead or not clear_segment(blocked,cell(*xy),cell(*q)):break
        target=q
    return p,target

def smooth_drive(xy,yaw,target,goal,speed,rotating,prev,dt):
    """Turn hysteresis, near-goal slowdown and simulation-time rate limits."""
    err=wrap(math.atan2(target[1]-xy[1],target[0]-xy[0])-yaw)
    rotating=abs(err)>(.30 if rotating else .75)
    w=max(-.42,min(.42,1.05*err)) if abs(err)>.045 else 0.
    dist=math.dist(xy,goal)
    v=0. if rotating else min(speed,.32,max(.035,dist*.40))*max(0.,math.cos(err))**2
    def slew(a,b,rate):
        lim=rate*max(0.,min(.5,dt));return a+max(-lim,min(lim,b-a))
    # Brake faster than acceleration; don't allow residual forward motion in turn mode.
    nv=0. if rotating else slew(prev[0],v,.30 if v<prev[0] else .16)
    nw=slew(prev[1],w,.65)
    return nv,nw,rotating,err
