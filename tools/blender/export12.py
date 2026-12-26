import sys;sys.path.insert(0,'C:/projects/tests/tools-blender/scripts')
from people import *
import hair,gzip,bmesh
from mathutils.bvhtree import BVHTree
from cast import WEAR
from mathutils import kdtree
np=hair.np;sm=hair.sm;k=sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=R+f'work/{k}_dress.blend');b=bpy.data.objects[k];rig=b.parent;P=hair.shape(b);bn={x.name:x for x in rig.data.bones};V=Vector
def target(n):
    d=np.zeros((len(P),3))
    for l in gzip.open(f'{R}x/mpfb/data/targets/expression/units/caucasian/{n}.target.gz','rt'):
        q=l.split()
        if len(q)==4 and not l.startswith('#'):x,y,z=map(float,q[1:]);d[int(q[0])]+=(x*.1,-z*.1,y*.1)
    return d
MO=dict(blink=target('eye-left-closure')+target('eye-right-closure'),open=target('mouth-open'),smile=target('mouth-corner-puller'));print('MORPH',{n:round(float(abs(d).max()),4) for n,d in MO.items()})
gi={g.index:g.name for g in b.vertex_groups};W=[{gi[g.group]:g.weight for g in v.groups if gi[g.group] in bn} for v in b.data.vertices];body=hair.verts_in(b,'body')
gone=set()
for m in b.modifiers:
    if m.type=='MASK' and m.name.startswith('Delete'):gone|=hair.verts_in(b,m.vertex_group,.5)
hipz=bn['thigh_l'].head_local.z;neckz=bn['neck_01'].head_local.z;zw=bn['spine_01'].head_local.z+.015;H_=bn['head'].tail_local.z;S_=H_/1.75;BODY=BVHTree.FromPolygons([V(p) for p in P],[tuple(p.vertices) for p in b.data.polygons if all(i in body for i in p.vertices)])
# skin that a garment hides is not shipped: look outwards from each point, and keep a margin inside every edge
GARB=[n for n in('low','top','skirt') if n in bpy.data.objects]
for g in GARB:
    o=bpy.data.objects[g];d=bpy.context.evaluated_depsgraph_get();me=o.evaluated_get(d).data;co=[v.co.copy() for v in me.vertices];bv=BVHTree.FromPolygons(co,[tuple(p.vertices) for p in me.polygons]);ec={}
    for p in me.polygons:
        for e in p.edge_keys:ec[e]=ec.get(e,0)+1
    rim=sorted({i for e,c in ec.items() if c==1 for i in e});t=kdtree.KDTree(len(rim));[t.insert(co[i],i) for i in rim];t.balance()
    for i in body:
        p=V(P[i]);q,nn,_,_=BODY.find_nearest(p)
        if t.find(p)[2]<.03:continue
        if P[i][2]>neckz or W[i].get('head',0)>.02:continue
        dd=bv.find_nearest(p,.11)[3]
        if dd is not None and (dd<.004 or bv.ray_cast(p+nn*.0005,nn,.11)[0]):gone.add(i)
np.save(R+f'work/{k}_gone.npy',np.array(sorted(gone)));D2=bpy.context.evaluated_depsgraph_get()
def out(name,V_,F,UV,w,morph=None,nor=None):
    m=bpy.data.meshes.new(name);m.from_pydata(V_,[],F);u=m.uv_layers.new(name='UVMap')
    for l,q in zip(u.data,UV):l.uv=q
    for p in m.polygons:p.use_smooth=True
    if nor is not None:m.normals_split_custom_set(nor)
    o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);mt=bpy.data.materials.get('x_'+name) or bpy.data.materials.new('x_'+name);m.materials.append(mt)
    G={}
    for i,d in enumerate(w):
        t=sorted(d.items(),key=lambda x:-x[1])[:4];s=sum(x for _,x in t) or 1
        for n,x in t:
            if x/s>.004:(G.get(n) or G.setdefault(n,o.vertex_groups.new(name=n))).add([i],x/s,'REPLACE')
    if morph:
        o.shape_key_add(name='Basis')
        for n,d in morph.items():
            q=o.shape_key_add(name=n)
            for i,x in enumerate(d):q.data[i].co=V(V_[i])+V(x)
    o.parent=rig;a=o.modifiers.new('Armature','ARMATURE');a.object=rig;return o
def take(o,ratio=1,mods=()):
    """final triangles of an object, thinned if asked"""
    for m in list(o.modifiers):
        if m.type not in mods:o.modifiers.remove(m)
    if ratio<1:q=o.modifiers.new('d','DECIMATE');q.ratio=ratio
    bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.data;M=o.matrix_world;u=m.uv_layers[0].data if m.uv_layers else None;nn=[tuple(x.vector) for x in m.corner_normals]
    return [tuple(M@v.co) for v in m.vertices],[tuple(p.vertices) for p in m.polygons],[tuple(u[i].uv) if u else (.5,.5) for p in m.polygons for i in p.loop_indices],[nn[i] for p in m.polygons for i in p.loop_indices],[p.material_index for p in m.polygons]
