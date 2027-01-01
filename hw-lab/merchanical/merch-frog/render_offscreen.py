#!/usr/bin/env python3
"""
Headless animation renderer for wind-up frog toy using FreeCADCmd + Coin3D offscreen.

Run with: freecadcmd render_offscreen.py

Outputs: /home/he/ai/hw-lab/mechanical/merch-frog/anim_frames/frame_XXXX.png
Then use ffmpeg to create GIF.
"""

import math, os, sys
import FreeCAD as App
import Part

# ────────────────────────── SETTINGS ──────────────────────────
FRAMES     = 240
KEY_DEG    = 720
OUTPUT_DIR = "/home/he/ai/hw-lab/mechanical/merch-frog/anim_frames"
FCSTD      = "/home/he/he/ai/hw-lab/mechanical/merch-frog/merch_frog.FCStd"
WIDTH      = 960
HEIGHT     = 540
# ────────────────────────────────────────────────────────────────

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Gear ratios
R_GW_PA = 40/10
R_G2_PB = 16/10

# Rotation centers (from BBox centers)
CENTERS = {
    "GreatWheel":   App.Vector(27.0,   1.7,  20.0),
    "Pinion_A":     App.Vector(0.2,    1.8,  23.5),
    "Gear_G2":      App.Vector(0.2,    1.8,  23.5),
    "Pinion_B":     App.Vector(11.5,   7.5,  20.8),
    "Gear_G3":      App.Vector(11.5,   7.5,  20.8),
    "Arbor_A1":     App.Vector(27.0,   1.7,  20.0),
    "Wind_Key":     App.Vector(27.0,   1.7,  20.0),
    "Barrel":       App.Vector(-20.0,  -7.0, 27.0),
    "Mainspring":   App.Vector(-20.0,  -7.0, 27.0),
}

CRANK_R = 5.0
CRANK_ANG0 = math.radians(45.0)

KL_PIVOT = App.Vector(-38.0, 11.4, 25.0)
LEVER_PIN_XZ = App.Vector(-28.0, 33.0)
HIP_XZ = App.Vector(-38.0, 25.0)
KL_RAD = (LEVER_PIN_XZ - HIP_XZ).Length

P0 = App.Vector(15.04, 7.5, 24.34)
L0 = App.Vector(-28.0, 14.8, 33.0)
ROD_LEN = (L0 - P0).Length
ROD_XZ = math.sqrt(ROD_LEN**2 - 7.3**2)

HIP_CENTER = App.Vector(-38.0, 0.0, 25.0)
LEG_ANGLE_MAX = 55.0

def rot_y(deg):
    return App.Rotation(App.Vector(0,1,0), deg)

def rot_z(deg):
    return App.Rotation(App.Vector(0,0,1), deg)

def set_rot_around_center(obj, center, rot):
    c = center
    rc = rot.multVec(c)
    new_base = c - rc
    obj.Placement.Base = new_base
    obj.Placement.Rotation = rot

def set_rot_around_base(obj, rot):
    obj.Placement.Rotation = rot

def compute_frame(frame_idx):
    t = frame_idx / FRAMES
    key_ang = KEY_DEG * t

    arbor_ang = key_ang
    gw_ang    = arbor_ang
    pa_ang    = -gw_ang * R_GW_PA
    g2_ang    = pa_ang
    pb_ang    = -g2_ang * R_G2_PB
    g3_ang    = pb_ang

    ang = math.radians(g3_ang) + CRANK_ANG0
    cx = 11.5 + CRANK_R * math.cos(ang)
    cy = 7.5
    cz = 20.8 + CRANK_R * math.sin(ang)

    def L_pos(theta):
        return HIP_XZ + App.Vector(KL_RAD * math.cos(theta), KL_RAD * math.sin(theta))

    def dist_sq_xz(theta):
        l = L_pos(theta)
        return (l.x - cx)**2 + (l.y - cz)**2

    theta = math.radians(-45.0)
    target = ROD_XZ**2
    for _ in range(15):
        d = dist_sq_xz(theta)
        d2 = dist_sq_xz(theta + 0.001)
        deriv = (d2 - d) / 0.001
        if deriv != 0:
            theta -= (d - target) / deriv
    theta = max(math.radians(-80), min(math.radians(-10), theta))
    lever_ang_deg = math.degrees(theta)

    hip_ang = (theta - math.radians(-45)) / math.radians(35) * LEG_ANGLE_MAX
    hip_ang = max(0, min(LEG_ANGLE_MAX, hip_ang))

    l_xz = L_pos(theta)
    lx, lz = l_xz.x, l_xz.y
    ly = 14.8

    return {
        "key_ang": key_ang, "arbor_ang": arbor_ang, "gw_ang": gw_ang,
        "pa_ang": pa_ang, "g2_ang": g2_ang, "pb_ang": pb_ang, "g3_ang": g3_ang,
        "crank_pos": (cx, cy, cz),
        "lever_ang": lever_ang_deg,
        "lever_pos": (lx, ly, lz),
        "hip_ang": hip_ang,
    }

