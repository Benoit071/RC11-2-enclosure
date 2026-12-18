"""
Parametric 3D-printable enclosure for the AgOpenGPS RC11-2 (Teensy 4.1) rate-control board.
CadQuery script. Coordinates are the KiCad board coordinates (mm): board spans
x 20..179, y 30..160 ; AMPSEAL header on the y=160 edge, RJ45 on the y=30 edge.

Assembly principle
  The AMPSEAL 23-pin header shroud passes through the front wall, so the board
  cannot be dropped in from above. It is lowered onto the two side rails at the
  rear of the box, then slid forward until the header gasket bears against the
  inside of the front wall. Two rear clamps (screwed into M3 inserts in the floor)
  push the board forward (compressing the AMPSEAL gasket) and hold its rear edge down.
  The lid closes on a 2 mm sealing cord laid in the rim groove, with 6 x M3 screws.

Run:  python3 rc11_2_enclosure.py   -> STL + STEP files in ./out
"""
import cadquery as cq
import os

# ------------------------------------------------------------------ parameters
WALL        = 4.0     # wall thickness (also AMPSEAL panel thickness, TE spec 2..5 mm)
FLOOR       = 3.0     # floor thickness
RAIL_H      = 6.0     # board underside height above the floor top (pin clearance)
PCB_T       = 1.6
HEAD_ROOM   = 47.0    # free height above PCB top surface (Cytron on standoffs ~32 mm)
LID_T       = 3.0

# board outline (KiCad coords)
BX0, BX1, BY0, BY1 = 20.0, 179.0, 30.0, 160.0

# interior clearances around the board
CLR_LEFT    = 0.5
CLR_RIGHT   = 4.5     # TO-220 (U4) tab overhangs the right edge by ~3.6 mm
SLIDE       = 22.0    # rear gap = travel needed to slide the AMPSEAL shroud through the wall
FRONT_IN    = 164.0   # inner face of the front wall (KF2 terminal overhangs to y~163)

# AMPSEAL 776087-1 (23 pos, right angle) - footprint origin (70,146.5), pin row centre x=84
AMP_X       = 84.0
AMP_FACE    = 160.3   # sealing face of the header (footprint body edge)
AMP_PAD_X0, AMP_PAD_X1 = 56.0, 112.0   # local wall pad where the gasket bears
AMP_CUT_W   = 45.4    # TE: shroud 44.0-44.5 ; official RC11 box uses 45.4
AMP_CUT_Z0  = 0.6     # cut-out bottom, above PCB top surface
AMP_CUT_Z1  = 19.0    # cut-out top, above PCB top surface (TE drawing: 18.1)

# cable gland for Ethernet (rear wall)
GLAND_D     = 20.5    # M20x1.5 gland (use 16.5 for M16, 12.7 for PG7...)
GLAND_X     = 112.0
GLAND_DZ    = 27.0    # centre height above PCB top

# screws / inserts
INSERT_D    = 4.0     # M3 heat-set insert hole (check your inserts: 4.0-4.2)
INSERT_L    = 6.0
SCREW_D     = 3.4
BOSS_D      = 10.0
SEAL_W, SEAL_D = 2.2, 1.5   # groove for 2 mm cord (25 % compression)

# derived
X0, X1 = BX0 - CLR_LEFT, BX1 + CLR_RIGHT
Y0, Y1 = BY0 - SLIDE, FRONT_IN
Z_PCB_BOT = FLOOR + RAIL_H
Z_PCB_TOP = Z_PCB_BOT + PCB_T
H = Z_PCB_TOP + HEAD_ROOM          # rim height

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")
os.makedirs(OUT, exist_ok=True)

# interior outline (with the AMPSEAL pad notch in the front wall)
INNER = [(X0, Y0), (X1, Y0), (X1, Y1), (AMP_PAD_X1, Y1), (AMP_PAD_X1, AMP_FACE),
         (AMP_PAD_X0, AMP_FACE), (AMP_PAD_X0, Y1), (X0, Y1)]

def outline(off, z=0):
    w = cq.Workplane("XY").workplane(offset=z).polyline(INNER).close()
    return w if off == 0 else w.offset2D(off, "arc" if off > 0 else "intersection")

def prism(off, z0, h):
    return outline(off, z0).extrude(h)

# boss centres: 2 mm outside the outer faces, corners + middle of the long sides
OX0, OX1 = X0 - WALL, X1 + WALL
OY0, OY1 = Y0 - WALL, Y1 + WALL
BOSSES = [(OX0 - 2, OY0 - 2), (OX1 + 2, OY0 - 2), (OX0 - 2, OY1 + 2), (OX1 + 2, OY1 + 2),
          (OX0 - 2, (OY0 + OY1) / 2), (OX1 + 2, (OY0 + OY1) / 2)]
