import FreeCAD
doc = FreeCAD.openDocument('merch_frog.FCStd')

# Check group contents in detail
for group_name in ['Mechanism', 'Legs', 'Shell']:
    grp = doc.getObject(group_name)
    if grp and hasattr(grp, 'Group'):
        print(f'{group_name} group ({len(grp.Group)} objects):')
        for obj in grp.Group:
            print(f'  {obj.Name} ({obj.TypeId})')
            if hasattr(obj, 'Placement'):
                print(f'    Base={obj.Placement.Base}')
                print(f'    Rot={obj.Placement.Rotation}')
    print()

# Check key object shapes for bounding boxes
key_objects = ['GreatWheel', 'Pinion_A', 'Gear_G2', 'Pinion_B', 'Gear_G3', 
               'Crank_Pin', 'Kick_Lever', 'Hip_Shaft', 'HindLeg_L', 'HindLeg_R']
for name in key_objects:
    obj = doc.getObject(name)
    if obj and hasattr(obj, 'Shape'):
        bb = obj.Shape.BoundBox
        print(f'{name}: BB=({bb.XMin:.1f},{bb.YMin:.1f},{bb.ZMin:.1f}) to ({bb.XMax:.1f},{bb.YMax:.1f},{bb.ZMax:.1f})')
        print(f'  Center=({(bb.XMin+bb.XMax)/2:.1f}, {(bb.YMin+bb.YMax)/2:.1f}, {(bb.ZMin+bb.ZMax)/2:.1f})')
