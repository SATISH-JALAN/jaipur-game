import bpy,bmesh,math,numpy as np
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
import hair
sm=hair.sm
def link(name,v,f,uv,mat,smooth=True):
    m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);l=m.uv_layers.new(name='UVMap')
    for q in m.loops:l.data[q.index].uv=uv[q.vertex_index]
    for p in m.polygons:p.use_smooth=smooth
    m.materials.append(mat);o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);return o
def fitted(b,Hd,name,f,mat,edge,push=.0045,bw=.013,relax=6):
    """cloth cut straight from the body where f(p)>0, pushed off the skin, with a border along every edge"""
    body=hair.verts_in(b,'body');W={}
    ng=[g.name for g in b.vertex_groups];bones={x.name for x in b.parent.data.bones};bm=bmesh.new();dl=bm.verts.layers.deform.verify();mp={}
    vals={i:f(V(Hd.P[i])) for i in body};keep={i for i in body if vals[i]>-.05}
    for i in keep:
        v=bm.verts.new(Hd.P[i]);mp[i]=v
        for g in b.data.vertices[i].groups:
            if ng[g.group] in bones:v[dl][g.group]=g.weight
    for p in b.data.polygons:
        if all(i in mp for i in p.vertices):bm.faces.new([mp[i] for i in p.vertices])
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True,smooth=0)
    def cut(level):
        val={v:f(v.co)-level for v in bm.verts};mv={}
        for v in bm.verts:
            if val[v]<=0:
                c=[(val[v]/(val[v]-val[w]),w) for e in v.link_edges for w in[e.other_vert(v)] if val[w]>0]
                if c:t,w=min(c,key=lambda q:q[0]);mv[v]=v.co.lerp(w.co,t)
        bad=[v for v in bm.verts if val[v]<=0 and v not in mv]
        for v,c in mv.items():v.co=c
        return bad
    bmesh.ops.delete(bm,geom=cut(0),context='VERTS')
    for e in [q for q in bm.faces if q.calc_area()<1e-9]:bm.faces.remove(e)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    for _ in range(relax):
        n={v:sum((e.other_vert(v).co for e in v.link_edges),V())/len(v.link_edges) for v in bm.verts if not v.is_boundary}
        for v,c in n.items():v.co=v.co.lerp(c,.5)
    for v in bm.verts:
        q,nn,_,_=Hd.bvh.find_nearest(v.co);v.co=q+nn*push if (v.co-q).dot(nn)<push else v.co
    bm.normal_update();uv=bm.loops.layers.uv.new('UVMap')
    for fc in bm.faces:
        fc.smooth=True;c=fc.calc_center_median();e=f(c)<bw;fc.material_index=1 if e else 0
        for l in fc.loops:
            p=l.vert.co;a=math.atan2(p.x,-p.y)*.14 if abs(p.x)<.16 else p.x+.0*p.y
            l[uv].uv=(a*7,p.z*7) if not e else ((a+p.z*.5)*9,1-min(1,max(0,f(p)/bw)))
    m=bpy.data.meshes.new(name);bm.to_mesh(m);bm.free();m.materials.append(mat);m.materials.append(edge);o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o)
    for g in ng:o.vertex_groups.new(name=g)
    s=o.modifiers.new('t','SOLIDIFY');s.thickness=.0022;s.offset=1;s.use_rim=True;return o
def simulate(o,b,frames,pin,mass=.25,stiff=6,bend=.4,gap=.006,others=(),slack=0,air=2.5):
    s=bpy.context.scene
    for q in(b,*others):
        if not any(m.type=='COLLISION' for m in q.modifiers):q.modifiers.new('hit','COLLISION');q.collision.thickness_outer=gap;q.collision.cloth_friction=12
    g=o.vertex_groups.new(name='pin')
    for i,w in pin.items():g.add([i],w,'REPLACE')
    c=o.modifiers.new('cloth','CLOTH');t=c.settings;t.quality=6;t.mass=mass;t.tension_stiffness=t.compression_stiffness=stiff;t.shear_stiffness=stiff*.6;t.bending_stiffness=bend;t.vertex_group_mass='pin';t.pin_stiffness=1;t.air_damping=air;t.shrink_min=-slack;c.collision_settings.collision_quality=3;c.collision_settings.distance_min=gap;c.point_cache.frame_end=frames
    for f in range(1,frames+1):s.frame_set(f)
    d=bpy.context.evaluated_depsgraph_get();m=bpy.data.meshes.new_from_object(o.evaluated_get(d));o.modifiers.remove(c);old=o.data;o.data=m;s.frame_set(1);o.vertex_groups.remove(o.vertex_groups['pin']) if 'pin' in o.vertex_groups else 0;return o
