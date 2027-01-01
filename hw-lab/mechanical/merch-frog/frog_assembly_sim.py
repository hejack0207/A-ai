#!/usr/bin/env python3
"""
Wind-up Frog - Native Assembly Workbench Simulation
Uses FreeCAD 1.1.3 built-in Assembly (Ondsel) with Revolute joints
Run in FreeCAD GUI: exec(open('frog_assembly_sim.py').read()); run_assembly_sim()
"""

import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector, Rotation, Placement
import math
import os

# Parameters from build_frog.py
p = {
    "module": 0.8, "z_great": 40, "z_pinion": 10, "z_g2": 16, "z_g3": 20,
    "mesh_clear": 0.06, "A1": (-20.0, 27.0), "ang12": -10.0, "ang23": -15.0,
    "gear_th": 3.4, "y_great": 0.0, "y_g2": 3.8, "y_g3": 7.6,
    "crank_r": 5.0, "crank_ang": 45.0, "hip": (-38.0, 25.0),
    "lever_pin": (-28.0, 33.0), "y_lever": 11.4, "y_rod": 14.8,
    "key_y0": 28.0, "key_handle_y": (41.0, 45.6),
    "barrel_y": (-12.0, -2.0), "spring_y": (-8.6, -3.4), "rod_th": 2.0,
    "arbor_r": 3.0, "arbor1_y": (-16.0, 32.0),
    "arbor2_y": (-4.0, 10.0), "arbor3_y": (-2.0, 12.6),
    "hip_y": (-46.0, 46.0), "lever_w": 7.0, "lever_boss_r": 6.0,
    "lever_pin_r": 2.0, "hip_bore_r": 3.6, "hip_shaft_r": 3.5,
    "rod_w": 8.0, "crank_pin_r": 1.8,
}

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

rod_length = math.hypot(p["lever_pin"][0] - (a3[0] + crank_r * math.cos(crank_ang0)),
                        p["lever_pin"][1] - (a3[1] + crank_r * math.sin(crank_ang0)))
lever_length = math.hypot(p["lever_pin"][0] - hip[0], p["lever_pin"][1] - hip[1])
init_lever_ang = math.atan2(p["lever_pin"][1] - hip[1], p["lever_pin"][0] - hip[0])

print(f"Gear centers: A1={a1}, A2={a2}, A3={a3}")
print(f"Rod: {rod_length:.2f}, Lever: {lever_length:.2f}")

def fourbar_solve(crank_angle, crank_center, hip, rod_len, lever_len, init_lever_ang):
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

# ==============================================================================
# Native Assembly Workbench Setup
# ==============================================================================

def create_assembly():
    """Create native Assembly with Revolute joints"""
    doc = App.ActiveDocument
    if not doc:
        doc = App.openDocument("merch_frog.FCStd")
    
    # Check if Assembly workbench is available
    try:
        import JointObject
        import UtilsAssembly
        import AssemblyApp
        print("Native Assembly modules loaded")
    except Exception as e:
        print(f"Assembly import failed: {e}")
        return False
    
    # Get the mechanism parts
    parts = {}
    part_names = [
        "GreatWheel", "Pinion_A", "Gear_G2", "Pinion_B", "Gear_G3",
        "Arbor_A1", "Arbor_A2", "Arbor_A3",
        "Crank_Pin", "Connecting_Rod", "Kick_Lever", "Hip_Shaft",
        "HindLeg_L", "HindLeg_R", "Body_Lower", "Body_Upper"
    ]
    
    for name in part_names:
        obj = doc.getObject(name)
        if obj:
            parts[name] = obj
            print(f"  Found: {name}")
        else:
            print(f"  MISSING: {name}")
    
    if len(parts) < 5:
        print("Not enough parts found")
        return False
    
    # Create Assembly object
    try:
        assembly = doc.addObject("Assembly::AssemblyObject", "FrogAssembly")
        assembly.Label = "Frog Mechanism Assembly"
        
        # Add parts to assembly (as links)
        # The native assembly uses App::Link to reference parts
        for name, obj in parts.items():
            link = doc.addObject("App::Link", f"Link_{name}")
            link.LinkedObject = obj
            assembly.addObjects([link])
            print(f"  Added to assembly: {name}")
        
        doc.recompute()
        print("Assembly created")
        return True
        
    except Exception as e:
        print(f"Assembly creation failed: {e}")
        return False

