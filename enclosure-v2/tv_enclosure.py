"""
Right Hand Cocktail TV - enclosure v2
=====================================

Retro 80s/Memphis "TV" enclosure for the TJC8048X370_011R 7" resistive
HMI display (800x480), an ESP32 DevKit, 3x 18650 (3S) + BMS, buck converter,
DC charge jack, rotary ON/OFF switch and a 40 mm speaker.

Run:
    .venv-cad/Scripts/python enclosure-v2/tv_enclosure.py

Outputs (enclosure-v2/out/):
    stl/<part>.stl        print-oriented, one file per part
    step/<part>.step      same parts as STEP (editable in Fusion/FreeCAD)
    tv_assembly.step      coloured, assembled model
    preview/<part>.stl    parts in assembled position (used by render.py)

Coordinate system (assembled):
    X = width (left -> right, looking at the screen)
    Y = depth (front face of body at y=0, back at y=+D)
    Z = up (bottom of body at z=0)
All dimensions are millimetres.

Display numbers come from the official TJC datasheet
"TJC8048X370_011R 规格书" V1.2 (2026-02-02), mechanical drawing page.
"""

import math
import os
import sys

import cadquery as cq
from cadquery import Location, Solid, Vector as V, Wire, Face

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bolt_shape import bolt_outline  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

# =============================================================================
# 1. DISPLAY  (TJC8048X370_011R, datasheet V1.2)
# =============================================================================
PCB_W, PCB_H, PCB_T = 181.0, 108.0, 1.6
LCD_W, LCD_H = 164.9, 100.0           # glass/touch panel, centred on PCB
AA_W, AA_H = 154.08, 85.92            # active (visible) area
AA_FROM_LEFT = 8.05 + 3.92            # PCB left edge (connector side) -> AA
AA_FROM_BOTTOM = 9.30                 # PCB bottom edge (notch side) -> AA
HOLE_DX, HOLE_DZ = 174.6 / 2, 101.6 / 2   # 4x d3.2 mounting holes
STACK = 7.48                          # touch-panel front -> PCB front face

# offset of the AA centre from the PCB centre (front view)
AA_OFF_X = AA_FROM_LEFT + AA_W / 2 - PCB_W / 2      # -1.49
AA_OFF_Z = AA_FROM_BOTTOM + AA_H / 2 - PCB_H / 2    # -1.74

# =============================================================================
# 2. BODY (turquoise shell)
# =============================================================================
WF = 290.0      # front width
WB = 216.0      # back width (sides taper like an old TV)
H = 176.0       # height (top and bottom are flat)
D = 150.0       # depth
R = 18.0        # corner radius of the front/back outline
T = 3.0         # wall thickness
FRONT_FILLET = 7.0

# screen position = centre of the visible picture
XB, ZB = -19.0, 90.0
PCBX, PCBZ = XB - AA_OFF_X, ZB - AA_OFF_Z

# =============================================================================
# 3. BEZEL (purple "CRT" frame)
# =============================================================================
# The display is screwed to bosses on the inside of the body's front wall, so
# the purple frame is purely decorative and can be as compact as the reference.
BZ_W, BZ_H, BZ_R, BZ_T = 196.0, 136.0, 22.0, 10.0
BZ_FRONT_FILLET = 5.0
BZ_OPEN_W, BZ_OPEN_H, BZ_OPEN_R = 172.0, 108.0, 24.0   # front opening of the CRT bowl
BZ_MID_W, BZ_MID_H, BZ_MID_R = 164.0, 97.0, 14.0       # bowl section 5 mm deep
WIN_W, WIN_H, WIN_R = AA_W + 2.0, AA_H + 1.0, 6.0      # picture window at the glass
TUBE_W, TUBE_H = AA_W + 8.0, AA_H + 8.0                # bezel lip inside the wall hole
BODY_HOLE_W, BODY_HOLE_H = TUBE_W + 1.0, TUBE_H + 1.0
BOSS_D = 7.0

# =============================================================================
# 4. RIGHT CONTROL PANEL, KNOBS, GRILLE, SPEAKER
# =============================================================================
PX = 111.0                      # x centre of the panel column
PANEL_W, PANEL_Z0, PANEL_Z1, PANEL_T, PANEL_R = 52.0, 76.0, 158.0, 6.0, 9.0
K1Z, K2Z = 137.0, 97.0          # knob centres (K1 = ON/OFF switch)
SWITCH_BUSHING_D = 7.4          # M7 bushing of pot-with-switch (use 9.8 for 3/8")
SWITCH_NUT_RECESS_D = 14.0
SWITCH_BODY_D = 26.0            # counterbore inside the wall for the switch body
SHAFT_D, SHAFT_FLAT = 6.0, 4.5  # 6 mm D-shaft (flat-to-round distance)
KNOB_SKIRT_D, KNOB_SKIRT_H = 36.0, 8.0
KNOB_CAP_D, KNOB_CAP_H = 30.0, 12.0
PANEL_SCREWS = [(PX, 117.0), (PX, 80.0)]

GRILLE_Z0, GRILLE_Z1, GRILLE_R = 22.0, 70.0, 7.0
GRILLE_PROUD = 3.0              # how far it stands out of the body front
GRILLE_POCKET = 1.5             # engraved depth in the body front (wall is 3 mm)
GRILLE_CLOTH = 0.3              # room for black speaker cloth behind the grille
GRILLE_CLEAR = 0.2              # gap all around in the pocket
SLOT_N, SLOT_L, SLOT_H, SLOT_PITCH = 5, 42.0, 4.4, 7.8
SPK_X, SPK_Z = PX, (GRILLE_Z0 + GRILLE_Z1) / 2
SPK_D, SPK_SOUND_HOLE = 40.0, 36.0
GRILLE_SCREWS = [(PX - 22, GRILLE_Z0 + 4), (PX + 22, GRILLE_Z1 - 4)]

# =============================================================================
# 5. HARDWARE
# =============================================================================
M3_CLEAR = 3.4
M3_INSERT = 4.0        # hole for M3 heat-set insert (OD ~4.6, L 5.7)
M3_PILOT = 2.5         # pilot for M3 self-tapping screw into plastic
M3_HEAD = 6.5
DC_JACK_D = 8.0        # panel DC jack hole - MEASURE YOUR JACK (8 / 11 / 12 mm)

# back-cover screw bosses (inside the back opening corners)
BACK_BOSS_INSET = 7.5
BACK_BOSS_D = 10.0
BACK_BOSSES = [(sx * (WB / 2 - T - BACK_BOSS_INSET), z)
               for sx in (-1, 1)
               for z in (T + BACK_BOSS_INSET, H - T - BACK_BOSS_INSET)]

# electronics tray
TRAY_X0, TRAY_X1, TRAY_Y0, TRAY_Y1, TRAY_T = -85.0, 85.0, 35.0, 125.0, 3.0
TRAY_STANDOFF = 6.0
TRAY_BOSSES = [(sx * 78.0, y) for sx in (-1, 1) for y in (40.0, 120.0)]
CELL_D, CELL_L = 18.6, 65.5
CELL_X = -42.0           # centre of the 3-cell pack on the tray