BOSS_H = 16.0

# ------------------------------------------------------------------ box
box = prism(WALL, 0, H).cut(prism(0, FLOOR, H))

# lid-screw bosses with a 45 deg cone underneath (support-free)
for (bx, by) in BOSSES:
    b = (cq.Workplane("XY").workplane(offset=H - BOSS_H).center(bx, by).circle(BOSS_D / 2).extrude(BOSS_H)
         .union(cq.Workplane("XY").workplane(offset=H - BOSS_H - BOSS_D / 2).center(bx, by)
                .circle(0.01).workplane(offset=BOSS_D / 2).circle(BOSS_D / 2).loft()))
    box = box.union(b)
    box = box.cut(cq.Workplane("XY").workplane(offset=H - INSERT_L).center(bx, by)
                  .circle(INSERT_D / 2).extrude(INSERT_L + 1))

# side rails the board slides on (kept clear of the THT pins: U8 pad @x24.7, U4 pad @x172.8)
for (rx0, rx1) in [(X0, 23.0), (174.8, X1)]:
    box = box.union(cq.Workplane("XY").box(rx1 - rx0, Y1 - Y0, RAIL_H, centered=False)
                    .translate((rx0, Y0, FLOOR)))

# floor bosses + inserts for the two rear clamps
CLAMP_X = [40.0, 160.0]
CLAMP_BOSS_Y = Y0 + 9.0
for cx in CLAMP_X:
    box = box.union(cq.Workplane("XY").workplane(offset=FLOOR).center(cx, CLAMP_BOSS_Y).circle(4.5).extrude(3.0))
    box = box.cut(cq.Workplane("XY").workplane(offset=FLOOR + 3.0 - 5.0).center(cx, CLAMP_BOSS_Y)
                  .circle(INSERT_D / 2).extrude(5.1))

# AMPSEAL cut-out through the pad wall
box = box.cut(cq.Workplane("XY").box(AMP_CUT_W, 20, AMP_CUT_Z1 - AMP_CUT_Z0, centered=(True, False, False))
              .translate((AMP_X, AMP_FACE - 2, Z_PCB_TOP + AMP_CUT_Z0)))

# Ethernet cable gland through the rear wall
box = box.cut(cq.Workplane("XZ").workplane(offset=-(Y0 + 1)).center(GLAND_X, Z_PCB_TOP + GLAND_DZ)
              .circle(GLAND_D / 2).extrude(WALL + 2))

# sealing-cord groove in the rim, following the wall centre line
groove = prism(WALL / 2 + SEAL_W / 2, H - SEAL_D, SEAL_D + 1).cut(prism(WALL / 2 - SEAL_W / 2, H - SEAL_D - 1, SEAL_D + 3))
box = box.cut(groove)

# variant without outside ears (fits 210 x 210 beds): 4 countersunk M4 holes in the floor,
# screwed from the inside before the board is fitted; flush heads, so nothing under the board path
FLOOR_HOLES = [(50.0, 55.0), (150.0, 55.0), (50.0, 140.0), (150.0, 140.0)]
CSK_D, CSK_HOLE = 8.4, 4.4          # M4 countersunk (ISO 10642 / DIN 7991)
box_no_ears = box
for (hx, hy) in FLOOR_HOLES:
    box_no_ears = box_no_ears.cut(cq.Workplane("XY").workplane(offset=-1).center(hx, hy)
                                  .circle(CSK_HOLE / 2).extrude(FLOOR + 2))
    csk_h = (CSK_D - CSK_HOLE) / 2   # 90 deg countersink
    box_no_ears = box_no_ears.cut(cq.Workplane("XY").workplane(offset=FLOOR - csk_h).center(hx, hy)
                                  .circle(CSK_HOLE / 2).workplane(offset=csk_h + 0.01).circle(CSK_D / 2).loft())

# mounting ears (bottom, left and right) with 5.5 mm slots
for ex, sgn in [(OX0, -1), (OX1, 1)]:
    for ey in [Y0 + 25, Y1 - 25]:
        ear = (cq.Workplane("XY").center(ex + sgn * 8, ey).rect(16, 22).extrude(4)
               .edges("|Z").fillet(3))
        ear = ear.cut(cq.Workplane("XY").center(ex + sgn * 9, ey).slot2D(11, 5.5, 90).extrude(5))
        box = box.union(ear)
        # gusset
        g = (cq.Workplane("XZ").polyline([(ex, 4), (ex + sgn * 10, 4), (ex, 14)]).close()
             .extrude(3).translate((0, ey + 1.5, 0)))
        box = box.union(g)

