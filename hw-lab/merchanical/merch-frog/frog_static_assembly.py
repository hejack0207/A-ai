#!/usr/bin/env python3
"""
Wind-up Frog - Static Assembly with Native Assembly Workbench
Creates Assembly::AssemblyObject with all Revolute/Cylindrical joints
Parts are positioned at their correct geometric locations from the original model.
Run in FreeCAD: exec(open('frog_static_assembly.py').read()); create_static_assembly()
"""

import FreeCAD as App
import JointObject
import UtilsAssembly
import itertools
from FreeCAD import Vector, Rotation, Placement

# Original model coordinates from build_frog.py
GEAR_POS = {
    "A1": (-20.0, 27.0),      # GreatWheel center
    "A2": (-0.2448, 23.5166), # Gear_G2/Pinion_A center  
    "A3": (9.8588, 20.8094),  # Gear_G3/Pinion_B/Crank_Pin center
    "hip": (-38.0, 25.0),     # Hip shaft center
    "lever_pin": (-28.0, 33.0), # Kick lever pin
    "crank_pin_offset": (5.0, 45.0), # crank radius 5mm, initial angle 45°
}

# Z heights (Y in build_frog.py coordinate system)
Y_POS = {
    "y_great": 0.0,
    "y_g2": 3.8,
    "y_g3": 7.6,
    "y_rod": 14.8,
    "y_lever": 11.4,
    "gear_th": 3.4,
}

