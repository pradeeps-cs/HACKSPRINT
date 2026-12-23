"""Reference-derived LUPEX exterior. All geometry dimensions are in mm."""
import json
from math import cos, pi, sin, sqrt
from pathlib import Path
import random

import cadquery as cq
from OCP.IFSelect import IFSelect_RetDone
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_ColorGen, XCAFDoc_DocumentTool

OUT = Path(__file__).resolve().parent
palette = {
    'alloy': (.44,.49,.53), 'light alloy': (.72,.76,.77),
    'titanium': (.27,.31,.35), 'graphite': (.065,.081,.095),
    'belt': (.31,.32,.30), 'tread': (.64,.63,.53),
    'foil': (.58,.35,.055), 'foil light': (.77,.52,.098),
    'foil shade': (.36,.20,.03), 'solar blue': (.025,.049,.095),
    'solar dark': (.023,.036,.065), 'copper': (.59,.30,.10),
    'glass': (.045,.19,.26), 'ceramic': (.83,.89,.9),
}
components = []


def add(name, color, *shapes):
    solids = [solid for shape in shapes for solid in shape.Solids()]
    components.extend((name, color, solid) for solid in solids)


def box(x,y,z,dx,dy,dz):
    return cq.Workplane('XY').box(dx,dy,dz).translate((x,y,z)).val()


def tube(start, end, radius, bore=0):
    origin = cq.Vector(*start)
    v = cq.Vector(*end) - origin
    outside = cq.Solid.makeCylinder(radius,v.Length,origin,v.normalized())
    if bore:
        outside = outside.cut(cq.Solid.makeCylinder(bore,v.Length,origin,v.normalized()))
    return outside


def bolt(point, axis=(0,0,1), dia=15):
    plane = cq.Plane(origin=point,normal=axis)
    return cq.Workplane(plane).polygon(6,dia).extrude(dia*.38).val()


def outline(points, plane, offset, thickness):
    if plane == 'XZ':
        wp = cq.Workplane('XZ',origin=(0,offset,0))
    elif plane == 'YZ':
        wp = cq.Workplane('YZ',origin=(offset,0,0))
    else:
        wp = cq.Workplane('XY',origin=(0,0,offset))
    return wp.polyline(points).close().extrude(thickness).val()


body = [(-575,-435),(-460,-530),(435,-530),(585,-400),(585,400),
        (435,530),(-460,530),(-575,435)]
inset = [(x*.94,y*.93) for x,y in body]
add('Octagonal chassis tub','foil',outline(body,'XY',358,450))
add('Machined lower chassis frame','titanium',outline(body,'XY',338,20))
add('Octagonal deck perimeter','alloy',outline(body,'XY',808,20))
add('Carbon deck skin','graphite',outline(inset,'XY',828,13))
for x in (-330,-110,110,330):
    for y in (-330,-110,110,330):
        add('Removable deck tile','graphite',box(x,y,844,217,217,6))
for a,b in zip(body,body[1:]+body[:1]):
    for t in (.12,.38,.62,.88):
        p = (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,829)
        add('Deck perimeter fastener','light alloy',bolt(p,dia=12))

# Thin triangular facets represent folds in the multilayer insulation blankets.
rng = random.Random(42)
for a,b in zip(body,body[1:]+body[:1]):
    dx,dy = b[0]-a[0],b[1]-a[1]
    length = sqrt(dx*dx+dy*dy)
    t = (dx/length,dy/length,0)
    normal = (t[1],-t[0],0)
    plane = cq.Plane(origin=(a[0],a[1],360),xDir=t,normal=normal)
    cols = max(2,round(length/58))
    # The plane's local positive Y points upward.
    grid = [[(i*length/cols, j*111+3*(j>0)) for i in range(cols+1)] for j in range(5)]
    for j in range(1,4):
        for i in range(1,cols):
            x,z = grid[j][i]
            grid[j][i] = (x+rng.uniform(-16,16),z+rng.uniform(-24,24))
    for j in range(4):
        for i in range(cols):
            a0,b0,c0,d0 = grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i]
            for tri in ((a0,b0,c0),(a0,c0,d0)):
                material = rng.choice(('foil','foil','foil light','foil shade'))
                facet = cq.Workplane(plane).polyline(tri).close().extrude(rng.uniform(1,4)).val()
                add('Thermal blanket fold',material,facet)

# Four roughly triangular articulated crawler modules.
profile = [(-308,64),(-306,119),(-92,314),(-49,330),(47,329),
           (307,128),(325,100),(322,67),(226,8),(183,0),(-188,0),(-226,7)]
