import sys;sys.path.insert(0,'C:/projects/tests/tools-blender/scripts')
from people import *
k=sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=R+f'work/{k}_dress.blend');s=bpy.context.scene;H_=bpy.data.objects[k].parent.data.bones['head'].tail_local.z
for i in list(bpy.data.images):
    if not i.users:bpy.data.images.remove(i)
s.render.engine='BLENDER_WORKBENCH';h=s.display.shading;h.light='STUDIO';h.color_type='TEXTURE';h.show_shadows=False;h.show_cavity=True;h.cavity_type='BOTH';h.show_backface_culling=False;s.display.render_aa='8';s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0
s.render.resolution_x=400;s.render.resolution_y=640;q=H_/1.75
for L in[o for o in bpy.data.objects if o.type=='MESH' and any(m.type=='SUBSURF' for m in o.modifiers)]:pass
shot(k+'_full',(1.1*q,-4.1*q,1.25*q),(0,0,.87*q),66);shot(k+'_rear',(1.6,3.9*q,1.3*q),(0,0,.87*q),66);shot(k+'_half',(.35,-1.35,H_-.05),(0,0,H_-.17),70);print('SHOTS',k)
