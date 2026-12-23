"""Build the LUNA track prototype as a solid assembly. Dimensions in mm."""
from dataclasses import dataclass
import json
from math import acos, atan2, cos, degrees, hypot, pi, sin
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parent
PARTS = ROOT/'parts'
PALETTE = {
    'aluminum': (.64,.67,.70), 'steel': (.34,.39,.43), 'dark metal': (.13,.17,.20),
    'rubber': (.065,.072,.079), 'housing': (.095,.115,.13), 'glass': (.037,.19,.27),
    'lens': (.71,.74,.62), 'sensor': (.26,.13,.36), 'wiring': (.12,.14,.16),
    'orange': (.87,.28,.055), 'label': (.66,.72,.74),
}


@dataclass
class Definition:
    label: str
    shape: cq.Shape
    material: str


definitions = {}
groups = {}


def definition(code, label, shape, material):
    definitions[code] = Definition(label, shape, material)
    return code


def place(group, code, xyz=(0,0,0), axis=(0,0,1), angle=0, name=None):
    instances = groups.setdefault(group,[])
    instances.append(dict(code=code, xyz=xyz, axis=axis, angle=angle,
                          name=name or f'{code}_{len(instances)+1:02d}'))


def box(dx,dy,dz, x=0,y=0,z=0):
    return cq.Workplane('XY').box(dx,dy,dz).translate((x,y,z)).val()


def cylinder(radius, length, xyz=(0,0,0), axis=(0,0,1)):
    return cq.Solid.makeCylinder(radius,length,cq.Vector(*xyz),cq.Vector(*axis))


def tube(radius, bore, length, xyz=(0,0,0), axis=(0,0,1)):
    return cylinder(radius,length,xyz,axis).cut(cylinder(bore,length,xyz,axis))


def compound(*shapes):
    return cq.Compound.makeCompound(shapes)


def xz_profile(points, length, y=None):
    return cq.Workplane('XZ',origin=(0,length/2 if y is None else y,0)).polyline(points).close().extrude(length).val()


def cut_bolt_pattern(shape, points, y, depth, bore):
    return shape.cut(*(cylinder(bore,depth,(x,y,z),(0,1,0)) for x,z in points))


def rounded_box(dx,dy,dz,r):
    return cq.Workplane('XY').box(dx,dy,dz).edges('|Z').fillet(r).val()


def cable(points, radius=6):
    xyz=[cq.Vector(*p) for p in points]
    path=cq.Wire.assembleEdges([cq.Edge.makeSpline(xyz)])
    pl=cq.Plane(origin=xyz[0],normal=xyz[1]-xyz[0])
    return cq.Workplane(pl).circle(radius).sweep(cq.Workplane(obj=path),isFrenet=True).val()


# Chassis extrusions use one cross section with four T-slots and a center bore.
def extrusion(length):
    section=box(45,45,length).cut(cylinder(4.3,length+2,(0,0,-length/2-1)))
    slots=[]
    for angle in (0,90,180,270):
        neck=box(8.5,5,length+2,0,21.5)
        foot=box(16,7,length+2,0,15.5)
        for cut in (neck,foot):
            slots.append(cut.rotate((0,0,0),(0,0,1),angle))
    return section.cut(*slots)


for code,length in [('rail_1400',1400),('cross_800',800),('upright_145',145),
                    ('mast_760',760)]:
    definition(code,f'45 mm T-slot extrusion, {length} mm',extrusion(length),'aluminum')
for z in (452.5,597.5):
    for y in (-422.5,422.5):
        place('Chassis', 'rail_1400', (0,y,z),(0,1,0),90)
    for x in (-677.5,677.5):
        place('Chassis', 'cross_800', (x,0,z),(1,0,0),90)
for x in (-677.5,677.5):
    for y in (-422.5,422.5):
        place('Chassis','upright_145',(x,y,525))
for x in (-266,266):
    place('Chassis','cross_800',(x,0,565),(1,0,0),90)

deck = rounded_box(1299,797,8,16).cut(box(290,244,12))
deck = deck.cut(*(cylinder(4.8,12,(x,y,-6)) for x in (-620,-275,275,620) for y in (-371,371)))
definition('deck','Deck plate with central drill bay',deck,'steel')
place('Chassis','deck',(0,0,624))
gusset = xz_profile([(0,0),(90,0),(90,12),(13,90),(0,90)],8)
gusset=cut_bolt_pattern(gusset,[(72,9),(9,69)],-8,16,4.5)
definition('gusset','Frame gusset with two mounting holes',gusset,'aluminum')
for sx in (-1,1):
    for y in (-445,445):
        place('Chassis','gusset',(sx*590,y,468),(0,0,1),0 if sx==1 else 180)