profile = [(x*.98,z) for x,z in profile]
center_z = 110
inner = [(x*.884,center_z+(z-center_z)*.80) for x,z in profile]
for sx in (-1,1):
    for sy in (-1,1):
        x,y = sx*630,sy*778
        def track(points, outside, width):
            return outline([(x+u,w) for u,w in points],'XZ',outside,width)
        belt = track(profile,y+66,132).cut(track(inner,y+68,136))
        add('Continuous crawler belt','belt',belt)
        for p,q in zip(profile,profile[1:]+profile[:1]):
            dx,dz = q[0]-p[0],q[1]-p[1]
            length = sqrt(dx*dx+dz*dz)
            steps = max(1,round(length/30))
            n = (dz/length,0,-dx/length)
            # The profile runs clockwise as seen in the XZ plane.
            n = tuple(-v for v in n)
            for i in range(steps):
                t = (i+.5)/steps
                pl = cq.Plane(origin=(x+p[0]+dx*t,y,p[1]+dz*t),
                              xDir=(dx/length,0,dz/length),normal=n)
                for yy in (-44,0,44):
                    shoe = cq.Workplane(pl).center(0,yy).rect(length/steps*.64,39).extrude(6).val()
                    add('Raised tread pad','tread',shoe)
        add('Crawler cheek plates','alloy',track([(u*.78,110+(w-110)*.74) for u,w in profile],y+68,10),
            track([(u*.78,110+(w-110)*.74) for u,w in profile],y-58,10))
        for u,z,r in [(-211,101,51),(-108,58,45),(0,57,46),(108,58,45),
                      (211,101,51),(0,242,64)]:
            add('Crawler running roller','titanium',tube((x+u,y-57,z),(x+u,y+57,z),r,19))
            add('Roller pin cap','light alloy',tube((x+u,y+sy*65,z),(x+u,y+sy*74,z),21))
            add('Roller retaining nut','titanium',bolt((x+u,y+sy*74,z),(0,sy,0),20))
        add('Crawler steering bearing','titanium',tube((x,y,309),(x,y,359),59))
        add('Steering spindle','light alloy',tube((x,y,351),(x,y,430),35))
        add('Upper steering collar','alloy',tube((x,y,410),(x,y,449),48,32))
        add('Suspension arm','foil',tube((sx*428,sy*465,404),(x,y,438),47))
        add('Suspension brace','titanium',tube((sx*362,sy*430,383),(x-48*sx,y,402),16))
        add('Suspension pivot flange','light alloy',tube((sx*428,sy*479,404),(sx*428,sy*510,404),60))
        for a in range(0,360,90):
            add('Steering mount bolt','light alloy',bolt((x+45*cos(a*pi/180),y+45*sin(a*pi/180),449),dia=12))

# Wing trays, support hinges and edge structure.
for sign in (-1,1):
    yc = sign*907
    poly = [(-371,yc-359),(335,yc-359),(387,yc+359),(-411,yc+359)]
    add('Side payload tray','foil shade',outline(poly,'XY',665,13))
    add('Insulated tray skin','foil',outline([(x*.98,yc+(y-yc)*.978) for x,y in poly],'XY',678,3))
    for a,b in zip(poly,poly[1:]+poly[:1]):
        add('Tray rolled edge','foil light',tube((*a,682),(*b,682),5))
    for x in (-314,305):
        add('Tray hinge bracket','alloy',box(x,sign*565,663,50,146,37))
        add('Tray hinge pin','titanium',tube((x-39,sign*601,670),(x+39,sign*601,670),16))
        add('Outrigger stiffener','alloy',tube((x,sign*469,451),(x,sign*919,667),13))
    for i in range(11):
        ya = yc-320+61*i
        add('Tray insulation seam','foil light',tube((-331,ya,683),(326,ya+9,683),1.8))

# Main vertical solar array, gimbal, hinge bar and photovoltaic cell geometry.
px = -654
add('Solar pedestal','titanium',tube((-465,85,829),(-465,85,980),61))
add('Solar slew bearing','alloy',tube((-465,85,947),(-465,85,1002),72))
add('Solar mast section','foil',box(-465,85,1417,58,58,848))
for yy in (53,117):
    add('Solar mast guide angle','foil light',box(-465,yy,1420,56,5,820))
add('Solar mast head','alloy',box(-531,85,1828,219,83,57))
add('Elevation gimbal axle','light alloy',tube((-654,16,1840),(-654,153,1840),23))
add('Solar center hinge','titanium',box(px,0,2488,55,37,1268))
for z in (1880,2140,2435,2780,3090):
    add('Panel hinge barrel','alloy',tube((px-21,0,z-27),(px-21,0,z+27),16,6))
    add('Hinge pin','light alloy',tube((px-21,0,z-34),(px-21,0,z+34),6))