# ------------------------------------------------------------------ lid
# modelled in place (plate on top of the rim, skirt hanging inside); printed upside down
lid = prism(WALL, H, LID_T)
for (bx, by) in BOSSES:
    lid = lid.union(cq.Workplane("XY").workplane(offset=H).center(bx, by).circle(BOSS_D / 2).extrude(LID_T))
skirt = prism(-0.4, H - 3.0, 3.0).cut(prism(-2.0, H - 4.0, 5.0))   # locating skirt inside the walls
lid = lid.union(skirt)
for (bx, by) in BOSSES:
    lid = lid.cut(cq.Workplane("XY").workplane(offset=H - 1).center(bx, by).circle(SCREW_D / 2).extrude(LID_T + 2))
cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
txt = (cq.Workplane("XY").workplane(offset=H + LID_T - 0.6).center(cx, cy)
       .text("RC11-2  Rate Control", 10, 1.0, combine=False, kind="bold", halign="center", valign="center"))
lid = lid.cut(txt)
lid_print = lid.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, H + LID_T))

# ------------------------------------------------------------------ rear clamp (print 2)
# block that pushes the board edge forward + lip that holds it down
CW = 16.0
c_y0, c_y1 = Y0 + 1.0, BY0            # from near the rear wall up to the board edge
z0 = FLOOR + 3.0                      # sits on the floor boss
clamp = cq.Workplane("XY").box(CW, c_y1 - c_y0, Z_PCB_TOP - z0, centered=(True, False, False)).translate((0, c_y0, z0))
clamp = clamp.union(cq.Workplane("XY").box(CW, c_y1 + 3.0 - c_y0, 3.0, centered=(True, False, False))
                    .translate((0, c_y0, Z_PCB_TOP)))
clamp = clamp.cut(cq.Workplane("XY").center(0, CLAMP_BOSS_Y).slot2D(3.4 + 4, 3.4, 90).extrude(40))   # +/-2 mm adjust
clamp = clamp.cut(cq.Workplane("XY").workplane(offset=Z_PCB_TOP + 3.0 - 2.0).center(0, CLAMP_BOSS_Y)
                  .slot2D(6.2 + 4, 6.2, 90).extrude(3))   # screw head recess
# floor-boss clearance underneath not needed: block sits on top of the boss
clamp_print = clamp.translate((0, -c_y0, -z0))

# ------------------------------------------------------------------ AMPSEAL test coupon
# small piece of the front wall to check the cut-out on the real board before the long print.
# The shelf at the back supports the PCB underside, so the cut-out sits at its true height.
cw = AMP_CUT_W + 14
coupon = cq.Workplane("XY").box(cw, WALL, (Z_PCB_TOP + AMP_CUT_Z1 + 5) - (Z_PCB_BOT - 6), centered=(True, False, False)) \
    .translate((0, 0, Z_PCB_BOT - 6))
coupon = coupon.cut(cq.Workplane("XY").box(AMP_CUT_W, WALL + 2, AMP_CUT_Z1 - AMP_CUT_Z0, centered=(True, False, False))
                    .translate((0, -1, Z_PCB_TOP + AMP_CUT_Z0)))
coupon = coupon.union(cq.Workplane("XY").box(cw, 12.0 + 0.3, 6, centered=(True, False, False))
                      .translate((0, -12.3, Z_PCB_BOT - 6)))
coupon = coupon.cut(cq.Workplane("XY").box(AMP_CUT_W + 8, 13, 7, centered=(True, False, False))
                    .translate((0, -13, Z_PCB_BOT - 6.5)))   # leave only side shelves (clear header pins)
coupon_print = coupon.rotate((0, 0, 0), (1, 0, 0), -90)
coupon_print = coupon_print.translate((0, 0, -coupon_print.val().BoundingBox().zmin))

# ------------------------------------------------------------------ export
def export(shape, name):
    cq.exporters.export(shape, os.path.join(OUT, name + ".stl"), tolerance=0.05, angularTolerance=0.15)
    cq.exporters.export(shape, os.path.join(OUT, name + ".step"))

if __name__ == "__main__":
    export(box, "RC11-2_boitier")
    export(box_no_ears, "RC11-2_boitier_sans_pattes")
    export(lid_print, "RC11-2_couvercle")
    export(clamp_print, "RC11-2_bride_arriere_x2")
    export(coupon_print, "RC11-2_test_decoupe_AMPSEAL")
    bb = box.val().BoundingBox()
    print("box  %.1f x %.1f x %.1f mm" % (bb.xlen, bb.ylen, bb.zlen))
    bb = lid.val().BoundingBox()
    print("lid  %.1f x %.1f x %.1f mm" % (bb.xlen, bb.ylen, bb.zlen))
    print("PCB top z=%.1f  rim z=%.1f  interior %.1f x %.1f" % (Z_PCB_TOP, H, X1 - X0, Y1 - Y0))