definition('bolt_m8','M8 socket-head fastener envelope',compound(cylinder(4,17),cylinder(6.5,5,(0,0,17))),'dark metal')
for x in (-620,-275,275,620):
    for y in (-371,371):
        place('Chassis','bolt_m8',(x,y,611))
# Paired plates and pins make the articulated leg load path visible.
def leg_link(dy, dz):
    span=hypot(dy,dz)
    angle=degrees(atan2(dz,dy))
    web=box(15,span,42,0,span/2,0).rotate((0,0,0),(1,0,0),angle)
    web=web.fuse(cylinder(27,15,(-7.5,0,0),(1,0,0)),
                 cylinder(27,15,(-7.5,dy,dz),(1,0,0))).clean()
    return web.cut(cylinder(13,17,(-8.5,0,0),(1,0,0)),
                   cylinder(13,17,(-8.5,dy,dz),(1,0,0)))

definition('leg_upper_link','Upper articulated leg plate',leg_link(135,7),'aluminum')
definition('leg_lower_link','Lower articulated leg plate',leg_link(98,-134),'aluminum')
definition('leg_pivot_pin','Through-pin for the leg articulation',
           cylinder(13,149,(-74.5,0,0),(1,0,0)),'steel')
definition('leg_pivot_washer','Leg pivot thrust washer',tube(24,13,6,(0,0,0),(1,0,0)),'dark metal')
definition('coilover_body','Suspension damper barrel',cylinder(15,105),'steel')
definition('coilover_rod','Suspension damper polished piston rod',cylinder(8,68),'aluminum')
spring_helix=cq.Wire.makeHelix(14,98,23)
spring=cq.Workplane('XZ').center(23,0).circle(3.7).sweep(spring_helix,isFrenet=True).val()
definition('coilover_spring','Suspension coil spring',spring,'orange')
definition('actuator_barrel','Leg positioning actuator body',cylinder(17,90),'housing')
definition('actuator_rod','Leg positioning actuator pushrod',cylinder(8,63),'steel')
definition('leg_eye','Shock or actuator clevis end',tube(16,7,15,(-7.5,0,0),(1,0,0)),'aluminum')
definition('leg_frame_tab','Reinforced frame pivot lug',box(190,40,133),'steel')

def aim_from_z(start,end):
    vector=cq.Vector(*(b-a for a,b in zip(start,end)))
    unit=vector.normalized()
    angle=degrees(acos(max(-1,min(1,unit.z))))
    axis=(-unit.y,unit.x,0)
    return axis if hypot(*axis[:2])>.001 else (1,0,0),angle,unit

def strut(group, start, end, springed):
    axis,angle,unit=aim_from_z(start,end)
    if springed:
        place(group,'coilover_body',start,axis,angle)
        place(group,'coilover_rod',tuple(a+95*b for a,b in zip(start,unit.toTuple())),axis,angle)
        place(group,'coilover_spring',tuple(a+9*b for a,b in zip(start,unit.toTuple())),axis,angle)
    else:
        place(group,'actuator_barrel',start,axis,angle)
        place(group,'actuator_rod',tuple(a+87*b for a,b in zip(start,unit.toTuple())),axis,angle)
    place(group,'leg_eye',start)
    place(group,'leg_eye',end)

definition('pivot_collar','Outrigger clevis pivot collar',tube(34,13,23,(0,0,-11.5)),'steel')

# The continuous loop is an offset of the three roller centers.
track_nodes=[(-240,76.5),(240,76.5),(0,369)]
def offset_prism(radius,width):
    wire=cq.Workplane('XZ',origin=(0,width/2,0)).polyline(track_nodes).close().val()
    outside=max(wire.offset2D(radius,kind='arc'),key=lambda w:w.Length())
    return cq.Solid.extrudeLinear(outside,[],cq.Vector(0,-width,0))