# base plinth (pink) + feet (yellow)
# The plinth is a low rail with a taller leg at each corner and an arch between
# the legs; the feet carry on the same corner shape and taper.
PL_H = 18.0             # height at the corner legs
PL_RAIL = 8.0           # height of the rail in the arches
PL_PTS = [(-133, 2), (133, 2), (98, 148), (-98, 148)]
PL_R = 7.0
PL_WALL = 3.0
PL_TAPER = 2.0          # legs lean in by this much over PL_H
LEG_XF, LEG_XB = 90.0, 60.0     # inner edge of the front / back legs (|x|, at the leg bottom)
LEG_YF, LEG_YB = 40.0, 110.0    # inner edge of the front / back legs (y, at the leg bottom)
LEG_FLARE = 6.0         # legs get this much wider towards the rail
ARCH_R = 6.0
PLINTH_SCREWS = [(-97, 20), (97, 20), (-76, 138), (76, 138)]
FEET = [(-118, 14), (118, 14), (-86, 134), (86, 134)]
FOOT_H = 10.0
FOOT_STEP = 0.6         # small shadow line between leg and foot
FOOT_TAPER = 2.0        # feet lean in by this much over FOOT_H

# antenna
DOME_X, DOME_Y, DOME_R, DOME_CUT = XB, 50.0, 28.0, 6.0
ROD_D, ROD_HOLE, ROD_L, ROD_ANGLE = 5.0, 5.3, 140.0, 35.0
TIP_D = 18.0


# =============================================================================
# helpers
# =============================================================================
def rrect_wire_xz(cx, cz, w, h, r, y):
    """Rounded rectangle in the plane y=const."""
    pts = [V(cx - w / 2, y, cz - h / 2), V(cx + w / 2, y, cz - h / 2),
           V(cx + w / 2, y, cz + h / 2), V(cx - w / 2, y, cz + h / 2)]
    w0 = Wire.makePolygon(pts, close=True)
    return w0.fillet2D(r, w0.Vertices()) if r > 0 else w0


def rbox_y(cx, cz, w, h, r, y0, y1):
    """Rounded-rect prism along +Y from y0 to y1."""
    f = Face.makeFromWires(rrect_wire_xz(cx, cz, w, h, r, y0))
    return Solid.extrudeLinear(f, V(0, y1 - y0, 0))


def cyl(p, d, length, direction=(0, 1, 0)):
    return Solid.makeCylinder(d / 2, length, V(*p), V(*direction))


def box(x0, x1, y0, y1, z0, z1):
    return Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def edges_where(shape, pred):
    return [e for e in shape.Edges() if pred(e.BoundingBox())]


def fuse_all(shapes):
    out = shapes[0]
    for s in shapes[1:]:
        out = out.fuse(s)
    return out.clean()


def half_w(y):
    return (WF + (WB - WF) * y / D) / 2


def xz_profile_solid(pts, y0, y1, fillet=0.0):
    """Polygon given in the XZ plane, extruded along Y (y0 -> y1)."""
    w = Wire.makePolygon([V(x, y0, z) for x, z in pts], close=True)
    if fillet:
        w = w.fillet2D(fillet, w.Vertices())
    return Solid.extrudeLinear(Face.makeFromWires(w), V(0, y1 - y0, 0))


def xy_poly(pts, z0, h, fillet=0.0):
    wp = cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(h)
    if fillet:
        wp = wp.edges("|Z").fillet(fillet)
    return wp.val()


# bezel screw positions (screws from inside the body into inserts in the bezel)
def bezel_screws():
    dx = (BZ_W / 2 + BODY_HOLE_W / 2) / 2
    dz = (BZ_H / 2 + BODY_HOLE_H / 2) / 2
    return [(XB - dx, ZB), (XB + dx, ZB), (XB, ZB + dz), (XB, ZB - dz)]


DISPLAY_HOLES = [(PCBX + sx * HOLE_DX, PCBZ + sz * HOLE_DZ) for sx in (-1, 1) for sz in (-1, 1)]


# =============================================================================
# parts
# =============================================================================
def make_outer(grow=0.0):
    """Outer solid of the body, optionally grown outwards by `grow` mm."""
    g = grow
    o = Solid.makeLoft([rrect_wire_xz(0, H / 2, WF + 2 * g, H + 2 * g, R + g, -g),
                        rrect_wire_xz(0, H / 2, WB + 2 * g, H + 2 * g, R + g, D)], True)
    return o.fillet(FRONT_FILLET + g, edges_where(o, lambda b: b.ymax < -g + 1e-3))


def make_body():
    outer = make_outer()

    yi0, yi1 = T, D + 1
    inner = Solid.makeLoft([
        rrect_wire_xz(0, H / 2, 2 * half_w(yi0) - 2 * T, H - 2 * T, R - T, yi0),
        rrect_wire_xz(0, H / 2, 2 * half_w(yi1) - 2 * T, H - 2 * T, R - T, yi1)], True)
    body = outer.cut(inner)

    adds = []
    # back-cover bosses with 45 deg supports running into the corner walls
    for (bx, bz) in BACK_BOSSES:
        sx = 1 if bx > 0 else -1
        sz = -1 if bz < H / 2 else 1
        boss = cyl((bx, D - 14, bz), BACK_BOSS_D, 14)
        sup = Solid.makeLoft([
            Wire.makeCircle(BACK_BOSS_D / 2, V(bx, D - 14, bz), V(0, 1, 0)),
            Wire.makeCircle(BACK_BOSS_D / 2, V(bx + sx * 12, D - 28, bz + sz * 12), V(0, 1, 0))],
            True)
        adds.append(boss.fuse(sup))
    # tray standoffs on the floor
    for (x, y) in TRAY_BOSSES:
        adds.append(cyl((x, y, T - 0.5), 9, TRAY_STANDOFF + 0.5, (0, 0, 1)))
    # plinth screw bosses (inserts pressed in from underneath)
    for (x, y) in PLINTH_SCREWS:
        adds.append(cyl((x, y, T - 0.5), 9, 6.5, (0, 0, 1)))
    # speaker ring behind the grille
    ring = cyl((SPK_X, T - 0.5, SPK_Z), SPK_D + 5, 7.5).cut(
        cyl((SPK_X, T - 1, SPK_Z), SPK_D + 0.6, 9))
    adds.append(ring)
    # display standoffs (the TJC screws on from behind)
    for (x, z) in DISPLAY_HOLES:
        adds.append(cyl((x, T - 0.5, z), BOSS_D, STACK + 0.5))
    # thicker pad around the antenna screw
    adds.append(cyl((DOME_X, DOME_Y, H - T - 4), 12, 4.5, (0, 0, 1)))

    body = body.fuse(*[a.intersect(outer) for a in adds]).clean()

    cuts = []
    # display tube opening
    cuts.append(rbox_y(XB, ZB, BODY_HOLE_W, BODY_HOLE_H, 5.5, -1, T + 1))
    for (x, z) in DISPLAY_HOLES:
        cuts.append(cyl((x, T + STACK - 6, z), M3_INSERT, 6.5))
    for (x, z) in bezel_screws():
        cuts.append(cyl((x, -1, z), M3_CLEAR, T + 2))
    # switch (knob 1): bushing hole + counterbore for the switch body
    cuts.append(cyl((PX, -1, K1Z), SWITCH_BUSHING_D, T + 2))
    cuts.append(cyl((PX, T - 1.5, K1Z), SWITCH_BODY_D, 3))
    # panel + grille screws
    for (x, z) in PANEL_SCREWS + GRILLE_SCREWS:
        cuts.append(cyl((x, -1, z), M3_CLEAR, T + 2))
    # engraved pocket the grille sits in
    cuts.append(rbox_y(PX, SPK_Z, PANEL_W + 2 * GRILLE_CLEAR, GRILLE_Z1 - GRILLE_Z0 + 2 * GRILLE_CLEAR,
                       GRILLE_R + GRILLE_CLEAR, -1, GRILLE_POCKET))
    # speaker sound hole
    cuts.append(cyl((SPK_X, -1, SPK_Z), SPK_SOUND_HOLE, T + 2))
    # back-cover insert holes
    for (bx, bz) in BACK_BOSSES:
        cuts.append(cyl((bx, D - 9, bz), M3_INSERT, 10))
    # tray standoff insert holes
    for (x, y) in TRAY_BOSSES:
        cuts.append(cyl((x, y, T + TRAY_STANDOFF - 6), M3_INSERT, 7, (0, 0, 1)))
    # plinth insert holes from below
    for (x, y) in PLINTH_SCREWS:
        cuts.append(cyl((x, y, -1), M3_INSERT, 7.5, (0, 0, 1)))
    # antenna screw
    cuts.append(cyl((DOME_X, DOME_Y, H - T - 5), M3_CLEAR, T + 6, (0, 0, 1)))
    # side vents (both sides), slot style like the reference picture
    for sx in (-1, 1):
        for i in range(7):
            z = 72 + i * 9
            cuts.append(box(min(sx * 100, sx * 170), max(sx * 100, sx * 170),
                            40, 100, z, z + 4.5))
    cuts.append(top_bolt_pocket_body())
    return body.cut(*cuts).clean()


