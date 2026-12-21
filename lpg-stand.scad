// LPG cylinder stand for the DYP L06 ultrasonic level sensor (DYP-L062MCW and the other L062 models).
//
// The cylinder stands on a board. Four guide blocks centre its foot ring. In the middle, a spring pushes a cup up
// through a sleeve; the sensor sits in the cup, face up, and the cup's raised rim forms a well around the sensor's
// face that holds silicone grease (or Vaseline). Setting a cylinder down presses the sensor onto the centre of its
// bottom; lifting it off lets the cup spring back up. Nothing is glued to the cylinder.
//
// 1. Measure A and B on your cylinder and set them below.
// 2. Pick a part, render (F6) and export each as STL: cup, sleeve_print, base_print, guide_block (print 4), box_print,
//    lid_print, bracket (the electronics box, for the PCB in pcb/).
//    To weigh the cylinder as well: cell_holder (print 4) and cell_foot (print 4), and cut 4 spacers from the MDF.
//    The spring: set spring (below) to yours; the cup and the spring housing are sized from it.
// 3. The board: 16 in square, 17 mm MDF. Seal every face, edge and drilled hole with 2-3 coats of PU varnish or paint.
// 4. PETG is best (it handles grease and the warmth of a kitchen); PLA works indoors.
//
// Sensor sizes are from DYP's L06 datasheet, section 1.6 (puck 33.8 mm across, 12.1 mm tall, face 17.5 mm, 4.2 mm proud).

part = "assembly";  // [assembly, cup, sleeve_print, base_print, guide_block, box_print, lid_print, bracket, cell_holder, cell_foot, spacer, box_with_pcb]
cut = false;        // true: cut the part in half through its centre, to see its cross-section

// ---- Measure these on your cylinder ----
A = 300;   // the foot ring the guide blocks are made for, mm. Yours measured 269.1 (84.5 cm round it / pi, 2026-12-21):
           // 300 takes wider rings too (the user's choice), and leaves yours about 15 mm of play each side. That's fine:
           // 15 mm from the middle, the bottom dome is only 0.4 mm higher and tilted 3 degrees.
B = 17;    // height from the floor to the lowest point of the cylinder's bottom (at its centre), mm (measured 2026-12-21).
           // Only used for the drawings: the stand takes any cylinder from B_min to B_max (below).
// The foot ring's bottom edge is curled inward, so its outside is straight down to the floor: the guide blocks fit as drawn.

// ---- Design choices ----
board = 406.4;  // the base board: square, 16 in. Anything from A + 70 up works; A + 80 or more leaves room for the feet
board_t = 17;   // its thickness: 17 mm MDF (sealed all over), or 18 mm plywood
// The cylinders it takes. IS 3196 asks for the foot ring to stand at least 8 mm below the shell of a 14.2 kg cylinder
// (33.3 L), and BPCL's tenders 10 mm; foot rings bend with years of use, so old ones sit lower; there's no maximum.
B_min = 5;      // the lowest cylinder bottom: lower than that, the cylinder lands on the sleeve's flange, never the sensor
B_max = 27;     // the highest
preload = 2;    // how far even the highest cylinder pushes the sensor down
travel = B_max + preload - B_min;   // the sensor's whole stroke
clr = 0.3;      // sliding clearance per side
$fn = 96;

// ---- Sensor (DYP L06 datasheet) ----
s_d = 33.8;                  // puck diameter
s_h = 12.1;                  // total height
s_face_d = 17.5;             // raised face diameter
s_face_h = 4.2;              // how far the face stands above the puck's shoulder
s_body_h = s_h - s_face_h;   // 7.9, the puck without the face

// ---- Cup ----
well_h = s_face_h - 2.0;     // rim stands 2.2 mm above the shoulder, 2 mm below the face: a grease well around the face
cup_d = 40;                  // upper body, slides through the sleeve's top lip
collar_d = 46;               // collar at the bottom, stops against the lip
collar_h = 4;
pocket_d = s_d + 2 * clr;
pocket_h = s_body_h + well_h;  // 10.1
cup_floor = 2.5;             // under the sensor, above the spring
spring = [12, 1.2, 52];      // the spring: outside diameter, wire, free length (IMPRINT 1.2 mm wire, 12 mm OD, 52 mm)
spring_seat_h = 3.4;         // its top end sits this deep in a snug bore in the cup's underside
cable_w = 5;                 // notch and channel for the sensor's cable
cable_hole_d = 9;           // the 1.25 mm 4-pin plug (about 6.3 × 3.2 mm) must pass through

