#!/usr/bin/env python3
"""
Wind-up Frog - Static Assembly with Native Assembly Workbench
Creates Assembly::AssemblyObject with all Revolute/Cylindrical joints
Run in FreeCAD: exec(open('frog_static_assembly.py').read()); create_static_assembly()
"""

import FreeCAD as App
import JointObject
import UtilsAssembly
from FreeCAD import Vector, Rotation, Placement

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
        "Body_Lower", "Body_Upper",           # Ground (fixed together)
        "GreatWheel", "Pinion_A", "Arbor_A1", "Wind_Key", "Barrel", "Mainspring",  # Stage 1: GreatWheel shaft
        "Gear_G2", "Arbor_A2",                 # Stage 2: Idler shaft
        "Pinion_B", "Gear_G3", "Arbor_A3", "Crank_Pin",  # Stage 3: Crank shaft
        "Connecting_Rod", "Kick_Lever",        # Linkage
        "Hip_Shaft", "HindLeg_L", "HindLeg_R"  # Legs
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
    
    # Get joint group
    joint_group = UtilsAssembly.getJointGroup(asm)
    
    # ============================================================
    # JOINT DEFINITIONS
    # Each: (joint_name, type_index, link1, link2, ref1_face, ref2_face, 
    #        placement1, placement2, angle_limit_min, angle_limit_max)
    # Types: 0=Fixed, 1=Revolute, 2=Cylindrical, 3=Slider, 4=Ball
    # ============================================================
    
    # Find cylindrical faces for each part (bore axes)
    def find_cylindrical_face(shape, name_hint=""):
        for i, f in enumerate(shape.Faces):
            if f.Surface.__class__.__name__ == 'Cylinder':
                axis = f.Surface.Axis
                pos = f.Surface.Position
                # Filter: Z-axis (vertical) or Y-axis (horizontal) for our mechanism
                if abs(axis.z) > 0.9 or abs(axis.y) > 0.9:
                    return f"Face{i+1}", axis, pos
        return None, None, None
    
    # Ground: Body_Lower is grounded (first in assembly)
    ground_link = links["Body_Lower"]
    
    # -----------------------------------------------------------------
    # Stage 1: GreatWheel shaft (rotates about Y-axis at A1 center)
    # -----------------------------------------------------------------
    gw_link = links["GreatWheel"]
    aw1_link = links["Arbor_A1"]
    wk_link = links["Wind_Key"]
    br_link = links["Barrel"]
    ms_link = links["Mainspring"]
    pa_link = links["Pinion_A"]  # Pinion_A on same shaft
    
    # All these rotate together - connect to ground with Fixed joints
    # GreatWheel revolute to ground
    create_revolute_joint(doc, joint_group, "J_GreatWheel_Ground",
        gw_link, ground_link,
        "GreatWheel bore", "Body cavity",
        Vector(-20, 0, 27), Vector(0,1,0),  # axis at GreatWheel center, Y direction
        Vector(-20, 0, 27), Vector(0,1,0),
        angle_min=-360, angle_max=360)
    
    # Other parts on same shaft: Fixed to GreatWheel
    for name, link in [("Arbor_A1", aw1_link), ("Wind_Key", wk_link), 
                       ("Barrel", br_link), ("Mainspring", ms_link), ("Pinion_A", pa_link)]:
        create_fixed_joint(doc, joint_group, f"J_{name}_GreatWheel",
            link, gw_link,
            f"{name} bore", "GreatWheel bore")
    
    # -----------------------------------------------------------------
    # Stage 2: Idler shaft (Gear_G2 + Arbor_A2) at A2 center, Y-axis
    # -----------------------------------------------------------------
    g2_link = links["Gear_G2"]
    aw2_link = links["Arbor_A2"]
    
    create_revolute_joint(doc, joint_group, "J_GearG2_Ground",
        g2_link, ground_link,
        "Gear_G2 bore", "Body cavity",
        Vector(-0.24, 0, 23.5), Vector(0,1,0),
        Vector(-0.24, 0, 23.5), Vector(0,1,0),
        angle_min=-360, angle_max=360)
    
    create_fixed_joint(doc, joint_group, "J_ArborA2_GearG2",
        aw2_link, g2_link, "Arbor_A2 bore", "Gear_G2 bore")
    
    # -----------------------------------------------------------------
    # Stage 3: Crank shaft (Pinion_B + Gear_G3 + Arbor_A3 + Crank_Pin) at A3 center, Y-axis
    # -----------------------------------------------------------------
    pb_link = links["Pinion_B"]
    g3_link = links["Gear_G3"]
    aw3_link = links["Arbor_A3"]
    cp_link = links["Crank_Pin"]
    
    create_revolute_joint(doc, joint_group, "J_GearG3_Ground",
        g3_link, ground_link,
        "Gear_G3 bore", "Body cavity",
        Vector(9.86, 0, 20.8), Vector(0,1,0),
        Vector(9.86, 0, 20.8), Vector(0,1,0),
        angle_min=-360, angle_max=360)
    
    for name, link in [("Pinion_B", pb_link), ("Arbor_A3", aw3_link), ("Crank_Pin", cp_link)]:
        create_fixed_joint(doc, joint_group, f"J_{name}_GearG3",
            link, g3_link, f"{name} bore", "Gear_G3 bore")
    
    # -----------------------------------------------------------------
    # Linkage: Connecting_Rod (Cylindrical joint at both ends)
    # -----------------------------------------------------------------
    cr_link = links["Connecting_Rod"]
    kl_link = links["Kick_Lever"]
    hs_link = links["Hip_Shaft"]
    hll_link = links["HindLeg_L"]
    hrl_link = links["HindLeg_R"]
    
    # Connecting Rod <-> Crank_Pin (Cylindrical: rotate + slide)
    create_cylindrical_joint(doc, joint_group, "J_Rod_CrankPin",
        cr_link, cp_link,
        "Rod crank end", "Crank_Pin",
        Vector(9.86+5, 14.8, 20.8), Vector(0,1,0),  # crank pin center
        Vector(9.86+5, 14.8, 20.8), Vector(0,1,0))
    
    # Connecting Rod <-> Kick_Lever (Cylindrical at lever pin)
    create_cylindrical_joint(doc, joint_group, "J_Rod_KickLever",
        cr_link, kl_link,
        "Rod lever end", "Kick_Lever pin",
        Vector(-28, 14.8, 33), Vector(0,1,0),
        Vector(-28, 14.8, 33), Vector(0,1,0))
    
    # Kick_Lever <-> Hip_Shaft (Revolute at hip center, Y-axis)
    create_revolute_joint(doc, joint_group, "J_KickLever_Hip",
        kl_link, hs_link,
        "Kick_Lever boss", "Hip_Shaft bore",
        Vector(-38, 11.4, 25), Vector(0,1,0),
        Vector(-38, 11.4, 25), Vector(0,1,0),
        angle_min=-10, angle_max=60)
    
    # Hind Legs fixed to Hip_Shaft
    for name, link in [("HindLeg_L", hll_link), ("HindLeg_R", hrl_link)]:
        create_fixed_joint(doc, joint_group, f"J_{name}_HipShaft",
            link, hs_link, f"{name} boss", "Hip_Shaft bore")
    
    # Hip_Shaft to Ground (Fixed - it's the grounded pivot)
    create_fixed_joint(doc, joint_group, "J_HipShaft_Ground",
        hs_link, ground_link, "Hip_Shaft bore", "Body cavity")
    
    # Body_Upper fixed to Body_Lower
    bu_link = links["Body_Upper"]
    create_fixed_joint(doc, joint_group, "J_BodyUpper_BodyLower",
        bu_link, ground_link, "Body_Upper base", "Body_Lower base")
    
    doc.recompute()
    print("\n=== Static Assembly Complete ===")
    print(f"Parts: {len(links)}")
    print(f"Joints: {len(joint_group.Group)}")
    
    # Verify
    for j in joint_group.Group:
        print(f"  {j.Name}: {j.JointType} | Ref1={j.Reference1} | Ref2={j.Reference2}")
    
    return asm

