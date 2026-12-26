import bpy,bmesh,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import hair,dress
sm=hair.sm
def cut(b,Hd,name,f,mats,push,relax=8,bw=.014,skirt=None,collar=0,uvk=7,sub=1):
    """cloth cut from the body where f(p)>0, eased off the skin by push(p); skirt=(z,flare,rows) lets the lower edge hang on as a panel"""
    body=hair.verts_in(b,'body');ng=[g.name for g in b.vertex_groups];P=Hd.P;keep=[i for i in body if f(V(P[i]))>-.06];bm=bmesh.new();mp={i:bm.verts.new(P[i]) for i in keep}
    for p in b.data.polygons:
        if all(i in mp for i in p.vertices):bm.faces.new([mp[i] for i in p.vertices])
    if sub:bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True)
    # cut exactly where f is zero
    val={v:f(v.co) for v in bm.verts}
    for v in val:
        if abs(val[v])<.0006:val[v]=0.
    for e in [e for e in bm.edges if val[e.verts[0]]*val[e.verts[1]]<0]:
        a,c=e.verts;t=val[a]/(val[a]-val[c]);_,n=bmesh.utils.edge_split(e,a,t);val[n]=0.
    for fc in bm.faces[:]:
        z=[v for v in fc.verts if val[v]==0];
        if len(z)==2 and any(val[v]>0 for v in fc.verts) and any(val[v]<0 for v in fc.verts) and not any(z[1] in e.verts for e in z[0].link_edges if e in fc.edges):bmesh.utils.face_split(fc,z[0],z[1])
    bmesh.ops.delete(bm,geom=[fc for fc in bm.faces if any(val[v]<0 for v in fc.verts)],context='FACES_ONLY')
    for e in [q for q in bm.faces if q.calc_area()<1e-9]:bm.faces.remove(e)
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    # only the biggest piece
    seen=set();best=[]
    for v0 in bm.verts:
        if v0 in seen:continue
        st=[v0];seen.add(v0);g=[]
        while st:
            a=st.pop();g.append(a)
            for e in a.link_edges:
                w=e.other_vert(a)
                if w not in seen:seen.add(w);st.append(w)
        if len(g)>len(best) and abs(sum(v.co.x for v in g)/len(g))<.08:best=g
    best=set(best);assert best,name;bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in best],context='VERTS')
    for _ in range(relax):
        n={v:sum((e.other_vert(v).co for e in v.link_edges),V())/len(v.link_edges) for v in bm.verts if not v.is_boundary}
        for v,c in n.items():v.co=v.co.lerp(c,.5)
    for v in bm.verts:
        q,nn,_,_=Hd.bvh.find_nearest(v.co);h=push(q)
        if (v.co-q).dot(nn)<h:v.co=q+nn*h
    for _ in range(4):
        n={v:sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary),V())/2 for v in bm.verts if v.is_boundary and sum(e.is_boundary for e in v.link_edges)==2}
        for v,c in n.items():v.co=v.co.lerp(c,.5)
    for _ in range(3):
        n={v:sum((e.other_vert(v).co for e in v.link_edges),V())/len(v.link_edges) for v in bm.verts if not v.is_boundary}
        for v,c in n.items():v.co=v.co.lerp(c,.4)
    bmesh.ops.remove_doubles(bm,verts=[v for v in bm.verts if v.is_boundary],dist=.003);bmesh.ops.triangulate(bm,faces=[q for q in bm.faces if len(q.verts)>4])
    # edges that run round in a ring
    def rings():
        E=[e for e in bm.edges if e.is_boundary];L=[];used=set()
        for e in E:
            if e in used:continue
            ch=[e.verts[0]];cur=e;v=e.verts[1];used.add(e)
            while v is not ch[0]:
                ch.append(v);nx=[q for q in v.link_edges if q.is_boundary and q not in used]
                if not nx:break
                cur=nx[0];used.add(cur);v=cur.other_vert(v)
            L.append(ch)
        return L
    tag=bm.verts.layers.float.new('edge');uvl=bm.verts.layers.float_vector.new('u')
    for v in bm.verts:v[tag]=max(0,1-f(v.co)/bw) if f(v.co)<bw else 0;a=math.atan2(v.co.x,-v.co.y)*.15 if abs(v.co.x)<.17 else v.co.x;v[uvl]=(a*uvk,v.co.z*uvk,0)
    info={}
    if skirt:
        zh,fl,rows=skirt;L=[l for l in rings() if len(l)>20];lp=min(L,key=lambda l:(sum(v.co.z for v in l)/len(l))+(10 if abs(sum(v.co.x for v in l)/len(l))>.08 else 0));c0=sum((v.co for v in lp),V())/len(lp);prev=lp;z0=c0.z;ph=[math.atan2(v.co.x,-v.co.y) for v in lp];base=[(v.co-c0) for v in lp];clo=(lp[0].co-lp[-1].co).length<.09;print('LOOP',name,len(lp),round((lp[0].co-lp[-1].co).length,3),[len(l) for l in L])
        for v in lp:v[tag]=0
        rr=[math.hypot(q.x,q.y) for q in base];n_=len(rr);rr=[max(rr[(i+d)%n_] for d in range(-5,6)) for i in range(n_)]
        for _ in range(8):rr=[(rr[i-1]+rr[i]*2+rr[(i+1)%n_])/4 for i in range(n_)]
        mxr=[0]*len(lp)
        for j in range(1,rows+1):
            t=j/rows;z=z0+(zh-z0)*t;row=[]
            for i,v in enumerate(lp):
                d=V((base[i].x,base[i].y,0));r=d.length+(rr[i]-d.length)*min(1,j/3);d.normalize();h=Hd.trunk.ray_cast(V((0,c0.y,z))+d*.6,-d)[0];hr=((h-V((0,c0.y,z))).length+.022) if h and z>.25 else 0;mxr[i]=max(mxr[i],min(hr,r+.07))
                R=max(r+fl*t+.012*fl/.1*math.sin(ph[i]*9+1)*t,mxr[i]);w=bm.verts.new(V((d.x*R,c0.y+d.y*R,v.co.z*(1-t)+z0*0+ (z+(v.co.z-z0)*(1-t))*t if 0 else z+(v.co.z-z0)*(1-t))));w[tag]=1 if j>rows-3 else 0;w[uvl]=(ph[i]*.15*uvk,w.co.z*uvk,0);row.append(w)
            n=len(lp)
            for i in range(n if clo else n-1):
                k=(i+1)%n;bm.faces.new((prev[i],prev[k],row[k],row[i]))
            prev=row
    if collar:
        L=rings();lp=max(L,key=lambda l:sum(v.co.z for v in l)/len(l)-(10 if abs(sum(v.co.x for v in l)/len(l))>.05 else 0));c=sum((v.co for v in lp),V())/len(lp);clo=(lp[0].co-lp[-1].co).length<.03;prev=lp
        for j in(1,2):
            row=[]
            for v in lp:w=bm.verts.new(v.co.lerp(V((c.x,c.y,v.co.z)),.1*j)+V((0,-.002*j,collar*j/2)));w[tag]=1;w[uvl]=(v[uvl].x,v[uvl].y+collar*j/2*uvk,0);row.append(w)
            for i in range(len(lp) if clo else len(lp)-1):k=(i+1)%len(lp);bm.faces.new((prev[i],prev[k],row[k],row[i]))
            prev=row
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);uv=bm.loops.layers.uv.new('UVMap')
    for fc in bm.faces:
        fc.smooth=True;e=len(mats)>1 and min(v[tag] for v in fc.verts)>.02;fc.material_index=1 if e else 0;us=[l.vert[uvl].x for l in fc.loops];wrap=max(us)-min(us)>2
        for l in fc.loops:
            p=l.vert;u,w=p[uvl].x,p[uvl].y
            if wrap and u<0:u+=math.tau*.15*uvk
            l[uv].uv=(u,w) if not e else (u*.9+p.co.z*2,(w*3.2)%1.0001 if False else min(1,max(0,1-p[tag])) if not skirt or p.co.z>skirt[0]+.05 else min(1,max(0,(p.co.z-skirt[0])/((c0.z-skirt[0])/skirt[2]*3))))
    m=bpy.data.meshes.new(name);bm.to_mesh(m);bm.free();[m.materials.append(x) for x in mats];o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);return o