// ---- Sleeve ----
lip_t = 3;                   // the flange on the board's top is the lip: 3 mm, all that stands above the board
wall = 3;
sleeve_id = collar_d + 2 * clr;
sleeve_od = sleeve_id + 2 * wall;
lip_id = cup_d + 2 * clr;
flange_d = 86;
hole_d = 54;                 // hole saw for the board: the tube is 52.6 across

// The sleeve hangs from its flange through a hole in the board. With no cylinder the spring holds the cup's collar
// against the flange (the lip), and the sensor's face stands at B_max + preload. A cylinder pushes it down; at the
// lowest the face is level with the flange's top, so a cylinder that low rests on the flange, not on the sensor.
face_free = B_max + preload;
cup_low_top = -collar_h;                                 // bottom of the cup with no cylinder: the collar under the lip
cup_h = face_free - 2.0 - cup_low_top;                   // the cup's rim is 2 mm below the face
spring_bore_h = cup_h - pocket_h - cup_floor;
cup_stop = lip_t - 2.0 - cup_h;                          // the cup's bottom at the lowest: face level with the flange
spring_bottom = cup_stop - 2;                            // the housing's floor; its ring is 2 mm high
spring_space_free = cup_low_top + spring_bore_h - spring_bottom;
spring_space_loaded = spring_space_free - (face_free - lip_t);   // at the lowest
// The spring housing under the board
base_d = 86;
base_rim_t = 3;
base_wall_od = sleeve_od + 2 * clr + 6;
base_floor_t = 4.5;
groove = [7, 3];                                         // for the cable in the housing's floor: width, depth
below_board = -spring_bottom + base_floor_t - board_t;   // how far the housing reaches under the board
// A guide tube on the housing's floor keeps the thin spring from bending sideways; when a cylinder pushes the cup down,
// the tube slides up into a recess in the cup's underside.
guide_id = spring[0] + 1;
guide_od = guide_id + 3.2;
recess_d = guide_od + 4 * clr;
recess_h = spring_bore_h - spring_seat_h;
guide_h = cup_stop + recess_h - 0.6 - spring_bottom;    // its top just clears the recess's roof at the lowest
spring_k = 1.6;              // N/mm, estimated for 1.2 mm wire, 12 mm OD and about 10 working coils

assert(board >= A + 70, "the board must be at least A + 70 mm square, so the guide blocks fit");
assert(B_min - lip_t >= 2, "B_min is too low: the flange would touch the cylinder");
assert(B >= B_min && B <= B_max, str("your cylinder (B = ", B, ") is outside B_min..B_max"));

echo(str("Takes cylinders with B from ", B_min, " to ", B_max, " mm. Drill a ", hole_d, " mm hole; the flange stands ",
         lip_t, " mm above the board, the housing ", below_board, " mm below it. Cup ", cup_h, " mm tall."));
echo(str("Spring ", spring[0], " mm OD, ", spring[1], " mm wire, ", spring[2], " mm long: ", spring_space_free,
         " mm long with no cylinder, ", spring_space_free - (face_free - B), " mm with yours, ", spring_space_loaded,
         " mm with the lowest; it must squash flat to under ", spring_space_loaded, " mm. Push about ",
         round(spring_k * (spring[2] - spring_space_free) / 9.81 * 10) / 10, " kg lifted, ",
         round(spring_k * (spring[2] - spring_space_free + face_free - B) / 9.81 * 10) / 10, " kg with yours"));
assert(spring[0] - 2 * spring[1] > cable_hole_d, "the sensor's plug must pass through the spring's middle");
assert(spring[2] > spring_space_free, "the spring is too short to lift the cup");

// ---- Guide blocks (4 around the foot ring) ----
g_w = 14;         // radial width
g_h = 16;         // height
g_ang = 30;       // arc each block covers, degrees
g_r_in = A / 2 + 2;