T=kdtree.KDTree(len(body));[T.insert(P[i],i) for i in body];T.balance()
trunkT=[i for i in body if not any(n.startswith(('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky')) and x>.35 for n,x in W[i].items())];TT=kdtree.KDTree(len(trunkT));[TT.insert(P[i],i) for i in trunkT];TT.balance()
noarm=[i for i in body if not any(n.startswith(('lowerarm','hand','thumb','index','middle','ring','pinky')) and x>.2 for n,x in W[i].items()) and P[i][2]<neckz+.04];TV=kdtree.KDTree(len(noarm));[TV.insert(P[i],i) for i in noarm];TV.balance()
near=lambda p,t=T:{}if 0 else (lambda r:{n:sum(W[i].get(n,0)/(d+.004) for _,i,d in r)/sum(1/(d+.004) for _,_,d in r) for n in {n for _,i,_ in r for n in W[i]}})(t.find_n(p,5))
E=[]
# ---- the body itself
keep=sorted(body-gone);mp={i:j for j,i in enumerate(keep)};F=[];UV=[];ul=b.data.uv_layers[0].data
for p in b.data.polygons:
    if all(i in mp for i in p.vertices):F.append([mp[i] for i in p.vertices]);UV+=[tuple(ul[i].uv) for i in p.loop_indices]
def skinuv(u,v,face):
    return ((u-.634)/.366,1-((1-v)-.17)/.69*1414/2048) if face else (u,1-(1414+(1-v)*634)/2048)
UV=[];Fp=[p for p in b.data.polygons if all(i in mp for i in p.vertices)]
for p in Fp:
    q=[tuple(ul[i].uv) for i in p.loop_indices];fc=all(u>.634 and .14<v<.83 for u,v in q) and sum(P[i][2] for i in p.vertices)/len(p.vertices)>neckz-.05;UV+=[skinuv(u,v,fc) for u,v in q]