belt=offset_prism(71.5,170).cut(offset_prism(61,172))
pads=[]
for (x,z),(xx,zz) in zip(track_nodes,track_nodes[1:]+track_nodes[:1]):
    dx,dz=xx-x,zz-z
    distance=hypot(dx,dz)
    tangent=(dx/distance,0,dz/distance)
    normal=(dz/distance,0,-dx/distance)
    count=round(distance/22)
    for i in range(count):
        u=(i+.5)/count
        anchor=(x+dx*u+70.5*normal[0],0,z+dz*u+70.5*normal[2])
        plane=cq.Plane(origin=anchor,xDir=tangent,normal=normal)
        pads.append(cq.Workplane(plane).rect(11,151).extrude(6).val())
belt=belt.fuse(*pads)
definition('belt','Triangular continuous belt with raised tread bars',belt,'rubber')
plate = offset_prism(48,10)
plate = cut_bolt_pattern(plate,track_nodes,-7,14,12.5)
plate = cut_bolt_pattern(plate,[(-105,155),(0,160),(105,155),(0,250)],-7,14,29)
for x,z in track_nodes:
    plate=cut_bolt_pattern(plate,[(x+24*cos(pi*k/2),z+24*sin(pi*k/2)) for k in range(4)],-7,14,3.4)
definition('cheek','Triangular bearing cheek plate with relief holes',plate,'aluminum')
definition('road_roller','Road roller with axle bore',tube(60,12,90,(0,-45,0),(0,1,0)),'dark metal')
definition('roller_hub','Machined roller hub collar',tube(26,12,11,(0,-5.5,0),(0,1,0)),'aluminum')
definition('axle','12 mm through axle',cylinder(12,147,(0,-73.5,0),(0,1,0)),'steel')
definition('axle_retainer','Hex axle retainer',cq.Workplane('XZ',origin=(0,5,0)).polygon(6,31).extrude(10).val(),'dark metal')
tooth_profile=[]
for k in range(18):
    for u,r in ((-.42,52),(-.25,60.6),(.25,60.6),(.42,52)):
        a=2*pi*(k+u)/18
        tooth_profile.append((r*cos(a),r*sin(a)))
sprocket=cut_bolt_pattern(xz_profile(tooth_profile,34),[(0,0)],-18,36,12)
sprocket=cut_bolt_pattern(sprocket,[(31*cos(k*pi/3),31*sin(k*pi/3)) for k in range(6)],-18,36,4)
definition('drive_sprocket','18-tooth upper drive sprocket envelope',sprocket,'steel')
definition('drive_motor','Drive geared motor envelope',cylinder(30,113,(0,-56.5,0),(0,1,0)),'housing')
definition('motor_flange','Drive motor gearhead and mounting flange',
           cut_bolt_pattern(xz_profile([(-37,-37),(37,-37),(37,37),(-37,37)],16),
                           [(x,z) for x in (-26,26) for z in (-26,26)],-9,18,4),'aluminum')
definition('encoder','Drive encoder cap',cylinder(24,21,(0,-10.5,0),(0,1,0)),'dark metal')
def capsule(radius, center_gap, width):
    core=box(2*radius,width,center_gap,0,0,center_gap/2)
    return core.fuse(cylinder(radius,width,(0,-width/2,0),(0,1,0)),
                     cylinder(radius,width,(0,-width/2,center_gap),(0,1,0))).clean()

definition('timing_pulley','Upper and lower timing pulley envelope',
           tube(27.5,12,18,(0,-9,0),(0,1,0)),'steel')
definition('timing_belt','Secondary synchronous drive belt envelope',
           capsule(32,141,19).cut(capsule(27.8,141,21)),'rubber')
cover = cut_bolt_pattern(capsule(41,141,3),[(0,141)],-3,6,13)
definition('timing_cover','Removable timing-belt cover',
           cut_bolt_pattern(cover,[(x,z) for x in (-34,34) for z in (0,141)],-3,6,2.7),'dark metal')
riser = capsule(40,141,10)
riser = cut_bolt_pattern(riser,[(0,0),(0,141)],-6,12,13)
definition('top_motor_riser','Top-motor riser with upper and lower shaft bores',riser,'aluminum')
definition('drive_jackshaft','Drive jackshaft extension from top sprocket',cylinder(12,146,(0,-70,0),(0,1,0)),'steel')
definition('motor_output_shaft','Top motor output shaft',cylinder(12,37,(0,-18.5,0),(0,1,0)),'steel')
definition('motor_standoff','Timing drive riser spacer',tube(9,4.2,21,(0,-10.5,0),(0,1,0)),'aluminum')
definition('top_motor_lead','Top-drive motor cable loop',
           cable([(0,0,0),(7,27,6),(29,48,41),(48,38,83),(81,6,86)],5),'orange')

