import sys;sys.path.insert(0,'C:/projects/tests/tools-blender/scripts')
from people import *
k=sys.argv[-1];wipe();P=make(k);studio();z=headz(P);print('HEAD',z,tuple(P['body'].dimensions))
shot(k+'_face',(.22,-1.0,z-.06),(0,-.03,z-.1),85);shot(k+'_side',(-1.0,-.35,z-.06),(0,0,z-.1),85)
bpy.ops.wm.save_as_mainfile(filepath=R+f'work/{k}_base.blend')