def create_static_assembly():
    """Create complete static assembly of the wind-up frog"""
    doc = App.ActiveDocument
    if not doc or doc.Name != "merch_frog":
        doc = App.openDocument("/home/he/ai/hw-lab/merchanical/merch-frog/merch_frog.FCStd")
    
    print("=== Creating Static Assembly ===")
    
    # Remove old assembly if exists
    for name in ["FrogAssembly", "Joints"]:
        obj = doc.getObject(name)
        if obj:
            doc.removeObject(name)
    
    # Create Assembly
    asm = doc.addObject("Assembly::AssemblyObject", "FrogAssembly")
    asm.Label = "Wind-up Frog Mechanism"
    
    # All mechanism parts to assemble
    part_names = [
        "Body_Lower", "Body_Upper",           
        "GreatWheel", "Pinion_A", "Arbor_A1", "Wind_Key", "Barrel", "Mainspring",
        "Gear_G2", "Arbor_A2",                 
        "Pinion_B", "Gear_G3", "Arbor_A3", "Crank_Pin",
        "Connecting_Rod", "Kick_Lever",        
        "Hip_Shaft", "HindLeg_L", "HindLeg_R"  
    ]
    
    links = {}
    for name in part_names:
        obj = doc.getObject(name)
        if obj:
            link = doc.addObject("App::Link", f"Link_{name}")
            link.LinkedObject = obj
            asm.addObjects([link])
            links[name] = link
            print(f"  Added Link_{name}")
        else:
            print(f"  MISSING: {name}")
    
    doc.recompute()
    
    # ============================================================
    # POSITION PARTS AT CORRECT GEOMETRIC LOCATIONS
    # Using original model coordinates
    # ============================================================
    print("\n=== Positioning Parts ===")
    
    # Ground parts - fixed at origin
    links["Body_Lower"].Placement = Placement(Vector(0, 0, 0), Rotation())
    links["Body_Upper"].Placement = Placement(Vector(0, 0, 0), Rotation())
    
    # Stage 1: GreatWheel shaft at A1 (-20, 27) - rotates about Y axis
    # Note: build_frog.py uses (x, z) for 2D layout, Y is vertical
    gw_pos = Vector(GEAR_POS["A1"][0], Y_POS["y_great"] + Y_POS["gear_th"]/2, GEAR_POS["A1"][1])
    links["GreatWheel"].Placement = Placement(gw_pos, Rotation(Vector(0,1,0), 0))
    links["Pinion_A"].Placement = Placement(gw_pos, Rotation(Vector(0,1,0), 0))
    links["Arbor_A1"].Placement = Placement(gw_pos, Rotation(Vector(0,1,0), 0))
    links["Wind_Key"].Placement = Placement(gw_pos, Rotation(Vector(0,1,0), 0))
    links["Barrel"].Placement = Placement(gw_pos, Rotation(Vector(0,1,0), 0))
    links["Mainspring"].Placement = Placement(gw_pos, Rotation(Vector(0,1,0), 0))
    
    # Stage 2: Idler shaft at A2 - rotates about Y axis
    g2_pos = Vector(GEAR_POS["A2"][0], Y_POS["y_g2"] + Y_POS["gear_th"]/2, GEAR_POS["A2"][1])
    links["Gear_G2"].Placement = Placement(g2_pos, Rotation(Vector(0,1,0), 0))
    links["Arbor_A2"].Placement = Placement(g2_pos, Rotation(Vector(0,1,0), 0))
    
    # Stage 3: Crank shaft at A3 - rotates about Y axis
    g3_pos = Vector(GEAR_POS["A3"][0], Y_POS["y_g3"] + Y_POS["gear_th"]/2, GEAR_POS["A3"][1])
    links["Gear_G3"].Placement = Placement(g3_pos, Rotation(Vector(0,1,0), 0))
    links["Pinion_B"].Placement = Placement(g3_pos, Rotation(Vector(0,1,0), 0))
    links["Arbor_A3"].Placement = Placement(g3_pos, Rotation(Vector(0,1,0), 0))
    
    # Crank pin: offset from A3 by crank radius
    crank_r = GEAR_POS["crank_pin_offset"][0]
    crank_ang = GEAR_POS["crank_pin_offset"][1]
    import math
    cp_x = GEAR_POS["A3"][0] + crank_r * math.cos(math.radians(crank_ang))
    cp_z = GEAR_POS["A3"][1] + crank_r * math.sin(math.radians(crank_ang))
    cp_pos = Vector(cp_x, Y_POS["y_g3"] + Y_POS["gear_th"]/2 + Y_POS["gear_th"]/2, cp_z)  # approx y_rod level
    links["Crank_Pin"].Placement = Placement(cp_pos, Rotation(Vector(0,1,0), crank_ang))
    
    # Connecting Rod: between crank pin and lever pin
    cr_pos = Vector((cp_pos.x + GEAR_POS["lever_pin"][0])/2, Y_POS["y_rod"], (cp_pos.z + GEAR_POS["lever_pin"][1])/2)
    rod_ang = math.degrees(math.atan2(GEAR_POS["lever_pin"][0] - cp_pos.x, GEAR_POS["lever_pin"][1] - cp_pos.z))
    links["Connecting_Rod"].Placement = Placement(cr_pos, Rotation(Vector(0,1,0), rod_ang))
    
    # Kick Lever: at hip center, rotates about Y
    kl_pos = Vector(GEAR_POS["hip"][0], Y_POS["y_lever"] + Y_POS["gear_th"]/2, GEAR_POS["hip"][1])
    links["Kick_Lever"].Placement = Placement(kl_pos, Rotation(Vector(0,1,0), 0))
    
    # Hip Shaft and Hind Legs: at hip center
    hip_pos_3d = Vector(GEAR_POS["hip"][0], 0, GEAR_POS["hip"][1])
    links["Hip_Shaft"].Placement = Placement(hip_pos_3d, Rotation(Vector(0,1,0), 0))
    
    # HindLeg_L and HindLeg_R: positioned symmetrically about hip
    # Legs extend backward (negative X) and downward
    leg_offset_y = 37.5  # from build_frog.py leg_y
    links["HindLeg_L"].Placement = Placement(Vector(GEAR_POS["hip"][0], leg_offset_y, GEAR_POS["hip"][1]), Rotation(Vector(0,1,0), 0))
    links["HindLeg_R"].Placement = Placement(Vector(GEAR_POS["hip"][0], -leg_offset_y, GEAR_POS["hip"][1]), Rotation(Vector(0,1,0), 0))
    
    doc.recompute()
    print("Parts positioned at geometric locations")
    
    # Verify positions
    for name, link in links.items():
        pos = link.Placement.Base
        print(f"  {name}: ({pos.x:.2f}, {pos.y:.2f}, {pos.z:.2f})")
    
    # Get joint group
    joint_group = UtilsAssembly.getJointGroup(asm)
    
    # ============================================================
    # CREATE JOINTS TO MAINTAIN POSITIONS
    # ============================================================
    print("\n=== Creating Joints ===")
    
    ground_link = links["Body_Lower"]
    y_axis = Vector(0,1,0)
    
    # Helper functions
    def find_cyl_face(link, axis_dir):
        shape = link.LinkedObject.Shape
        for i, f in enumerate(shape.Faces):
            if f.Surface.__class__.__name__ == 'Cylinder':
                axis = f.Surface.Axis
                if (abs(axis_dir.y) > 0.9 and abs(axis.y) > 0.9) or \
                   (abs(axis_dir.z) > 0.9 and abs(axis.z) > 0.9):
                    return f"Face{i+1}"
        for i, f in enumerate(shape.Faces):
            if f.Surface.__class__.__name__ == 'Cylinder':
                return f"Face{i+1}"
        return None
    
    def find_any_face(link):
        shape = link.LinkedObject.Shape
        for i, f in enumerate(shape.Faces):
            if f.Surface.__class__.__name__ == 'Plane':
                return f"Face{i+1}"
        if shape.Faces:
            return "Face1"
        return None
    
    def create_revolute(name, link1, link2, axis_pos, axis_dir, angle_min=-360, angle_max=360):
        j = joint_group.newObject("App::FeaturePython", name)
        JointObject.Joint(j, 1)
        JointObject.ViewProviderJoint(j.ViewObject)
        
        ref1 = find_cyl_face(link1, axis_dir)
        ref2 = find_cyl_face(link2, axis_dir)
        if ref1 and ref2:
            j.Reference1 = [link1, [ref1]]
            j.Reference2 = [link2, [ref2]]
        else:
            print(f"  WARNING: {name} - no cylindrical faces")
            return None
        
        rot = Rotation(axis_dir, 0)
        j.Placement1 = Placement(axis_pos, rot)
        j.Placement2 = Placement(axis_pos, Rotation(axis_dir, 0))
        
        if hasattr(j, 'AngleMin'):
            j.AngleMin = angle_min
            j.AngleMax = angle_max
            j.EnableAngleMin = angle_min > -360
            j.EnableAngleMax = angle_max < 360
        
        doc.recompute()
        print(f"  Created {name}: {link1.Name} <-> {link2.Name}")
        return j
    
    def create_cylindrical(name, link1, link2, axis_pos, axis_dir):
        j = joint_group.newObject("App::FeaturePython", name)
        JointObject.Joint(j, 2)
        JointObject.ViewProviderJoint(j.ViewObject)
        
        ref1 = find_cyl_face(link1, axis_dir)
        ref2 = find_cyl_face(link2, axis_dir)
        if ref1 and ref2:
            j.Reference1 = [link1, [ref1]]
            j.Reference2 = [link2, [ref2]]
        else:
            print(f"  WARNING: {name} - no cylindrical faces")
            return None
        
        rot = Rotation(axis_dir, 0)
        j.Placement1 = Placement(axis_pos, rot)
        j.Placement2 = Placement(axis_pos, Rotation(axis_dir, 0))
        
        doc.recompute()
        print(f"  Created {name}: {link1.Name} <-> {link2.Name}")
        return j
    
    def create_fixed(name, link1, link2):
        j = joint_group.newObject("App::FeaturePython", name)
        JointObject.Joint(j, 0)
        JointObject.ViewProviderJoint(j.ViewObject)
        
        ref1 = find_any_face(link1)
        ref2 = find_any_face(link2)
        if ref1 and ref2:
            j.Reference1 = [link1, [ref1]]
            j.Reference2 = [link2, [ref2]]
        else:
            print(f"  WARNING: {name} - no faces")
            return None
        
        doc.recompute()
        print(f"  Created {name}: {link1.Name} fixed to {link2.Name}")
        return j
    
    # ============================================================
    # JOINT CREATION
    # ============================================================
    
    # Ground
    ground_link = links["Body_Lower"]
    
    # Stage 1: GreatWheel shaft revolute to ground
    create_revolute("J_GreatWheel_Ground", links["GreatWheel"], ground_link,
        gw_pos, y_axis, -360, 360)
    
    # Fixed to GreatWheel
    for name in ["Pinion_A", "Arbor_A1", "Wind_Key", "Barrel", "Mainspring"]:
        create_fixed(f"J_{name}_GreatWheel", links[name], links["GreatWheel"])
    
    # Stage 2: Idler shaft revolute to ground
    create_revolute("J_GearG2_Ground", links["Gear_G2"], ground_link,
        g2_pos, y_axis, -360, 360)
    create_fixed("J_ArborA2_GearG2", links["Arbor_A2"], links["Gear_G2"])
    
    # Stage 3: Crank shaft revolute to ground
    create_revolute("J_GearG3_Ground", links["Gear_G3"], ground_link,
        g3_pos, y_axis, -360, 360)
    for name in ["Pinion_B", "Arbor_A3", "Crank_Pin"]:
        create_fixed(f"J_{name}_GearG3", links[name], links["Gear_G3"])
    
    # Linkage: Connecting Rod - Cylindrical joints
    cp_pos = links["Crank_Pin"].Placement.Base
    create_cylindrical("J_Rod_CrankPin", links["Connecting_Rod"], links["Crank_Pin"],
        cp_pos, y_axis)
    
    lever_pin_3d = Vector(GEAR_POS["lever_pin"][0], Y_POS["y_rod"], GEAR_POS["lever_pin"][1])
    create_cylindrical("J_Rod_KickLever", links["Connecting_Rod"], links["Kick_Lever"],
        lever_pin_3d, y_axis)
    
    # Kick Lever revolute at hip
    hip_lever_pos = Vector(GEAR_POS["hip"][0], Y_POS["y_lever"] + Y_POS["gear_th"]/2, GEAR_POS["hip"][1])
    create_revolute("J_KickLever_Hip", links["Kick_Lever"], links["Hip_Shaft"],
        hip_lever_pos, y_axis, -10, 60)
    
    # Hind Legs fixed to Hip_Shaft
    for name in ["HindLeg_L", "HindLeg_R"]:
        create_fixed(f"J_{name}_HipShaft", links[name], links["Hip_Shaft"])
    
    # Hip Shaft fixed to ground
    create_fixed("J_HipShaft_Ground", links["Hip_Shaft"], ground_link)
    
    # Body_Upper fixed to Body_Lower
    create_fixed("J_BodyUpper_BodyLower", links["Body_Upper"], ground_link)
    
    doc.recompute()
    
    # ============================================================
    # SOLVE ASSEMBLY
    # ============================================================
    print("\n=== Solving Assembly ===")
    try:
        asm.solve()
        doc.recompute()
        print("Assembly solved successfully")
    except Exception as e:
        print(f"Assembly solve error: {e}")
    
    # ============================================================
    # VERIFY & INTERFERENCE CHECK
    # ============================================================
    print("\n=== Link Positions After Solve ===")
    for name, link in links.items():
        pos = link.Placement.Base
        print(f"  {name}: ({pos.x:.2f}, {pos.y:.2f}, {pos.z:.2f})")
    
    print("\n=== Interference Check ===")
    check_interferences(doc, links)
    
    print("\n=== Static Assembly Complete ===")
    print(f"Parts: {len(links)}")
    print(f"Joints: {len(joint_group.Group)}")
    
    for j in joint_group.Group:
        print(f"  {j.Name}: {j.JointType}")
    
    return asm


