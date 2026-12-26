import sys;sys.path.insert(0,'C:/projects/tests/tools-blender/scripts')
from people import *
for k in sys.argv[sys.argv.index('--')+1:]:
    wipe();P=make(k);studio((420,520),20);z=headz(P);print('HEAD',k,round(z,3),[round(x,3) for x in P['body'].dimensions])
    bpy.ops.wm.save_as_mainfile(filepath=R+f'work/{k}_base.blend')
