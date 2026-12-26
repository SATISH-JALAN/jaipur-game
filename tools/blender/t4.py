import sys;sys.path.insert(0,'C:/projects/tests/tools-blender/scripts')
from people import *
import hair,json
k=sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=R+f'work/{k}_base.blend')
for o in list(bpy.data.objects):
    if o.name.startswith('hair_'):bpy.data.objects.remove(o)
b=bpy.data.objects[k];Hd=hair.Head(b);print('HEADBB',Hd.lo,Hd.hi)
np=hair.np;uv=b.data.uv_layers[0].data;lips=hair.verts_in(b,'lips',.3);ears=hair.verts_in(b,'ears',.3);bd=hair.verts_in(b,'body')
np.savez(R+f'work/{k}_uv.npz',P=Hd.P,F=np.array([list(p.vertices)+[p.vertices[-1]]*(4-len(p.vertices)) for p in b.data.polygons if p.vertices[0] in bd]),U=np.array([[tuple(uv[i].uv) for i in p.loop_indices]+[tuple(uv[p.loop_indices[-1]].uv)]*(4-len(p.loop_indices)) for p in b.data.polygons if p.vertices[0] in bd]),scalp=np.array(sorted(Hd.sc)),lips=np.array(sorted(lips)),ears=np.array(sorted(ears)))
HM=mat('hair',R+'work/strands.png',.38,alpha=True,color=(.075,.05,.038),spec=.45)
if k=='arjun':o=hair.crop(Hd).mesh('hair',HM)
else:
    K=hair.V((0,Hd.out(hair.V((0,.2,Hd.top-.165)))[0].y+.012,Hd.top-.165));o=hair.tied(Hd,K).mesh('hair',HM);v,f,u,path=hair.braid(Hd,K,1.02);m=bpy.data.meshes.new('braid');m.from_pydata(v,[],f);l=m.uv_layers.new(name='UVMap')
    for q in m.loops:l.data[q.index].uv=u[q.vertex_index]
    for p in m.polygons:p.use_smooth=True
    m.materials.append(HM);bpy.context.scene.collection.objects.link(bpy.data.objects.new('braid',m))
print('TRIS',len(o.data.polygons)*2)
sk=R+f'work/{k}_skin2.png'
if os.path.exists(sk):
    for n in b.data.materials[0].node_tree.nodes:
        if n.type=='TEX_IMAGE' and '_skin' in n.image.filepath:n.image=img(sk)
import people
z=headz(dict(rig=bpy.data.objects[k].parent));c=bpy.context.preferences.addons['cycles'].preferences;c.compute_device_type='OPTIX';c.get_devices()
for d in c.devices:d.use=d.type=='OPTIX'
bpy.context.scene.cycles.samples=32
shot(k+'_face',(.22,-1.0,z-.06),(0,-.03,z-.1),85);shot(k+'_side',(-1.0,-.35,z-.02),(0,0,z-.1),85);shot(k+'_back',(.5,1.1,z+.1),(0,0,z-.18),70)
bpy.ops.wm.save_as_mainfile(filepath=R+f'work/{k}_hair.blend')