for sx in (1,-1):
    for sy in (1,-1):
        group=('Front' if sx==1 else 'Rear')+('_Left_Track' if sy==1 else '_Right_Track')
        cx,cy=sx*525,sy*680
        def local(code, x=0,y=0,z=0,name=None):
            place(group,code,(cx+sy*x,cy+sy*y,z),(0,0,1),0 if sy==1 else 180,name)
        local('belt')
        for y in (-54,54):
            local('cheek',y=y)
        for x,z in track_nodes[:2]:
            local('axle',x=x,z=z)
            for y in (-65,65):
                local('roller_hub',x=x,y=y,z=z)
            for y in (-76,76):
                local('axle_retainer',x=x,y=y,z=z)
        local('roller_hub',y=-65,z=369)
        for x in (-240,240):
            local('road_roller',x=x,z=76.5)
        local('drive_sprocket',z=369)
        local('top_motor_riser',y=64,z=369)
        local('drive_jackshaft',z=369)
        local('timing_belt',y=68,z=369)
        for z in (369,510):
            local('timing_pulley',y=68,z=z)
        local('timing_cover',y=82,z=369)
        local('drive_motor',y=-14,z=510,name='Top_mount_motor')
        local('motor_flange',y=50.5,z=510)
        local('motor_output_shaft',y=59,z=510)
        for x in (-28,28):
            local('motor_standoff',x=x,y=58,z=537)
        local('encoder',y=-81,z=510)
        local('top_motor_lead',x=15,y=-86,z=538)

        group_leg=group.replace('_Track','_Leg')
        turn=0 if sy==1 else 180
        place('Chassis','leg_frame_tab',(cx,sy*440,577))
        for xoffset in (-59,59):
            place(group_leg,'leg_upper_link',(cx+xoffset,sy*447,553),(0,0,1),turn)
            place(group_leg,'leg_lower_link',(cx+xoffset,sy*582,560),(0,0,1),turn)
        for y,z in ((447,553),(582,560),(680,426)):
            place(group_leg,'leg_pivot_pin',(cx,sy*y,z))
            for xoffset in (-76,70):
                place(group_leg,'leg_pivot_washer',(cx+xoffset,sy*y,z))
        place(group_leg,'pivot_collar',(cx,sy*680,426))
        strut(group_leg,(cx+sy*79,sy*582,560),(cx+sy*79,sy*448,652),True)
        strut(group_leg,(cx-sy*79,sy*582,560),(cx-sy*79,sy*457,642),False)


# Payload: split deck enclosures preserve the central opening.
definition('battery_box','Battery enclosure with radiused corners',rounded_box(390,408,139,16),'housing')
definition('battery_lid','Removable battery enclosure lid',rounded_box(399,417,12,16),'aluminum')
place('Power_and_Control','battery_box',(343,0,699))
place('Power_and_Control','battery_lid',(343,0,774))
for x in (167,519):
    for y in (-186,186):
        place('Power_and_Control','bolt_m8',(x,y,757))
definition('controller_box','Control electronics enclosure',rounded_box(322,380,104,11),'housing')
definition('controller_lid','Removable controller cover',rounded_box(330,388,9,11),'aluminum')
place('Power_and_Control','controller_box',(-360,0,681))
place('Power_and_Control','controller_lid',(-360,0,737))
definition('imu_case','IMU enclosure and mount',rounded_box(74,58,23,5),'steel')
place('Power_and_Control','imu_case',(-297,-138,753))
definition('gland','M20 style cable gland envelope',compound(
    cylinder(10,20),cq.Workplane('XY').polygon(6,27).extrude(7).val()),'dark metal')
for y in (-123,-69,69,123):
    place('Power_and_Control','gland',(148,y,694),(0,1,0),-90)
definition('antenna','Radio antenna and base mount',compound(
    cylinder(7,210),cylinder(11,19,(0,0,-9))), 'housing')
place('Power_and_Control','antenna',(-609,-310,633))
definition('battery_cable_pair','Pair of deck power cables',compound(
    cable([(0,0,0),(-45,12,-10),(-70,62,-28),(-115,104,-30),(-149,127,-11)],7),
    cable([(0,20,0),(-50,30,-10),(-81,79,-28),(-126,126,-29),(-149,147,-12)],7)),
    'orange')
place('Power_and_Control','battery_cable_pair',(148,-124,701))