def make_bezel():
    """Purple CRT frame: rounded slab + smooth curved bowl down to the glass."""
    fr = rbox_y(XB, ZB, BZ_W, BZ_H, BZ_R, -BZ_T, 0)
    fr = fr.fillet(BZ_FRONT_FILLET, edges_where(fr, lambda b: b.ymax < -BZ_T + 1e-3))
    fr = fr.fuse(rbox_y(XB, ZB, TUBE_W, TUBE_H, 5, -0.5, T))
    k = 1.0 / 5.0   # extrapolate the front section 1 mm forward
    bowl = Solid.makeLoft([
        rrect_wire_xz(XB, ZB, BZ_OPEN_W + (BZ_OPEN_W - BZ_MID_W) * k,
                      BZ_OPEN_H + (BZ_OPEN_H - BZ_MID_H) * k, BZ_OPEN_R + 1, -BZ_T - 1),
        rrect_wire_xz(XB, ZB, BZ_OPEN_W, BZ_OPEN_H, BZ_OPEN_R, -BZ_T),
        rrect_wire_xz(XB, ZB, BZ_MID_W, BZ_MID_H, BZ_MID_R, -5),
        rrect_wire_xz(XB, ZB, WIN_W, WIN_H, WIN_R, T),
        rrect_wire_xz(XB, ZB, WIN_W, WIN_H, WIN_R, T + 1)], False)
    cuts = [bowl] + [cyl((x, -6.5, z), M3_INSERT, 6.6) for (x, z) in bezel_screws()]
    cuts.append(top_bolt_pocket_bezel())
    return fr.cut(*cuts).clean()


def make_panel():
    zc = (PANEL_Z0 + PANEL_Z1) / 2
    p = rbox_y(PX, zc, PANEL_W, PANEL_Z1 - PANEL_Z0, PANEL_R, -PANEL_T, 0)
    p = p.fillet(2.0, edges_where(p, lambda b: b.ymax < -PANEL_T + 1e-3))
    cuts = [cyl((PX, -PANEL_T - 1, K1Z), SWITCH_BUSHING_D, PANEL_T + 2),
            cyl((PX, -PANEL_T - 1, K1Z), SWITCH_NUT_RECESS_D, 1 + 3),
            cyl((PX, -PANEL_T - 1, K2Z), 6.0, PANEL_T + 2)]
    for (x, z) in PANEL_SCREWS:
        cuts.append(cyl((x, -4.5, z), M3_PILOT, 5))
    return p.cut(*cuts).clean()


def make_grille():
    """Yellow grille, sunk into the body front, with wide softened slots."""
    zc, yf, yb = SPK_Z, -GRILLE_PROUD, GRILLE_POCKET - GRILLE_CLOTH
    g = rbox_y(PX, zc, PANEL_W, GRILLE_Z1 - GRILLE_Z0, GRILLE_R, yf, yb)
    g = g.fillet(1.5, edges_where(g, lambda b: b.ymax < yf + 1e-3))
    g = g.cut(*[rbox_y(PX, zc + (i - (SLOT_N - 1) / 2) * SLOT_PITCH, SLOT_L, SLOT_H,
                       SLOT_H / 2 - 0.05, yf - 1, yb + 1) for i in range(SLOT_N)])
    # round over the slot edges on the front
    g = g.fillet(0.7, edges_where(g, lambda b: b.ymax < yf + 1e-3 and b.xmin > PX - SLOT_L / 2 - 0.1
                                  and b.xmax < PX + SLOT_L / 2 + 0.1
                                  and abs((b.zmin + b.zmax) / 2 - zc) < 2 * SLOT_PITCH + SLOT_H / 2 + 0.1))
    return g.cut(*[cyl((x, yf + 0.8, z), M3_PILOT, 6) for (x, z) in GRILLE_SCREWS]).clean()


def make_knob_base(power=True):
    """Pink knurled skirt + hub. Local Z = outward axis, z=0 is the back."""
    skirt = Solid.makeCylinder(KNOB_SKIRT_D / 2, KNOB_SKIRT_H)
    ribs = [Solid.makeCylinder(1.6, KNOB_SKIRT_H,
                               V(KNOB_SKIRT_D / 2 * math.cos(a), KNOB_SKIRT_D / 2 * math.sin(a), 0))
            for a in [i * 2 * math.pi / 24 for i in range(24)]]
    skirt = skirt.fuse(*ribs)
    hub = Solid.makeCylinder(6.0, KNOB_SKIRT_H + 10)
    k = skirt.fuse(hub).clean()
    # recess underneath for the switch nut
    k = k.cut(Solid.makeCylinder(16.5 / 2, 3.0, V(0, 0, -0.01)))
    if power:
        bore = Solid.makeCylinder(SHAFT_D / 2 + 0.1, 15, V(0, 0, -1))
        flat = Solid.makeBox(10, 10, 16, V(-5, -SHAFT_D / 2 + SHAFT_FLAT + 0.1, -1))
        k = k.cut(bore.cut(flat))
    else:
        # pin into the panel; runs up through the 3 mm recess into the hub
        k = k.fuse(Solid.makeCylinder(5.8 / 2, 8.5, V(0, 0, -5.0)))
    return k.clean()


