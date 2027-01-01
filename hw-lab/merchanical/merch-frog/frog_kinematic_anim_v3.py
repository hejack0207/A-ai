#!/usr/bin/env python3
"""
Wind-up Frog - Kinematic Animation for FreeCAD GUI
Run: exec(open('frog_kinematic_anim_v3.py').read()); run_animation()
"""

import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector, Rotation
import math
import os

# -----------------------------------------------------------------------------
# Parameters (COMPLETE - must match build_frog.py exactly)
# -----------------------------------------------------------------------------
p = {
    "body_a": 55.0,
    "body_b": 36.0,
    "body_H": 42.0,
    "body_z0": 6.0,
    "wall": 2.4,
    "floor": 3.0,
    "fillet_bot": 9.0,
    "fillet_top": 20.0,
    "parting_z": 31.0,
    "eye_r": 9.5,
    "eye_xy": (28.0, 18.5),
    "eye_sink": 0.45,
    "pupil_r": 2.6,
    "pupil_depth": 4.0,
    "mouth_z": (15.6, 17.0),
    "mouth_x0": 22.0,
    "post_r": 3.2,
    "post_xy": (33.0, 21.0),
    "pin_r": 1.0,
    "pin_len": 3.5,
    "hole_r": 1.2,
    "hole_depth": 4.0,
    "module": 0.8,
    "pa_deg": 20.0,
    "z_great": 40, "z_pinion": 10, "z_g2": 16, "z_g3": 20,
    "mesh_clear": 0.06,
    "A1": (-20.0, 27.0),
    "ang12": -10.0,
    "ang23": -15.0,
    "gear_th": 3.4,
    "y_great": 0.0,
    "y_g2": 3.8,
    "y_g3": 7.6,
    "barrel_y": (-12.0, -2.0),
    "barrel_r": 15.0,
    "barrel_wall": 1.2,
    "barrel_cap": 1.0,
    "spring_y": (-8.6, -3.4),
    "spring_r": (4.6, 12.9),
    "spring_turns": 3.5,
    "spring_w": 0.9,
    "arbor_r": 3.0,
    "arbor_bore": 3.1,
    "arbor1_y": (-16.0, 32.0),
    "arbor2_y": (-4.0, 10.0),
    "arbor3_y": (-2.0, 12.6),
    "hip_shaft_r": 3.5,
    "hip_bore_r": 3.6,
    "hip_y": (-46.0, 46.0),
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
    "key_shaft_r": 3.3,
    "key_y0": 28.0,
    "key_handle_y": (41.0, 45.6),
    "key_hub_r": 6.0,
    "key_lobe_r": 7.0,
    "key_lobe_off": 9.5,
    "key_hole_r": 2.5,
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
    "leg_y": 37.5,
    "hip_boss_r": 6.0,
    "front_foot": {"x": (24.0, 43.0), "y": (5.5, 15.5), "z": 6.0,
                   "toe_r": 2.4, "toe_x": 44.0, "toe_y": (7.7, 10.5, 13.3)},
    "stl_deflection": 0.05,
}

# -----------------------------------------------------------------------------
# Gear positions
# -----------------------------------------------------------------------------
def gear_positions(p):
    a1 = p["A1"]
    d12 = p["module"] * (p["z_great"] + p["z_pinion"]) / 2.0 + p["mesh_clear"]
    t12 = math.radians(p["ang12"])
    a2 = (a1[0] + d12 * math.cos(t12), a1[1] + d12 * math.sin(t12))
    d23 = p["module"] * (p["z_g2"] + p["z_pinion"]) / 2.0 + p["mesh_clear"]
    t23 = math.radians(p["ang23"])
    a3 = (a2[0] + d23 * math.cos(t23), a2[1] + d23 * math.sin(t23))
    return a1, a2, a3

a1, a2, a3 = gear_positions(p)
crank_center = a3
crank_r = p["crank_r"]
crank_ang0 = math.radians(p["crank_ang"])
hip = p["hip"]

ratio_1 = p["z_great"] / p["z_pinion"]      # 4.0
ratio_2 = p["z_g2"] / p["z_pinion"]         # 1.6

# Link lengths
rod_length = math.hypot(p["lever_pin"][0] - (a3[0] + crank_r * math.cos(crank_ang0)),
                        p["lever_pin"][1] - (a3[1] + crank_r * math.sin(crank_ang0)))
lever_length = math.hypot(p["lever_pin"][0] - hip[0], p["lever_pin"][1] - hip[1])

print(f"Rod: {rod_length:.2f}, Lever: {lever_length:.2f}")

