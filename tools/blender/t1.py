import bpy,time,importlib,addon_utils
t=time.time()
n='bl_ext.user_default.mpfb'
print('EN',addon_utils.enable(n,default_set=True))
S=lambda m,c:getattr(importlib.import_module(f'{n}.services.{m}'),c)
L=S('locationservice','LocationService');print('DATA',L.get_user_data())
H=S('humanservice','HumanService');T=S('targetservice','TargetService')
d=T.get_default_macro_info_dict();print(d)
b=H.create_human(macro_detail_dict=d);print('HUMAN',b.name,len(b.data.vertices),tuple(b.dimensions),round(time.time()-t,1))
r=H.add_builtin_rig(b,'game_engine');print('RIG',[x.name for x in r.data.bones])
bpy.ops.wm.save_userpref()