def make_knob_cap():
    """Yellow cap with the grip bar. z=0 sits on the skirt."""
    c = Solid.makeCylinder(KNOB_CAP_D / 2, KNOB_CAP_H)
    c = c.fillet(2.0, edges_where(c, lambda b: b.zmin > KNOB_CAP_H - 1e-3))
    bar = Solid.makeBox(KNOB_CAP_D - 2, 7, 5, V(-(KNOB_CAP_D - 2) / 2, -3.5, KNOB_CAP_H - 1))
    bar = bar.fillet(1.5, edges_where(bar, lambda b: b.zmin > KNOB_CAP_H + 4 - 1e-3))
    c = c.fuse(bar)
    c = c.cut(Solid.makeCylinder(12.4 / 2, 10.2, V(0, 0, -0.01)))
    return c.clean()


def make_back_cover():
    c = rbox_y(0, H / 2, WB, H, R, D, D + 3)
    c = c.fillet(2.0, edges_where(c, lambda b: b.ymin > D + 3 - 1e-3))
    cuts = []
    for (bx, bz) in BACK_BOSSES:
        cuts.append(cyl((bx, D - 1, bz), M3_CLEAR, 5))
        cuts.append(cyl((bx, D + 1.5, bz), M3_HEAD, 2))
    for col in (-1, 1):
        for i in range(6):
            z = 108 + i * 9
            x0 = col * 12 if col > 0 else -72
            cuts.append(rbox_y(x0 + 30, z, 60, 4.5, 2, D - 1, D + 5))
    cuts.append(cyl((62, D - 1, 38), DC_JACK_D, 5))
    # small dimple to mark the jack (reads as a "socket")
    cuts.append(rbox_y(62, 38, DC_JACK_D + 10, DC_JACK_D + 10, 4, D + 2.4, D + 4))
    return c.cut(*cuts).clean()


def make_tray():
    z0 = T + TRAY_STANDOFF
    tr = box(TRAY_X0, TRAY_X1, TRAY_Y0, TRAY_Y1, z0, z0 + TRAY_T)
    tr = tr.fillet(4.0, edges_where(tr, lambda b: b.zlen > TRAY_T - 1e-3))
    # 3-cell battery saddles
    zc = z0 + TRAY_T + 1.5 + CELL_D / 2
    y_mid = (TRAY_Y0 + TRAY_Y1) / 2
    pitch = CELL_D + 0.8
    adds, cuts = [], []
    for ys in (y_mid - CELL_L / 2 + 4, y_mid + CELL_L / 2 - 14):
        s = box(CELL_X - 1.5 * pitch - 2.5, CELL_X + 1.5 * pitch + 2.5, ys, ys + 10,
                z0 + TRAY_T - 0.5, zc)
        for i in (-1, 0, 1):
            s = s.cut(cyl((CELL_X + i * pitch, ys - 1, zc), CELL_D + 0.4, 12))
        adds.append(s)
    # end stops
    for ys in (y_mid - CELL_L / 2 - 3, y_mid + CELL_L / 2 + 0.5):
        adds.append(box(CELL_X - 1.5 * pitch, CELL_X + 1.5 * pitch, ys, ys + 2.5,
                        z0 + TRAY_T - 0.5, z0 + TRAY_T + 8))
    tr = tr.fuse(*adds)
    # strap slots either side of the pack
    for sx in (-1, 1):
        cuts.append(box(CELL_X + sx * (1.5 * pitch + 5) - 2, CELL_X + sx * (1.5 * pitch + 5) + 2,
                        y_mid - 12, y_mid + 12, z0 - 1, z0 + TRAY_T + 1))
    # mounting holes
    for (x, y) in TRAY_BOSSES:
        cuts.append(cyl((x, y, z0 - 1), M3_CLEAR, TRAY_T + 2, (0, 0, 1)))
    # 10 mm grid of M3 / zip-tie holes for ESP32, BMS and buck converter
    for ix in range(8):
        for iy in range(9):
            x, y = 2 + ix * 10, 40 + iy * 10
            if any(math.hypot(x - bx, y - by) < 8 for bx, by in TRAY_BOSSES):
                continue
            cuts.append(cyl((x, y, z0 - 1), 3.2, TRAY_T + 2, (0, 0, 1)))
    return tr.cut(*cuts).clean()


def _base_wire(inset, z):
    w = Wire.makePolygon([V(x, y, z) for x, y in PL_PTS], close=True)
    w = w.fillet2D(PL_R, w.Vertices())
    return w.offset2D(-inset)[0] if inset else w


def make_plinth():
    outer = Solid.makeLoft([_base_wire(PL_TAPER, -PL_H), _base_wire(0, 0)], True)
    outer = outer.chamfer(1.0, None, edges_where(outer, lambda b: b.zmin > -1e-3))
    cavity = Solid.extrudeLinear(Face.makeFromWires(_base_wire(PL_WALL + PL_TAPER, -PL_H - 1)),
                                 V(0, 0, PL_H - PL_WALL + 1))
    p = outer.cut(cavity)
    # solid corner legs
    legs = [box(*sorted((sx * 150, sx * (xi - 2 * LEG_FLARE))), *ys, -PL_H, 0).intersect(outer)
            for sx in (-1, 1)
            for xi, ys in ((LEG_XF, (0, LEG_YF + 2 * LEG_FLARE)), (LEG_XB, (LEG_YB - 2 * LEG_FLARE, 150)))]
    p = p.fuse(*legs)

    def arch(half, centre=0.0):
        """Arch opening as (u, z) wire points -> flared sides, rounded top corners."""
        k = LEG_FLARE / (PL_H - PL_RAIL)
        lo = half + k * 1.0
        return [(centre - lo, -PL_H - 1), (centre + lo, -PL_H - 1),
                (centre + half - LEG_FLARE, -PL_RAIL), (centre - half + LEG_FLARE, -PL_RAIL)]

    def arch_wire(pts, to3d):
        w = Wire.makePolygon([to3d(u, z) for u, z in pts], close=True)
        return w.fillet2D(ARCH_R, [v for v in w.Vertices() if v.Z > -PL_RAIL - 1e-3])

    ym = (LEG_YF + LEG_YB) / 2
    front = arch_wire(arch(LEG_XF), lambda u, z: V(u, -5, z))
    back = arch_wire(arch(LEG_XB), lambda u, z: V(u, ym, z))
    side = arch_wire(arch((LEG_YB - LEG_YF) / 2, ym), lambda u, z: V(-200, u, z))
    cuts = [Solid.extrudeLinear(Face.makeFromWires(front), V(0, ym + 5, 0)),
            Solid.extrudeLinear(Face.makeFromWires(back), V(0, 160 - ym, 0)),
            Solid.extrudeLinear(Face.makeFromWires(side), V(400, 0, 0))]
    for (x, y) in PLINTH_SCREWS:
        cuts.append(cyl((x, y, -PL_H - 1), M3_CLEAR, PL_H + 2, (0, 0, 1)))
        cuts.append(cyl((x, y, -PL_H - 1), M3_HEAD, 1 + PL_H - 6, (0, 0, 1)))
    for (x, y) in FEET:
        cuts.append(cyl((x, y, -PL_H - 1), M3_INSERT, 1 + 9, (0, 0, 1)))
    return p.cut(*cuts).clean()


