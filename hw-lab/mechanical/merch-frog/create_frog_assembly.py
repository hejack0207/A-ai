import FreeCAD as App
import JointObject
import UtilsAssembly
from FreeCAD import Vector, Rotation, Placement

doc = App.ActiveDocument
print("Doc:", doc.Name)

# Create Assembly
asm = doc.addObject("Assembly::AssemblyObject", "FrogAssembly")
print("Assembly created:", asm.Name)

# Add mechanism parts as links
part_names = ["GreatWheel", "Pinion_A", "Gear_G2", "Pinion_B", "Gear_G3", "Crank_Pin", "Connecting_Rod", "Kick_Lever", "Hip_Shaft", "HindLeg_L", "HindLeg_R", "Body_Lower"]

for name in part_names:
    obj = doc.getObject(name)
    if obj:
        link = doc.addObject("App::Link", "Link_" + name)
        link.LinkedObject = obj
        asm.addObjects([link])
        print("  Added", name)
    else:
        print("  MISSING:", name)

doc.recompute()
print("Done adding parts")
