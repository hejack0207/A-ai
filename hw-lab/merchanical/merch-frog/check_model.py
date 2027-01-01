import FreeCAD
doc = FreeCAD.openDocument('merch_frog.FCStd')

# Check group contents
for group_name in ['Mechanism', 'Legs', 'Shell']:
    grp = doc.getObject(group_name)
    if grp and hasattr(grp, 'Group'):
        print(f'{group_name} group:')
        for obj in grp.Group:
            print(f'  {obj.Name} ({obj.TypeId})')
    print()

# Check placements
for obj in doc.Objects:
    if hasattr(obj, 'Placement'):
        print(f'{obj.Name}: Base={obj.Placement.Base}, Rot={obj.Placement.Rotation}')
