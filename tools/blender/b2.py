# hair, moustache, beard; and the tables roots12.py needs to paint scalp and stubble
import sys;sys.path.insert(0,'C:/projects/tests/tools-blender/scripts')
from people import *
import hair;from jaw import jaw
np=hair.np;V=hair.V
def lnk(n,v,f,u,m):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);l=me.uv_layers.new(name='UVMap')
    for q in me.loops:l.data[q.index].uv=u[q.vertex_index]
    for p in me.polygons:p.use_smooth=True
    me.materials.append(m);o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);return o
def hc(h,k=1):
    return tuple((int(h[i:i+2],16)/255)**2.2*k for i in(1,3,5))
for k in sys.argv[sys.argv.index('--')+1:]:
    c=CAST[k];bpy.ops.wm.open_mainfile(filepath=R+f'work/{k}_base.blend');b=bpy.data.objects[k];Hd=hair.Head(b);uv=b.data.uv_layers[0].data;lips=hair.verts_in(b,'lips',.3);ears=hair.verts_in(b,'ears',.3);bd=hair.verts_in(b,'body');jw=jaw(Hd.P,Hd.top,lips,ears)
    pl=[p for p in b.data.polygons if p.vertices[0] in bd];q4=lambda l:l+[l[-1]]*(4-len(l))
    np.savez(R+f'work/{k}_uv.npz',P=Hd.P,F=np.array([q4(list(p.vertices)) for p in pl]),U=np.array([q4([tuple(uv[i].uv) for i in p.loop_indices]) for p in pl]),scalp=np.array(sorted(Hd.sc)),lips=np.array(sorted(lips)),ears=np.array(sorted(ears)),jaw=jw)
    HM=mat('hair',R+'work/strands.png',.38,alpha=True,color=hc(c['hair'],2.6),spec=.45);st=c['style'];z=Hd.top-.165;K=V((0,Hd.out(V((0,.2,z)))[0].y+.012,z))
    if st=='crop':hair.crop(Hd).mesh('hair',HM)
    elif st in('tied','bun','nape'):
        hair.tied(Hd,K).mesh('hair',HM)
        if st=='bun':lnk('bun',*hair.bun(K),HM)
        elif st=='tied':v,f,u,_=hair.braid(Hd,K,.62*b.parent.data.bones['head'].tail_local.z);lnk('braid',v,f,u,HM)
    elif st=='braids':
        KS={s:Hd.out(V((s*.2,.09,z+.012)))[0]+V((s*.008,.006,0)) for s in(-1,1)};hair.tied(Hd,lambda p:KS[1 if p.x>0 else -1]).mesh('hair',HM);A=[];F=[];U=[]
        for s in(-1,1):
            v,f,u,_=hair.braid(Hd,KS[s],.68*b.parent.data.bones['head'].tail_local.z);n=len(A);v=[p+V((KS[s].x*(1-0*.1),0,0)) for p in v];A+=v;F+=[tuple(i+n for i in q) for q in f];U+=u
        lnk('braid',A,F,U,HM)
    if 'tache' in c:hair.tache(Hd,lips,c['tache'][1]).mesh('tache',mat('tache',R+'work/strands.png',.5,alpha=True,color=hc(c['tache'][0],2.4)))
    if 'beard' in c:hair.beard(Hd,jw).mesh('beard',mat('beard',R+'work/strands.png',.55,alpha=True,color=hc(c['beard'][0],2.4)))
    if 'brows' in c:bpy.data.materials['eyebrows'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*hc(c['brows'],.8),1)
    bpy.ops.wm.save_as_mainfile(filepath=R+f'work/{k}_hair.blend');print('HAIR',k,{o.name:len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH' and o.name in('hair','braid','bun','tache','beard')})