def make_foot(front=True):
    """Left foot in its assembled position (the right one is the mirror image).
    Same corner shape as the leg above it. A peg on top drops into the plinth's
    screw recess, so one M3 screw holds the foot without it turning."""
    zt, zb = -PL_H, -PL_H - FOOT_H
    i0 = PL_TAPER + FOOT_STEP
    f = Solid.makeLoft([_base_wire(i0 + FOOT_TAPER, zb), _base_wire(i0, zt)], True)
    # sloped inner ends
    xi, yi, sy = (LEG_XF, LEG_YF, 1) if front else (LEG_XB, LEG_YB, -1)
    lo, hi = FOOT_STEP + FOOT_TAPER, FOOT_STEP

    def rect(d, z):
        ys = sorted((yi - sy * d, yi - sy * 80))
        return Wire.makePolygon([V(-200, ys[0], z), V(-xi - d, ys[0], z),
                                 V(-xi - d, ys[1], z), V(-200, ys[1], z)], close=True)
    f = f.intersect(Solid.makeLoft([rect(lo, zb), rect(hi, zt)], True)).clean()
    f = f.chamfer(0.8, None, edges_where(f, lambda b: b.zmax < zb + 1e-3))
    (px, py), (sx, sy_) = (PLINTH_SCREWS[0], FEET[0]) if front else (PLINTH_SCREWS[2], FEET[2])
    f = f.fuse(cyl((px, py, zt - 1), M3_HEAD - 0.4, 4, (0, 0, 1)))
    return f.cut(cyl((sx, sy_, zb - 1), M3_CLEAR, FOOT_H + 2, (0, 0, 1)),
                 cyl((sx, sy_, zb - 1), M3_HEAD, 1 + FOOT_H - 4, (0, 0, 1))).clean()


def rod_dir(side):
    a = math.radians(ROD_ANGLE)
    return V(side * math.sin(a), 0, math.cos(a))


def rod_start(side):
    return V(DOME_X + side * 6, DOME_Y, H + 9)


def make_dome():
    s = Solid.makeSphere(DOME_R, V(DOME_X, DOME_Y, H - DOME_CUT), angleDegrees1=-90, angleDegrees2=90)
    d = s.intersect(box(DOME_X - 40, DOME_X + 40, DOME_Y - 40, DOME_Y + 40, H, H + 40))
    cuts = [cyl((DOME_X, DOME_Y, H - 1), M3_INSERT, 7.5, (0, 0, 1))]
    for side in (-1, 1):
        p, dv = rod_start(side), rod_dir(side)
        cuts.append(Solid.makeCylinder(ROD_HOLE / 2, 40, p, dv))
    return d.cut(*cuts).clean()


def make_tip():
    """Ball tip, local: flat at z=0, rod hole along +z."""
    r = TIP_D / 2
    s = Solid.makeSphere(r, V(0, 0, r - 1.5), angleDegrees1=-90, angleDegrees2=90)
    s = s.intersect(Solid.makeBox(40, 40, 40, V(-20, -20, 0)))
    return s.cut(Solid.makeCylinder(ROD_HOLE / 2, 10, V(0, 0, -0.01))).clean()


def make_rod():
    return Solid.makeCylinder(ROD_D / 2, ROD_L)


# ---------- decorations (glue-on, flat back, local XY, thickness +Z) ----------
# --- top bolt: sits in a pocket in the purple frame and one in the body ---
# outline in front view (x, z): lower tip, peak, notch, tail tip, valley, notch
TB_PTS = [(47, 145), (88, 172), (85, 158.5), (136, 170), (77, 146.5), (74.5, 154.5)]
TB_PROUD = 3.0           # how far it stands out in front of the purple frame
TB_POCKET_BEZEL = 1.5    # engraving depth in the purple frame
TB_POCKET_BODY = 1.0     # engraving depth in the turquoise front (wall is 3 mm)
TB_CLEAR = 0.2           # glue gap all around


def _tb_prism(y0, y1, grow=0.0):
    w = Wire.makePolygon([V(x, y0, z) for x, z in TB_PTS], close=True)
    if grow:
        w = w.offset2D(grow, "intersection")[0]
    return Solid.extrudeLinear(Face.makeFromWires(w), V(0, y1 - y0, 0))


def _tb_neighbours(g, y_bezel, y_panel):
    """Bezel and control panel outlines grown by g, from the given y backwards."""
    zc = (PANEL_Z0 + PANEL_Z1) / 2
    return [rbox_y(XB, ZB, BZ_W + 2 * g, BZ_H + 2 * g, BZ_R + g, y_bezel, 5),
            rbox_y(PX, zc, PANEL_W + 2 * g, PANEL_Z1 - PANEL_Z0 + 2 * g, PANEL_R + g, y_panel, 5)]


def _tb_flat(y0, y1):
    """Flat part of the body's front face (inside its rounded edge)."""
    m = FRONT_FILLET + 1.5
    return rbox_y(0, H / 2, WF - 2 * m - 4, H - 2 * m, R - m, y0, y1)


def top_bolt_pocket_bezel():
    return _tb_prism(-BZ_T - 1, -BZ_T + TB_POCKET_BEZEL, TB_CLEAR)


def top_bolt_pocket_body():
    p = _tb_prism(-1, TB_POCKET_BODY, TB_CLEAR).intersect(_tb_flat(-2, 3))
    return p.cut(*_tb_neighbours(0.1, -3, -3))


def make_top_bolt():
    """Assembled position. The back is stepped: it fills down to the bottom of
    the bezel pocket, the control panel and the body pocket."""
    yf, yb = -BZ_T - TB_PROUD, -BZ_T + TB_POCKET_BEZEL - 0.1
    b = _tb_prism(yf, TB_POCKET_BODY - 0.1)
    b = b.chamfer(1.0, None, edges_where(b, lambda bb: bb.ymax < yf + 1e-3))
    behind = box(-200, 200, yb, 5, -50, 250).cut(_tb_flat(yb - 1, 6))
    return b.cut(behind, *_tb_neighbours(0.3, yb, -PANEL_T - 0.1)).clean()


# --- big bolt wrapped around the front-left corner (as in the reference) ---
CB_SCALE = 0.72          # size of the corner bolt
CB_T = 4.0               # thickness standing off the body
CB_Z = 47.0              # height of its centre on the body
CB_DIR_DEG = 200.0       # projection direction in plan view (180 = pure side, 270 = pure front)
CB_FRONT_OVERLAP = 6.0   # how many mm (in bolt units) of the tail wrap onto the front face


