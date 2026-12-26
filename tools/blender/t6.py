import bpy
for k in('arjun','diya'):
    bpy.ops.wm.open_mainfile(filepath=f'C:/projects/tests/tools-blender/work/{k}_dress.blend');d=bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type=='MESH':
            m=o.evaluated_get(d).data;m.calc_loop_triangles();print('OBJ',k,o.name,'tris',len(m.loop_triangles),'mods',[(q.name,q.type) for q in o.modifiers],'vg',len(o.vertex_groups),'sk',bool(o.data.shape_keys))