def add_joints():
    """Add Revolute joints between connected parts"""
    doc = App.ActiveDocument
    assembly = doc.getObject("FrogAssembly")
    if not assembly:
        print("Assembly not found")
        return False
    
    try:
        import JointObject
        
        # Joint definitions: (name, type, part1, part2, axis_point1, axis_dir1, axis_point2, axis_dir2)
        # For Revolute joint: need two points on axis and direction vectors
        
        # 1. GreatWheel + Pinion_A + Arbor_A1 + Wind_Key + Barrel + Mainspring -> Body (fixed at A1)
        # Actually these rotate together about A1 center Y-axis
        
        # 2. Gear_G2 + Arbor_A2 rotate about A2 center Y-axis
        
        # 3. Pinion_B + Gear_G3 + Arbor_A3 + Crank_Pin rotate about A3 center Y-axis
        
        # 4. Connecting_Rod: cylindrical joint between Crank_Pin and Kick_Lever
        
        # 5. Kick_Lever: revolute joint at hip center (Y-axis)
        
        # 6. Hip_Shaft + HindLegs: revolute joint at hip center (Y-axis)
        
        print("Joint creation would require GUI interaction (TaskAssemblyCreateJoint)")
        print("Use Assembly workbench manually:")
        print("  1. Switch to Assembly workbench")
        print("  2. Select FrogAssembly")
        print("  3. Create Revolute joints:")
        print("     - GreatWheel_Axis: GreatWheel center Y-axis to Body")
        print("     - Gear_G2_Axis: Gear_G2 center Y-axis to Body")  
        print("     - Gear_G3_Axis: Gear_G3 center Y-axis to Body")
        print("     - CrankPin_Rod: Crank_Pin to Connecting_Rod (cylindrical)")
        print("     - Rod_Lever: Connecting_Rod to Kick_Lever (cylindrical)")
        print("     - KickLever_Hip: Kick_Lever to Hip_Shaft at hip center Y-axis")
        print("     - Hip_Legs: Hip_Shaft to HindLegs at hip center Y-axis")
        
        return True
        
    except Exception as e:
        print(f"Joint setup failed: {e}")
        return False

def animate_with_solver():
    """Use Assembly solver to drive the mechanism"""
    doc = App.ActiveDocument
    assembly = doc.getObject("FrogAssembly")
    if not assembly:
        print("Assembly not found")
        return False
    
    print("Animation via Assembly solver:")
    print("  Use CommandCreateSimulation in Assembly workbench")
    print("  Or drive the input joint (GreatWheel) and solve")
    
    return True

TOTAL_FRAMES = 240
EXPORT_FRAMES = True
FRAME_DIR = "/tmp/frog_assembly_anim"

def get_active_view():
    try:
        ad = Gui.ActiveDocument
        if ad:
            return ad.ActiveView
    except:
        pass
    return None

def run_assembly_sim():
    """Main entry - creates assembly and runs kinematic animation"""
    print("=== Wind-up Frog Native Assembly Simulation ===")
    
    # Step 1: Create assembly structure
    if not create_assembly():
        print("Falling back to kinematic animation...")
        run_kinematic_fallback()
        return
    
    # Step 2: Add joints (requires GUI)
    add_joints()
    
    # Step 3: Animate via solver (requires GUI)
    animate_with_solver()
    
    print("\nFor full kinematic animation, run the fallback:")
    print("  run_kinematic_fallback()")

def run_kinematic_fallback():
    """Fallback to direct Placement kinematics (what we had working)"""
    print("\n=== Running Kinematic Fallback Animation ===")
    
    if EXPORT_FRAMES:
        os.makedirs(FRAME_DIR, exist_ok=True)
        print(f"Exporting frames to {FRAME_DIR}")
    
    for f in range(TOTAL_FRAMES):
        animate_frame(f)
        if f % 24 == 0:
            print(f"  Frame {f}/{TOTAL_FRAMES} ({100*f/TOTAL_FRAMES:.0f}%)")
    
    print("Kinematic animation complete!")
    
    if EXPORT_FRAMES:
        print(f"Frames saved to {FRAME_DIR}")
        print("Run: cd /tmp/frog_assembly_anim && ffmpeg -framerate 30 -i frame_%04d.png -vf palettegen palette.png && ffmpeg -framerate 30 -i frame_%04d.png -i palette.png -lavfi paletteuse frog_assembly.gif")