module cup() {
    difference() {
        union() {
            cylinder(d = collar_d, h = collar_h);
            cylinder(d = cup_d, h = cup_h);
        }
        // pocket for the puck, whose upper 2.2 mm is the grease well around the face
        translate([0, 0, cup_h - pocket_h]) cylinder(d = pocket_d, h = pocket_h + 1);
        // underneath: a recess the housing's guide tube slides into, then a snug seat for the spring's top end
        translate([0, 0, -1]) cylinder(d = recess_d, h = recess_h + 1);
        translate([0, 0, -1]) cylinder(d = spring[0] + 4 * clr, h = spring_bore_h + 1);
        // cable: down through the floor, through the spring's middle
        translate([0, 0, -1]) cylinder(d = cable_hole_d, h = cup_h);
        // cable: notch in the wall and a channel under the puck to the hole
        translate([0, -cable_w / 2, cup_h - pocket_h - 2.5]) cube([cup_d, cable_w, pocket_h + 4]);
    }
}

// Drawn as fitted: z = 0 is the board's top. The flange sits on the board and is the lip the cup's collar stops
// against; the tube hangs through the board's hole. Print it flange down.
module sleeve() {
    difference() {
        union() {
            cylinder(d = flange_d, h = lip_t);
            translate([0, 0, spring_bottom]) cylinder(d = sleeve_od, h = -spring_bottom);
        }
        translate([0, 0, spring_bottom - 1]) cylinder(d = sleeve_id, h = -spring_bottom + 1);   // bore, open below
        translate([0, 0, -1]) cylinder(d = lip_id, h = lip_t + 2);                               // lip: the collar stops
        // three wood screws down into the board, countersunk in the flange
        for (a = [60, 180, 300]) rotate(a) translate([flange_d / 2 - 6, 0, -1]) {
            cylinder(d = 4.2, h = lip_t + 2);
            translate([0, 0, lip_t + 1 - 2.1]) cylinder(d1 = 4.2, d2 = 8.4 + 0.1, h = 2.11);
        }
    }
}

// The spring housing, drawn as fitted: its rim screws up into the board's underside, the tube's end stands on its
// floor, and the spring stands on the floor inside the tube. The cable leaves sideways along a groove in the floor,
// towards the box (+x), so nothing hangs below it.
module base() {
    zr = -board_t;                                   // the rim's top, against the board
    zf = spring_bottom;                              // the floor's top
    difference() {
        union() {
            difference() {
                union() {
                    translate([0, 0, zr - base_rim_t]) cylinder(d = base_d, h = base_rim_t);
                    translate([0, 0, zf - base_floor_t]) cylinder(d = base_wall_od, h = zr - zf + base_floor_t);
                }
                translate([0, 0, zf]) cylinder(d = sleeve_od + 2 * clr, h = zr - zf + 1);   // the tube's end goes in here
            }
            translate([0, 0, zf]) difference() {                                    // the guide tube round the spring
                cylinder(d = guide_od, h = guide_h);
                translate([0, 0, -1]) cylinder(d = guide_id, h = guide_h + 2);
            }
        }
        // the cable: a pocket in the middle for its bend, a groove out to the side, through the wall
        translate([0, 0, zf - groove[1]]) cylinder(d = 12, h = groove[1] + 3);
        translate([0, -groove[0] / 2, zf - groove[1]]) cube([base_d, groove[0], groove[1] + 2.01]);
        // three wood screws up into the board's underside, countersunk underneath, between the flange's
        for (a = [0, 120, 240]) rotate(a) translate([base_d / 2 - 6, 0, zr - base_rim_t - 1]) {
            cylinder(d = 4.2, h = base_rim_t + 2);
            cylinder(d1 = 8.4 + 2, d2 = 4.2, h = 1 + 2.1 + 1);
        }
    }
}

module guide_block() {
    // A chamfer on the inner top edge lets the foot ring slide in.
    difference() {
        rotate(-g_ang / 2) rotate_extrude(angle = g_ang, $fn = 720)
            translate([g_r_in, 0]) polygon([[0, 0], [g_w, 0], [g_w, g_h], [5, g_h], [0, g_h - 5]]);
        for (a = [-g_ang / 4, g_ang / 4]) rotate(a) translate([g_r_in + 9, 0, -1]) {
            cylinder(d = 4.2, h = g_h + 2);
            translate([0, 0, g_h - 4]) cylinder(d = 8.5, h = 6);
        }
    }
}

module sensor() {
    color("dimgray") {
        cylinder(d = s_d, h = s_body_h);
        cylinder(d = s_face_d, h = s_h);
    }
}


