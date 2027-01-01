import FreeCAD as App
import JointObject
import UtilsAssembly
from FreeCAD import Vector, Rotation, Placement

doc = App.openDocument("/home/he/ai/hw-lab/merchanical/merch-frog/merch_frog.FCStd")
print("Doc:", doc.Name)

asm = doc.getObject("FrogAssembly")
joint_group = UtilsAssembly.getJointGroup(asm)

print("Creating joints...")

# Joint definitions: (name, type_index, link1, link2, edge1, edge2, placement1, placement2)
# Type: 0=Fixed, 1=Revolute, 2=Cylindrical, 3=Slider, 4=Ball

# First, let's create a simple test joint to understand the API
# Revolute joint between GreatWheel and Body_Lower
# GreatWheel rotates about Y-axis at its center

link_gw = doc.getObject("Link_GreatWheel")
link_body = doc.getObject("Link_Body_Lower")

if link_gw and link_body:
    j = joint_group.newObject("App::FeaturePython", "Joint_GW_Body")
    JointObject.Joint(j, 1)  # Revolute
    JointObject.ViewProviderJoint(j.ViewObject)
    
    # For revolute, we need to define the axis on each part
    # Use the cylindrical bore of GreatWheel as reference
    # GreatWheel has a cylindrical bore at its center
    # Body_Lower has the cavity where the arbor sits
    
    # Let's try using a cylindrical face or edge
    # Find a cylindrical face on GreatWheel
    gw_shape = link_gw.LinkedObject.Shape
    body_shape = link_body.LinkedObject.Shape
    
    print("GreatWheel faces:", len(gw_shape.Faces))
    print("Body_Lower faces:", len(body_shape.Faces))
    
    # Find cylindrical faces (bores)
    gw_cyl = None
    for i, f in enumerate(gw_shape.Faces):
        if f.Surface.__class__.__name__ == 'Cylinder':
            gw_cyl = f"Face{i+1}"
            print(f"  GreatWheel cylindrical face: {gw_cyl}, axis: {f.Surface.Axis}, pos: {f.Surface.Position}")
            break
    
    body_cyl = None
    for i, f in enumerate(body_shape.Faces):
        if f.Surface.__class__.__name__ == 'Cylinder':
            body_cyl = f"Face{i+1}"
            print(f"  Body_Lower cylindrical face: {body_cyl}, axis: {f.Surface.Axis}, pos: {f.Surface.Position}")
            break
    
    if gw_cyl and body_cyl:
        j.Reference1 = [link_gw, [gw_cyl]]
        j.Reference2 = [link_body, [body_cyl]]
        print("References set")
        
        # Set placements - joint coordinate systems
        # The joint aligns the Z axes of Placement1 and Placement2
        j.Placement1 = Placement(Vector(0,0,0), Rotation(Vector(0,0,1), 0))
        j.Placement2 = Placement(Vector(0,0,0), Rotation(Vector(0,0,1), 0))
        print("Placements set")
        
        doc.recompute()
        print("Recomputed")
        
        # Try driving
        print("Before angle:", j.Angle)
        print("Link GW placement:", link_gw.Placement.Base)
        j.Angle = 45
        asm.solve()
        doc.recompute()
        print("After angle=45:", j.Angle)
        print("Link GW placement:", link_gw.Placement.Base)
    else:
        print("Could not find cylindrical faces")