# Forward mast and the two specified camera locations.
place('Perception','mast_760',(600,0,1008))
definition('mast_base','Mast base flange with four corner holes',
           rounded_box(121,126,12,10).cut(*(cylinder(5,14,(x,y,-7)) for x in (-43,43) for y in (-44,44))),'aluminum')
place('Perception','mast_base',(600,0,632))
definition('lidar_extension','Mast extension and two flange shoulders',compound(
    cylinder(25,204), cylinder(36,11), cylinder(36,11,(0,0,193))),'aluminum')
place('Perception','lidar_extension',(600,0,1388))
definition('lidar_glass','360 degree LiDAR optical window',cylinder(60,103),'glass')
definition('lidar_endcap','LiDAR upper/lower end cap',cylinder(62,25),'aluminum')
place('Perception','lidar_endcap',(600,0,1593))
place('Perception','lidar_glass',(600,0,1618))
place('Perception','lidar_endcap',(600,0,1721))
definition('camera_bracket','Perception crossbar and camera support',box(62,547,24),'aluminum')
place('Perception','camera_bracket',(625,0,1237))
definition('front_camera_case','Front stereo depth camera housing',
           cq.Workplane('XY').box(37,162,50).edges('|X').fillet(13).val(),'housing')
place('Perception','front_camera_case',(674,0,1273))
definition('camera_lens','Round optical window and ring',compound(
    cylinder(14,2),tube(16,14,4)), 'glass')
for y in (-54,0,54):
    place('Perception','camera_lens',(692,y,1273),(0,1,0),90)
definition('headlight_case','Headlight housing with rounded edges',
           cq.Workplane('XY').box(53,73,64).edges('|X').fillet(9).val(),'housing')
definition('headlight_lens','Headlight lens face',
           cq.Workplane('XY').box(4,61,51).edges('|X').fillet(8).val(),'lens')
for y in (-216,216):
    place('Perception','headlight_case',(657,y,1281))
    place('Perception','headlight_lens',(685,y,1281))
definition('rear_camera_case','Rear RGB camera housing',
           cq.Workplane('XY').box(42,93,56).edges('|X').fillet(10).val(),'housing')
place('Perception','rear_camera_case',(-699,0,500))
place('Perception','camera_lens',(-720,0,503),(0,1,0),-90)
definition('tof_case','Cliff ToF module and protective bracket',rounded_box(39,35,21,4),'housing')
definition('tof_window','ToF optical window',rounded_box(19,14,3,2),'sensor')
for x in (-675,675):
    for y in (-405,405):
        place('Perception','tof_case',(x,y,404))
        place('Perception','tof_window',(x,y,392))
definition('mast_harness','Front mast cable loom',cable([(0,0,0),(-37,7,78),(-71,24,181),
    (-75,30,381),(-65,22,580),(2,7,643)],7),'wiring')
place('Perception','mast_harness',(597,-42,634))

# Center-mounted sampling tower and geometrically continuous auger.
definition('drill_upright','Center drill tower upright, 680 mm',extrusion(680),'aluminum')
for y in (-153,153):
    place('Center_Drill','drill_upright',(0,y,970))
definition('tower_foot','Tower floor mounting plate',rounded_box(160,87,12,10).cut(
    *(cylinder(5,14,(x,y,-7)) for x in (-57,57) for y in (-31,31))),'aluminum')
for y in (-153,153):
    place('Center_Drill','tower_foot',(0,y,634))
definition('tower_top','Tower bridge with center drive opening',
    rounded_box(158,371,18,14).cut(cylinder(43,20,(0,0,-10))),'aluminum')
place('Center_Drill','tower_top',(0,0,1314))
definition('linear_guide','Hardened linear guide rod',cylinder(12,626),'steel')
for y in (-113,113):
    place('Center_Drill','linear_guide',(0,y,678))
definition('lead_screw','Drill feed screw with simplified thread envelope',compound(
    cylinder(8,584),cylinder(6,33,(0,0,584))), 'steel')
place('Center_Drill','lead_screw',(-56,0,712))
definition('feed_motor','Vertical feed motor envelope',compound(
    rounded_box(69,69,98,7).translate((0,0,49)), cylinder(6,28,(0,0,-28))), 'housing')
place('Center_Drill','feed_motor',(-56,0,1323))
definition('drill_carriage','Drill carriage with guide bores',
    rounded_box(126,263,38,10).cut(*(cylinder(12.5,40,(0,y,-20)) for y in (-113,113))), 'aluminum')