// ---- Electronics box, for the PCB (pcb/ folder): an ESP-01, an HX711 module and the HLK-5M03 (230 V AC to 3.3 V) ----
// It hangs on the edge of the board, beside the cylinder, at the height of the board's top, off the floor (kitchen
// floors get mopped). A plate under the box rests against the board's edge, and a flat printed bracket under the board
// joins the two: it screws up into the board's underside and up into the bottom of the plate. Screws hold well in the
// faces of MDF but badly in its edges, so nothing screws into the edge. The sensor and load-cell wires run along a
// groove in the bracket's top and up a hole in the plate. Box frame: x along the board's edge, y away from the board,
// z up from the board's top.
bx_wall = 2.4;
bx_floor = 3;
bx_in_h = 32;                   // inside height
post = 6;                       // room at the box's ends (the PCB's clips at its HX711 end)
// The PCB (120 x 50 x 1.6) lies on four posts, its notched edge towards the stand and its mains end towards the cord
// gland, which is then in the box's far end wall (x = bx_out[0]). Seen from above with the stand at the bottom, the
// board is turned 180 degrees from KiCad's view: KiCad's x runs the other way along the box.
pcb = [120, 50, 1.6];
pcb_holes = [[3.5, 3.5], [116.5, 3.5], [3.5, 46.5], [116.5, 46.5]];   // M3 holes, in KiCad's coordinates: pins on the posts locate the board
pcb_notch = [58, 68, 8];        // KiCad x from, x to, depth: the wires come up here
pcb_standoff = 6;               // posts: the pins reach 3.3 mm under the board
pcb_cord = 18;                  // between the board's mains end and the gland's wall: the cord's wires go straight into J2
pcb_y = 2;                      // gap between the board and the back wall
pcb_x0 = bx_wall + post + 1;    // where the board's HX711 end starts (room for its clips)
function pcb_pt(p) = [pcb_x0 + pcb[0] - p[0], bx_wall + pcb_y + p[1]];   // KiCad point -> box
bx_in = [post + 1 + pcb[0] + pcb_cord, pcb[1] + 2 * pcb_y];
bx_out = [bx_in[0] + 2 * bx_wall, bx_in[1] + 2 * bx_wall, bx_floor + bx_in_h];
plate_t = 10;                   // the plate against the board's edge
brk = [30, 6];                  // bracket under the board: how far it reaches in from the edge, thickness
brk_wood = [16, 45, 100, bx_out[0] - 16];   // 4 wood screws (4 x 16) up through the bracket into the board; x along the box
brk_m3 = [28, bx_out[0] - 28];  // 2 screws (M3 x 12 self-tapping) up through the bracket into the plate
cab = [8, 5, 3];                // cable hole in the plate: x width, y depth, y offset from the board face
cab_groove = 3;                 // depth of the groove for the wires in the bracket's top
cab_x = pcb_pt([(pcb_notch[0] + pcb_notch[1]) / 2, 0])[0];   // its position along the box: under the PCB's notch
gland_d = 12.5;                 // PG7 cable gland for the mains cord
lid_t = 2.4;
// Clips instead of screws. The PCB: a pin on each post goes up through its M3 hole, and four hooks rising from the
// floor, two at each short end, snap over the board's top edge. The lid: four tabs hang inside the long walls, each
// with a catch that clicks into a slot in the wall; push the catches in through the slots with a small screwdriver to
// open it, so the mains box still needs a tool.
pin_d = 2.8;                    // locating pins, in the board's 3.2 mm holes
clip = [8, 1.6, 1.0, 0.2];      // board hooks: width, arm thickness, how far the catch reaches in, gap to the board's edge
pcb_clip_y = [12.5, 37.5];      // KiCad y of the hooks at each end: clear of the mounting holes and of J2's wires
lid_tab = [10, 1.6, 12, 1.2];   // lid tabs: width, thickness, length below the lid, how far the catch sticks out
lid_tab_x = [0.25, 0.75];       // along the box, as fractions of its length

