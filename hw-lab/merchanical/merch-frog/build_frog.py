"""Wind-up jumping frog toy (发条跳蛙) — parametric FreeCAD model.

Run inside FreeCAD (GUI, via freecad-mcp `execute_code`) or headless with
`freecadcmd build_frog.py`:

    exec(compile(open('/home/he/ai/hw-lab/merchanical/merch-frog/build_frog.py').read(),
                 'build_frog.py', 'exec'))

All dimensions in millimetres.  Origin: body centre in XY, Z = 0 at the ground
plane (feet / belly support plane).  +X is the snout, +Z is up.
Change the values in PARAMS and re-run to rebuild the whole document.

Sub-assemblies
--------------
Shell     : Body_Lower / Body_Upper — hollow elliptical shell, split at the
            parting plane, 4 alignment pillars with Ø2 press pins (no screws),
            frog eyes with recessed pupils fused into the upper half, mouth
            slot cut in the front of the lower half, side bushings for the
            wind-up key and the hind-leg shaft.
Movement  : Barrel + Mainspring (flat spiral ribbon), GreatWheel 40T,
            Pinion_A 10T, Gear_G2 16T, Pinion_B 10T, Gear_G3 20T (crank wheel),
            three Ø6 arbors, crank pin, connecting rod, kick lever, hip shaft,
            movement plate, outside butterfly wind-up key.
Legs      : Hind legs (hip disc + thigh + shin + webbed foot, one extruded
            plate each side) and front feet under the chest.
"""

import math
import os
from math import pi, cos, sin, tan, acos, radians, sqrt, atan2, hypot

import FreeCAD as App
import Part
from FreeCAD import Vector

try:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:                                    # exec() without __file__
    BASE_DIR = "/home/he/ai/hw-lab/merchanical/merch-frog"

DOC_NAME = "WindUpFrog"

# --------------------------------------------------------------------- params
PARAMS = {
    # --- body shell ---------------------------------------------------------
    "body_a": 55.0,          # outer ellipse semi-axis, X (snout direction)
    "body_b": 36.0,          # outer ellipse semi-axis, Y
    "body_H": 42.0,          # outer shell height
    "body_z0": 6.0,          # belly plane above ground (front/hind feet below)
    "wall": 2.4,             # shell wall thickness
    "floor": 3.0,            # lower-shell floor thickness
    "fillet_bot": 9.0,       # outer bottom rim fillet
    "fillet_top": 20.0,      # outer top rim fillet
    "parting_z": 31.0,       # parting plane height (above ground)
    # --- eyes / mouth -------------------------------------------------------
    "eye_r": 9.5,
    "eye_xy": (28.0, 18.5),  # x, |y|
    "eye_sink": 0.45,        # fraction of eye radius buried in the shell
    "pupil_r": 2.6,
    "pupil_depth": 4.0,
    "mouth_z": (15.6, 17.0),
    "mouth_x0": 22.0,
    # --- alignment pillars (no screws) -------------------------------------
    "post_r": 3.2,
    "post_xy": (33.0, 21.0),
    "pin_r": 1.0,            # Ø2 press pin on the upper pillar
    "pin_len": 3.5,
    "hole_r": 1.2,           # Ø2.4 hole in the lower post
    "hole_depth": 4.0,
    # --- gear train ---------------------------------------------------------
    "module": 0.8,
    "pa_deg": 20.0,
    "z_great": 40, "z_pinion": 10, "z_g2": 16, "z_g3": 20,
    "mesh_clear": 0.06,      # extra centre distance (= backlash)
    "A1": (-20.0, 27.0),     # great wheel / barrel / key axis (x, z)
    "ang12": -10.0,          # A1 -> A2 direction, degrees
    "ang23": -15.0,          # A2 -> A3 direction, degrees
    "gear_th": 3.4,
    "y_great": 0.0,          # great wheel + pinion A plane start (Y)
    "y_g2": 3.8,             # gear G2 + pinion B plane start
    "y_g3": 7.6,             # final wheel G3 plane start
    # --- barrel / mainspring ------------------------------------------------
    "barrel_y": (-12.0, -2.0),
    "barrel_r": 15.0,
    "barrel_wall": 1.2,
    "barrel_cap": 1.0,
    "spring_y": (-8.6, -3.4),
    "spring_r": (4.6, 12.9),
    "spring_turns": 3.5,
    "spring_w": 0.9,
    # --- arbors / pins ------------------------------------------------------
    "arbor_r": 3.0,
    "arbor_bore": 3.1,
    "arbor1_y": (-16.0, 32.0),
    "arbor2_y": (-4.0, 10.0),
    "arbor3_y": (-2.0, 12.6),
    "hip_shaft_r": 3.5,
    "hip_bore_r": 3.6,
    "hip_y": (-46.0, 46.0),
    # --- crank / rod / lever ------------------------------------------------
    "crank_r": 5.0,
    "crank_pin_r": 1.8,
    "crank_ang": 45.0,
    "rod_w": 8.0,
    "rod_th": 2.0,
    "y_lever": 11.4,
    "y_rod": 14.8,
    "lever_pin": (-28.0, 33.0),
    "lever_w": 7.0,
    "lever_boss_r": 6.0,
    "lever_pin_r": 2.0,
    # --- wind-up key --------------------------------------------------------
    "key_shaft_r": 3.3,
    "key_y0": 28.0,
    "key_handle_y": (41.0, 45.6),
    "key_hub_r": 6.0,
    "key_lobe_r": 7.0,
    "key_lobe_off": 9.5,
    "key_hole_r": 2.5,
    # --- legs ---------------------------------------------------------------
    "hip": (-38.0, 25.0),
    "knee": (6.0, 16.0),
    "ankle": (-30.0, 7.5),
    "foot_end": (-52.0, 5.6),
    "toe_tips": ((-63.0, 3.0), (-65.0, 5.6), (-63.0, 8.2)),
    "thigh_w": 12.0,
    "shin_w": 11.0,
    "foot_w": 6.2,
    "toe_w": 3.6,
    "leg_th": 8.0,
    "leg_y": 37.5,           # inner face of the right leg plate
    "hip_boss_r": 6.0,
    "front_foot": {"x": (24.0, 43.0), "y": (5.5, 15.5), "z": 6.0,
                   "toe_r": 2.4, "toe_x": 44.0, "toe_y": (7.7, 10.5, 13.3)},
    # --- misc ---------------------------------------------------------------
    "stl_deflection": 0.05,
}