for side in (-1,1):
    cy = side*401
    add('Photovoltaic leaf backsheet','graphite',box(px,cy,2490,20,770,1216))
    for yy in (cy-382,cy+382):
        add('Panel frame upright','titanium',box(px,yy,2490,32,9,1222))
    for z in (1882,3098):
        add('Panel frame cross rail','titanium',box(px,cy,z,32,770,9))
    for row in range(22):
        zz = 1912+55*row
        for col in range(12):
            yy = cy+(col-5.5)*62.5
            corners = [(yy-27,zz-24),(yy+27,zz-24),(yy+30,zz-21),
                       (yy+30,zz+21),(yy+27,zz+24),(yy-27,zz+24),
                       (yy-30,zz+21),(yy-30,zz-21)]
            add('Chamfered photovoltaic cell', 'solar dark' if (row+col)%4==0 else 'solar blue',
                outline(corners,'YZ',px+10,2.5))
            add('Solar cell busbar','copper',box(px+13.1,yy,zz,.8,56,1.2))
    for iz in (1980,2260,2540,2820,3000):
        add('Solar harness comb','titanium',box(px-19,cy,iz,16,748,13))

# Drill support frame, twin linear guides and service plumbing.
tx,ty = 604,-130
add('Sampling tower deck mount','titanium',box(567,ty,820,233,302,35))
add('Tower lower face gusset','alloy',outline([(520,442),(669,448),(669,869),(535,850)],
                                              'XZ',ty+71,142))
add('Drill tower front cover','alloy',box(700,ty-110,836,43,111,818))
for z in (457,778,1234,1634,1940):
    add('Tower rail cross member','alloy',box(tx,ty,z,108,193,38))
    for off in (-75,75):
        add('Cross member socket head','titanium',bolt((tx+56,ty+off,z),(1,0,0),15))
for off in (-62,62):
    y = ty+off
    add('Linear motion guide','light alloy',tube((tx,y,491),(tx,y,2062),19))
    add('Guide support extrusion','titanium',box(tx-29,y,1305,38,29,1565))
    add('Upper rail end cap','alloy',tube((tx,y,2020),(tx,y,2111),32))
    add('Stacked guide cap','titanium',tube((tx,y,2108),(tx,y,2172+(off>0)*41),21))
    add('Slide limit switch','titanium',box(tx+25,y,1770,38,41,53))
    add('Drive head linear bearing','alloy',tube((tx,y,1480),(tx,y,1615),31,18))
    add('Slanted tower brace','alloy',tube((403,ty+off*2.1,834),(tx-30,y,1692),12))
    add('Tower base anchor bolt','light alloy',bolt((511,ty+off*1.8,840),dia=19))
add('Drill carriage','titanium',box(tx+23,ty,1504,103,135,95))
add('Spindle mount','alloy',tube((tx+67,ty,1388),(tx+67,ty,1535),44))
add('Spindle quill','light alloy',tube((tx+67,ty,1320),(tx+67,ty,1418),28))
bitx = tx+67
add('Sampling bit shaft','titanium',tube((bitx,ty,928),(bitx,ty,1343),12))
helix = cq.Wire.makeHelix(78,385,17)
flute = cq.Workplane('XZ').center(17,0).rect(10,8).sweep(helix,isFrenet=True).val()
add('Helical sample auger','light alloy',flute.translate((bitx,ty,938)))
add('Sample cutter tip','titanium',cq.Solid.makeCone(2,18,27,cq.Vector(bitx,ty,911)))
for off in (-47,47):
    points = [(tx-43,ty+off,2030),(tx-60,ty+off,1952),(tx-67,ty+off,1370),
              (tx-90,ty+off,1230),(tx-118,ty+off,863)]
    for p,q in zip(points,points[1:]):
        add('Drill harness conduit','graphite',tube(p,q,7))

# Camera mast, head optics, radar / avionics housings and radiator fittings.
mx,my = -409,319
for bottom,top,r,c in [(835,926,47,'titanium'),(915,1113,26,'alloy'),
                       (1105,1378,17,'light alloy'),(1374,1425,26,'alloy')]:
    add('Camera mast stage',c,tube((mx,my,bottom),(mx,my,top),r))
add('Camera head housing','graphite',cq.Workplane('XY').box(67,230,63)
    .edges('|X').fillet(15).translate((mx+19,my,1185)).val())