def world(o):
    m=o.data;return [v.co.copy() for v in m.vertices]
def veil(b,Hd,mats,zh,wid=.46,back=.95):
    """a square of cloth laid over the head from the hairline, and dropped"""
    n=64;m=62;v=[];f=[];uv=[];top=Hd.top;fy=Hd.lo[1]-.004;pins={}
    q=lambda y:(lambda h:h.z if h else None)(Hd.bvh.ray_cast(V((0,y,3)),V((0,0,-1)))[0]);cz=Hd.c
    for i in range(n+1):
        s=i/n*back
        for j in range(m+1):
            x=(j/m-.5)*2*wid
            # over the crown: follow a dome, then hang behind
            a=min(s/.165,2.05);R=.128;y=cz.y-math.cos(a+.18)*R*1.02;z=cz.z+math.sin(a+.18)*R*.98+.02
            if s>.165*2.05:z-=(s-.165*2.05)*.6;y+=(s-.165*2.05)*.72
            ax=abs(x);dx=min(ax,.3*math.pi/2*.33);tx=dx/.118;xx=.118*math.sin(min(1.5,tx));zz=.118*(1-math.cos(min(1.5,tx)))*.95;rest=max(0,ax-.1555);xx+=rest*.5;zz+=rest*.86
            v.append((math.copysign(xx,x),y+.02*min(1,ax/.12),z-zz));uv.append(((x)*6,s*6))
            if ax<.075 and s<.2:pins[len(v)-1]=1
    for i in range(n):
        for j in range(m):a=i*(m+1)+j;f.append((a,a+1,a+m+2,a+m+1))
    o=dress.link('veil',v,f,uv,mats[0])
    if len(mats)>1:
        o.data.materials.append(mats[1]);l=o.data.uv_layers[0].data
        for p in o.data.polygons:
            i,j=p.index//m,p.index%m;e=min(i,n-1-i,j,m-1-j)
            if e<2:
                p.material_index=1;ends=min(i,n-1-i)<2
                for li in p.loop_indices:
                    a=o.data.loops[li].vertex_index;r,c=a//(m+1),a%(m+1);l[li].uv=(c*.16,min(r,n-r)/2) if ends else (r*.16,min(c,m-c)/2)
    return o,pins