place('Center_Drill','drill_carriage',(0,0,1047))
definition('spindle_motor','Drill spindle motor and flange',compound(
    cylinder(46,171),cylinder(55,13),cylinder(24,35,(0,0,-35))), 'housing')
place('Center_Drill','spindle_motor',(0,0,1067))
definition('drill_chuck','Drill chuck and spindle adaptor',compound(
    cylinder(29,47),cq.Solid.makeCone(27,17,24,cq.Vector(0,0,-24))), 'steel')
place('Center_Drill','drill_chuck',(0,0,979))
definition('auger_shaft','Replaceable auger shaft and pointed cutter',compound(
    cylinder(14,451),cq.Solid.makeCone(1,18,32,cq.Vector(0,0,-32))), 'steel')
place('Center_Drill','auger_shaft',(0,0,535))
helix=cq.Wire.makeHelix(86,418,25)
flight=cq.Workplane('XZ').center(25,0).rect(25,7).sweep(helix,isFrenet=True).val()
definition('auger_flight','Helical auger flight',flight,'dark metal')
place('Center_Drill','auger_flight',(0,0,549))
definition('drill_loom','Drill motor harness loop',cable(
    [(0,0,0),(-55,16,45),(-75,40,8),(-65,54,-138),(-57,60,-323),(-64,19,-526)],7),'wiring')
place('Center_Drill','drill_loom',(-31,64,1237))

# Exterior sample handling, hinged solar leaves, thermal panels and instruments.
definition('sample_collar','Annular drill sample intake collar',tube(61,46,18),'aluminum')
place('Sample_Handling','sample_collar',(0,0,628))
chute_start=(0,-49,637)
chute_end=(-58,-239,578)
chute_axis, chute_angle, chute_direction=aim_from_z(chute_start,chute_end)
chute_len=hypot(*(b-a for a,b in zip(chute_start,chute_end)))
definition('sample_chute','Removable regolith transfer chute',tube(23,19,chute_len),'steel')
place('Sample_Handling','sample_chute',chute_start,chute_axis,chute_angle)
drawer_shell=rounded_box(126,126,71,8).cut(box(108,108,66,0,0,9))
definition('drawer_shell','Sample drawer receiver housing',drawer_shell,'housing')
definition('drawer_front','Sample drawer faceplate with grip',
    compound(box(117,8,64),box(68,15,12,0,-10,0)),'aluminum')
definition('regolith_cup','Removable regolith sample cup',
    cylinder(32,46).cut(cylinder(28,44,(0,0,5))),'steel')
place('Sample_Handling','drawer_shell',(-58,-247,544))
place('Sample_Handling','drawer_front',(-58,-313,547))
place('Sample_Handling','regolith_cup',(-58,-247,518))

definition('science_case','Sealed science instrument bay envelope',rounded_box(169,148,116,12),'housing')
definition('science_cap','Science instrument removable cover',rounded_box(173,151,8,12),'aluminum')
definition('science_window','Science enclosure inspection port',compound(
    tube(24,18,7),cylinder(18,4)),'glass')
place('Science_and_Thermal','science_case',(-273,-284,686))
place('Science_and_Thermal','science_cap',(-273,-284,747))
place('Science_and_Thermal','science_window',(-273,-359,703),(1,0,0),90)
definition('thermal_panel','Finned passive radiator plate',
    box(227,8,93).fuse(*(box(222,22,3,0,-13,z) for z in range(-39,40,10))).clean(),'steel')
place('Science_and_Thermal','thermal_panel',(-433,-197,680))
place('Science_and_Thermal','thermal_panel',(345,212,700),(0,0,1),180)
definition('thermal_spreader','Under-deck equipment heat spreader',box(289,221,12),'aluminum')
place('Science_and_Thermal','thermal_spreader',(350,0,611))

# Panel pivots shown at a shallow, partially deployed angle to expose the hinge.
leaf_length=192
def solar_frame():
    frame=box(leaf_length,463,15,leaf_length/2,0,-6)
    rails=[box(leaf_length,9,12,leaf_length/2,y,4) for y in (-228,228)]
    rails += [box(9,463,12,x,0,4) for x in (4,leaf_length-4)]
    return frame.fuse(*rails).clean()