# -------------------------------------------------------------------- helpers
def bx(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, Vector(x0, y0, z0))


def cyl_y(r, y0, y1, cx, cz):
    return Part.makeCylinder(r, y1 - y0, Vector(cx, y0, cz), Vector(0, 1, 0))


def cyl_z(r, z0, z1, cx, cy):
    return Part.makeCylinder(r, z1 - z0, Vector(cx, cy, z0), Vector(0, 0, 1))


def _ccw(pts):
    """Return the 2D point list with positive (CCW) signed area."""
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return pts if a >= 0 else list(reversed(pts))


def plate_xz(pts, thick, y0):
    """Extrude a 2D outline given in the XZ plane along +Y from y0."""
    vecs = [Vector(p[0], p[1], 0.0) for p in _ccw(pts)]
    face = Part.Face(Part.makePolygon(vecs + [vecs[0]]))
    sol = face.extrude(Vector(0, 0, thick))
    sol.rotate(Vector(0, 0, 0), Vector(1, 0, 0), 90.0)
    sol.translate(Vector(0, y0 + thick, 0))
    return sol


def bar_pts(p0, p1, w):
    """Rectangle (4 points in XZ) along the segment p0-p1 with width w."""
    x0, z0 = p0
    x1, z1 = p1
    L = hypot(x1 - x0, z1 - z0)
    nx, nz = -(z1 - z0) / L * w / 2.0, (x1 - x0) / L * w / 2.0
    return [(x0 + nx, z0 + nz), (x1 + nx, z1 + nz),
            (x1 - nx, z1 - nz), (x0 - nx, z0 - nz)]