module box() {
    in0 = [bx_wall, bx_wall, bx_floor];            // inside corner
    difference() {
        union() {
            difference() {
                cube(bx_out);
                translate(in0) cube([bx_in[0], bx_in[1], bx_in_h + 1]);
            }
            // plate under the box's back edge, against the board's edge face
            translate([0, 0, -board_t]) cube([bx_out[0], plate_t, board_t + bx_floor]);
            // PCB posts, each with a pin that goes up through the board's hole
            for (h = pcb_holes) translate([pcb_pt(h)[0], pcb_pt(h)[1], 0]) {
                cylinder(d = 7, h = bx_floor + pcb_standoff, $fn = 32);
                translate([0, 0, bx_floor + pcb_standoff]) {
                    cylinder(d = pin_d, h = pcb[2] + 0.2, $fn = 24);
                    translate([0, 0, pcb[2] + 0.2]) cylinder(d1 = pin_d, d2 = pin_d - 1, h = 0.5, $fn = 24);
                }
            }
            // PCB hooks: two at each short end
            for (y = pcb_clip_y) {
                translate([pcb_x0, bx_wall + pcb_y + y, bx_floor]) board_clip();
                translate([pcb_x0 + pcb[0], bx_wall + pcb_y + y, bx_floor]) mirror([1, 0, 0]) board_clip();
            }
        }
        // slots for the lid's catches, through both long walls
        for (f = lid_tab_x, y = [-1, bx_out[1] - bx_wall - 1])
            translate([f * bx_out[0] - lid_tab[0] / 2 - 0.2, y, bx_out[2] - lid_tab[2] - 0.3]) cube([lid_tab[0] + 0.4, bx_wall + 2, 2.3]);
        // wires: up through the plate and the box floor, under the PCB's notch
        translate([cab_x - cab[0] / 2, cab[2], -board_t - 1]) cube([cab[0], cab[1], board_t + bx_floor + 2]);
        // mains cord gland, in the far end wall, where J2's openings face
        translate([bx_out[0] - bx_wall - 1, bx_out[1] / 2, bx_floor + 14]) rotate([0, 90, 0]) cylinder(d = gland_d, h = bx_wall + 2, $fn = 48);
        // pilot holes in the bottom of the plate for the bracket's M3 screws
        for (x = brk_m3) translate([x, plate_t / 2, -board_t - 1]) cylinder(d = 2.5, h = 11, $fn = 24);
    }
}

// A hook for the PCB's edge: the board's edge at x = 0 (the board towards +x), centred on y = 0, standing on the floor.
// Its catch has a flat underside just above the board's top and a sloped face, so the board pushes it aside going in.
module board_clip() {
    zt = pcb_standoff + pcb[2];     // the board's top, above the floor
    translate([-clip[3] - clip[1], -clip[0] / 2, 0]) cube([clip[1], clip[0], zt + 2.2]);
    translate([-clip[3], clip[0] / 2, zt + 0.1]) rotate([90, 0, 0]) linear_extrude(clip[0]) polygon([[0, 0], [clip[2], 0], [0, 2.1]]);
}

// The bracket, as it's fitted: its top against the board's underside (z = -board_t) and the plate's bottom.
module bracket() {
    difference() {
        translate([0, -brk[0], -board_t - brk[1]]) cube([bx_out[0], brk[0] + plate_t, brk[1]]);
        // groove for the wires, from the bracket's inner end to the plate's cable hole
        translate([cab_x - cab[0] / 2, -brk[0] - 1, -board_t - cab_groove]) cube([cab[0], brk[0] + cab[2] + cab[1] + 1, cab_groove + 1]);
        // screws, countersunk underneath: wood screws into the board, M3 into the plate
        for (s = concat([for (x = brk_wood) [x, -brk[0] / 2, 4.2]], [for (x = brk_m3) [x, plate_t / 2, 3.4]]))
            translate([s[0], s[1], -board_t - brk[1] - 1]) {
                cylinder(d = s[2], h = brk[1] + 2, $fn = 24);
                cylinder(d1 = 2 * s[2] + 2, d2 = s[2], h = 1 + s[2] / 2 + 1, $fn = 24);
            }
    }
}

