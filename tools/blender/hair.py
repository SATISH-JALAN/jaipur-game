import bpy,bmesh,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
def baked(o):
    d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d);m=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=d);return m
def verts_in(o,name,t=.5):
    i=o.vertex_groups[name].index;return {v.index for v in o.data.vertices if any(q.group==i and q.weight>t for q in v.groups)}
def shape(o):
    """positions with every face and body slider applied, unposed"""
    n=len(o.data.vertices);k=o.data.shape_keys
    if not k:a=np.zeros(n*3);o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
    b=np.zeros(n*3);k.key_blocks[0].data.foreach_get('co',b);r=b.copy()
    for q in k.key_blocks[1:]:
        if q.value and not q.mute:
            c=np.zeros(n*3);q.data.foreach_get('co',c);r+=(c-b)*q.value
    return r.reshape(-1,3)
class Head:
    def __init__(s,o):
        s.P=shape(o);body=verts_in(o,'body');s.sc=verts_in(o,'scalp',.3);F=[tuple(p.vertices) for p in o.data.polygons if all(i in body for i in p.vertices)]
        nb={i:set() for i in body}
        for e in o.data.edges:
            if e.vertices[0] in nb and e.vertices[1] in nb:nb[e.vertices[0]].add(e.vertices[1]);nb[e.vertices[1]].add(e.vertices[0])
        z=verts_in(o,'nipple',.01)|verts_in(o,'nippleTip',.01)
        for _ in range(2):z|={j for i in z for j in nb[i]}
        for _ in range(25):
            for i in z:s.P[i]=s.P[i]*.5+np.mean([s.P[j] for j in nb[i]],0)*.5
        s.trunk=BVHTree.FromPolygons([V(p) for p in s.P],[tuple(p.vertices) for p in o.data.polygons if all(i in body and abs(s.P[i][0])<.215 for i in p.vertices)])
        s.bvh=BVHTree.FromPolygons([V(p) for p in s.P],F);s.F=[f for f in F if all(i in s.sc for i in f)]
        T=[(f[0],f[i],f[i+1]) for f in s.F for i in range(1,len(f)-1)];A=[(V(s.P[b])-V(s.P[a])).cross(V(s.P[c])-V(s.P[a])).length for a,b,c in T];s.T=T;s.A=np.array(A)/sum(A)
        q=np.array([s.P[i] for i in s.sc]);s.lo=q.min(0);s.hi=q.max(0);s.top=s.hi[2];s.c=V((0,(s.lo[1]+s.hi[1])/2,s.top-.095))
    def roots(s,n,seed):
        r=np.random.default_rng(seed)
        for k in r.choice(len(s.T),n,p=s.A):
            a,b,c=(V(s.P[i]) for i in s.T[k]);u,v=r.random(2)
            if u+v>1:u,v=1-u,1-v
            yield a+(b-a)*u+(c-a)*v
    def out(s,p):
        q,n,_,_=s.bvh.find_nearest(p)
        return q,(n if n.dot(q-s.c)>0 else -n)
class Cards:
    def __init__(s):s.v=[];s.f=[];s.uv=[];s.n=[];s.r=[]
    def add(s,pts,nor,w,col,taper=.35,roll=0):
        b=len(s.v);n=len(pts);acc=[0]
        for i in range(1,n):acc.append(acc[-1]+(pts[i]-pts[i-1]).length)
        L=acc[-1] or 1
        for i,(p,m) in enumerate(zip(pts,nor)):
            t=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalized();side=t.cross(m).normalized()
            if roll:side=(side*math.cos(roll)+m*math.sin(roll)).normalized()
            k=acc[i]/L;h=w*(1-(1-taper)*k**2)/2
            for q,u in((-1,0),(1,1)):s.v.append(p+side*h*q-m*h*.22);s.uv.append((col*.25+.008+u*.234,1-k*.995));s.n.append((m+side*q*.35).normalized())
            if i:s.f.append((b+2*i-2,b+2*i-1,b+2*i+1,b+2*i))
    def mesh(s,name,mat):
        m=bpy.data.meshes.new(name);m.from_pydata(s.v,[],s.f);u=m.uv_layers.new(name='UVMap')
        for l in m.loops:u.data[l.index].uv=s.uv[l.vertex_index]
        for p in m.polygons:p.use_smooth=True
        m.normals_split_custom_set_from_vertices(s.n);m.materials.append(mat);o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);return o
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def comb(H,p,flow,length,segs,lift,fall=.0,bend=1):
    """walk a lock over the skull: flow(q,n,k) is the combing direction, lift(k) the height above the skin"""
    P=[];N=[];q,n=H.out(p);x=q-n*.002;st=length/segs
    for i in range(segs+1):
        k=i/segs;q,n=H.out(x);h=lift(k);y=q+n*h if (x-q).dot(n)<h or k<.5 else x
        P.append(y.copy());N.append(n.copy());d=flow(y,n,k);d=d-n*d.dot(n)*(1-fall*k);d.normalize();x=y+d*st
    return P,N