def create_revolute_joint(doc, joint_group, name, link1, link2, 
                           ref1_desc, ref2_desc,
                           axis1_pos, axis1_dir, axis2_pos, axis2_dir,
                           angle_min=-360, angle_max=360):
    """Create a Revolute joint between two links"""
    j = joint_group.newObject("App::FeaturePython", name)
    JointObject.Joint(j, 1)  # Revolute
    JointObject.ViewProviderJoint(j.ViewObject)
    
    # Find cylindrical faces automatically
    ref1 = find_cyl_face(link1, axis1_dir)
    ref2 = find_cyl_face(link2, axis2_dir)
    
    if ref1 and ref2:
        j.Reference1 = [link1, [ref1]]
        j.Reference2 = [link2, [ref2]]
    else:
        print(f"  WARNING: {name} - could not find cylindrical faces")
        return None
    
    # Set joint coordinate systems (Placement1/2 define axis in each part's local coords)
    # For revolute, Z axis of placement = rotation axis
    rot = Rotation(axis1_dir, 0)
    j.Placement1 = Placement(axis1_pos, rot)
    j.Placement2 = Placement(axis2_pos, Rotation(axis2_dir, 0))
    
    # Set limits
    if hasattr(j, 'AngleMin'):
        j.AngleMin = angle_min
        j.AngleMax = angle_max
        j.EnableAngleMin = angle_min > -360
        j.EnableAngleMax = angle_max < 360
    
    doc.recompute()
    print(f"  Created {name}: {link1.Name} <-> {link2.Name}")
    return j