# -----------------------------------------------------------------------------
# Four-bar linkage solver
# -----------------------------------------------------------------------------
def fourbar_solve(crank_angle, crank_center, hip, rod_len, lever_len, init_lever_ang):
    """Solve 4-bar: crank -> rod -> lever -> ground (hip)"""
    px = crank_center[0] + crank_r * math.cos(crank_angle)
    py = crank_center[1] + crank_r * math.sin(crank_angle)
    d_hp = math.hypot(px - hip[0], py - hip[1])
    
    if d_hp > rod_len + lever_len + 1e-6:
        return None, None, None
    
    ang_hp = math.atan2(py - hip[1], px - hip[0])
    cos_lever = (lever_len**2 + d_hp**2 - rod_len**2) / (2 * lever_len * d_hp)
    cos_lever = max(-1, min(1, cos_lever))
    ang_lever = math.acos(cos_lever)
    
    lever_ang1 = ang_hp + ang_lever
    lever_ang2 = ang_hp - ang_lever
    
    lever_ang = lever_ang1 if abs(lever_ang1 - init_lever_ang) < abs(lever_ang2 - init_lever_ang) else lever_ang2
    
    lpx = hip[0] + lever_len * math.cos(lever_ang)
    lpy = hip[1] + lever_len * math.sin(lever_ang)
    
    return lever_ang, (lpx, lpy), (px, py)

init_lever_ang = math.atan2(p["lever_pin"][1] - hip[1], p["lever_pin"][0] - hip[0])

# -----------------------------------------------------------------------------
# Object centers for center-rotation technique
# -----------------------------------------------------------------------------
gear_centers = {
    "GreatWheel": (a1[0], p["y_great"] + p["gear_th"]/2, a1[1]),
    "Pinion_A": (a2[0], p["y_great"] + p["gear_th"]/2, a2[1]),
    "Arbor_A1": (a1[0], 0, a1[1]),
    "Wind_Key": (a1[0], p["key_y0"] + (p["key_handle_y"][1] - p["key_y0"])/2, a1[1]),
    "Barrel": (a1[0], (p["barrel_y"][0] + p["barrel_y"][1])/2, a1[1]),
    "Mainspring": (a1[0], (p["spring_y"][0] + p["spring_y"][1])/2, a1[1]),
    "Gear_G2": (a2[0], p["y_g2"] + p["gear_th"]/2, a2[1]),
    "Arbor_A2": (a2[0], 0, a2[1]),
    "Pinion_B": (a3[0], p["y_g2"] + p["gear_th"]/2, a3[1]),
    "Gear_G3": (a3[0], p["y_g3"] + p["gear_th"]/2, a3[1]),
    "Arbor_A3": (a3[0], 0, a3[1]),
    "Crank_Pin": (a3[0] + crank_r * math.cos(crank_ang0), p["y_g3"] + p["gear_th"]/2 + p["rod_th"]/2, a3[1] + crank_r * math.sin(crank_ang0)),
}

hip_center_3d = (hip[0], 0, hip[1])
hip_lever_center_3d = (hip[0], p["y_lever"], hip[1])

# -----------------------------------------------------------------------------
# Center-rotation helper
# -----------------------------------------------------------------------------
def rotate_about_center(obj, axis, angle_deg, center):
    """Rotate object about an arbitrary center point."""
    if obj is None:
        return
    R = Rotation(axis, angle_deg)
    c = Vector(*center)
    new_base = c - R.multVec(c)
    obj.Placement.Base = new_base
    obj.Placement.Rotation = R

# -----------------------------------------------------------------------------
# Animation state
# -----------------------------------------------------------------------------
TOTAL_FRAMES = 240
EXPORT_FRAMES = True
FRAME_DIR = "/tmp/frog_kinematic_final"

# -----------------------------------------------------------------------------
# Get active view for rendering
# -----------------------------------------------------------------------------
def get_active_view():
    """Get the active 3D view for rendering."""
    try:
        ad = Gui.ActiveDocument
        if ad:
            return ad.ActiveView
    except:
        pass
    return None

