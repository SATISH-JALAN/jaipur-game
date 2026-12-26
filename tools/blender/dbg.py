import sys;sys.path.insert(0,'C:/projects/tests/tools-blender/scripts')
from people import *
import hair,garb,dress
k='rukhsana';bpy.ops.wm.open_mainfile(filepath=R+f'work/{k}_hair.blend');b=bpy.data.objects[k];Hd=hair.Head(b);m=mat('v',color=(1,.5,.1))
def go(t,pins=None,coll=True,**q):
    o,p=garb.veil(b,Hd,[m],.95,wid=.42,back=.98)
    e=sorted((o.data.vertices[x.vertices[0]].co-o.data.vertices[x.vertices[1]].co).length for x in o.data.edges);a=[v.co.copy() for v in o.data.vertices];kw=dict(mass=.3,stiff=7,bend=.1,gap=.012,air=1);kw.update(q)
    bb=b if coll else bpy.data.objects.new('empty',bpy.data.meshes.new('e'));dress.simulate(o,bb,20,p if pins is None else pins,**kw);d=[(v.co-w).length for v,w in zip(o.data.vertices,a)];print('MOVED',t,round(max(d),3),round(sum(d)/len(d),4),'edges',e[0],e[-1])
go('base');go('nocoll',coll=False);go('nopin',{0:1});go('air2.5',air=2.5);go('mass.2 stiff10 bend.5',mass=.2,stiff=10,bend=.5)