definition('solar_frame','Hinged solar leaf and backsheet',solar_frame(),'aluminum')
definition('solar_cells','Solar leaf photovoltaic cell field',compound(
    *(box(31,48,2,x,y,4) for x in (25,60,95,130,165)
      for y in (-193,-138,-83,-28,27,82,137,192))),'glass')
definition('solar_hinge','Solar hinge barrel and mounting saddle',compound(
    tube(13,5,32,(0,-16,0),(0,1,0)),box(38,36,9,0,0,-12)),'steel')
definition('solar_pin','Solar deployment hinge pin',cylinder(5,52,(0,-26,0),(0,1,0)),'dark metal')
definition('solar_support','Rear-deck solar support stanchion',tube(17,8,215),'aluminum')
hinge=(-628,0,849)
for y in (-191,191):
    place('Solar_Deployment','solar_support',(hinge[0],y,630))
    place('Solar_Deployment','solar_hinge',(hinge[0],y,hinge[2]))
    place('Solar_Deployment','solar_pin',(hinge[0],y,hinge[2]))
for code in ('solar_frame','solar_cells'):
    place('Solar_Deployment',code,hinge,(0,1,0),-18)
knuckle=(hinge[0]+leaf_length*cos(18*pi/180),0,hinge[2]+leaf_length*sin(18*pi/180))
for y in (-191,191):
    place('Solar_Deployment','solar_hinge',(knuckle[0],y,knuckle[2]))
    place('Solar_Deployment','solar_pin',(knuckle[0],y,knuckle[2]))
for code in ('solar_frame','solar_cells'):
    place('Solar_Deployment',code,knuckle,(0,1,0),-9)
definition('solar_latch','Solar leaf restraint latch',compound(box(31,25,10),box(7,25,21,12,0,13)),'dark metal')
for y in (-201,201):
    place('Solar_Deployment','solar_latch',(-254,y,916))


def export():
    PARTS.mkdir(exist_ok=True)
    root=cq.Assembly(name='LUNA_Tracked_Prototype')
    envelope=[]
    for group,instances in groups.items():
        sub=cq.Assembly(name=group)
        for entry in instances:
            part=definitions[entry['code']]
            loc=cq.Location(cq.Vector(*entry['xyz']),cq.Vector(*entry['axis']),entry['angle'])
            sub.add(part.shape,loc=loc,name=entry['name'],color=cq.Color(*PALETTE[part.material]))
            envelope.append(part.shape.moved(loc))
        root.add(sub)
    model=cq.Compound.makeCompound(envelope)
    bbox=model.BoundingBox()
    files={}
    for code,part in definitions.items():
        if not part.shape.isValid() or not part.shape.Solids():
            raise ValueError(f'Invalid solid geometry in {code}')
        path=PARTS/(code+'.step')
        cq.exporters.export(part.shape,str(path))
        files[code]=dict(label=part.label,file=str(path.relative_to(ROOT)),
                         material=part.material,solids=len(part.shape.Solids()))
    root.export(str(ROOT/'LUNA_Tracked_Prototype.step'))
    manifest=dict(parts=files,groups=groups,palette=PALETTE,
                  envelope=[bbox.xlen,bbox.ylen,bbox.zlen],
                  instance_count=sum(len(x) for x in groups.values()))
    (ROOT/'assembly_manifest.json').write_text(json.dumps(manifest,indent=2))
    print(f"STEP assembly: {len(groups)} subassemblies, {manifest['instance_count']} occurrences, {len(files)} part definitions.")
    print(f'Bounding box [mm]: {bbox.xlen:.1f} × {bbox.ylen:.1f} × {bbox.zlen:.1f}')
    mesh={key:[[],[]] for key in PALETTE}
    tessellations={code:part.shape.tessellate(.68,.21) for code,part in definitions.items()}
    for instances in groups.values():
        for entry in instances:
            code=entry['code']
            loc=cq.Location(cq.Vector(*entry['xyz']),cq.Vector(*entry['axis']),entry['angle'])
            transform=cq.Matrix(loc.wrapped.Transformation())
            verts,tris=tessellations[code]
            vv,ff=mesh[definitions[code].material]
            offset=len(vv)
            vv.extend(tuple(p/1000 for p in v.transform(transform).toTuple()) for v in verts)
            ff.extend(tuple(t+offset for t in tri) for tri in tris)
    (ROOT/'preview_mesh.json').write_text(json.dumps({'palette':PALETTE,'mesh':mesh}))

if __name__=='__main__':
    export()
