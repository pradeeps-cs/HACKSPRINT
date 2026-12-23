// ============================================================================
//  STM8S Pixel board (4x WS2812B) - SLIM enclosure, v2: tactile switch holder + 5 mm cable hole in the base
//  Generated from the gerber files STM8S_Pixel-rounded (KiCad 8.0.7)
//
//  - No cutouts anywhere: the whole lid top is a 0.4 mm diffuser skin
//  - Diffuser height is set by DIFF_H (total PCB-top -> top of skin, 12 mm); the 4 hold-down posts under the lid follow it
//  - The lid is a cap whose skirt slides over the base wall (press fit)
//  - NEW: on the bottom wall of the BASE there is a 5 mm hole for the power cable and a pocket for one
//    5.5 x 5.5 mm tactile switch (pressed from outside with a printed pusher pin). Both sit in the
//    space UNDER the PCB, so wires are soldered to the board pads from below. The lid is unchanged.
//  - The PCB sits on 4 standoffs (locating pins in the 3.2 mm holes) and is held
//    down by 4 posts under the lid, so no screws are needed
//
//  Coordinates: X/Y in mm relative to the PCB centre, seen from the TOP of the
//  board (same view as the top silkscreen). Z = 0 is the TOP surface of the PCB.
//
//  Render one part:   openscad -D 'part="base"' -o base.stl pixel_slim.scad
//  part = "base" | "lid" | "pusher" | "pusher_asm" | "assembly" | "ghost" | "lid_asm" | "fitcheck_lid" | "fitcheck_tall" | "fitcheck_base" | "lid_vs_base"
// ============================================================================

part = "assembly";
SEC_X = -4;            // x position of the preview cross-section


// ---- Board outline (exact, from Edge_Cuts) ----------------------------------
PIXEL_OUTLINE = [
[-15.760,20.016],
[15.734,20.010],
[16.130,19.916],
[16.521,19.803],
[16.907,19.672],
[17.286,19.522],
[17.657,19.355],
[18.020,19.169],
[18.373,18.967],
[18.716,18.748],
[19.049,18.513],
[19.370,18.262],
[19.678,17.996],
[19.974,17.716],
[20.255,17.422],
[20.523,17.115],
[20.775,16.795],
[21.012,16.464],
[21.232,16.121],
[21.436,15.769],
[21.623,15.407],
[21.793,15.037],
[21.944,14.659],
[22.077,14.274],
[22.192,13.883],
[22.288,13.487],
[22.365,13.087],
[22.422,12.684],
[22.461,12.279],
[22.479,11.872],
[22.479,11.465],
[22.459,11.058],
[22.490,-13.281],
[22.396,-13.677],
[22.283,-14.068],
[22.152,-14.454],
[22.002,-14.833],
[21.835,-15.204],
[21.649,-15.567],
[21.447,-15.920],
[21.228,-16.263],
[20.993,-16.596],
[20.742,-16.917],
[20.476,-17.225],
[20.196,-17.521],
[19.902,-17.802],
[19.595,-18.070],
[19.275,-18.322],
[18.944,-18.559],
[18.601,-18.779],
[18.249,-18.983],
[17.887,-19.170],
[17.517,-19.340],
[17.139,-19.491],
[16.754,-19.624],
[16.363,-19.739],
[15.967,-19.835],
[15.567,-19.912],
[15.164,-19.969],
[14.759,-20.008],
[14.352,-20.026],
[13.945,-20.026],
[13.538,-20.006],
[-13.538,-20.016],
[-13.945,-20.036],
[-14.352,-20.036],
[-14.759,-20.018],
[-15.164,-19.979],
[-15.567,-19.922],
[-15.967,-19.845],
[-16.363,-19.749],
[-16.754,-19.634],
[-17.139,-19.501],
[-17.517,-19.350],
[-17.887,-19.180],
[-18.249,-18.993],
[-18.601,-18.789],
[-18.944,-18.569],
[-19.275,-18.332],
[-19.595,-18.080],
[-19.902,-17.812],
[-20.196,-17.531],
[-20.476,-17.235],
[-20.742,-16.927],
[-20.993,-16.606],
[-21.228,-16.273],
[-21.447,-15.930],
[-21.649,-15.577],
[-21.835,-15.214],
[-22.002,-14.843],
[-22.152,-14.464],
[-22.283,-14.078],
[-22.396,-13.687],
[-22.490,-13.291],
[-22.485,11.064],
[-22.505,11.471],
[-22.506,11.878],
[-22.487,12.285],
[-22.449,12.690],
[-22.391,13.093],
[-22.314,13.493],
[-22.218,13.889],
[-22.104,14.280],
[-21.971,14.665],
[-21.819,15.043],
[-21.650,15.413],
[-21.463,15.775],
[-21.259,16.127],
[-21.038,16.470],
[-20.801,16.801],
[-20.549,17.121],
[-20.282,17.428],
[-20.000,17.722],
[-19.705,18.002],
[-19.396,18.268],
[-19.075,18.519],
[-18.743,18.754],
[-18.399,18.973],
[-18.046,19.175],
[-17.683,19.360],
[-17.312,19.528],
[-16.933,19.678],
[-16.548,19.809],
[-16.157,19.922]
];