def _corner_frame():
    a = math.radians(CB_DIR_DEG)
    d = V(math.cos(a), math.sin(a), 0)          # points from the body towards the viewer
    right = V(-math.sin(a), math.cos(a), 0)     # viewer's right = towards the front face
    return d, right, V(0, 0, 1)


def make_corner_bolt():
    """Bolt projected onto a 4 mm skin around the body, so it hugs the side,
    the rounded corner and the front face exactly. Its walls are bevelled."""
    d, right, up = _corner_frame()
    pts = [(u * CB_SCALE, v * CB_SCALE) for u, v in bolt_outline()]
    umax = max(p[0] for p in pts)
    vmid = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
    corner = V(-WF / 2 + FRONT_FILLET, 0, CB_Z)
    origin = corner - right * (umax - CB_FRONT_OVERLAP) - up * vmid + d * 90
    w = Wire.makePolygon([origin + right * u + up * v for u, v in pts], close=True)
    prism = Solid.extrudeLinear(Face.makeFromWires(w), d * -180)
    outer = make_outer()
    skin = make_outer(CB_T).cut(outer)
    bolt = prism.intersect(skin).clean()
    # bevel: round over the edges of the top (outer-skin) faces
    from cadquery import Vertex
    top = [f for f in bolt.Faces()
           if outer.distance(Vertex.makeVertex(*f.Center().toTuple())) > CB_T - 1.0]
    edges = list({e.hashCode(): e for f in top for e in f.Edges()}.values())
    for size in (1.4, 1.0, 0.6):
        try:
            r = bolt.fillet(size, edges)
            if r.isValid():
                return r
        except Exception:
            continue
    return bolt


def corner_bolt_print_rotation(shape):
    """Lay the side part of the corner bolt flat on the bed (inner face down)."""
    theta = math.degrees(math.atan2((WF - WB) / 2, D))
    s = shape.rotate(V(0, 0, 0), V(0, 0, 1), theta)
    return s.rotate(V(0, 0, 0), V(0, 1, 0), 90)


def make_triangle(side=40.0, t=4.0):
    h = side * math.sqrt(3) / 2
    tri = xy_poly([(-side / 2, -h / 3), (side / 2, -h / 3), (0, 2 * h / 3)], 0, t, 3.0)
    return tri.fillet(0.8, edges_where(tri, lambda bb: bb.zmin > t - 1e-3)).clean()


def make_dot(d=30.0, t=4.0):
    c = Solid.makeCylinder(d / 2, t)
    return c.fillet(1.0, edges_where(c, lambda bb: bb.zmin > t - 1e-3))


# --- checker band: flat front strip + one wrapped piece per side ---
CK_SQ = 7.0              # square size
CK_Z0 = FRONT_FILLET     # bottom of the band (the front face is flat from here up)
CK_BASE, CK_RAISED = 1.6, 1.0
CK_FRONT_N = 35          # squares on the flat front strip; must be ODD so both ends match
CK_WRAP_N = 22           # squares on each wrapped piece (corner + side)
CK_GAP = 0.05            # keeps diagonal squares from sharing an edge (clean mesh)


def make_checker(n, rows=2, part="all"):
    """Flat two-colour strip: print the base in white, swap to black at
    z = CK_BASE (filament change / AMS) so the raised squares come out black."""
    sq, g = CK_SQ, CK_GAP
    strip = Solid.makeBox(n * sq, rows * sq, CK_BASE, V(-n * sq / 2, -rows * sq / 2, 0))
    squares = [Solid.makeBox(sq - 2 * g, sq - 2 * g, CK_RAISED + 0.01,
                             V(-n * sq / 2 + i * sq + g, -rows * sq / 2 + j * sq + g, CK_BASE - 0.01))
               for i in range(n) for j in range(rows) if (i + j) % 2 == 0]
    if part == "squares":
        return cq.Compound.makeCompound(squares)
    return strip.fuse(*squares).clean()


def _wrap_point(s):
    """Plan-view point + outward normal, `s` mm along the body surface from the
    left end of the front strip, around the corner and back along the side."""
    th = math.atan2((WF - WB) / 2, D)
    r = FRONT_FILLET
    cx = -WF / 2 + r * (1 + math.sin(th)) / math.cos(th)     # corner arc centre (cx, r)
    x0 = -CK_FRONT_N * CK_SQ / 2
    flat, turn = x0 - cx, math.pi / 2 + th
    if s <= flat:
        return x0 - s, 0.0, 0.0, -1.0
    a = min((s - flat) / r, turn)
    nx, ny = -math.sin(a), -math.cos(a)
    rest = max(0.0, s - flat - r * turn)
    return cx + r * nx + rest * math.sin(th), r + r * ny + rest * math.cos(th), nx, ny


def make_checker_wrap():
    """Left wrapped piece: hugs the front, the rounded corner and the side.
    Returns (complete part, black squares only). The right one is its mirror."""
    body, base, top = make_outer(), make_outer(CK_BASE), make_outer(CK_BASE + CK_RAISED)

    def cell(s0, s1, z0, z1):
        (xa, ya, na, ma), (xb, yb, nb, mb) = _wrap_point(s0), _wrap_point(s1)
        i, o = 5.5, 8.0      # reach inwards / outwards of the body surface
        # tangent corner point keeps the outside of the arc inside the cell
        xm, ym, nm, mm = _wrap_point((s0 + s1) / 2)
        return xy_poly([(xa - na * i, ya - ma * i), (xa + na * o, ya + ma * o),
                        (xm + nm * (o + 1), ym + mm * (o + 1)),
                        (xb + nb * o, yb + mb * o), (xb - nb * i, yb - mb * i)], z0, z1 - z0)

    skin_base, skin_top = base.cut(body), top.cut(body)
    strip, squares = [], []
    for k in range(CK_WRAP_N):
        s0, s1 = k * CK_SQ, (k + 1) * CK_SQ
        strip.append(cell(s0, s1, CK_Z0, CK_Z0 + 2 * CK_SQ).intersect(skin_base))
        for j in range(2):
            if (k + 1 + j) % 2 == 0:       # carries on the pattern of the front strip
                z = CK_Z0 + j * CK_SQ
                squares.append(cell(s0 + CK_GAP, s1 - CK_GAP, z + CK_GAP, z + CK_SQ - CK_GAP)
                               .intersect(skin_top))
    whole = strip[0].fuse(*strip[1:]).fuse(*squares).clean()
    black = cq.Compound.makeCompound([q.cut(base) for q in squares])
    return whole, black


# =============================================================================
# placement helpers for the assembled preview
# =============================================================================
def place_front(shape, x, y, z):
    """Local +Z (outward) -> -Y (towards viewer); local +Y -> +Z (up)."""
    return shape.rotate(V(0, 0, 0), V(1, 0, 0), 90).translate(V(x, y, z))


def place_left_side(shape, y, z, outset=0.0):
    theta = math.degrees(math.atan2((WF - WB) / 2, D))
    s = shape.rotate(V(0, 0, 0), V(0, 0, 1), 90)       # local x -> y (depth)
    s = s.rotate(V(0, 0, 0), V(0, 1, 0), -90)          # local z -> -x (outward)
    s = s.rotate(V(0, 0, 0), V(0, 0, 1), -theta)       # follow the side taper
    return s.translate(V(-half_w(y) - outset, y, z))