module lid() {
    in0 = [bx_wall, bx_wall];
    difference() {
        union() {
            cube([bx_out[0], bx_out[1], lid_t]);
            // a rim that drops inside the walls, so the lid can't slide; cut back beside the tabs
            difference() {
                translate([in0[0] + 0.3, in0[1] + 0.3, -2]) cube([bx_in[0] - 0.6, bx_in[1] - 0.6, 2]);
                translate([in0[0] + 1.8, in0[1] + 1.8, -3]) cube([bx_in[0] - 3.6, bx_in[1] - 3.6, 4]);
                for (f = lid_tab_x) translate([f * bx_out[0] - lid_tab[0] / 2 - 1, -1, -3]) cube([lid_tab[0] + 2, bx_out[1] + 2, 3]);
            }
            // the tabs, one on each long wall at each place, with their catches
            for (f = lid_tab_x, m = [0, 1]) translate([f * bx_out[0], m * bx_out[1], 0]) mirror([0, m, 0]) {
                translate([-lid_tab[0] / 2, in0[1] + 0.3, -lid_tab[2]]) cube([lid_tab[0], lid_tab[1], lid_tab[2]]);
                // catch: sloped below, so the wall pushes it in on the way down; flat on top, under the slot's top edge
                translate([lid_tab[0] / 2, in0[1] + 0.3, -lid_tab[2]]) rotate([0, -90, 0]) linear_extrude(lid_tab[0])
                    polygon([[0, 0], [1.2, -lid_tab[3]], [2, -lid_tab[3]], [2, 0]]);
            }
        }
    }
}

// ---- Load-cell feet: four 50 kg half-bridge "body scale" load cells carry the board, like a bathroom scale ----
// Each holder screws under a corner of the board (into an MDF spacer glued and screwed there), open side down. The cell sits in it with its centre bump facing the
// floor: the holder's ledge takes the cell's outer frame, and a recess above the middle lets the centre flex. A printed
// foot on each bump stands on the floor, so the board, the cylinder and everything on them rest on the four cells.
// Sizes for the common 34 x 34 x 7.8 mm cell: measure yours.
lc = [34, 34, 7.8];       // load cell outline, bump included
lc_clr = 0.3;
lc_relief = 26;           // square recess over the cell's flexing middle
lc_relief_h = 2;          // its depth: the centre bottoms out here if a cell is overloaded
lc_base = [54, 4];        // holder base: square size, thickness
lc_wall = 3;
lc_wall_h = 4;            // the cell stands 3.8 mm out of its holder
lc_wire = 4;              // slot for the cell's wires
lc_in = 35;               // cell centres this far in from the board's edges
spacer = [60, 17];        // an MDF square between each holder and the board: size, thickness (0 for none). It lifts
                          // the board so the spring housing clears the floor by more than a few mm.
spacer_screw = 22;        // 2 wood screws (4 x 30) up through each spacer into the board, on the diagonal the holder's
                          // screws don't use, this far from its centre in x and y; glue it as well
foot = [30, 12, 14];      // foot: base diameter, top (neck) diameter, height (14: the spring housing needs the room)
foot_dimple = [9, 1.5];   // cone in the top that sits on the cell's bump: diameter, depth
foot_pad = [20.5, 1];     // recess under the foot for a stick-on rubber bumper: diameter, depth

// Printed and drawn base-down; it's fitted the other way up, base against the board.
module cell_holder() {
    p = lc[0] + 2 * lc_clr;
    difference() {
        union() {
            translate([-lc_base[0] / 2, -lc_base[0] / 2, 0]) cube([lc_base[0], lc_base[0], lc_base[1]]);
            translate([-p / 2 - lc_wall, -p / 2 - lc_wall, 0]) cube([p + 2 * lc_wall, p + 2 * lc_wall, lc_base[1] + lc_wall_h]);
        }
        translate([-p / 2, -p / 2, lc_base[1]]) cube([p, p, 20]);                                  // pocket
        translate([-lc_relief / 2, -lc_relief / 2, lc_base[1] - lc_relief_h]) cube([lc_relief, lc_relief, 20]);  // relief
        translate([p / 2 - 1, -lc_wire / 2, lc_base[1]]) cube([lc_wall + 2, lc_wire, 20]);         // wire slot
        // two wood screws into the board, heads on the open side
        for (c = [[-1, -1], [1, 1]]) translate([c[0] * (lc_base[0] / 2 - 4.5), c[1] * (lc_base[0] / 2 - 4.5), -1]) {
            cylinder(d = 4.2, h = 10, $fn = 24);
            translate([0, 0, lc_base[1] + 1 - 2.1]) cylinder(d1 = 4.2, d2 = 8.5, h = 2.15, $fn = 24);
        }
    }
}

