#!/usr/bin/env python3
"""
Wind-up Frog Mechanism Simulation using FreeCAD Robot Workbench
or custom kinematic simulation.
"""

import FreeCAD as App
import FreeCADGui as Gui
import Part
from FreeCAD import Vector, Rotation
import math
import os

# Load the model
BASE_DIR = "/home/he/ai/hw-lab/merchanical/merch-frog"
doc = App.openDocument(os.path.join(BASE_DIR, "merch_frog.FCStd"))

# -----------------------------------------------------------------------------
# Extract key geometric parameters from the model
# -----------------------------------------------------------------------------
p = {
    "A1": (-20.0, 27.0),      # great wheel center (x, z)
    "ang12": -10.0,            # A1 -> A2 direction (deg)
    "ang23": -15.0,            # A2 -> A3 direction (deg)
    "module": 0.8,
    "z_great": 40, "z_pinion": 10, "z_g2": 16, "z_g3": 20,
    "mesh_clear": 0.06,
    "y_great": 0.0,
    "y_g2": 3.8,
    "y_g3": 7.6,
    "crank_ang": 45.0,         # initial crank angle (deg)
    "crank_r": 5.0,            # crank radius
    "hip": (-38.0, 25.0),      # hip center (x, z)
    "lever_pin": (-28.0, 33.0), # connecting rod / lever connection point
    "y_rod": 14.8,
    "y_lever": 11.4,
    "lever_w": 7.0,
    "hip_shaft_r": 3.5,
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
print(f"Gear centers: A1={a1}, A2={a2}, A3={a3}")

# -----------------------------------------------------------------------------
# Kinematic simulation
# -----------------------------------------------------------------------------
# Gear ratios
# GreatWheel (40T) drives Pinion_A (10T) -> ratio 4:1
# Pinion_A on same shaft as Gear_G2 (16T)
# Gear_G2 (16T) drives Pinion_B (10T) -> ratio 1.6:1
# Pinion_B on same shaft as Gear_G3 (20T)
# Gear_G3 has crank pin

ratios = {
    "great_to_pinionA": p["z_great"] / p["z_pinion"],      # 4.0
    "g2_to_pinionB": p["z_g2"] / p["z_pinion"],            # 1.6
    "overall": p["z_great"] / p["z_pinion"] * p["z_g2"] / p["z_pinion"]  # 6.4
}

print(f"Gear ratios: {ratios}")

# -----------------------------------------------------------------------------
# Four-bar linkage: Crank Pin -> Connecting Rod -> Kick Lever -> Hip Shaft
# -----------------------------------------------------------------------------
# Crank pin on Gear_G3
crank_center = a3
crank_r = p["crank_r"]
crank_ang0 = math.radians(p["crank_ang"])

# Lever pivot at hip
hip = p["hip"]

# Connecting rod connects crank pin to lever_pin
rod_length = math.hypot(p["lever_pin"][0] - (a3[0] + crank_r * math.cos(crank_ang0)),
                        p["lever_pin"][1] - (a3[1] + crank_r * math.sin(crank_ang0)))
print(f"Connecting rod length: {rod_length:.2f}")

# Kick lever: hip to lever_pin
lever_length = math.hypot(p["lever_pin"][0] - hip[0], p["lever_pin"][1] - hip[1])
print(f"Kick lever length (hip to pin): {lever_length:.2f}")

# Ground link: hip to crank center
ground_length = math.hypot(a3[0] - hip[0], a3[1] - hip[1])
print(f"Ground link length (hip to crank): {ground_length:.2f}")

# -----------------------------------------------------------------------------
# Simulation: compute positions over time
# -----------------------------------------------------------------------------
def fourbar_solve(crank_angle, crank_center, hip, rod_length, lever_length):
    """Solve 4-bar linkage: crank -> rod -> lever -> ground (hip)"""
    # Crank pin position
    px = crank_center[0] + crank_r * math.cos(crank_angle)
    py = crank_center[1] + crank_r * math.sin(crank_angle)
    
    # Distance from hip to crank pin
    d_hp = math.hypot(px - hip[0], py - hip[1])
    
    # Check if reachable
    if d_hp > rod_length + lever_length + 1e-6:
        return None, None, None
    
    # Angle from hip to crank pin
    ang_hp = math.atan2(py - hip[1], px - hip[0])
    
    # Law of cosines for lever angle
    cos_lever = (lever_length**2 + d_hp**2 - rod_length**2) / (2 * lever_length * d_hp)
    cos_lever = max(-1, min(1, cos_lever))
    ang_lever = math.acos(cos_lever)
    
    # Two solutions (elbow up/down) - pick the one that makes sense
    # Lever angle relative to hip->crank line
    lever_ang1 = ang_hp + ang_lever
    lever_ang2 = ang_hp - ang_lever
    
    # Choose solution where lever points generally toward lever_pin initial position
    # Initial lever angle
    init_lever_ang = math.atan2(p["lever_pin"][1] - hip[1], p["lever_pin"][0] - hip[0])
    
    # Pick closest to initial
    lever_ang = lever_ang1 if abs(lever_ang1 - init_lever_ang) < abs(lever_ang2 - init_lever_ang) else lever_ang2
    
    # Lever pin position
    lpx = hip[0] + lever_length * math.cos(lever_ang)
    lpy = hip[1] + lever_length * math.sin(lever_ang)
    
    # Verify rod length
    actual_rod = math.hypot(lpx - px, lpy - py)
    
    return lever_ang, (lpx, lpy), (px, py)

# Test
for ang_deg in [0, 45, 90, 135, 180, 225, 270, 315]:
    ang = math.radians(ang_deg)
    lever_ang, lever_pin_pos, crank_pos = fourbar_solve(ang, crank_center, hip, rod_length, lever_length)
    if lever_ang:
        print(f"Crank {ang_deg:3d}°: lever={math.degrees(lever_ang):6.1f}°, pin=({crank_pos[0]:.1f},{crank_pos[1]:.1f}), lever_pin=({lever_pin_pos[0]:.1f},{lever_pin_pos[1]:.1f})")
    else:
        print(f"Crank {ang_deg:3d}°: UNREACHABLE")

# -----------------------------------------------------------------------------
# Apply animation to FreeCAD objects
# -----------------------------------------------------------------------------
def animate_frame(frame, total_frames=360):
    """Compute and apply positions for a single frame"""
    theta = 2 * math.pi * frame / total_frames  # GreatWheel angle
    
    # Gear rotations
    pinionA_ang = -theta * ratios["great_to_pinionA"]  # opposite direction
    g2_ang = pinionA_ang  # same shaft
    pinionB_ang = -g2_ang * ratios["g2_to_pinionB"]
    g3_ang = pinionB_ang  # same shaft
    
    # Crank pin position on Gear_G3
    crank_ang = g3_ang + crank_ang0
    
    # Solve 4-bar
    lever_ang, lever_pin_pos, crank_pos = fourbar_solve(crank_ang, crank_center, hip, rod_length, lever_length)
    
    if lever_ang is None:
        return False
    
    # Apply rotations to objects
    # GreatWheel, Pinion_A, Arbor_A1, Wind_Key, Barrel, Mainspring
    for name in ["GreatWheel", "Pinion_A", "Arbor_A1", "Wind_Key", "Barrel", "Mainspring"]:
        obj = doc.getObject(name)
        if obj:
            obj.Placement.Rotation = Rotation(Vector(0, 1, 0), math.degrees(theta))
    
    # Pinion_A, Gear_G2, Arbor_A2
    for name in ["Pinion_A", "Gear_G2", "Arbor_A2"]:
        obj = doc.getObject(name)
        if obj:
            obj.Placement.Rotation = Rotation(Vector(0, 1, 0), math.degrees(pinionA_ang))
    
    # Pinion_B, Gear_G3, Arbor_A3, Crank_Pin
    for name in ["Pinion_B", "Gear_G3", "Arbor_A3", "Crank_Pin"]:
        obj = doc.getObject(name)
        if obj:
            obj.Placement.Rotation = Rotation(Vector(0, 1, 0), math.degrees(g3_ang))
    
    # Crank_Pin position (relative to Gear_G3 center)
    # Note: Crank_Pin rotates WITH Gear_G3, but its center moves in a circle
    # The crank pin is already at correct position relative to Gear_G3 center
    # We just need to ensure its placement follows
    cp = doc.getObject("Crank_Pin")
    if cp:
        # Crank pin center is at a3 + crank_r * (cos, sin) relative to a3
        # But since it rotates with Gear_G3, its placement rotation handles it
        pass
    
    # Connecting_Rod - complex, need to position and orient
    # Kick_Lever - rotates around hip
    kl = doc.getObject("Kick_Lever")
    if kl:
        kl.Placement.Rotation = Rotation(Vector(0, 1, 0), math.degrees(lever_ang))
        kl.Placement.Base = Vector(0, p["y_lever"], 0)
    
    # Hip_Shaft and HindLegs
    for name in ["Hip_Shaft", "HindLeg_L", "HindLeg_R"]:
        obj = doc.getObject(name)
        if obj:
            obj.Placement.Rotation = Rotation(Vector(0, 1, 0), math.degrees(lever_ang))
            if name in ["HindLeg_L", "HindLeg_R"]:
                # Legs have their own Y offset
                pass
    
    doc.recompute()
    return True

# Test a few frames
print("\nTesting animation frames...")
for f in [0, 45, 90, 135, 180, 225, 270, 315]:
    animate_frame(f, 360)

print("Animation test complete")

# -----------------------------------------------------------------------------
# Export animation frames (optional)
# -----------------------------------------------------------------------------
# Uncomment to render frames
# for f in range(360):
#     animate_frame(f, 360)
#     if f % 30 == 0:
#         Gui.ActiveDocument.ActiveView.saveImage(f"/tmp/frog_anim/frame_{f:04d}.png", 1920, 1080)

print("Done")
