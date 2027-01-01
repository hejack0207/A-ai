import FreeCAD as App
import FreeCADGui as Gui
import Part
import math

doc = App.newDocument()

# Create simple parts
box1 = doc.addObject("Part::Box", "Box1")
box1.Length = 20
box1.Width = 10
box1.Height = 5

box2 = doc.addObject("Part::Box", "Box2")
box2.Length = 20
box2.Width = 10
box2.Height = 5
box2.Placement.Base = App.Vector(30, 0, 0)

doc.recompute()

# Create Assembly
asm = doc.addObject("Assembly::AssemblyObject", "Assembly")
print("Assembly created:", asm.Name)

# Add parts as links
for name in ["Box1", "Box2"]:
    obj = doc.getObject(name)
    link = doc.addObject("App::Link", f"Link_{name}")
    link.LinkedObject = obj
    asm.addObjects([link])
    print(f"  Added {name}")

doc.recompute()

# Check what joint types are available
print("\nAssembly object types:")
for t in doc.getDocumentObjectTypes():
    if "Joint" in t or "Assembly" in t:
        print(" ", t)

# Check assembly properties
print("\nAssembly properties:", [p for p in asm.PropertiesList if "Joint" in p])
print("Joints list:", asm.Joints)