// Drawn as it stands: floor side down, dimple up.
module cell_foot() {
    difference() {
        union() {
            cylinder(d = foot[0], h = 3, $fn = 64);
            translate([0, 0, 3]) cylinder(d1 = foot[0], d2 = foot[1], h = foot[2] - 3 - 3, $fn = 64);
            translate([0, 0, foot[2] - 3]) cylinder(d = foot[1], h = 3, $fn = 48);
        }
        translate([0, 0, foot[2] - foot_dimple[1]]) cylinder(d1 = 0.1, d2 = foot_dimple[0], h = foot_dimple[1] + 0.01, $fn = 48);
        translate([0, 0, -0.01]) cylinder(d = foot_pad[0], h = foot_pad[1] + 0.01, $fn = 64);
    }
}

// The four spacers, holders, cells and feet under the board (the board's underside is at z = -board_t).
lc_at = board / 2 - lc_in;
// Drawn board side down.
module spacer() {
    difference() {
        translate([-spacer[0] / 2, -spacer[0] / 2, 0]) cube([spacer[0], spacer[0], spacer[1]]);
        // its own 2 screws, countersunk on the holder's side
        for (c = [[1, -1], [-1, 1]]) translate([c[0] * spacer_screw, c[1] * spacer_screw, -1]) {
            cylinder(d = 4.2, h = spacer[1] + 2, $fn = 24);
            translate([0, 0, spacer[1] + 1 - 2.1]) cylinder(d1 = 4.2, d2 = 8.5, h = 2.15, $fn = 24);
        }
    }
}
module feet_placed(what) {
    for (x = [-1, 1], y = [-1, 1]) translate([x * lc_at, y * lc_at, -board_t]) {
        if (what == "spacer" && spacer[1] > 0) mirror([0, 0, 1]) spacer();
        translate([0, 0, -spacer[1]]) mirror([0, 0, 1]) {  // wire slots all face +x, towards the box
            if (what == "holder") cell_holder();
            if (what == "cell") translate([-lc[0] / 2, -lc[1] / 2, lc_base[1]]) cube([lc[0], lc[1], lc[2] - 1.2]);
            if (what == "cell") translate([0, 0, lc_base[1] + lc[2] - 1.2]) cylinder(d = 8, h = 1.2, $fn = 32);
            if (what == "foot") translate([0, 0, lc_base[1] + lc[2] - foot_dimple[1] + foot[2]]) mirror([0, 0, 1]) cell_foot();
        }
    }
}
legs = spacer[1] + lc_base[1] + lc[2] - foot_dimple[1] + foot[2];
echo(str("Box: ", bx_out[0], " x ", bx_out[1], " x ", bx_out[2], " mm outside; the wires' hole at x ", cab_x,
         "; the PCB's top ", bx_floor + pcb_standoff + pcb[2], " mm and the HLK's top ", bx_floor + pcb_standoff + 19.7, " mm above the box floor's underside, the lid's rim at ", bx_out[2] - 2));
echo(str("With the load-cell feet and ", spacer[1], " mm spacers, the board's underside stands ", legs,
         " mm above the floor, and the spring housing ", legs - below_board, " mm"));

// The PCB with its parts, exported from KiCad (pcb/pcb3d.stl: x 0..120, y -50..0, the board's underside at z = 0).
module pcb_model() {
    translate([pcb_x0 + pcb[0], bx_wall + pcb_y, bx_floor + pcb_standoff]) rotate([0, 0, 180]) {
        import("pcb/pcb3d.stl");
        // F1, the 5 x 20 mm fuse in its two clips (KiCad's STL export leaves out its VRML model): at KiCad (20, 43)
        translate([20, -43, pcb[2]]) {
            translate([-10, 0, 7]) rotate([0, 90, 0]) cylinder(d = 5, h = 20, $fn = 24);
            for (s = [-1, 1]) translate([s * 8.4 - 2, -3, 0]) cube([4, 6, 8.5]);
        }
    }
}

// The box placed on the stand: on the board's +x edge, centred, facing out.
module box_placed(lid_too = true) {
    translate([board / 2, bx_out[0] / 2, 0]) rotate([0, 0, -90]) {
        box();
        bracket();
        color("darkgreen") pcb_model();
        if (lid_too) translate([0, 0, bx_out[2]]) lid();
    }
}