def gear_solid(teeth, m, thick, y0, cx, cz, phase, bore_r, pa_deg=20.0):
    """Involute spur gear in the XZ plane, axis along +Y, spanning [y0, y0+thick]."""
    R = m * teeth / 2.0
    ra = R + 0.8 * m
    rf = R - 1.0 * m
    rb = R * cos(radians(pa_deg))
    inv = lambda a: tan(a) - a
    inv_pa = inv(radians(pa_deg))
    s_half = (pi * m / 2.0) / (2.0 * R)      # half tooth angle at pitch circle
    psi_base = s_half + inv_pa
    lo = max(rf, rb)
    n = 5
    radii = ([rf] if rf < rb - 1e-9 else []) + \
            [lo + (ra - lo) * j / n for j in range(n + 1)]
    pts = []
    for k in range(teeth):
        c = phase + 2.0 * pi * k / teeth
        up = []
        for r in radii:
            psi = psi_base if r <= rb else psi_base - inv(acos(min(1.0, rb / r)))
            psi = max(psi, 0.05 / R)
            up.append((c - psi, r))
        dn = [(2.0 * c - a, r) for (a, r) in reversed(up)]
        for a, r in up + dn:
            pts.append((cx + r * cos(a), cz + r * sin(a)))
        pts.append((cx + rf * cos(c + pi / teeth), cz + rf * sin(c + pi / teeth)))
    sol = plate_xz(pts, thick, y0)
    if bore_r > 0:
        sol = sol.cut(cyl_y(bore_r, y0 - 1.0, y0 + thick + 1.0, cx, cz))
    return sol


def spiral_solid(r0, r1, turns, width, y0, y1, cx, cz, n_per_turn=40):
    """Flat spiral ribbon (mainspring) in the XZ plane, extruded along Y."""
    n = int(turns * n_per_turn)
    outer, inner = [], []
    for i in range(n + 1):
        t = 2.0 * pi * turns * i / n
        r = r0 + (r1 - r0) * i / n
        outer.append((cx + (r + width / 2.0) * cos(t), cz + (r + width / 2.0) * sin(t)))
        inner.append((cx + (r - width / 2.0) * cos(t), cz + (r - width / 2.0) * sin(t)))
    return plate_xz(outer + list(reversed(inner)), y1 - y0, y0)


def _clean(s):
    """No-op placeholder: no extra shape cleaning is applied.

    The shell is a filleted, boolean-heavy solid whose faces are B-splines.
    removeSplitter() (ShapeUpgrade_UnifySameDomain) corrupts this shape on
    OCCT 7.x / FreeCAD 1.1 — it reports a volume of 2.6e6 mm3 and an invalid
    solid — while the un-cleaned boolean result is valid and correct. So the
    helper deliberately returns the shape untouched.
    """
    return s


def top_z(shape, x, y, z0=0.0, z1=80.0):
    """Z of the uppermost surface of `shape` above (x, y)."""
    probe = bx(x - 0.05, x + 0.05, y - 0.05, y + 0.05, z0, z1)
    inter = shape.common(probe)
    return inter.BoundBox.ZMax


# ---------------------------------------------------------------------- gears
def gear_positions(p):
    a1 = p["A1"]
    d12 = p["module"] * (p["z_great"] + p["z_pinion"]) / 2.0 + p["mesh_clear"]
    t12 = radians(p["ang12"])
    a2 = (a1[0] + d12 * cos(t12), a1[1] + d12 * sin(t12))
    d23 = p["module"] * (p["z_g2"] + p["z_pinion"]) / 2.0 + p["mesh_clear"]
    t23 = radians(p["ang23"])
    a3 = (a2[0] + d23 * cos(t23), a2[1] + d23 * sin(t23))
    return a1, a2, a3