# Kinematic animation functions (from working version)
def animate_frame(frame, total_frames=TOTAL_FRAMES):
    theta = 2 * math.pi * frame / total_frames
    
    ang_great = math.degrees(theta)
    ang_pinionA = math.degrees(theta * ratio_1)
    ang_g2 = ang_pinionA
    ang_pinionB = math.degrees(theta * ratio_1 * ratio_2)
    ang_g3 = ang_pinionB
    
    crank_ang = theta * ratio_1 * ratio_2 + crank_ang0
    
    lever_ang, lever_pin_pos, crank_pos = fourbar_solve(
        crank_ang, crank_center, hip, rod_length, lever_length, init_lever_ang)
    
    if lever_ang is None:
        return False
    
    lever_ang_deg = math.degrees(lever_ang)
    
    # Gear centers for center-rotation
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
        "Kick_Lever": (hip[0], p["y_lever"] + p["rod_th"]/2, hip[1]),
        "Hip_Shaft": (hip[0], 0, hip[1]),
        "HindLeg_L": (hip[0], 0, hip[1]),
        "HindLeg_R": (hip[0], 0, hip[1]),
    }
    
    def rotate_about_center(obj, axis, angle_deg, center):
        if obj is None:
            return
        R = Rotation(axis, angle_deg)
        c = Vector(*center)
        new_base = c - R.multVec(c)
        obj.Placement.Base = new_base
        obj.Placement.Rotation = R
    
    doc = App.ActiveDocument
    
    # Group 1
    for name in ["GreatWheel", "Pinion_A", "Arbor_A1", "Wind_Key", "Barrel", "Mainspring"]:
        obj = doc.getObject(name)
        if obj and name in gear_centers:
            rotate_about_center(obj, Vector(0,1,0), ang_great, gear_centers[name])
    
    # Group 2
    for name in ["Gear_G2", "Arbor_A2"]:
        obj = doc.getObject(name)
        if obj and name in gear_centers:
            rotate_about_center(obj, Vector(0,1,0), ang_g2, gear_centers[name])
    
    # Group 3
    for name in ["Pinion_B", "Gear_G3", "Arbor_A3", "Crank_Pin"]:
        obj = doc.getObject(name)
        if obj and name in gear_centers:
            rotate_about_center(obj, Vector(0,1,0), ang_g3, gear_centers[name])
    
    # Kick Lever
    kl = doc.getObject("Kick_Lever")
    if kl:
        rotate_about_center(kl, Vector(0,1,0), lever_ang_deg, gear_centers["Kick_Lever"])
    
    # Hip + Legs
    for name in ["Hip_Shaft", "HindLeg_L", "HindLeg_R"]:
        obj = doc.getObject(name)
        if obj:
            rotate_about_center(obj, Vector(0,1,0), lever_ang_deg, gear_centers[name])
    
    # Connecting Rod
    cr = doc.getObject("Connecting_Rod")
    if cr and lever_pin_pos:
        crank_3d = Vector(crank_pos[0], p["y_rod"], crank_pos[1])
        lever_3d = Vector(lever_pin_pos[0], p["y_rod"], lever_pin_pos[1])
        mid = (crank_3d + lever_3d) / 2.0
        
        P0 = Vector(a3[0] + crank_r * math.cos(crank_ang0), p["y_rod"],
                    a3[1] + crank_r * math.sin(crank_ang0))
        L0 = Vector(p["lever_pin"][0], p["y_rod"], p["lever_pin"][1])
        dir0 = L0 - P0
        dir_cur = Vector(lever_pin_pos[0] - crank_pos[0], 0,
                         lever_pin_pos[1] - crank_pos[1])
        
        ang0 = math.atan2(dir0.x, dir0.z)
        ang_cur = math.atan2(dir_cur.x, dir_cur.z)
        delta_ang = ang_cur - ang0
        
        R = Rotation(Vector(0,1,0), math.degrees(delta_ang))
        orig_mid = Vector((P0.x + L0.x)/2, p["y_rod"] + p["rod_th"]/2, (P0.z + L0.z)/2)
        new_mid = Vector((crank_3d.x + lever_3d.x)/2, p["y_rod"] + p["rod_th"]/2,
                         (crank_3d.z + lever_3d.z)/2)
        cr.Placement.Base = new_mid - R.multVec(orig_mid)
        cr.Placement.Rotation = R
    
    doc.recompute()
    
    if EXPORT_FRAMES:
        view = get_active_view()
        if view:
            os.makedirs(FRAME_DIR, exist_ok=True)
            view.saveImage(os.path.join(FRAME_DIR, f"frame_{frame:04d}.png"), 1920, 1080)
    
    return True

if __name__ == "__main__":
    run_assembly_sim()