module board2d() { polygon(PIXEL_OUTLINE); }

// ---- PCB / enclosure --------------------------------------------------------
PCB_T     = 1.6;
CLR       = 0.5;        // clearance PCB <-> wall
WALL      = 3.0;        // overall wall thickness (base lower wall)
SKIRT_T   = 1.4;        // lid skirt thickness
TOL       = 0.10;       // fit clearance lid skirt <-> base upper wall (tune for your printer)
RIB       = 0.25;       // crush ribs on the base upper wall (friction fit); 0 = off
FLOOR     = 2.0;
STANDOFF  = 6.5;        // PCB underside -> floor: room for the cable hole, switch and wires
SK        = 2.0;        // how far the lid skirt reaches below the PCB top plane (base shoulder)
LED_H     = 1.6;        // WS2812B height
LED_GAP   = 0.4;        // gap between LED tops and the diffuser skin
SKIN      = 0.4;        // lid top = diffuser skin
DIFF_H    = 12.0;       // TOTAL diffuser height: PCB top plane -> top of the diffuser skin (was 2.4 mm)
H_CAV     = DIFF_H - SKIN;     // PCB top -> underside of the lid skin   (11.6 mm). The 4 hold-down posts follow this value.
ZTOP      = 0.8;        // base wall top above the PCB top plane


// ---- Tactile switch (front/bottom wall, -Y) and cable hole (back wall, +Y) -
BOT_Y     = -20.02;                      // board edge on the front side
TOP_Y     =  20.02;                      // board edge on the back side
Y_IN      = BOT_Y - CLR;                 // front wall: inner face
Y_OUT     = BOT_Y - CLR - WALL;          //             outer face
YB_IN     = TOP_Y + CLR;                 // back wall:  inner face
YB_OUT    = TOP_Y + CLR + WALL;          //             outer face
FLOOR_TOP = -PCB_T - STANDOFF;           // top of the base floor

// Tactile switch 6 x 6 x 7 mm, lying on its side, plunger pointing out through the front wall
SW_X      = 0.0;                         // centred on the front wall
HOLE_Z    = FLOOR_TOP + 0.6 + 2.5;       // centre height of the switch (unchanged, -5.0)
SW_W      = 6.0;                         // width along the wall
SW_Z      = 6.0;                         // height
SW_T      = 3.5;                         // body length along the plunger axis                    VERIFY split
SW_ACT    = 3.5;                         // plunger length (body + plunger = 7 mm overall)         VERIFY split
SW_PLUNGER_D = 3.5;
SW_POCKET_W  = 7.0;                      // inner width of the pocket (leaves room for the pin legs)
SW_HOLE_D = 4.0;                         // pusher hole through the wall
RIBW      = 1.2;                         // pocket rib thickness
PUSH_STEM = 3.6;  PUSH_FL = 6.0;  PUSH_FL_T = 0.8;  PUSH_OUT = 0.6;   // pusher pin
SW_TIP_GAP = 1.1;                        // wall inner face -> plunger tip (flange 0.8 + 0.3 travel)

// Power-cable hole, BACK wall (+Y)
CABLE_X   = 9.0;                         // in line with the V/SW/G pads, the cable runs straight under the PCB
CABLE_D   = 3.6;
CABLE_Z   = FLOOR_TOP + 0.5 + CABLE_D/2; // resting just above the floor

// ---- Mounting holes (3.2 mm, 5.7 mm pads) -----------------------------------
MOUNT     = [[-17.37, 15.35], [-17.21, -15.22], [17.62, 15.15], [17.69, -14.90]];
SO_OD     = 6.4;        // base standoff
PIN_D     = 3.0;        // locating pin through the PCB hole
TUBE_OD   = 5.6;        // lid post pressing on the pad ring