def create_cylindrical_joint(doc, joint_group, name, link1, link2,
                              ref1_desc, ref2_desc,
                              axis1_pos, axis1_dir, axis2_pos, axis2_dir):
    """Create a Cylindrical joint (revolute + prismatic)"""
    j = joint_group.newObject("App::FeaturePython", name)
    JointObject.Joint(j, 2)  # Cylindrical
    JointObject.ViewProviderJoint(j.ViewObject)
    
    ref1 = find_cyl_face(link1, axis1_dir)
    ref2 = find_cyl_face(link2, axis2_dir)
    
    if ref1 and ref2:
        j.Reference1 = [link1, [ref1]]
        j.Reference2 = [link2, [ref2]]
    else:
        print(f"  WARNING: {name} - could not find cylindrical faces")
        return None
    
    rot = Rotation(axis1_dir, 0)
    j.Placement1 = Placement(axis1_pos, rot)
    j.Placement2 = Placement(axis2_pos, Rotation(axis2_dir, 0))
    
    doc.recompute()
    print(f"  Created {name}: {link1.Name} <-> {link2.Name}")
    return j

def create_fixed_joint(doc, joint_group, name, link1, link2, ref1_desc, ref2_desc):
    """Create a Fixed joint (rigid connection)"""
    j = joint_group.newObject("App::FeaturePython", name)
    JointObject.Joint(j, 0)  # Fixed
    JointObject.ViewProviderJoint(j.ViewObject)
    
    # For fixed joint, use any planar or cylindrical faces
    ref1 = find_any_face(link1)
    ref2 = find_any_face(link2)
    
    if ref1 and ref2:
        j.Reference1 = [link1, [ref1]]
        j.Reference2 = [link2, [ref2]]
    else:
        print(f"  WARNING: {name} - could not find faces")
        return None
    
    doc.recompute()
    print(f"  Created {name}: {link1.Name} fixed to {link2.Name}")
    return j

def find_cyl_face(link, axis_dir):
    """Find a cylindrical face on the linked object matching axis direction"""
    shape = link.LinkedObject.Shape
    for i, f in enumerate(shape.Faces):
        if f.Surface.__class__.__name__ == 'Cylinder':
            axis = f.Surface.Axis
            # Check if axis aligns with desired direction (Y or Z)
            if (abs(axis_dir.y) > 0.9 and abs(axis.y) > 0.9) or \
               (abs(axis_dir.z) > 0.9 and abs(axis.z) > 0.9):
                return f"Face{i+1}"
    # Fallback: first cylindrical face
    for i, f in enumerate(shape.Faces):
        if f.Surface.__class__.__name__ == 'Cylinder':
            return f"Face{i+1}"
    return None

def find_any_face(link):
    """Find any suitable face for fixed joint"""
    shape = link.LinkedObject.Shape
    for i, f in enumerate(shape.Faces):
        # Prefer planar faces
        if f.Surface.__class__.__name__ == 'Plane':
            return f"Face{i+1}"
    # Fallback: first face
    if shape.Faces:
        return "Face1"
    return None

# Entry point
if __name__ == "__main__":
    create_static_assembly()