def check_interferences(doc, links):
    """Check for interferences between all pairs of links"""
    import itertools
    from FreeCAD import Part
    
    fixed_pairs = [
        ("GreatWheel", "Pinion_A"), ("GreatWheel", "Arbor_A1"), ("GreatWheel", "Wind_Key"),
        ("GreatWheel", "Barrel"), ("GreatWheel", "Mainspring"),
        ("Gear_G2", "Arbor_A2"),
        ("Gear_G3", "Pinion_B"), ("Gear_G3", "Arbor_A3"), ("Gear_G3", "Crank_Pin"),
        ("HindLeg_L", "Hip_Shaft"), ("HindLeg_R", "Hip_Shaft"),
        ("Body_Upper", "Body_Lower"),
    ]
    
    for name1, name2 in itertools.combinations(links.keys(), 2):
        skip = False
        for a, b in fixed_pairs:
            if (name1 == a and name2 == b) or (name1 == b and name2 == a):
                skip = True
                break
        if skip:
            continue
        
        link1 = links[name1]
        link2 = links[name2]
        
        try:
            shape1 = link1.LinkedObject.Shape.copy()
            shape2 = link2.LinkedObject.Shape.copy()
            shape1.Placement = link1.Placement
            shape2.Placement = link2.Placement
            
            common = shape1.common(shape2)
            if common.Volume > 0.01:
                print(f"  WARNING: Interference {name1} <-> {name2}: Volume={common.Volume:.2f} mm³")
        except Exception as e:
            pass


# Entry point
if __name__ == "__main__":
    create_static_assembly()