module assembly() {
    // the board (17 mm MDF, 16 in square) with a hole for the cable, on feet
    color("burlywood") difference() {
        translate([-board / 2, -board / 2, -board_t]) cube([board, board, board_t]);
        translate([0, 0, -board_t - 1]) cylinder(d = hole_d, h = board_t + 2);
    }
    color("steelblue", 0.9) sleeve();
    color("orange") translate([0, 0, cup_low_top]) {
        cup();
        translate([0, 0, cup_h - pocket_h]) sensor();
    }
    translate([0, 0, spring_bottom]) spring_model(spring_space_free, spring[0], spring[1], 11);
    color("steelblue", 0.9) base();
    color("seagreen") for (a = [0, 90, 180, 270]) rotate(a) guide_block();
    color("dimgray") box_placed();
    color("tan") feet_placed("spacer");
    color("steelblue") feet_placed("holder");
    color("silver") feet_placed("cell");
    color("black") feet_placed("foot");
    // the cylinder's foot ring, for reference
    %difference() {
        cylinder(d = A, h = B + 20, $fn = 180);
        translate([0, 0, -1]) cylinder(d = A - 6, h = B + 22, $fn = 180);
    }
}

// Removes the half in front of the XZ plane, so a view from the front shows the cut face.
module show() {
    if (cut) difference() { children(); translate([-1000, -2000, -1000]) cube([2000, 2000, 2000]); }
    else children();
}

// A plain coil, only to show the spring in the assembly.
module spring_model(len, od = 26, wire = 2, turns = 6) {
    color("silver") for (i = [0 : turns * 8 - 1])
        hull() for (j = [i, i + 1]) rotate(j * 45) translate([od / 2 - wire / 2, 0, wire / 2 + j * (len - wire) / (turns * 8)])
            sphere(d = wire, $fn = 8);
}

show() {
    if (part == "cup") cup();
    else if (part == "sleeve") sleeve();
    else if (part == "base") base();
    else if (part == "base_print") translate([0, 0, base_floor_t - spring_bottom]) base();          // floor down; support the flange from the bed
    else if (part == "box_print") translate([0, 0, board_t]) box();   // upright on the plate; support the floor's underside
    else if (part == "lid_print") translate([0, 0, 2.4]) mirror([0, 0, 1]) lid();                       // top face down
    else if (part == "sleeve_print") translate([0, 0, lip_t]) mirror([0, 0, 1]) sleeve();              // flange down
    else if (part == "guide_block") guide_block();
    else if (part == "sensor") sensor();
    else if (part == "box") box();
    else if (part == "lid") lid();
    else if (part == "pcb_model") pcb_model();
    else if (part == "box_with_pcb") { color("dimgray") box(); color("darkgreen") pcb_model(); }
    else if (part == "cell_holder") cell_holder();
    else if (part == "cell_foot") cell_foot();
    else if (part == "feet_holder") feet_placed("holder");
    else if (part == "feet_cell") feet_placed("cell");
    else if (part == "feet_foot") feet_placed("foot");
    else if (part == "feet_spacer") feet_placed("spacer");
    else if (part == "spacer") spacer();
    else if (part == "box_placed") translate([board / 2, bx_out[0] / 2, 0]) rotate([0, 0, -90]) box();
    else if (part == "bracket_placed") translate([board / 2, bx_out[0] / 2, 0]) rotate([0, 0, -90]) bracket();
    else if (part == "bracket") translate([0, brk[0], board_t + brk[1]]) bracket();
    else if (part == "lid_placed") translate([board / 2, bx_out[0] / 2, bx_out[2]]) rotate([0, 0, -90]) lid();
    else if (part == "spring") spring_model(spring_space_free, spring[0], spring[1], 11);
    // exact 2D cross-sections through the centre (the XZ plane), for drawings: export as SVG
    else if (part == "sec_cup") projection(cut = true) rotate([-90, 0, 0]) cup();
    else if (part == "sec_sleeve") projection(cut = true) rotate([-90, 0, 0]) sleeve();
    else if (part == "sec_base") projection(cut = true) rotate([-90, 0, 0]) base();
    else if (part == "sec_guide_block") projection(cut = true) rotate([-90, 0, 0]) guide_block();
    else if (part == "sec_sensor") projection(cut = true) rotate([-90, 0, 0]) sensor();
    else if (part != "none") assembly();
}
