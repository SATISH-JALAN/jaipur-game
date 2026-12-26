"""Takes the seated people sent by tools/film/riders.js and makes light, closed versions of them for traffic."""
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.dont_write_bytecode=True
import kit;from kit import *
from mathutils.kdtree import KDTree
src,out=sys.argv[sys.argv.index('--')+1:][:2];SKIN=16;HOLD={};lin=lambda c:tuple(max(0,min(1,(12.92*x if x<.0031308 else 1.055*x**(1/2.4)-.055))) for x in c)
def person(name,total,kind):
    d=json.load(open(f'{src}/rider_{name}.json'));P=[Vector(d['pos'][i:i+3]) for i in range(0,len(d['pos']),3)];C=[lin(d['col'][i:i+3]) for i in range(0,len(d['col']),3)];I=d['idx'];L={};hair=[];fuzz=[]
    for n,b,nv,at,ni in d['pt']:
        if n[:4] in('hair','brai') or n.startswith('bun'):hair+=P[b:b+nv];
        if n[:4] in('bear','tach'):fuzz+=P[b:b+nv]
        if n[:4] in('hair','bear','tach'):continue
        L.setdefault('skin' if n=='skin' else 'eyes' if n=='eyes' else 'bun' if n[:3] in('bun','bra') else 'cloth',[]).extend(tuple(I[at+i:at+i+3]) for i in range(0,ni,3))
    allF=[f for q in L.values() for f in q];bv=BVHTree.FromPolygons(P,allF);dirs=[Vector((math.cos(a)*math.sqrt(u),math.sin(a)*math.sqrt(u),math.sqrt(1-u))) for i in range(18) for a,u in[(i*2.39996,(i+.5)/18)]];top=max(p.y for p in P);objs=[]
    def tree(l):
        t=KDTree(len(l));[t.insert(p,i) for i,p in enumerate(l)];t.balance();return t
    hb=tree(hair) if hair else None;fz=tree(fuzz) if fuzz else None;seen=0;K={}
    for k,F in L.items():
        keep=[]
        for f in F:
            a,b,c=(P[i] for i in f);n=(b-a).cross(c-a)
            if n.length<1e-10:continue
            n.normalize();m=(a+b+c)/3;t=n.orthogonal().normalized();q=n.cross(t);free=0
            for e in dirs:
                if bv.ray_cast(m+n*.0025,t*e.x+q*e.y+n*e.z,.35)[0] is None:free+=1
            if free>=(1 if k!='cloth' else 1):keep.append(f)
        K[k]=keep;seen+=len(keep)
    for k,F in K.items():
        if not F:continue
        ids=sorted({i for f in F for i in f});mp={v:i for i,v in enumerate(ids)};me=bpy.data.meshes.new(k);me.from_pydata([P[i] for i in ids],[],[tuple(mp[i] for i in f) for f in F]);o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o);ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER')
        for l in me.loops:
            v=ids[l.vertex_index];c=C[v]
            if k=='skin' and fz and fz.find(P[v])[2]<.007:c=(.10,.08,.065)
            ca.data[l.index].color=(*c,1)
        if k=='skin' and hb and not d.get('helmet'):
            # a cap of hair: the scalp again, pushed out
            b=bmesh.new();b.from_mesh(me);b.verts.ensure_lookup_table();sc=[f for f in b.faces if all(hb.find(v.co)[2]<.016 for v in f.verts) and f.calc_center_median().y>top-.26]
            if sc:
                g=bmesh.ops.duplicate(b,geom=sc);nv=[v for v in g['geom'] if isinstance(v,bmesh.types.BMVert)];nf=[f for f in g['geom'] if isinstance(f,bmesh.types.BMFace)];lay=b.loops.layers.float_color['Col'];b.normal_update();edge={v for v in nv if v.is_boundary}
                for v in nv:v.co+=v.normal*(.003 if v in edge else .020+.006*math.sin(v.co.x*90)*math.sin(v.co.z*80))
                for f in nf:
                    for l in f.loops:s=.7+.3*math.sin(l.vert.co.z*400);l[lay]=(.085*s+.03,.066*s+.026,.055*s+.022,1)
                b.to_mesh(me)
            b.free()
        b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0006);b.to_mesh(me);b.free();want=max(60,total*len(F)/seen*(2.2 if k=='skin' else .7));r=want/max(1,len(me.polygons))
        if r<1:m=o.modifiers.new('d','DECIMATE');m.ratio=r;bpy.context.view_layer.update();o.data=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear()
        o['code']=SKIN if k!='cloth' else MATTE;objs.append(o)
    # corners with colour, smooth normals, own shade
    V=[];F=[]
    for o in objs:b=len(V);V+=[v.co.copy() for v in o.data.vertices];F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]
    bv=BVHTree.FromPolygons(V,F);out=[];ix=[];sn={}
    for o in objs:
        me=o.data;me.shade_smooth();me.calc_loop_triangles();ca=me.color_attributes['Col'].data;vn=me.vertices
        for tr in me.loop_triangles:
            for vi,li in zip(tr.vertices,tr.loops):
                c=ca[li].color;q=(o.name,vi,round(c[0]*24),round(c[1]*24),round(c[2]*24))
                if q not in sn:
                    co=vn[vi].co;n=vn[vi].normal;t=n.orthogonal().normalized();e=n.cross(t);h=0
                    for g in dirs:
                        r=bv.ray_cast(co+n*.006,t*g.x+e*g.y+n*g.z,.4)
                        if r[0] is not None:h+=1-r[3]/.4
                    sn[q]=len(out);out.append((*co,*n,*c[:3],o['code'],max(0,1-h/18*.9)))
                ix.append(sn[q])
    kit.Q=kind==''
    if d.get('helmet'):
        hd=[p for p in P if p.y>top-.16];cx=sum(p.x for p in hd)/len(hd);cz=sum(p.z for p in hd)/len(hd);reset();o=ball((cx-.012,top-.115,cz),(.150,.148,.134),mat(d.get('helmet'),PAINTF),26 if kit.Q else 10);cut(o,slab(.5,.16,.4,(cx+.10,top-.30,cz),mat('#151515',MATTE),0,keep=False));f=prism(rnd([(cz-.095,top-.185),(cz-.105,top-.095),(cz+.105,top-.095),(cz+.095,top-.185)],.03),'x',cx,cx+1,mat('#0b0c0d',MATTE));v=dup(o);z=cut(o,f);b=ball((cx-.010,top-.115,cz),(.146,.143,.130),mat('#0f1317',CHROME),22 if kit.Q else 9);drop(v);p2,i2=arrays(list(PARTS),floor=False);n=len(out);out+=p2;ix+=[n+i for i in i2]
    for o in objs:
        try:bpy.data.objects.remove(o,do_unlink=True)
        except ReferenceError:pass
    print('RIDER',name+kind,len(allF),'->',seen,'->',len(ix)//3);HOLD[name+kind]=(out,ix)
reset()
for n in('khaki','ladyback','manback','shirt','scoot','moto','manfront'):
    person(n,8000,'');person(n,1300,'1')
kit.arrays=lambda L,**o:HOLD[L];ship(out,{n:n for n in HOLD},{})