# -----------------------------------------------------------------------------
# Main animation function
# -----------------------------------------------------------------------------
def animate_frame(frame, total_frames=TOTAL_FRAMES):
    """Apply kinematic positions for a single frame"""
    theta = 2 * math.pi * frame / total_frames
    
    # Gear rotations (Y-axis)
    ang_great = math.degrees(theta)
    ang_pinionA = math.degrees(-theta * ratio_1)
    ang_g2 = ang_pinionA
    ang_pinionB = math.degrees(theta * ratio_1 * ratio_2)
    ang_g3 = ang_pinionB
    
    # Crank angle
    crank_ang = theta * ratio_1 * ratio_2 + crank_ang0
    
    # Solve 4-bar
    lever_ang, lever_pin_pos, crank_pos = fourbar_solve(
        crank_ang, crank_center, hip, rod_length, lever_length, init_lever_ang)
    
    if lever_ang is None:
        print(f"Frame {frame}: UNREACHABLE")
        return False
    
    lever_ang_deg = math.degrees(lever_ang)
    
    # ---- Rotate gear groups ----
    # Group 1: GreatWheel, Pinion_A, Arbor_A1, Wind_Key, Barrel, Mainspring
    for name in ["GreatWheel", "Pinion_A", "Arbor_A1", "Wind_Key", "Barrel", "Mainspring"]:
        obj = App.ActiveDocument.getObject(name)
        if obj and name in gear_centers:
            rotate_about_center(obj, Vector(0,1,0), ang_great, gear_centers[name])
    
    # Group 2: Gear_G2, Arbor_A2
    for name in ["Gear_G2", "Arbor_A2"]:
        obj = App.ActiveDocument.getObject(name)
        if obj and name in gear_centers:
            rotate_about_center(obj, Vector(0,1,0), ang_pinionA, gear_centers[name])
    
    # Group 3: Pinion_B, Gear_G3, Arbor_A3, Crank_Pin
    for name in ["Pinion_B", "Gear_G3", "Arbor_A3", "Crank_Pin"]:
        obj = App.ActiveDocument.getObject(name)
        if obj and name in gear_centers:
            rotate_about_center(obj, Vector(0,1,0), ang_g3, gear_centers[name])
    
    # ---- Kick Lever ----
    kl = App.ActiveDocument.getObject("Kick_Lever")
    if kl:
        rotate_about_center(kl, Vector(0,1,0), lever_ang_deg, hip_lever_center_3d)
    
    # ---- Hip Shaft and Hind Legs ----
    for name in ["Hip_Shaft", "HindLeg_L", "HindLeg_R"]:
        obj = App.ActiveDocument.getObject(name)
        if obj:
            rotate_about_center(obj, Vector(0,1,0), lever_ang_deg, hip_center_3d)
    
    # ---- Connecting Rod ----
    cr = App.ActiveDocument.getObject("Connecting_Rod")
    if cr and lever_pin_pos:
        crank_3d = Vector(crank_pos[0], p["y_rod"], crank_pos[1])
        lever_3d = Vector(lever_pin_pos[0], p["y_rod"], lever_pin_pos[1])
        mid = (crank_3d + lever_3d) / 2.0
        direction = lever_3d - crank_3d
        length = direction.Length
        
        if length > 0:
            ang_z = math.atan2(direction.x, direction.z)
            R = Rotation(Vector(0,1,0), math.degrees(ang_z))
            cr.Placement.Base = mid - R.multVec(Vector(0, 0, 0))
            cr.Placement.Rotation = R
    
    App.ActiveDocument.recompute()
    
    if EXPORT_FRAMES:
        view = get_active_view()
        if view:
            os.makedirs(FRAME_DIR, exist_ok=True)
            view.saveImage(os.path.join(FRAME_DIR, f"frame_{frame:04d}.png"), 1920, 1080)
        else:
            print(f"Frame {frame}: No active view for rendering")
    
    return True

def run_animation():
    """Run full animation"""
    print(f"Running {TOTAL_FRAMES} frames...")
    
    if EXPORT_FRAMES:
        os.makedirs(FRAME_DIR, exist_ok=True)
        print(f"Exporting frames to {FRAME_DIR}")
        
        # Check if we have a view
        view = get_active_view()
        if view:
            print("Active view found for rendering")
        else:
            print("WARNING: No active view - frames won't be saved")
    
    for f in range(TOTAL_FRAMES):
        animate_frame(f)
        if f % 24 == 0:
            print(f"  Frame {f}/{TOTAL_FRAMES} ({100*f/TOTAL_FRAMES:.0f}%)")
    
    print("Animation complete!")
    
    if EXPORT_FRAMES:
        print(f"Frames saved to {FRAME_DIR}")
        print("Run: cd /tmp/frog_kinematic_final && ffmpeg -framerate 30 -i frame_%04d.png -vf palettegen palette.png && ffmpeg -framerate 30 -i frame_%04d.png -i palette.png -lavfi paletteuse frog_kinematic.gif")

# -----------------------------------------------------------------------------
# Entry point
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    run_animation()