def crop(H,seed=2):
    """short sides, longer top swept across from a parting"""
    C=Cards();r=np.random.default_rng(seed);part=.034
    for layer,(num,up,wd) in enumerate([(620,.0,.0135),(520,.004,.0125),(230,.008,.010)]):
        for p in H.roots(num,seed+layer):
            h=(H.top-p.z)/.125;top=1-sm(.12,.52,h);front=sm(-.02,-.09,p.y)if False else 1-sm(H.lo[1]+.005,H.lo[1]+.07,p.y)
            if layer==2 and top<.35:continue
            L=(.017+.05*top+.012*front*top)*r.uniform(.8,1.15);s=-1 if p.x<part else 1;w=r.normal(0,.16)
            def flow(q,n,k,s=s,top=top,front=front,w=w):
                a=V((s*(.95+w),.34+w-.55*front*(1-k)*0,.0))+V((0,-.25*front,0));b=V((0,.42+w,-1));d=a*top+b*(1-top)
                return d+V((0,0,-.5*k*top))
            lf=lambda k,top=top,up=up,front=front:.0015+up+(.008+.011*front)*top*math.sin(min(1,k*1.25)*math.pi*.62)
            P,N=comb(H,p,flow,L,5 if top>.3 else 3,lf);C.add(P,N,wd*r.uniform(.8,1.2)*(1 if top>.3 else .85),int(r.integers(0,3 if layer<2 else 4)),roll=r.normal(0,.22))
    return C
def fuzz(H,C,seed=9,n=150):
    return C
def tied(H,K,seed=5):
    """a centre parting, combed down and back to the nape"""
    C=Cards();r=np.random.default_rng(seed)
    for layer,(num,up,wd) in enumerate([(330,.0,.017),(300,.0045,.015),(90,.0085,.009)]):
        for p in H.roots(num,seed+layer):
            if layer and abs(p.x)<.006:continue
            if H.top-p.z>.112 and p.y<-.005:continue
            s=1 if p.x>0 else -1;w=r.normal(0,.07);d0=(p-K).length
            def flow(q,n,k,s=s,w=w):
                g=(K-q);t=1-sm(.03,.105,H.top-q.z);return g.normalized()*(1-.62*t)+V((s*.95*t,.1+w,-.35*t))
            lf=lambda k,up=up:.002+up*sm(0,.25,k)+.004*math.sin(k*math.pi)
            segs=11;P,N=comb(H,p,flow,d0*1.22,segs,lf)
            # gather into the tie
            for i in range(len(P)):
                k=i/segs;g=sm(.72,1,k);a=r.uniform(-.011,.011);P[i]=P[i].lerp(K+V((a,.004+r.uniform(-.004,.004),0)),g)
            C.add(P,N,wd*r.uniform(.8,1.15),int(r.integers(0,3)) if layer<2 else 3,taper=.45,roll=r.normal(0,.1))
    return C
def braid(H,K,zend,seed=3):
    """three locks plaited down the back"""
    n=120;v=[];f=[];uv=[];S=12;turns=(K.z-zend)/.052;path=[]
    for i in range(n+1):
        t=i/n;z=K.z-.004+(zend-K.z)*t;hit=H.bvh.ray_cast(V((0,.6,z)),V((0,-1,0)));y=hit[0].y if hit[0] else (path[-1].y if path else K.y);path.append(V((.004*math.sin(t*3),max(y,K.y-.02*0 if t<.12 else y)+.019,z)))
    for i in range(1,n):path[i].y=(path[max(0,i-6)].y+path[i].y*2+path[min(n,i+6)].y)/4
    for s in range(3):
        b=len(v)
        for i in range(n+1):
            t=i/n;a=t*turns*math.pi*2/1+s*2.0944;R=(.0125*(1-.45*t))*(1 if t<.94 else .8);w=.0125*(1-.42*t);p=path[i]+V((math.sin(a)*R*1.25,math.sin(2*a)*R*.55,0));da=.02;a2=a+da*turns*0+.05;dr=V((math.cos(a)*R*1.25*2*math.pi*turns,2*math.cos(2*a)*R*.55*2*math.pi*turns,zend-K.z)).normalized();e1=dr.cross(V((0,1,0))).normalized();e2=e1.cross(dr)
            for j in range(S+1):
                g=j/S*math.tau;v.append(p+e1*math.cos(g)*w*.98+e2*math.sin(g)*w*.74);uv.append((.03+.19*(j/S*2%1.0001),t*9%1*0+1-(t*6)%1*0-.02-.5*(.5+.5*math.sin(t*14+s))))
            if i:
                for j in range(S):q=b+i*(S+1)+j;f.append((q-S-1,q-S,q+1,q))
    return v,f,uv,path