# ---------------------------------------------------------------------- build
def build():
    p = PARAMS
    if DOC_NAME in App.listDocuments():
        App.closeDocument(DOC_NAME)
    doc = App.newDocument(DOC_NAME)
    doc.Label = "WindUpFrog"

    def group(name, label):
        g = doc.addObject("App::DocumentObjectGroup", name)
        g.Label = label
        return g

    g_shell = group("Shell", "壳体 Shell")
    g_mech = group("Mechanism", "机芯 Mechanism")
    g_legs = group("Legs", "腿 Legs")

    def add(g, name, label, shape, color=None):
        o = doc.addObject("Part::Feature", name)
        o.Label = label
        o.Shape = shape
        g.addObject(o)
        try:
            if color:
                o.ViewObject.ShapeColor = color
        except Exception:
            pass
        return o

    # ------------------------------------------------------------- shell outer
    a, b, H, z0 = p["body_a"], p["body_b"], p["body_H"], p["body_z0"]
    top = z0 + H
    ell = Part.Ellipse(Vector(0, 0, z0), a, b)
    outer = Part.Face(Part.Wire([ell.toShape()])).extrude(Vector(0, 0, H))
    outer = outer.makeFillet(p["fillet_bot"], [
        e for e in outer.Edges
        if abs(e.BoundBox.ZMax - z0) < 1e-6 and abs(e.BoundBox.ZMin - z0) < 1e-6])
    outer = outer.makeFillet(p["fillet_top"], [
        e for e in outer.Edges
        if abs(e.BoundBox.ZMax - top) < 1e-6 and abs(e.BoundBox.ZMin - top) < 1e-6])

    # ------------------------------------------------------------- shell cavity
    w, f = p["wall"], p["floor"]
    zc0 = z0 + f
    zc1 = top - w
    Hc = zc1 - zc0
    ell_in = Part.Ellipse(Vector(0, 0, zc0), a - w, b - w)
    cavity = Part.Face(Part.Wire([ell_in.toShape()])).extrude(Vector(0, 0, Hc))
    cavity = cavity.makeFillet(max(p["fillet_bot"] - w, 2.0), [
        e for e in cavity.Edges
        if abs(e.BoundBox.ZMax - zc0) < 1e-6 and abs(e.BoundBox.ZMin - zc0) < 1e-6])
    cavity = cavity.makeFillet(p["fillet_top"] - w, [
        e for e in cavity.Edges
        if abs(e.BoundBox.ZMax - zc1) < 1e-6 and abs(e.BoundBox.ZMin - zc1) < 1e-6])

    shell = outer.cut(cavity)
    zp = p["parting_z"]
    lower = shell.common(bx(-80, 80, -60, 60, 0, zp))
    upper = shell.common(bx(-80, 80, -60, 60, zp, 90))

    # --------------------------------------------------------- alignment pillars
    post_r, pin_r = p["post_r"], p["pin_r"]
    px, py = p["post_xy"]
    posts_lo, pillars_up, pins_up, holes_lo = [], [], [], []
    for sx in (1, -1):
        for sy in (1, -1):
            x, y = sx * px, sy * py
            posts_lo.append(cyl_z(post_r, z0, zp, x, y).common(outer))
            pillars_up.append(cyl_z(post_r, zp, top, x, y).common(outer))
            pins_up.append(cyl_z(pin_r, zp - p["pin_len"], zp + 2.0, x, y))
            holes_lo.append(cyl_z(p["hole_r"], zp - p["hole_depth"], zp + 1.0, x, y))
    # The mouth slot must be cut before the alignment posts are fused: the slot
    # spans the full width and would otherwise slice the free-standing posts
    # into floating pieces.
    lower = lower.cut(bx(p["mouth_x0"], 70.0, -45.0, 45.0,
                         p["mouth_z"][0], p["mouth_z"][1]))
    lower = lower.fuse(posts_lo)
    upper = upper.fuse(pillars_up)

    # ------------------------------------------------------------------- eyes
    er = p["eye_r"]
    ex, ey = p["eye_xy"]
    eyes, pupils = [], []
    for sy in (1, -1):
        zs = top_z(outer, ex, sy * ey)
        # keep the sphere above the parting plane so it never bites into the
        # lower shell half
        ez = max(zs - er * p["eye_sink"], zp + er + 0.1)
        eyes.append(Part.makeSphere(er, Vector(ex, sy * ey, ez)))
        pupils.append(cyl_z(p["pupil_r"], ez + er - p["pupil_depth"] - 0.5,
                            ez + er + 2.0, ex, sy * ey))
    upper = upper.fuse(eyes)

    # ------------------------------------------------------- shell bushings
    a1, a2, a3 = gear_positions(p)
    # wind-up key bushing on the +Y side wall, flush with the parting plane
    key_boss = cyl_y(5.5, 22.0, 37.5, a1[0], a1[1]).common(outer).common(
        bx(-80, 80, -60, 60, 0, zp))
    lower = lower.fuse(key_boss)
    # hind-leg (hip) bushings on both sides
    hip = p["hip"]
    hip_boss = cyl_y(p["hip_boss_r"], 20.0, 37.5, hip[0], hip[1]).common(outer).common(
        bx(-80, 80, -60, 60, 0, zp))
    lower = lower.fuse([hip_boss])

    # ------------------------------------------------------------ cuts: lower
    cut_lo = [
        # Ø2.4 pin holes in the alignment posts
        *holes_lo,
        # wind-up key / barrel arbor hole through the +Y wall
        cyl_y(3.6, 20.0, 40.0, a1[0], a1[1]),
        # hip shaft hole through both bushings
        cyl_y(3.9, -50.0, 50.0, hip[0], hip[1]),
    ]
    lower = lower.cut(cut_lo)

    # ------------------------------------------------------------ cuts: upper
    upper = upper.cut(pupils + pins_up)

    lower = _clean(lower)
    upper = _clean(upper)

    add(g_shell, "Body_Lower", "Body_Lower 下壳", lower, (0.18, 0.45, 0.28))
    add(g_shell, "Body_Upper", "Body_Upper 上壳", upper, (0.25, 0.55, 0.32))

    # ------------------------------------------------------------------ barrel
    by0, by1 = p["barrel_y"]
    br, bw = p["barrel_r"], p["barrel_wall"]
    barrel = cyl_y(br, by0, by1, a1[0], a1[1]).cut(
        cyl_y(br - bw, by0 + p["barrel_cap"], by1 + 1.0, a1[0], a1[1])).cut(
        cyl_y(p["arbor_bore"] + 0.05, by0 - 1.0, by1 + 1.0, a1[0], a1[1]))
    add(g_mech, "Barrel", "Barrel 发条盒", barrel, (0.8, 0.72, 0.45))

    spring = spiral_solid(p["spring_r"][0], p["spring_r"][1], p["spring_turns"],
                          p["spring_w"], p["spring_y"][0], p["spring_y"][1],
                          a1[0], a1[1])
    add(g_mech, "Mainspring", "Mainspring 发条", spring, (0.55, 0.6, 0.66))

    # ------------------------------------------------------------- gear train
    m, th = p["module"], p["gear_th"]
    t12 = radians(p["ang12"])
    t23 = radians(p["ang23"])
    # phases: gear1 tooth points at gear2, gear2 gap faces gear1
    ph_great = t12
    ph_pinA = (t12 + pi) - pi / p["z_pinion"]
    ph_g2 = t23
    ph_pinB = (t23 + pi) - pi / p["z_pinion"]

    great = gear_solid(p["z_great"], m, th, p["y_great"], a1[0], a1[1],
                       ph_great, p["arbor_bore"], p["pa_deg"])
    pinA = gear_solid(p["z_pinion"], m, th, p["y_great"], a2[0], a2[1],
                      ph_pinA, p["arbor_bore"], p["pa_deg"])
    g2 = gear_solid(p["z_g2"], m, th, p["y_g2"], a2[0], a2[1],
                    ph_g2, p["arbor_bore"], p["pa_deg"])
    pinB = gear_solid(p["z_pinion"], m, th, p["y_g2"], a3[0], a3[1],
                      ph_pinB, p["arbor_bore"], p["pa_deg"])
    g3 = gear_solid(p["z_g3"], m, th, p["y_g3"], a3[0], a3[1],
                    radians(p["crank_ang"]) + 0.3, p["arbor_bore"], p["pa_deg"])

    add(g_mech, "GreatWheel", "GreatWheel 40T 大齿轮", great, (0.85, 0.78, 0.35))
    add(g_mech, "Pinion_A", "Pinion_A 10T 小齿轮", pinA, (0.85, 0.78, 0.35))
    add(g_mech, "Gear_G2", "Gear_G2 16T 过轮", g2, (0.85, 0.78, 0.35))
    add(g_mech, "Pinion_B", "Pinion_B 10T 小齿轮", pinB, (0.85, 0.78, 0.35))
    add(g_mech, "Gear_G3", "Gear_G3 20T 曲柄轮", g3, (0.85, 0.65, 0.3))

    # crank pin: pressed through a hole in G3, extends to the rod plane
    cr, ca = p["crank_r"], radians(p["crank_ang"])
    P = (a3[0] + cr * cos(ca), a3[1] + cr * sin(ca))
    g3 = g3.cut(cyl_y(p["crank_pin_r"] + 0.05, p["y_g3"] - 1.0, p["y_g3"] + th + 1.0, *P))
    doc.getObject("Gear_G3").Shape = g3
    crank_pin = cyl_y(p["crank_pin_r"], p["y_g3"] + 1.4, p["y_rod"] + p["rod_th"] + 1.2, *P)
    add(g_mech, "Crank_Pin", "Crank_Pin 曲柄销", crank_pin, (0.35, 0.37, 0.4))

    # arbors
    add(g_mech, "Arbor_A1", "Arbor_A1 发条轴", cyl_y(p["arbor_r"], *p["arbor1_y"], *a1), (0.4, 0.42, 0.45))
    add(g_mech, "Arbor_A2", "Arbor_A2 过轮轴", cyl_y(p["arbor_r"], *p["arbor2_y"], *a2), (0.4, 0.42, 0.45))
    add(g_mech, "Arbor_A3", "Arbor_A3 曲柄轴", cyl_y(p["arbor_r"], *p["arbor3_y"], *a3), (0.4, 0.42, 0.45))

    # movement plate (rests on the cavity floor, carries the three arbors)
    plate = bx(-42.0, 30.0, -15.0, -13.0, zc0 + 0.05, 41.0)
    plate = plate.makeFillet(5.0, [
        e for e in plate.Edges
        if abs(e.Vertexes[0].Point.y - e.Vertexes[1].Point.y) > 1.0])
    plate = plate.cut([cyl_y(p["arbor_r"] + 0.1, -16.0, -12.0, *a1),
                       cyl_y(p["arbor_r"] + 0.1, -16.0, -12.0, *a2),
                       cyl_y(p["arbor_r"] + 0.1, -16.0, -12.0, *a3)])
    add(g_mech, "Movement_Plate", "Movement_Plate 机芯夹板", plate, (0.5, 0.52, 0.56))

    # --------------------------------------------------- connecting rod / lever
    L = p["lever_pin"]
    y_r = p["y_rod"]
    rod = plate_xz(bar_pts(P, L, p["rod_w"]), p["rod_th"], y_r)
    rod = rod.fuse([cyl_y(p["rod_w"] / 2.0, y_r, y_r + p["rod_th"], *P),
                    cyl_y(p["rod_w"] / 2.0, y_r, y_r + p["rod_th"], *L)])
    rod = rod.cut([cyl_y(p["crank_pin_r"] + 0.25, y_r - 1.0, y_r + p["rod_th"] + 1.0, *P),
                   cyl_y(p["lever_pin_r"] + 0.15, y_r - 1.0, y_r + p["rod_th"] + 1.0, *L)])
    add(g_mech, "Connecting_Rod", "Connecting_Rod 连杆", rod, (0.72, 0.2, 0.2))

    y_l = p["y_lever"]
    lever = plate_xz(bar_pts(hip, L, p["lever_w"]), p["rod_th"], y_l)
    lever = lever.fuse([cyl_y(p["lever_boss_r"], y_l, y_l + p["rod_th"], *hip),
                        cyl_y(p["lever_w"] / 2.0, y_l, y_l + p["rod_th"], *L),
                        cyl_y(p["lever_pin_r"], y_l - 1.0, y_r + p["rod_th"] + 1.2, *L)])
    lever = lever.cut(cyl_y(p["hip_bore_r"], y_l - 1.0, y_l + p["rod_th"] + 1.0, *hip))
    add(g_mech, "Kick_Lever", "Kick_Lever 拨腿摆杆", lever, (0.72, 0.35, 0.2))

    add(g_mech, "Hip_Shaft", "Hip_Shaft 髋轴", cyl_y(p["hip_shaft_r"], *p["hip_y"], *hip),
        (0.4, 0.42, 0.45))

    # ------------------------------------------------------------- wind-up key
    ksr, ky0 = p["key_shaft_r"], p["key_y0"]
    key = cyl_y(ksr, ky0, p["key_handle_y"][0] + 1.0, *a1)
    key = key.fuse([
        cyl_y(p["key_hub_r"], p["key_handle_y"][0], p["key_handle_y"][1], *a1),
        cyl_y(p["key_lobe_r"], p["key_handle_y"][0], p["key_handle_y"][1],
              a1[0] + p["key_lobe_off"], a1[1]),
        cyl_y(p["key_lobe_r"], p["key_handle_y"][0], p["key_handle_y"][1],
              a1[0] - p["key_lobe_off"], a1[1]),
    ])
    key = key.cut([
        cyl_y(p["key_hole_r"], p["key_handle_y"][0] - 1.0, p["key_handle_y"][1] + 1.0,
              a1[0] + p["key_lobe_off"], a1[1]),
        cyl_y(p["key_hole_r"], p["key_handle_y"][0] - 1.0, p["key_handle_y"][1] + 1.0,
              a1[0] - p["key_lobe_off"], a1[1]),
        # socket for the arbor end
        cyl_y(p["arbor_r"] + 0.15, ky0 - 0.5, p["arbor1_y"][1] + 0.2, *a1),
    ])
    add(g_mech, "Wind_Key", "Wind_Key 发条钥匙", key, (0.85, 0.55, 0.15))

    # ------------------------------------------------------------------- legs
    H_, K_, A_, B_ = p["hip"], p["knee"], p["ankle"], p["foot_end"]
    leg_parts = [plate_xz(bar_pts(H_, K_, p["thigh_w"]), p["leg_th"], 0.0),
                 plate_xz(bar_pts(K_, A_, p["shin_w"]), p["leg_th"], 0.0),
                 plate_xz(bar_pts(A_, B_, p["foot_w"]), p["leg_th"], 0.0)]
    for tip in p["toe_tips"]:
        leg_parts.append(plate_xz(bar_pts(B_, tip, p["toe_w"]), p["leg_th"], 0.0))
    leg_parts.append(cyl_y(6.0, 0.0, p["leg_th"], *H_))
    leg_parts.append(cyl_y(5.5, 0.0, p["leg_th"], *K_))
    leg_parts.append(cyl_y(4.0, 0.0, p["leg_th"], *A_))
    leg_parts.append(cyl_y(3.6, 0.0, p["leg_th"], *B_))
    for tip in p["toe_tips"]:
        leg_parts.append(cyl_y(p["toe_w"] / 2.0, 0.0, p["leg_th"], *tip))
    leg = leg_parts[0].fuse(leg_parts[1:])
    leg = leg.cut(cyl_y(p["hip_bore_r"], -1.0, p["leg_th"] + 1.0, *H_))
    leg = _clean(leg)
    leg_L = leg.copy()
    leg_L.translate(Vector(0, -p["leg_y"] - p["leg_th"], 0))
    leg_R = leg.copy()
    leg_R.translate(Vector(0, p["leg_y"], 0))
    add(g_legs, "HindLeg_L", "HindLeg_L 左后腿", leg_L, (0.22, 0.5, 0.3))
    add(g_legs, "HindLeg_R", "HindLeg_R 右后腿", leg_R, (0.22, 0.5, 0.3))

    ff = p["front_foot"]
    foot = bx(ff["x"][0], ff["x"][1], ff["y"][0], ff["y"][1], 0.0, ff["z"])
    foot = foot.fuse([cyl_z(ff["toe_r"], 0.0, ff["z"], ff["toe_x"], ty)
                      for ty in ff["toe_y"]])
    foot = _clean(foot)
    foot_L = foot.copy()
    foot_L.translate(Vector(0, -sum(ff["y"]), 0))
    add(g_legs, "FrontFoot_L", "FrontFoot_L 左前脚", foot_L, (0.28, 0.56, 0.32))
    add(g_legs, "FrontFoot_R", "FrontFoot_R 右前脚", foot.copy(), (0.28, 0.56, 0.32))

    # ------------------------------------------------------------ view defaults
    doc.recompute()
    hidden = ("Barrel", "Mainspring", "Movement_Plate", "GreatWheel", "Pinion_A",
              "Gear_G2", "Pinion_B", "Gear_G3", "Arbor_A1", "Arbor_A2",
              "Arbor_A3", "Crank_Pin", "Connecting_Rod", "Kick_Lever", "Hip_Shaft")
    for o in doc.Objects:
        if o.TypeId != "Part::Feature":
            continue
        try:
            o.ViewObject.Visibility = o.Name not in hidden
        except Exception:
            pass
    try:
        App.ActiveDocument = doc
        Gui.activeDocument().activeView().viewAxometric()
        Gui.SendMsgToActiveView("ViewFit")
    except Exception:
        pass
    return doc


