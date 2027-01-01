#!/usr/bin/env python3
"""
Wind-up Frog Mechanism - Full Kinematic Animation
Run in FreeCAD GUI: exec(open('frog_kinematic_anim.py').read()); run_animation()
"""

import FreeCAD as App
import FreeCADGui as Gui
import Part
from FreeCAD import Vector, Rotation
import math
import os

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
BASE_DIR = "/home/he/ai/hw-lab/merchanical/merch-frog"
DOC_NAME = "WindUpFrog"
EXPORT_FRAMES = False
FRAME_DIR = "/tmp/frog_kinematic_anim"
TOTAL_FRAMES = 240

# -----------------------------------------------------------------------------
# Model parameters (matching build_frog.py)
# -----------------------------------------------------------------------------
p = {
    "A1": (-20.0, 27.0),
    "ang12": -10.0,
    "ang23": -15.0,
    "module": 0.8,
    "z_great": 40, "z_pinion": 10, "z_g2": 16, "z_g3": 20,
    "mesh_clear": 0.06,
    "y_great": 0.0,
    "y_g2": 3.8,
    "y_g3": 7.6,
    "crank_ang": 45.0,
    "crank_r": 5.0,
    "hip": (-38.0, 25.0),
    "lever_pin": (-28.0, 33.0),
    "y_rod": 14.8,
    "y_lever": 11.4,
    "lever_w": 7.0,
    "hip_shaft_r": 3.5,
    "leg_y": 37.5,
}

# Gear train positions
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

# Gear ratios
ratio_1 = p["z_great"] / p["z_pinion"]      # 4.0
ratio_2 = p["z_g2"] / p["z_pinion"]         # 1.6

# Link lengths
rod_length = math.hypot(p["lever_pin"][0] - (a3[0] + crank_r * math.cos(crank_ang0)),
                        p["lever_pin"][1] - (a3[1] + crank_r * math.sin(crank_ang0)))
lever_length = math.hypot(p["lever_pin"][0] - hip[0], p["lever_pin"][1] - hip[1])
ground_length = math.hypot(a3[0] - hip[0], a3[1] - hip[1])

print(f"Rod length: {rod_length:.2f}")
print(f"Lever length: {lever_length:.2f}")
print(f"Ground length: {ground_length:.2f}")

# -----------------------------------------------------------------------------
# Four-bar linkage solver
# -----------------------------------------------------------------------------
def fourbar_solve(crank_angle, crank_center, hip, rod_len, lever_len):
    """Solve 4-bar: crank -> rod -> lever -> ground (hip)"""
    # Crank pin position
    px = crank_center[0] + crank_r * math.cos(crank_angle)
    py = crank_center[1] + crank_r * math.sin(crank_angle)
    
    d_hp = math.hypot(px - hip[0], py - hip[1])
    
    if d_hp > rod_len + lever_len + 1e-6:
        return None, None, None
    
    ang_hp = math.atan2(py - hip[1], px - hip[0])
    cos_lever = (lever_len**2 + d_hp**2 - rod_len**2) / (2 * lever_len * d_hp)
    cos_lever = max(-1, min(1, cos_lever))
    ang_lever = math.acos(cos_lever)
    
    init_lever_ang = math.atan2(p["lever_pin"][1] - hip[1], p["lever_pin"][0] - hip[0])
    lever_ang1 = ang_hp + ang_lever
    lever_ang2 = ang_hp - ang_lever
    
    lever_ang = lever_ang1 if abs(lever_ang1 - init_lever_ang) < abs(lever_ang2 - init_lever_ang) else lever_ang2
    
    lpx = hip[0] + lever_len * math.cos(lever_ang)
    lpy = hip[1] + lever_len * math.sin(lever_ang)
    
    return lever_ang, (lpx, lpy), (px, py)

# -----------------------------------------------------------------------------
# Center-rotation technique for objects with Base=(0,0,0) but off-center geometry
# -----------------------------------------------------------------------------
def rotate_about_center(obj, axis, angle_deg, center):
    """Rotate object about an arbitrary center point."""
    if obj is None:
        return
    R = Rotation(axis, angle_deg)
    # New base = center - R * center
    c = Vector(*center)
    new_base = c - R.multVec(c)
    obj.Placement.Base = new_base
    obj.Placement.Rotation = R

# Gear centers in 3D (x, y, z)
gear_centers = {
    "GreatWheel": (a1[0], p["y_great"] + p["gear_th"]/2, a1[1]),
    "Pinion_A": (a2[0], p["y_great"] + p["gear_th"]/2, a2[1]),
    "Gear_G2": (a2[0], p["y_g2"] + p["gear_th"]/2, a2[1]),
    "Pinion_B": (a3[0], p["y_g2"] + p["gear_th"]/2, a3[1]),
    "Gear_G3": (a3[0], p["y_g3"] + p["gear_th"]/2, a3[1]),
    "Arbor_A1": (a1[0], 0, a1[1]),
    "Arbor_A2": (a2[0], 0, a2[1]),
    "Arbor_A3": (a3[0], 0, a3[1]),
    "Crank_Pin": (a3[0] + crank_r * math.cos(crank_ang0), p["y_g3"] + p["gear_th"]/2 + p["rod_th"]/2, a3[1] + crank_r * math.sin(crank_ang0)),
    "Wind_Key": (a1[0], p["key_y0"] + (p["key_handle_y"][1] - p["key_y0"])/2, a1[1]),
    "Barrel": (a1[0], (p["barrel_y"][0] + p["barrel_y"][1])/2, a1[1]),
    "Mainspring": (a1[0], (p["spring_y"][0] + p["spring_y"][1])/2, a1[1]),
}