// ---- Parts (only used for the fit check) -------------------------------------
LEDS      = [[-17.91, 0.0], [-0.02, 14.27], [-0.02, -14.27], [17.92, 0.0]];   // D1 left, D2 top, D3 bottom, D4 right
J1_PINS   = [-2.61, -0.07, 2.47, 5.01];   J1_Y = 6.84;       // 4-pin SWIM header
HDR3_PINS = [6.32, 8.86, 11.40];          HDR3_Y = -17.97;   // V / SW / G header
C8        = [9.40, -9.16];  C8_D = 8.4;  C8_H = 12.0;        // electrolytic capacitor

$fn = 48;
EPS = 0.01;
module poly_off(r, h) { linear_extrude(height = h) offset(r = r) board2d(); }

// ---------------------------------------------------------------- BASE ------
module base() {
    z0 = -PCB_T - STANDOFF - FLOOR;
    difference() {
        union() {
            translate([0,0,z0]) poly_off(CLR + WALL, -SK - z0);                            // lower wall
            translate([0,0,-SK - EPS]) poly_off(CLR + WALL - SKIRT_T, SK + ZTOP + EPS);    // upper wall (lid slides over it)
        }
        translate([0,0,z0 + FLOOR]) poly_off(CLR, -z0 + ZTOP + 1);                          // cavity
        // pusher hole (front wall) and power-cable hole (back wall)
        translate([SW_X,    Y_IN + 1,  HOLE_Z])  rotate([90,0,0])  cylinder(d = SW_HOLE_D, h = WALL + 2);
        translate([CABLE_X, YB_IN - 1, CABLE_Z]) rotate([-90,0,0]) cylinder(d = CABLE_D, h = WALL + 2);
    }
    switch_pocket();
    // PCB standoffs with locating pins
    for (p = MOUNT) {
        translate([p[0], p[1], z0 + FLOOR - EPS]) cylinder(d = SO_OD, h = STANDOFF + EPS);
        translate([p[0], p[1], -PCB_T - EPS])     cylinder(d = PIN_D, h = PCB_T - 0.4 + EPS);
    }
    // crush ribs for the friction fit (8 short ribs on the outer face of the upper wall)
    if (RIB > 0) intersection() {
        translate([0,0,-SK + 0.4]) difference() {
            poly_off(CLR + WALL - SKIRT_T + RIB, SK + ZTOP - 0.8);
            translate([0,0,-1]) poly_off(CLR + WALL - SKIRT_T - 0.2, SK + 2);
        }
        union() {
            for (x = [-12, 12], s = [-1, 1]) translate([x - 4, s > 0 ? 14 : -30, -10]) cube([8, 16, 20]);
            for (y = [-8, 8],  s = [-1, 1]) translate([s > 0 ? 14 : -30, y - 4, -10]) cube([16, 8, 20]);
        }
    }
}

module switch_pocket() {
    y_tip  = Y_IN + SW_TIP_GAP;                  // plunger tip (measured inward = +Y)
    y_back = y_tip + SW_ACT + SW_T + 0.2;        // stop behind the switch body
    wx     = SW_POCKET_W/2;                      // half inner width
    top    = -PCB_T - 0.6;                       // ribs stop 0.6 mm under the PCB
    ped    = max(0.01, (HOLE_Z - SW_Z/2 - 0.1) - FLOOR_TOP);
    // pedestal lifts the switch to the hole height
    translate([SW_X - wx, Y_IN - 0.2, FLOOR_TOP - EPS]) cube([2*wx, y_back - Y_IN + 0.2, ped + EPS]);
    // side ribs
    for (sx = [-1, 1]) translate([SW_X + (sx > 0 ? wx : -wx - RIBW), Y_IN - 0.2, FLOOR_TOP - EPS])
        cube([RIBW, y_back - Y_IN + 0.2 + RIBW, top - FLOOR_TOP + EPS]);
    // centre back stop only (the pin legs run along the sides and stay free)
    translate([SW_X - 1.5, y_back, FLOOR_TOP - EPS]) cube([3.0, RIBW, top - FLOOR_TOP + EPS]);
}

// pusher pin: printed separately, stands on its flange
module pusher() {
    cylinder(d = PUSH_FL, h = PUSH_FL_T);
    translate([0,0,PUSH_FL_T - EPS]) cylinder(d = PUSH_STEM, h = WALL + PUSH_OUT + EPS);
}