# --------------------------------------------------------------------- report
def check_pairs(doc):
    """Interference checks between parts that must not overlap."""
    def solid(name):
        return doc.getObject(name).Shape

    tests = [
        ("Body_Lower", "Body_Upper"), ("Body_Lower", "GreatWheel"),
        ("Body_Upper", "GreatWheel"), ("Body_Lower", "Gear_G3"),
        ("Body_Upper", "Connecting_Rod"), ("Body_Lower", "Kick_Lever"),
        ("Body_Lower", "Barrel"), ("Body_Upper", "Kick_Lever"),
        ("Body_Lower", "HindLeg_R"), ("Body_Lower", "FrontFoot_R"),
        ("Body_Lower", "Movement_Plate"), ("Body_Lower", "Wind_Key"),
        ("GreatWheel", "Pinion_A"), ("Gear_G2", "Pinion_B"),
        ("GreatWheel", "Gear_G2"), ("Pinion_A", "Gear_G4" if False else "Gear_G2"),
        ("Gear_G3", "Connecting_Rod"), ("Gear_G2", "Connecting_Rod"),
        ("Connecting_Rod", "Kick_Lever"), ("Hip_Shaft", "Kick_Lever"),
        ("Hip_Shaft", "HindLeg_R"), ("Barrel", "GreatWheel"),
        ("Barrel", "Mainspring"), ("Mainspring", "Arbor_A1"),
        ("Arbor_A1", "GreatWheel"), ("Arbor_A2", "Pinion_A"),
        ("Arbor_A3", "Gear_G3"), ("Crank_Pin", "Connecting_Rod"),
        ("Wind_Key", "Arbor_A1"), ("Body_Lower", "Hip_Shaft"),
    ]
    lines = []
    for n1, n2 in tests:
        try:
            vol = solid(n1).common(solid(n2)).Volume
        except Exception as exc:
            vol = float("nan")
            lines.append("%-16s x %-16s ERROR %s" % (n1, n2, exc))
            continue
        lines.append("%-16s x %-16s %10.4f mm3" % (n1, n2, vol))
    return lines