# -----------------------------------------------------------------------------
# Animation function
# -----------------------------------------------------------------------------
def animate_frame(frame, total_frames=TOTAL_FRAMES):
    """Apply kinematic positions for a single frame"""
    theta = 2 * math.pi * frame / total_frames  # GreatWheel angle (1 rev = 360 frames)
    
    # Gear rotations (Y-axis)
    ang_great = math.degrees(theta)
    ang_pinionA = math.degrees(-theta * ratio_1)
    ang_g2 = ang_pinionA
    ang_pinionB = math.degrees(theta * ratio_1 * ratio_2)  # double negative = positive
    ang_g3 = ang_pinionB
    
    # Crank angle
    crank_ang = theta * ratio_1 * ratio_2 + crank_ang0
    
    # Solve 4-bar
    lever_ang, lever_pin_pos, crank_pos = fourbar_solve(crank_ang, crank_center, hip, rod_length, lever_length)
    
    if lever_ang is None:
        print(f"Frame {frame}: UNREACHABLE")
        return False
    
    lever_ang_deg = math.degrees(lever_ang)
    
    # Rotate gears about their centers (Y-axis)
    for name, center in gear_centers.items():
        obj = App.ActiveDocument.getObject(name)
        if obj:
            if name in ["GreatWheel", "Arbor_A1", "Wind_Key", "Barrel", "Mainspring"]:
                rotate_about_center(obj, Vector(0,1,0), ang_great, center)
            elif name in ["Pinion_A", "Gear_G2", "Arbor_A2"]:
                rotate_about_center(obj, Vector(0,1,0), ang_pinionA, center)
            elif name in ["Pinion_B", "Gear_G3", "Arbor_A3", "Crank_Pin"]:
                rotate_about_center(obj, Vector(0,1,0), ang_g3, center)
    
    # Kick_Lever rotates about hip (Y-axis)
    kl = App.ActiveDocument.getObject("Kick_Lever")
    if kl:
        hip_center_3d = (hip[0], p["y_lever"], hip[1])
        rotate_about_center(kl, Vector(0,1,0), lever_ang_deg, hip_center_3d)
    
    # Hip_Shaft and HindLegs
    for name in ["Hip_Shaft", "HindLeg_L", "HindLeg_R"]:
        obj = App.ActiveDocument.getObject(name)
        if obj:
            hip_center_3d = (hip[0], 0, hip[1])
            rotate_about_center(obj, Vector(0,1,0), lever_ang_deg, hip_center_3d)
    
    # Connecting_Rod - complex, need position + orientation
    cr = App.ActiveDocument.getObject("Connecting_Rod")
    if cr and lever_pin_pos:
        # Rod connects crank pin to lever pin
        # We'll position it by placing its center at midpoint and rotating
        crank_3d = Vector(crank_pos[0], p["y_rod"], crank_pos[1])
        lever_3d = Vector(lever_pin_pos[0], p["y_rod"], lever_pin_pos[1])
        mid = (crank_3d + lever_3d) / 2.0
        direction = lever_3d - crank_3d
        length = direction.Length
        
        if length > 0:
            # Align rod along the direction
            z_axis = Vector(0, 0, 1)
            target_dir = direction.normalize()
            # Compute rotation from Z to target_dir in XZ plane
            ang_z = math.atan2(target_dir.x, target_dir.z)
            R = Rotation(Vector(0,1,0), math.degrees(ang_z))
            cr.Placement.Base = mid - R.multVec(Vector(0, 0, 0))
            cr.Placement.Rotation = R
    
    App.ActiveDocument.recompute()
    
    if EXPORT_FRAMES and Gui.ActiveDocument:
        os.makedirs(FRAME_DIR, exist_ok=True)
        Gui.ActiveDocument.ActiveView.saveImage(
            os.path.join(FRAME_DIR, f"frame_{frame:04d}.png"), 1920, 1080)
    
    return True

def run_animation():
    """Run full animation"""
    print(f"Running {TOTAL_FRAMES} frames...")
    
    if EXPORT_FRAMES:
        os.makedirs(FRAME_DIR, exist_ok=True)
        print(f"Exporting frames to {FRAME_DIR}")
    
    for f in range(TOTAL_FRAMES):
        animate_frame(f)
        if f % 24 == 0:
            print(f"  Frame {f}/{TOTAL_FRAMES} ({100*f/TOTAL_FRAMES:.0f}%)")
    
    print("Animation complete!")
    
    if EXPORT_FRAMES:
        print(f"Frames saved to {FRAME_DIR}")
        print("Run: cd /tmp/frog_kinematic_anim && ffmpeg -framerate 30 -i frame_%04d.png -vf palettegen palette.png && ffmpeg -framerate 30 -i frame_%04d.png -i palette.png -lavfi paletteuse frog_kinematic.gif")

# -----------------------------------------------------------------------------
# Entry point
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    run_animation()