// ----------------------------------------------------------------- LID ------
module lid() {
    TOT = SK + H_CAV + SKIN;
    difference() {
        translate([0,0,-SK]) poly_off(CLR + WALL, TOT);
        translate([0,0,-SK - 1]) poly_off(CLR + WALL - SKIRT_T + TOL, SK + 1 + H_CAV);      // inside; top skin stays
    }
    for (p = MOUNT) translate([p[0], p[1], 0]) cylinder(d = TUBE_OD, h = H_CAV + EPS);       // hold-down posts
}

// -------------------------------------------------------------- GHOST PCB ---
module ghost(tall = false) {
    translate([0,0,-PCB_T]) difference() {
        linear_extrude(height = PCB_T) board2d();
        for (p = MOUNT) translate([p[0], p[1], -1]) cylinder(d = 3.2, h = PCB_T + 2);
    }
    for (p = LEDS) translate([p[0] - 2.5, p[1] - 2.5, 0]) cube([5, 5, LED_H]);   // WS2812B
    translate([-4.5, -1.2, 0]) cube([9, 7, 1.2]);                                  // MCU (TSSOP-20) and small SMD parts
    // tactile switch (envelope) and the power cable running under the PCB to the V/G pads
    translate([SW_X - SW_W/2, Y_IN + SW_TIP_GAP + SW_ACT, HOLE_Z - SW_Z/2]) cube([SW_W, SW_T, SW_Z]);
    translate([SW_X, Y_IN + SW_TIP_GAP, HOLE_Z]) rotate([-90,0,0]) cylinder(d = SW_PLUNGER_D, h = SW_ACT + EPS);
    translate([CABLE_X, YB_OUT + 6, CABLE_Z]) rotate([90,0,0]) cylinder(d = CABLE_D - 0.2, h = (YB_OUT + 6) + 17.0);
    if (tall) {
        translate([C8[0], C8[1], 0]) cylinder(d = C8_D, h = C8_H);                 // C8 electrolytic
        translate([J1_PINS[0] - 1.27, J1_Y - 1.27, 0]) cube([10.16, 2.54, 8.5]);   // J1 pin header
        translate([HDR3_PINS[0] - 1.27, HDR3_Y - 1.27, 0]) cube([7.62, 2.54, 8.5]); // V/SW/G pin header
    }
}
module tall_only() {
    translate([C8[0], C8[1], 0]) cylinder(d = C8_D, h = C8_H);
    translate([J1_PINS[0] - 1.27, J1_Y - 1.27, 0]) cube([10.16, 2.54, 8.5]);
    translate([HDR3_PINS[0] - 1.27, HDR3_Y - 1.27, 0]) cube([7.62, 2.54, 8.5]);
}

// -------------------------------------------------------------- OUTPUT ------
if (part == "base")          base();
else if (part == "lid")      translate([0,0,H_CAV + SKIN]) rotate([180,0,0]) lid();   // printed face-down
else if (part == "ghost")    ghost();
else if (part == "pusher")   pusher();
else if (part == "pusher_asm") translate([SW_X, Y_IN + PUSH_FL_T, HOLE_Z]) rotate([90,0,0]) pusher();
else if (part == "lid_asm")  lid();
else if (part == "fitcheck_lid")  intersection() { ghost(); lid(); }
else if (part == "fitcheck_tall") intersection() { tall_only(); lid(); }
else if (part == "fitcheck_base") intersection() { ghost(); base(); }
else if (part == "pusher_vs_base") intersection() { translate([SW_X, Y_IN + PUSH_FL_T, HOLE_Z]) rotate([90,0,0]) pusher(); base(); }
else if (part == "pusher_vs_ghost") intersection() { translate([SW_X, Y_IN + PUSH_FL_T, HOLE_Z]) rotate([90,0,0]) pusher(); ghost(); }
else if (part == "sec_base") difference() { base(); translate([SEC_X, -100, -60]) cube([200, 200, 120]); }
else if (part == "sec_lid")  difference() { lid();  translate([SEC_X, -100, -60]) cube([200, 200, 120]); }
else if (part == "sec_ghost") difference() { ghost(); translate([SEC_X, -100, -60]) cube([200, 200, 120]); }
else if (part == "sec_push") difference() { translate([SW_X, Y_IN + PUSH_FL_T, HOLE_Z]) rotate([90,0,0]) pusher(); translate([SEC_X, -100, -60]) cube([200, 200, 120]); }
else if (part == "lid_vs_base") intersection() { lid(); base(); }
else if (part == "assembly") { color("#2d6a4f") base(); color("#d8f3dc", 0.7) lid(); color("#222") ghost();
    color("#e9c46a") translate([SW_X, Y_IN + PUSH_FL_T, HOLE_Z]) rotate([90,0,0]) pusher(); }