# =============================================================================
# build
# =============================================================================
TURQ = cq.Color(0.16, 0.68, 0.68)
PURPLE = cq.Color(0.42, 0.17, 0.72)
PINK = cq.Color(1.0, 0.18, 0.58)
YELLOW = cq.Color(1.0, 0.78, 0.10)
WHITE = cq.Color(0.95, 0.95, 0.95)
BLACK = cq.Color(0.08, 0.08, 0.08)
SILVER = cq.Color(0.75, 0.75, 0.78)
GLASS = cq.Color(0.05, 0.05, 0.12)
GREEN = cq.Color(0.05, 0.35, 0.65)


def build():
    print("building parts ...")
    P = {}           # name -> (assembled shape, colour, print shape or None, qty)

    body = make_body()
    P["body"] = (body, TURQ, body.rotate(V(0, 0, 0), V(1, 0, 0), 90), 1)
    print("  body")
    bezel = make_bezel()
    P["bezel"] = (bezel, PURPLE, bezel.rotate(V(0, 0, 0), V(1, 0, 0), 90), 1)
    print("  bezel")
    panel = make_panel()
    P["control_panel"] = (panel, WHITE, panel.rotate(V(0, 0, 0), V(1, 0, 0), 90), 1)
    grille = make_grille()
    P["speaker_grille"] = (grille, YELLOW, grille.rotate(V(0, 0, 0), V(1, 0, 0), 90), 1)
    back = make_back_cover()
    P["back_cover"] = (back, TURQ, back.rotate(V(0, 0, 0), V(1, 0, 0), -90), 1)
    print("  panel, grille, back cover")
    tray = make_tray()
    P["electronics_tray"] = (tray, WHITE, tray, 1)
    plinth = make_plinth()
    P["base_plinth"] = (plinth, PINK, plinth.rotate(V(0, 0, 0), V(1, 0, 0), 180), 1)
    print("  tray, plinth")

    for end in ("front", "back"):
        foot = make_foot(end == "front")
        P[f"foot_{end}_left"] = (foot, YELLOW, foot, 1)
        P[f"foot_{end}_right"] = (foot.mirror("YZ"), YELLOW, foot.mirror("YZ"), 1)

    kb_p, kb_d, cap = make_knob_base(True), make_knob_base(False), make_knob_cap()
    gap = 1.0
    P["knob_base_power"] = (place_front(kb_p, PX, -PANEL_T - gap, K1Z), PINK, kb_p, 1)
    P["knob_base_dummy"] = (place_front(kb_d, PX, -PANEL_T, K2Z), PINK, kb_d, 1)
    caps = [place_front(cap.translate(V(0, 0, KNOB_SKIRT_H)), PX, y, z)
            for y, z in ((-PANEL_T - gap, K1Z), (-PANEL_T, K2Z))]
    P["knob_cap"] = (cq.Compound.makeCompound(caps), YELLOW, cap, 2)
    print("  feet, knobs")

    dome = make_dome()
    P["antenna_dome"] = (dome, YELLOW, dome, 1)
    tip = make_tip()
    rod = make_rod()
    tips, rods = [], []
    for side in (-1, 1):
        p0, dv = rod_start(side), rod_dir(side)
        ang = side * ROD_ANGLE
        r = rod.rotate(V(0, 0, 0), V(0, 1, 0), ang).translate(p0)
        rods.append(r)
        end = p0 + dv * (ROD_L - 8.5)
        tips.append(tip.rotate(V(0, 0, 0), V(0, 1, 0), ang).translate(end))
    P["antenna_tip"] = (cq.Compound.makeCompound(tips), PINK, tip, 2)
    P["antenna_rod_optional"] = (cq.Compound.makeCompound(rods), SILVER, rod.rotate(V(0, 0, 0), V(0, 1, 0), 90), 2)
    print("  antenna")

    # decorations (positions are only a suggestion - they are glued on)
    tbolt, tri, dot = make_top_bolt(), make_triangle(27.0), make_dot(20.0)
    lm = (-WF / 2 + FRONT_FILLET + XB - BZ_W / 2) / 2      # middle of the left margin
    P["deco_bolt_top"] = (tbolt, PINK, tbolt.rotate(V(0, 0, 0), V(1, 0, 0), 90), 1)
    cbolt = make_corner_bolt()
    P["deco_bolt_corner"] = (cbolt, PINK, corner_bolt_print_rotation(cbolt), 1)
    P["deco_triangle"] = (place_front(tri, lm, 0, 140), YELLOW, tri, 1)
    P["deco_dot"] = (place_front(dot, lm, 0, 102), PINK, dot, 1)
    zc = CK_Z0 + CK_SQ
    chk_front, chk_vert = make_checker(CK_FRONT_N), make_checker(10)
    vert_rot = (V(0, 0, 0), V(0, 0, 1), 90)
    wrap_l, wrap_black = make_checker_wrap()
    wrap_r = wrap_l.mirror("YZ")
    P["deco_checker_front"] = (place_front(chk_front, 0, 0, zc), WHITE, chk_front, 1)
    P["deco_checker_wrap_left"] = (wrap_l, WHITE, wrap_l, 1)
    P["deco_checker_wrap_right"] = (wrap_r, WHITE, wrap_r, 1)
    P["deco_checker_vertical"] = (place_left_side(chk_vert.rotate(*vert_rot), 17, 120),
                                  WHITE, chk_vert, 1)
    print("  decorations")

    # black squares of the checker strips (preview colour only)
    wrap_black = wrap_black.translate(V(-0.05, -0.05, 0))
    checker_black = cq.Compound.makeCompound([
        place_front(make_checker(CK_FRONT_N, part="squares"), 0, -0.05, zc),
        wrap_black, wrap_black.mirror("YZ"),
        place_left_side(make_checker(10, part="squares").rotate(*vert_rot), 17, 120, outset=0.05)])

    # reference (not printed): display module, speaker, cells
    disp = rbox_y(PCBX, PCBZ, PCB_W, PCB_H, 3, T + STACK, T + STACK + PCB_T)
    disp = disp.fuse(rbox_y(PCBX, PCBZ, LCD_W, LCD_H, 0, T, T + STACK))
    ref = {
        "ref_display": (disp, GREEN),
        "ref_screen": (rbox_y(XB, ZB, AA_W, AA_H, 0, T - 0.05, T + 0.2), GLASS),
        "ref_checker_black": (checker_black, BLACK),
        "ref_speaker": (cyl((SPK_X, T, SPK_Z), SPK_D, 5.2), BLACK),
        "ref_speaker_cloth": (rbox_y(PX, SPK_Z, PANEL_W - 1, GRILLE_Z1 - GRILLE_Z0 - 1, GRILLE_R,
                                     GRILLE_POCKET - GRILLE_CLOTH + 0.05, GRILLE_POCKET - 0.05), BLACK),
        "ref_cells": (cq.Compound.makeCompound([
            cyl((CELL_X + i * (CELL_D + 0.8), (TRAY_Y0 + TRAY_Y1) / 2 - CELL_L / 2,
                 T + TRAY_STANDOFF + TRAY_T + 1.5 + CELL_D / 2), CELL_D, CELL_L)
            for i in (-1, 0, 1)]), GREEN),
    }
    return P, ref