def apply_frame(doc, data):
    for name, ang in [
        ("Wind_Key", data["key_ang"]),
        ("Arbor_A1", data["arbor_ang"]),
        ("GreatWheel", data["gw_ang"]),
        ("Pinion_A", data["pa_ang"]),
        ("Gear_G2", data["g2_ang"]),
        ("Pinion_B", data["pb_ang"]),
        ("Gear_G3", data["g3_ang"]),
        ("Barrel", data["arbor_ang"]),
        ("Mainspring", data["arbor_ang"]),
    ]:
        center = CENTERS.get(name)
        if center:
            o = doc.getObject(name)
            if o:
                set_rot_around_center(o, center, rot_y(ang))

    cx, cy, cz = data["crank_pos"]
    o = doc.getObject("Crank_Pin")
    if o:
        set_rot_around_center(o, App.Vector(cx, cy, cz), rot_y(data["g3_ang"]))

    lx, ly, lz = data["lever_pos"]
    o = doc.getObject("Connecting_Rod")
    if o:
        mx = (cx + lx) / 2
        my = (cy + ly) / 2
        mz = (cz + lz) / 2
        dx = lx - cx
        dy = ly - cy
        dz = lz - cz
        length = math.sqrt(dx*dx + dy*dy + dz*dz)
        if length > 0:
            axis = App.Vector(dx, dy, dz).normalize()
            rot = App.Rotation(App.Vector(0,0,1), axis)
            o.Placement.Base = App.Vector(mx, my, mz)
            o.Placement.Rotation = rot

    o = doc.getObject("Kick_Lever")
    if o:
        set_rot_around_base(o, rot_z(data["lever_ang"]))

    o = doc.getObject("Hip_Shaft")
    if o:
        set_rot_around_center(o, HIP_CENTER, rot_y(-data["hip_ang"]))

    for name in ("HindLeg_L", "HindLeg_R"):
        o = doc.getObject(name)
        if o:
            set_rot_around_base(o, rot_y(-data["hip_ang"]))

    doc.recompute()

def render_offscreen(doc, frame_idx):
    """Render current view to PNG using Coin3D offscreen renderer."""
    try:
        import pivy.coin as coin
        from pivy.sogui import SoGui
        from pivy.sogui import SoGuiRenderArea
    except ImportError:
        print("pivy not available, skipping render")
        return False

    # Get the scenegraph root
    try:
        view = FreeCADGui.getDocument(doc.Name).getActiveView()
        if not view:
            return False
        scene = view.getSceneGraph()
        camera = view.getCamera()
    except:
        # No GUI available in freecadcmd
        return False

    # This won't work in freecadcmd without GUI
    return False

def main():
    print(f"Opening {FCSTD}")
    doc = App.openDocument(FCSTD)
    print(f"Document: {doc.Name}")

    # Try to use the ViewProvider for offscreen rendering
    # In freecadcmd, we can use the FreeCAD's built-in render module
    # but it requires FreeCADGui. Alternative: use the macro approach.

    print("FreeCADCmd cannot render without GUI. Use the macro in FreeCAD GUI instead.")
    print("Or install pivy and use Coin3D directly (complex).")

    # Just compute frames for verification
    for f in range(FRAMES):
        data = compute_frame(f)
        apply_frame(doc, data)
        if f % 24 == 0:
            print(f"Frame {f}/{FRAMES}: key={data['key_ang']:.1f} hip={data['hip_ang']:.1f} lever={data['lever_ang']:.1f}")

    print("Frames computed. For rendering, run the macro in FreeCAD GUI.")

if __name__ == "__main__":
    main()