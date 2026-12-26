import bpy,sys
for k in('arjun','diya'):
    bpy.ops.wm.open_mainfile(filepath=f'C:/projects/tests/tools-blender/work/{k}_dress.blend')
    for o in bpy.data.objects:print('OB',k,o.name,o.type,len(o.data.vertices) if o.type=='MESH' else '',[m.type for m in o.modifiers],o.parent and o.parent.name,tuple(round(x,3) for x in o.location))