def lehenga(b,Hd,mats,zw,zh,r1=.36,pleats=26):
    """a gathered skirt: waist from the body, then let it hang"""
    S=pleats*8;R=34;v=[];uv=[];f=[];c=b.data
    ring=[]
    for i in range(S):
        a=i/S*math.tau;d=V((math.sin(a),-math.cos(a),0));h=Hd.trunk.ray_cast(V((0,-.01,zw))+d*.5,-d);ring.append((h[0]-V((0,-.01,zw))).length+.009 if h[0] else .14)
    for j in range(R+1):
        t=j/R;z=zw+(zh-zw)*t
        for i in range(S):
            a=i/S*math.tau;flare=sm(0,1,t**.62);r=ring[i]*(1-flare)+r1*flare*(1 if True else 0)+.0;hip=0
            if t<.42:
                h=Hd.trunk.ray_cast(V((0,-.01,z))+V((math.sin(a),-math.cos(a),0))*.6,V((-math.sin(a),math.cos(a),0)));hip=(h[0]-V((0,-.01,z))).length+.014 if h[0] else 0
            r=max(r,hip);A=(.0025+.034*sm(0,.9,t));w=math.sin(i/8*math.tau+.6*math.sin(i*.31))
            v.append((math.sin(a)*(r+A*w),-math.cos(a)*(r+A*w)*.95-.01,z));uv.append((i/S*9,(1-t)*3.6))
    for j in range(R):
        for i in range(S):q=j*S;f.append((q+i,q+S+i,q+S+(i+1)%S,q+(i+1)%S))
    o=link('lehenga',v,f,uv,mats[0]);l=o.data.uv_layers[0].data
    for p in o.data.polygons:
        k=[o.data.loops[i].vertex_index for i in p.loop_indices];j=min(k)//S;last=max(x%S for x in k)==S-1 and min(x%S for x in k)==0
        if j>=R-3:p.material_index=1
        for li,vi in zip(p.loop_indices,k):
            u,w=uv[vi];u=9 if last and vi%S==0 else u
            l[li].uv=(u,w) if j<R-3 else (u*1.6,(R-vi//S)/3)
    o.data.materials.append(mats[1]);return o,S,R
def dupatta(b,Hd,mats,sh,front,back,hw):
    """a long scarf thrown over the left shoulder; the middle is pleated tight, the ends fan out"""
    n=70;m=36;v=[];uv=[];f=[];top=Hd.bvh.ray_cast(V((sh,.0,3)),V((0,0,-1)))[0]
    LF=top.z-front;LB=top.z-back;tot=LF+LB
    def reach(z,sg):
        h=[Hd.trunk.ray_cast(V((sh+q,sg*.6,z)),V((0,-sg,0)))[0] for q in(-.07,-.035,0,.035,.07)];return max([sg*x.y for x in h if x] or [0])
    zs=[top.z-.02-i*.012 for i in range(60)];ev={}
    for sg in(-1,1):
        m0=0;ev[sg]=[]
        for q in zs:m0=max(m0,reach(q,sg));ev[sg].append(m0)
    def env(z,s):
        sg=-1 if s<0 else 1;i=min(59,max(0,int((top.z-.02-z)/.012)));e=sg*(ev[sg][i]+.024);k=sm(0,.09,abs(s));return top.y*(1-k)+e*k
    for i in range(n+1):
        s=i/n*tot-LF;k=abs(s)/(LF if s<0 else LB)
        # path: up the front, over the shoulder, down the back
        z=top.z+.022-max(0,abs(s)-.05)*.98;y=env(z,s);w=.055+(hw-.055)*sm(.15,1,k)
        for j in range(m+1):
            q=j/m-.5;v.append((sh+q*2*w*(1 if q>0 else 1)-(.05*k if s<0 else .02*k),y-(.012+.016*k)*math.sin(q*math.tau*4.5+.7),z));uv.append((j/m*2.2,i/n*tot*3.2))
    for i in range(n):
        for j in range(m):q=i*(m+1)+j;f.append((q,q+m+1,q+m+2,q+1))
    o=link('dupatta',v,f,uv,mats[0]);o.data.materials.append(mats[1]);l=o.data.uv_layers[0].data
    for p in o.data.polygons:
        i,j=p.index//m,p.index%m
        if i<3 or i>=n-3:
            p.material_index=1
            for li in p.loop_indices:
                a=o.data.loops[li].vertex_index;r=a//(m+1);l[li].uv=(a%(m+1)/m*5,(r if i<3 else n-r)/3)
    c=[i*(m+1)+j for i in range(n+1) if abs(i/n*tot-LF)<.035 for j in range(m+1)];return o,c
def tube(pts,r,seg=8,closed=False):
    v=[];f=[];n=len(pts)
    for i,p in enumerate(pts):
        a=pts[(i-1)%n if closed else max(0,i-1)];c=pts[(i+1)%n if closed else min(n-1,i+1)];t=(c-a).normalized();e=t.cross(V((0,0,1)) if abs(t.z)<.9 else V((1,0,0))).normalized();g=t.cross(e);R=r(i/n) if callable(r) else r
        for j in range(seg):q=j/seg*math.tau;v.append(p+e*math.cos(q)*R+g*math.sin(q)*R)
    for i in range(n if closed else n-1):
        for j in range(seg):a,c=i*seg,(i+1)%n*seg;f.append((a+j,a+(j+1)%seg,c+(j+1)%seg,c+j))
    return v,f
def ball(c,r,s=8,sc=(1,1,1)):
    v=[];f=[]
    for i in range(s//2+1):
        t=i/(s//2)*math.pi
        for j in range(s):a=j/s*math.tau;v.append(V(c)+V((math.sin(t)*math.cos(a)*r*sc[0],math.sin(t)*math.sin(a)*r*sc[1],math.cos(t)*r*sc[2])))
    for i in range(s//2):
        for j in range(s):f.append((i*s+j,(i+1)*s+j,(i+1)*s+(j+1)%s,i*s+(j+1)%s))
    return v,f
def fuse(parts,name,mat):
    v=[];f=[]
    for a,b in parts:
        n=len(v);v+=a;f+=[tuple(i+n for i in q) for q in b]
    return link(name,v,f,[(.5,.5)]*len(v),mat)

def jewels(b,Hd,bn,gold,ruby,pearl,neck,red):
    G=[];Rb=[];Pl=[];Bn=[];P=Hd.P;out=[]
    ear=hair.verts_in(b,'ears',.3)
    for s in(-1,1):
        e=min((V(P[i]) for i in ear if P[i][0]*s>0),key=lambda q:q.z+abs(q.y+.05)*.2);x=e+V((s*.004,-.002,.004));G.append(ball(x,.0055));Rb.append(ball(x+V((s*.004,0,0)),.003,8));c=x+V((s*.002,0,-.022))
        for i in range(5):r=.0035+.0085*math.sin(i/4*1.45);G.append(tube([c+V((math.cos(a)*r,math.sin(a)*r,-.003*i)) for a in[q/16*math.tau for q in range(16)]],.0021,6,True))
        G.append(ball(c+V((0,0,.0)),.006));[Pl.append(ball(c+V((math.cos(q/10*math.tau)*.0115,math.sin(q/10*math.tau)*.0115,-.0165)),.0022,6)) for q in range(10)]
        # bangles
        n='l' if s>0 else 'r';A,B=V(bn['lowerarm_'+n].head_local),V(bn['lowerarm_'+n].tail_local);ax=(B-A).normalized();e1=ax.cross(V((0,0,1))).normalized();e2=ax.cross(e1)
        for i in range(9):
            t=.70+i*.021;o=A.lerp(B,t);rr=[]
            for q in range(20):
                a=q/20*math.tau;d=e1*math.cos(a)+e2*math.sin(a);h=Hd.bvh.ray_cast(o+d*.09,-d)[0];rr.append((d,(h-o).length if h else .03))
            m=max(x for _,x in rr)+.003;(G if i%3==0 else Bn).append(tube([o+d*(m*.7+(x+.004)*.3) for d,x in rr],.0032 if i%3==0 else .0027,6,True))
    def chain(z0,drop,r,n,rad,bag,alt=None):
        for i in range(n):
            a=(i/(n-1)-.5)*4.4;q=V((math.sin(a)*rad,neck.y+.012-math.cos(a)*rad,z0-drop*max(0,math.cos(a))**1.5));p,nn,_,_=Hd.trunk.find_nearest(q);bag.append(ball(p+nn*(r+.0008),r,6));out.append(p+nn*.004)
            if alt and i%5==2:alt.append(ball(p+nn*(r+.0028)-V((0,0,r*2)),r*1.05,6))
    chain(neck.z+.004,.028,.0034,64,.064,G,Rb);chain(neck.z-.004,.075,.0042,60,.078,G,Rb)
    c,nn,_,_=Hd.trunk.find_nearest(V((0,neck.y-.12,neck.z-.098)));G.append(ball(c+nn*.004,.013,12,(1,.4,1.15)));Rb.append(ball(c+nn*.0085,.0065,10,(1,.5,1.1)));[Pl.append(ball(c+nn*.004+V((q*.0065,0,-.0165-.002*(2-abs(q)))),.0024,6)) for q in(-2,-1,0,1,2)]
    # bindi and the ornament on the parting
    z=Hd.top;h=Hd.bvh.ray_cast(V((0,-.5,z-.098)),V((0,1,0)))[0];red.append(ball(h+V((0,-.0004,0)),.0042,12,(1,.28,1)))
    for i in range(15):
        zz=z-.056+.0 if i==0 else z-.056+i*.0036;q,nn=Hd.out(V((0,-.16+i*.004,zz)));G.append(ball(q+nn*(.0035+.006*min(1,i/4)),.0021,6))
    q,nn=Hd.out(V((0,-.2,z-.062)));G.append(ball(q+nn*.004,.0088,12,(1,.42,1.1)));Rb.append(ball(q+nn*.0068,.0045,8,(1,.5,1)));Pl.append(ball(q+nn*.004-V((0,0,.0125)),.0026,6))
    return G,Rb,Pl,Bn