for offset in (-84,84):
    y = my+offset
    add('Stereo camera bezel','alloy',tube((mx+52,y,1185),(mx+60,y,1185),21,12))
    add('Stereo camera glass','glass',tube((mx+52,y,1185),(mx+58,y,1185),13))
add('Stereo camera illuminator','ceramic',box(mx+55,my,1185,10,57,32))
add('Square antenna radiator','graphite',cq.Workplane('XY').box(29,223,221)
    .edges('|X').fillet(11).translate((mx-21,my,1474)).val())
add('Antenna rear mount','alloy',box(mx-41,my,1468,25,83,77))
for y in (my-88,my+88):
    for z in (1388,1560):
        add('Antenna panel fastener','light alloy',bolt((mx-36,y,z),(-1,0,0),11))
for x,y in ((352,365),(-448,-335),(318,-384)):
    add('Deck feedthrough flange','light alloy',tube((x,y,838),(x,y,857),32))
    add('Ceramic feedthrough','ceramic',cq.Solid.makeCone(26,9,51,cq.Vector(x,y,856)))
    add('Feedthrough stud','titanium',tube((x,y,905),(x,y,930),5))
for y in (-316,316):
    add('Forward instrument cradle','titanium',box(570,y,705,135,163,110))
    add('Forward instrument casing','alloy',box(618,y,782,97,137,120))
    add('Optic port bezel','titanium',tube((665,y,791),(680,y,791),35,24))
    add('Instrument window','glass',tube((666,y,791),(671,y,791),24.8))
    for off in (-40,40):
        add('Front equipment fastener','light alloy',bolt((667,y+off,818),(1,0,0),12))
    for z in range(464,647,23):
        add('Electronics heat sink fin','alloy',box(588,y,z,30,118,8))
    add('Radiator housing','titanium',box(571,y,548,21,124,205))
for y in (-395,395):
    add('Rear avionics enclosure','foil light',box(-609,y,585,89,195,181))
    for i in range(6):
        add('Avionics blanket rib','foil shade',box(-655,y-73+i*28,585,3,3,168))
for x,y in ((402,-489),(402,489),(-335,-489),(-335,489)):
    add('Deck lifting eye','titanium',tube((x-10,y,858),(x+10,y,858),21,10))
    add('Lift eye root','alloy',box(x,y,837,36,36,12))


def export():
    invalid = [name for name,_,solid in components if not solid.isValid()]
    if invalid:
        raise ValueError(f'Invalid CAD bodies: {invalid}')
    compound = cq.Compound.makeCompound([solid for _,_,solid in components])
    document = TDocStd_Document(TCollection_ExtendedString('LUPEX'))
    shape_tool = XCAFDoc_DocumentTool.ShapeTool_s(document.Main())
    color_tool = XCAFDoc_DocumentTool.ColorTool_s(document.Main())
    root = shape_tool.AddShape(compound.wrapped, False)
    TDataStd_Name.Set_s(root,TCollection_ExtendedString('LUPEX reference rover'))
    colors = {name: Quantity_Color(*rgb,Quantity_TOC_RGB) for name,rgb in palette.items()}
    for index,(name,color,solid) in enumerate(components,1):
        label = shape_tool.AddSubShape(root,solid.wrapped)
        if label.IsNull():
            raise ValueError(f'Missing subshape {index}')
        TDataStd_Name.Set_s(label,TCollection_ExtendedString(f'{name} {index:04d}'))
        color_tool.SetColor(label,colors[color],XCAFDoc_ColorGen)
    writer = STEPCAFControl_Writer()
    writer.SetColorMode(True)
    writer.SetNameMode(True)
    if not writer.Transfer(document, STEPControl_AsIs):
        raise RuntimeError('STEP transfer failed')
    filename = OUT/'LUPEX_Rover.step'
    if writer.Write(str(filename)) != IFSelect_RetDone:
        raise RuntimeError('STEP write failed')
    bbox = compound.BoundingBox()
    print(f'{len(components)} valid solids. Envelope {bbox.xlen:.0f} × {bbox.ylen:.0f} × {bbox.zlen:.0f} mm')
    mesh = {key: [[],[]] for key in palette}
    for _,color,solid in components:
        verts, faces = mesh[color]
        v,f = solid.tessellate(0.65,0.17)
        offset = len(verts)
        verts.extend(tuple(coord/1000 for coord in point.toTuple()) for point in v)
        faces.extend(tuple(i+offset for i in face) for face in f)
    (OUT/'preview_mesh.json').write_text(json.dumps({'palette':palette,'mesh':mesh}))


if __name__ == '__main__':
    export()
