import bpy
bpy.ops.wm.open_mainfile(filepath='C:/projects/tests/tools-blender/work/arjun_base.blend')
r=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for b in r.data.bones:
    if b.name.endswith('_l') and b.name.split('_')[0] in('lowerarm','hand','thumb','index','middle','ring','pinky'):print('B',b.name,[round(x,3) for x in b.head_local],[round(x,3) for x in (b.tail_local-b.head_local).normalized()])