def report(doc):
    out = []
    out.append("DOC %s  objects %d" % (doc.Name, len(doc.Objects)))
    out.append("%-16s %3s %10s %10s  %-26s %s" %
               ("name", "s#", "volume", "area", "bbox X", "valid"))
    for o in doc.Objects:
        if o.TypeId != "Part::Feature":
            continue
        s = o.Shape
        bb = s.BoundBox
        out.append("%-16s %3d %10.1f %10.1f  X[%7.2f,%7.2f] Y[%7.2f,%7.2f] Z[%7.2f,%7.2f] %s" %
                   (o.Name, len(s.Solids), s.Volume, s.Area, bb.XMin, bb.XMax,
                    bb.YMin, bb.YMax, bb.ZMin, bb.ZMax, s.isValid()))
    out.append("")
    out.append("INTERFERENCE (expected 0.0000 for every pair):")
    out += check_pairs(doc)
    return "\n".join(out)


def export_all(doc, base=None):
    import MeshPart
    base = base or BASE_DIR
    stl_dir = os.path.join(base, "stl")
    if not os.path.isdir(stl_dir):
        os.makedirs(stl_dir)
    parts = [o for o in doc.Objects if o.TypeId == "Part::Feature"]
    step = os.path.join(base, "merch_frog.step")
    Part.export(parts, step)
    for o in parts:
        if o.Name in ("Arbor_A1", "Arbor_A2", "Arbor_A3", "Hip_Shaft"):
            continue
        mesh = MeshPart.meshFromShape(Shape=o.Shape,
                                      LinearDeflection=PARAMS["stl_deflection"],
                                      AngularDeflection=0.3, Relative=False)
        mesh.write(os.path.join(stl_dir, o.Name.lower() + ".stl"))
    return step


def run(do_export=True):
    doc = build()
    txt = report(doc)
    print(txt)
    try:
        os.makedirs(os.path.join(BASE_DIR, "docs"), exist_ok=True)
        with open(os.path.join(BASE_DIR, "docs", "verify.txt"), "w") as fh:
            fh.write(txt + "\n")
    except Exception as exc:
        print("verify.txt write failed:", exc)
    if do_export:
        doc.saveAs(os.path.join(BASE_DIR, "merch_frog.FCStd"))
        print("STEP:", export_all(doc))
    return doc


run()