def tight_bbox(shape):
    """Exact bounding box from the tessellated mesh (OCC's quick box is loose
    for rotated curved faces, which would leave parts floating above the bed)."""
    from types import SimpleNamespace
    pts, _ = shape.tessellate(0.02, 0.1)
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    return SimpleNamespace(xmin=min(xs), xmax=max(xs), ymin=min(ys), ymax=max(ys),
                           zmin=min(zs), zmax=max(zs), xlen=max(xs) - min(xs),
                           ylen=max(ys) - min(ys), zlen=max(zs) - min(zs))


def export(P, ref):
    for sub in ("stl", "step", "preview"):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    assy = cq.Assembly(name="right_hand_tv_v2")
    for name, (asm, color, prn, qty) in P.items():
        assy.add(asm, name=name, color=color)
        asm.exportStl(os.path.join(OUT, "preview", f"{name}.stl"), 0.03, 0.1)
        if prn is not None:
            bb = tight_bbox(prn)
            prn = prn.translate(V(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))
            fn = name + (f"_x{qty}" if qty > 1 else "")
            prn.exportStl(os.path.join(OUT, "stl", f"{fn}.stl"), 0.03, 0.15)
            prn.exportStep(os.path.join(OUT, "step", f"{fn}.step"))
            bb = tight_bbox(prn)
            print(f"  {fn:28s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f} mm")
    for name, (shape, color) in ref.items():
        assy.add(shape, name=name, color=color)
        shape.exportStl(os.path.join(OUT, "preview", f"{name}.stl"), 0.03, 0.1)
    assy.export(os.path.join(OUT, "tv_assembly.step"))
    export_color_obj(P, ref)


# client-preview colours (picked from the reference picture)
SHOW_COLORS = {
    "turquoise": (0.13, 0.66, 0.66), "purple": (0.47, 0.18, 0.78),
    "pink": (1.0, 0.12, 0.56), "yellow": (1.0, 0.76, 0.05),
    "white": (0.96, 0.96, 0.96), "black": (0.05, 0.05, 0.05),
    "silver": (0.78, 0.78, 0.82), "screen": (0.10, 0.06, 0.25),
}
SHOW_PARTS = {
    "body": "turquoise", "back_cover": "turquoise", "bezel": "purple",
    "control_panel": "white", "speaker_grille": "yellow", "knob_cap": "yellow",
    "knob_base_power": "pink", "knob_base_dummy": "pink", "base_plinth": "pink",
    "foot_front_left": "yellow", "foot_front_right": "yellow",
    "foot_back_left": "yellow", "foot_back_right": "yellow", "antenna_dome": "yellow", "antenna_tip": "pink",
    "antenna_rod_optional": "silver", "deco_bolt_top": "pink", "deco_bolt_corner": "pink",
    "deco_triangle": "yellow", "deco_dot": "pink", "deco_checker_front": "white",
    "deco_checker_wrap_left": "white", "deco_checker_wrap_right": "white", "deco_checker_vertical": "white",
    "ref_checker_black": "black", "ref_speaker_cloth": "black", "ref_screen": "screen",
}


def export_color_obj(P, ref):
    """Assembled TV as one coloured OBJ (+MTL) - opens in colour in Bambu Studio."""
    shapes = {k: v[0] for k, v in P.items()}
    shapes.update({k: v[0] for k, v in ref.items()})
    path = os.path.join(OUT, "tv_client_preview.obj")
    with open(os.path.join(OUT, "tv_client_preview.mtl"), "w") as m:
        for name, (r, g, b) in SHOW_COLORS.items():
            m.write(f"newmtl {name}\nKd {r:.3f} {g:.3f} {b:.3f}\nKa 0 0 0\nd 1\n\n")
    base = 1
    with open(path, "w") as f:
        f.write("# Right Hand TV v2 - client preview (assembled, coloured)\nmtllib tv_client_preview.mtl\n")
        for name, col in SHOW_PARTS.items():
            if name not in shapes:
                continue
            verts, tris = shapes[name].tessellate(0.03, 0.1)
            f.write(f"o {name}\nusemtl {col}\n")
            for v in verts:
                f.write(f"v {v.x:.3f} {v.y:.3f} {v.z:.3f}\n")
            for a, b, c in tris:
                f.write(f"f {a + base} {b + base} {c + base}\n")
            base += len(verts)
    print("  coloured preview:", path)


def check(P, ref):
    """Interference checks between parts that must not touch."""
    pairs = [("base_plinth", "foot_front_left"), ("base_plinth", "foot_front_right"),
             ("base_plinth", "foot_back_left"), ("base_plinth", "foot_back_right"),
             ("base_plinth", "deco_checker_front"),
             ("speaker_grille", "ref_speaker_cloth"), ("body", "ref_speaker_cloth"),
             ("body", "deco_bolt_top"), ("bezel", "deco_bolt_top"), ("control_panel", "deco_bolt_top"),
             ("knob_base_power", "deco_bolt_top"), ("knob_cap", "deco_bolt_top"),
             ("body", "bezel"), ("body", "control_panel"), ("body", "speaker_grille"),
             ("body", "back_cover"), ("body", "electronics_tray"), ("body", "base_plinth"),
             ("body", "antenna_dome"), ("body", "deco_bolt_corner"), ("bezel", "deco_bolt_corner"),
             ("deco_bolt_corner", "deco_checker_vertical"), ("deco_bolt_corner", "deco_checker_wrap_left"),
             ("body", "deco_checker_wrap_left"), ("body", "deco_checker_wrap_right"),
             ("body", "deco_checker_front"), ("bezel", "deco_checker_front"),
             ("speaker_grille", "deco_checker_front"), ("base_plinth", "deco_checker_wrap_left"),
             ("deco_checker_front", "deco_checker_wrap_left"), ("deco_checker_front", "deco_checker_wrap_right"),
             ("bezel", "ref_display"), ("body", "ref_display"), ("bezel", "ref_screen"),
             ("body", "ref_speaker"), ("electronics_tray", "ref_cells"),
             ("body", "ref_cells"), ("body", "knob_base_power"), ("control_panel", "knob_base_power")]
    shapes = {k: v[0] for k, v in P.items()}
    shapes.update({k: v[0] for k, v in ref.items()})
    bad = False
    for a, b in pairs:
        vol = shapes[a].intersect(shapes[b]).Volume()
        flag = "OK " if vol < 1.0 else "HIT"
        bad |= vol >= 1.0
        print(f"  [{flag}] {a:18s} x {b:18s} overlap {vol:8.2f} mm3")
    return not bad


if __name__ == "__main__":
    parts, refs = build()
    print("interference check:")
    ok = check(parts, refs)
    print("exporting ...")
    export(parts, refs)
    print("done" if ok else "done (with overlaps - see above)")
    sys.exit(0 if ok else 1)
