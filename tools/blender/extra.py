# things from the shops, draped on the two heroes: a shawl, a waistcoat and a gold haar for Arjun; a veil and a haar for Diya
import sys;sys.path.insert(0,'C:/projects/tests/tools-blender/scripts')
from people import *
import hair,dress,garb
from mathutils.bvhtree import BVHTree
from mathutils import kdtree
np=hair.np;V=Vector;sm=hair.sm;k=sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=R+f'work/{k}_dress.blend');b=bpy.data.objects[k];rig=b.parent;Hd=hair.Head(b);P=hair.shape(b);bn={x.name:x for x in rig.data.bones};S_=bn['head'].tail_local.z/1.75
A=V(bn['upperarm_l'].head_local);neck=V(bn['neck_01'].head_local);waist=bn['spine_01'].head_local.z;hip=bn['thigh_l'].head_local.z;zw=waist+.015;neckz=neck.z
pl=mat('x',color=(.5,.4,.3));p2=mat('x2',color=(.7,.5,.3));tree=lambda o:(lambda e:BVHTree.FromPolygons([o.matrix_world@v.co for v in e.vertices],[tuple(p.vertices) for p in e.polygons]))(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
new=[]
def dummy():
    """the body, padded to the thickness of what is worn over it"""
    body=hair.verts_in(b,'body');ix=sorted(body);z={i:j for j,i in enumerate(ix)};F=[[z[i] for i in p.vertices] for p in b.data.polygons if all(i in z for i in p.vertices)]
    m=bpy.data.meshes.new('dummy');m.from_pydata([tuple(P[i]) for i in ix],[],F);m.update();nn=[v.normal.copy() for v in m.vertices]
    for v,n in zip(m.vertices,nn):
        q=v.co;pad=(.02 if k=='arjun' else .011)*sm(neck.z+.03,neck.z-.02,q.z)
        if k=='diya' and q.z>neck.z+.06*S_:pad=.012+.014*sm(Hd.c.y-.02,Hd.c.y+.05,q.y)
        q+=n*pad
    if k=='diya':
        nb=[set() for _ in m.vertices]
        for e in m.edges:a,c=e.vertices;nb[a].add(c);nb[c].add(a)
        X=np.array([v.co for v in m.vertices]);hd=[i for i in range(len(X)) if X[i,2]>neck.z+.05*S_];c0=np.array(Hd.c)
        for _ in range(60):Y_=X.copy();[Y_.__setitem__(i,X[list(nb[i])].mean(0)) for i in hd if nb[i]];X=Y_
        for i in hd:X[i]+=(X[i]-c0)/max(1e-6,np.linalg.norm(X[i]-c0))*.012*sm(neck.z+.05*S_,neck.z+.1*S_,X[i,2])
        for v,x in zip(m.vertices,X):v.co=x
    m.update();o=bpy.data.objects.new('dummy',m);bpy.context.scene.collection.objects.link(o);sm_=o.modifiers.new('s','LAPLACIANSMOOTH') if 0 else None;return o
for m in list(b.modifiers):
    if m.type=='MASK' and m.name.startswith('Delete'):b.modifiers.remove(m)
print('MASKS',[(m.name,m.type) for m in b.modifiers])
def haar(over,rows):
    """a gold necklace: chains of beads with a pendant, lying on whatever is worn"""
    L=[]
    for (hw,drop,r,n,pend) in rows:
        for i in range(n):
            a=i/n*math.tau;x=math.sin(a)*hw;f=.5+.5*math.cos(a);z=neck.z+.028*S_-f**1.5*drop;q=None
            for t in over:
                h=t.ray_cast(V((x,-1,z)),V((0,1,0)))[0] if math.cos(a)>0 else t.ray_cast(V((x,1,z+.004)),V((0,-1,0)))[0]
                if h and(q is None or (h.y<q.y if math.cos(a)>0 else h.y>q.y)):q=h
            if q is None:continue
            s=-1 if math.cos(a)>0 else 1;q=q+V((0,s*r*.8,0));L.append(dress.ball(q,r*(1 if i%4 else 1.35),6))
            if i==0 and pend:L.append(dress.ball(q+V((0,-.001,-pend*.9)),pend,14,(1,.35,1.15)));L+=[dress.ball(q+V((math.sin(j/9*math.tau)*pend*1.2,-.001,-pend*.9+math.cos(j/9*math.tau)*pend*1.35)),pend*.2,6) for j in range(9)]
    dress.fuse(L,'haar',pl);return bpy.data.objects['haar']
if k=='arjun':
    suit=bpy.data.objects['clothes_male_casualsuit03'];tb=tree(suit);zc=hip+.03*S_
    def f(p):
        q=V((abs(p.x),p.y,p.z));nk=(math.hypot(q.x/(.095*S_),(q.z-neck.z-.012*S_)/(.05*S_))-1)*.09;arm=min(math.hypot((q.x-A.x-.01)/.9,(q.z-A.z+.03)*.55)-.05*S_,(A.x+.012-q.x) if q.z>A.z-.16*S_ else 1) if q.x>A.x-.09 else 1
        op=q.x-(.008+max(0,(q.z-(neck.z-.24*S_))*.2)) if q.y<neck.y else 1;return min(q.z-zc,nk,neck.z+.05*S_-q.z if q.x<.09 else 1,arm,op,A.x*1.3-q.x)
    ve=garb.cut(b,Hd,'vest',f,[pl],lambda p:.024,relax=8,bw=.008)
    for v in ve.data.vertices:
        n=Hd.bvh.find_nearest(v.co);h=tb.ray_cast(n[0]+n[1]*.001,n[1],.07)[0]
        if h:v.co=h+n[1]*.0075
    be={};cnt={}
    for p in ve.data.polygons:
        for e in p.edge_keys:cnt[e]=cnt.get(e,0)+1
    for (a,c),n in cnt.items():
        if n==1:be.setdefault(a,[]).append(c);be.setdefault(c,[]).append(a)
    for _ in range(14):
        nw={i:(ve.data.vertices[q[0]].co+ve.data.vertices[q[1]].co)/2 for i,q in be.items() if len(q)==2}
        for i,c in nw.items():ve.data.vertices[i].co=ve.data.vertices[i].co.lerp(c,.5)
    ve.data.update();s2=ve.modifiers.new('s','LAPLACIANSMOOTH');s2.iterations=3;s2.lambda_factor=.25;so=ve.modifiers.new('t','SOLIDIFY');so.thickness=.005;so.offset=1;new.append(ve);print('VEST',len(ve.data.vertices))
    new.append(haar([tb,Hd.trunk],[(.085*S_,.115*S_,.0026,96,0),(.092*S_,.17*S_,.003,104,.013)]))
    du,pins=dress.dupatta(b,Hd,(pl,p2),A.x*.6,hip-.16*S_,hip-.05*S_,.25*S_);du.name='shawl'
    for v in du.data.vertices:v.co+=V((0,(-.03 if v.co.y<neck.y else .03),.035))
    dress.simulate(du,dummy(),50,{i:1 for i in pins},mass=.35,stiff=10,bend=.6,gap=.008,others=[]);new.append(du)
else:
    ch=bpy.data.objects['choli'];le=bpy.data.objects['lehenga'];new.append(haar([tree(ch),Hd.trunk],[(.1*S_,.2*S_,.0028,120,.015)]))
    ve,pins=garb.veil(b,Hd,[pl,p2],waist,wid=.42*S_/.9,back=.98*S_/.9);dress.simulate(ve,dummy(),170,pins,mass=.3,stiff=7,bend=.03,gap=.01,others=[le],air=1);new.append(ve)
# ---- weights and export, as in export12
gi={g.index:g.name for g in b.vertex_groups};W=[{gi[g.group]:g.weight for g in v.groups if gi[g.group] in bn} for v in b.data.vertices];body=hair.verts_in(b,'body')
def kd(l):
    t=kdtree.KDTree(len(l));[t.insert(P[i],i) for i in l];t.balance();return t
FI=('hand','thumb','index','middle','ring','pinky');T=kd(list(body));TT=kd([i for i in body if not any(n.startswith(('upperarm','lowerarm')+FI) and x>.35 for n,x in W[i].items())]);TV=kd([i for i in body if not any(n.startswith(('lowerarm',)+FI) and x>.2 for n,x in W[i].items()) and P[i][2]<neckz+.04])
def near(p,t=T):r=t.find_n(p,5);s=sum(1/(d+.004) for _,_,d in r);return {n:sum(W[i].get(n,0)/(d+.004) for _,i,d in r)/s for n in {n for _,i,_ in r for n in W[i]}}
E=[]
for o in new:
    n=o.name;keep=('SOLIDIFY','LAPLACIANSMOOTH') if n=='vest' else ()
    if n!='vest':# keep the fallen shape
        pass
    for m in list(o.modifiers):
        if m.type not in keep and m.type!='CLOTH':o.modifiers.remove(m)
        elif m.type=='CLOTH':o.modifiers.remove(m)
    rt=dict(vest=.45,shawl=.6,veil=.8,haar=.6)[n];q=o.modifiers.new('d','DECIMATE');q.ratio=rt;bpy.context.view_layer.update();m=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;nn=[tuple(x.vector) for x in m.corner_normals];u=m.uv_layers[0].data if m.uv_layers else None
    v=[tuple(x.co) for x in m.vertices];w=[]
    for p in v:
        if n=='veil':h=sm(neckz-.005,neckz+.09*S_,p[2]);q=near(p,TV);q={**{a:x*(1-h) for a,x in q.items()},'head':q.get('head',0)*(1-h)+h}
        elif n=='shawl':q=near(p,TT);t=sm(-.12,.06,zw-p[2]);q={**{a:x*(1-t) for a,x in q.items()},'pelvis':q.get('pelvis',0)*(1-t)+t}
        elif n=='haar':q=near(p,TT);h=q.pop('head',0);q['spine_03']=q.get('spine_03',0)+h
        else:q=near(p)
        w.append(q)
    for mi in sorted({p.material_index for p in m.polygons}):
        ps=[p for p in m.polygons if p.material_index==mi];ix=sorted({i for p in ps for i in p.vertices});z={i:j for j,i in enumerate(ix)};nm=n+('_edge' if mi else '');me=bpy.data.meshes.new(nm);me.from_pydata([v[i] for i in ix],[],[[z[i] for i in p.vertices] for p in ps]);ul=me.uv_layers.new(name='UVMap')
        for l,i in zip(ul.data,[i for p in ps for i in p.loop_indices]):l.uv=u[i].uv if u else (.5,.5)
        for p in me.polygons:p.use_smooth=True
        me.normals_split_custom_set([nn[i] for p in ps for i in p.loop_indices]);me.materials.append(bpy.data.materials.new('x_'+nm));e=bpy.data.objects.new('X'+nm,me);bpy.context.scene.collection.objects.link(e)
        for j,i in enumerate(ix):
            t=sorted(w[i].items(),key=lambda x:-x[1])[:4];s=sum(x for _,x in t) or 1
            for a,x in t:
                if x/s>.004:(e.vertex_groups.get(a) or e.vertex_groups.new(name=a)).add([j],x/s,'REPLACE')
        e.parent=rig;a=e.modifiers.new('Armature','ARMATURE');a.object=rig;E.append((e,nm));me.calc_loop_triangles();print('EXTRA',k,nm,len(ix),len(me.loop_triangles),flush=True)
for o in list(bpy.data.objects):
    if o is not rig and o not in [e for e,_ in E]:bpy.data.objects.remove(o)
for e,n in E:e.name=n
rig.animation_data_clear();d='C:/projects/tests/jaipur/assets/bodies/'+k+'_extra.glb'
bpy.ops.export_scene.gltf(filepath=d,export_format='GLB',export_materials='PLACEHOLDER',export_animations=False,export_skins=True,export_yup=True,export_all_influences=False,export_apply=False);print('SIZE',k,os.path.getsize(d)//1024,'KB')