E.append(out('skin',[tuple(P[i]) for i in keep],F,UV,[W[i] for i in keep],{n:d[keep] for n,d in MO.items()}))
head=lambda n:[{'head':1}]*n
for o in[o for o in bpy.data.objects if o.type=='MESH' and o is not b and o not in E and o.name!='Plane']:
    n=o.name;r=dict(top=.85 if CAST[k]['sex']=='f' else .55,low=.5,vest=.8,shawl=.5,veil=.8,scarf=.6,skirt=.75,sash=.8,bun=.8).get(n) or .14 if not n.startswith(('eyes','eyebrows','eyelashes','clothes')) and n in('top','low','vest','shawl','veil','scarf','skirt','sash','bun') else .14 if n.startswith('eyebrows') else .3 if n.startswith('eyelashes') else .07 if 'flats' in n else .45 if n=='choli' else .6 if 'shoes' in n else .7 if n=='braid' else 1
    if n.startswith('clothes'):# move fitted clothes from the rest mesh
        pass
    if n.startswith(('eyebrows','eyelashes')):
        bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();seen=set();c=0;dead=[]
        for v0 in bm.verts:
            if v0 in seen:continue
            st=[v0];seen.add(v0);g=[]
            while st:
                a=st.pop();g.append(a)
                for e in a.link_edges:
                    w2=e.other_vert(a)
                    if w2 not in seen:seen.add(w2);st.append(w2)
            c+=1
            if c%(3 if 'brow' in n else 2):dead+=g
            else:
                cc=sum((q.co for q in g),V())/len(g)
                ax=max(((a.co-cc) for a in g),key=lambda q:q.length).normalized()
                for q in g:t_=q.co-cc;al=ax*t_.dot(ax);q.co=cc+al+(t_-al)*1.7
        bmesh.ops.delete(bm,geom=dead,context='VERTS');bm.to_mesh(o.data);bm.free();r=.45;print('HAIRS',n,c)
    v,f,u,nn,mi=take(o,r,('SOLIDIFY','LAPLACIANSMOOTH') if n=='vest' else ());nor=nn if n in('hair','tache','beard') else None;mo=None
    if n.startswith('eyebrows'):w=head(len(v));nm='brow'
    elif n.startswith('eyelashes'):
        w=head(len(v));nm='lash';mo={'blink':[]}
        lid=[i for i in keep if abs(MO['blink'][i]).max()>.0004 or np.linalg.norm(P[i]-np.array(v[0]))<.05];t=kdtree.KDTree(len(lid));[t.insert(P[i],i) for i in lid];t.balance()
        # each hair moves with the lid at its root: hairs are separate islands
        par=list(range(len(v)))
        def fd(a):
            while par[a]!=a:par[a]=par[par[a]];a=par[a]
            return a
        for q in f:
            for a in q[1:]:par[fd(a)]=fd(q[0])
        isl={}
        for i in range(len(v)):isl.setdefault(fd(i),[]).append(i)
        dl=[None]*len(v)
        for g in isl.values():
            i=min(g,key=lambda i:t.find(v[i])[2]);d=MO['blink'][t.find(v[i])[1]]
            for j in g:dl[j]=tuple(d)
        mo['blink']=dl
    elif n.startswith('eyes'):w=head(len(v));nm='eyes'
    elif n in('hair','bindi','tache','bun'):w=head(len(v));nm=n
    elif n=='beard':w=head(len(v));nm=n
    elif n=='braid':
        zt=max(p[2] for p in v);nm='braid';w=[(lambda a:{'head':1-a,'spine_03':a*(1-c),'spine_02':a*c})(sm(.03,.16,zt-p[2])) for p in v for c in[sm(.2,.42,zt-p[2])]]
    elif n in('gold','ruby','pearl') and 'vest' not in bpy.data.objects:
        zn=bn['neck_01'].tail_local.z-.03;nm=n;w=[{'head':1} if p[2]>zn else near(p) if abs(p[0])<.25 else {'lowerarm_l' if p[0]>0 else 'lowerarm_r':1} for p in v]
    elif n=='bangles':nm=n;w=[{'lowerarm_l' if p[0]>0 else 'lowerarm_r':1} for p in v]
    elif n=='choli':nm=n;w=[near(p) for p in v]
    elif n in('top','vest','low','sash'):
        nm=n;w=[];loose=n!='low'
        for p in v:
            q=near(p);t=0
            if loose and abs(p[0])<.34*S_ and True:t=sm(.0,.16*S_,hipz+.05*S_-p[2])
            if t:
                s=.5+.5*math.sin(max(-1,min(1,p[0]/(.15*S_)))*1.5708);c=sm(.30,.52,(hipz-p[2])/S_)*.75;L={'pelvis':.12,'thigh_l':.88*s*(1-c),'thigh_r':.88*(1-s)*(1-c),'calf_l':.88*s*c,'calf_r':.88*(1-s)*c};q={a:q.get(a,0)*(1-t)+L.get(a,0)*t for a in {*q,*L}}
            if n=='sash' and p[2]<hipz+.03*S_:q={'pelvis':1-t*.6,'thigh_r':t*.6}
            w.append(q)
    elif n=='veil':
        nm=n;w=[]
        for p in v:
            h=sm(neckz-.005,neckz+.09*S_,p[2]);q=near(p,TV);w.append({**{a:x*(1-h) for a,x in q.items()},'head':q.get('head',0)*(1-h)+h})
    elif n=='gold' and 'vest' in bpy.data.objects:nm=n;w=[near(p) for p in v]
    elif n in('lehenga','skirt'):
        nm=n;w=[]
        for p in v:
            t=sm(0,.36,zw-p[2])*.94;s=.5+.42*math.sin(max(-1,min(1,p[0]/.2))*1.5708);c=sm(.36,.6,zw-p[2])*.8;w.append({'pelvis':1-t,'thigh_l':t*s*(1-c),'thigh_r':t*(1-s)*(1-c),'calf_l':t*s*c,'calf_r':t*(1-s)*c})
    elif n in('dupatta','scarf','shawl'):
        nm=n;w=[]
        for p in v:
            q=near(p,TT);t=sm(.10,-.06,p[2]-zw) if 0 else sm(-.12,.06,zw-p[2]);w.append({**{a:x*(1-t) for a,x in q.items()},'pelvis':q.get('pelvis',0)*(1-t)+t})
    else:nm='suit' if 'suit' in n else 'shoe';w=[near(p) if nm=='suit' else ({x:y for x,y in near(p).items() if x.startswith(('foot','ball','calf'))} or {'foot_l' if p[0]>0 else 'foot_r':1}) for p in v]
    if len(set(mi))>1:# a border is its own piece
        for m_,sf in((0,''),(1,'_edge')):
            idx=sorted({i for q,x in zip(f,mi) if x==m_ for i in q});z={i:j for j,i in enumerate(idx)};ff=[];uu=[];nr=[];c=0
            for q,x in zip(f,mi):
                if x==m_:ff.append([z[i] for i in q]);uu+=u[c:c+len(q)];nr+=nn[c:c+len(q)]
                c+=len(q)
            E.append(out(nm+sf,[v[i] for i in idx],ff,uu,[w[i] for i in idx],nor=nr))
    else:E.append(out(nm,v,f,u,w,mo,nor))
for o in list(bpy.data.objects):
    if o is not rig and o not in E:bpy.data.objects.remove(o)
for o in E:o.data.calc_loop_triangles();print('OUT',o.name,len(o.data.vertices),len(o.data.loop_triangles))
rig.animation_data_clear();d=R+'work/out/';os.makedirs(d,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=d+k+'.glb',export_format='GLB',export_materials='PLACEHOLDER',export_animations=False,export_skins=True,export_morph=True,export_morph_normal=False,export_yup=True,export_all_influences=False,export_tangents=False,export_apply=False)
print('SIZE',os.path.getsize(d+k+'.glb')//1024,'KB')
