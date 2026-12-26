"""Small coachbuilder's kit. x is forward, y up, z to the side, metres: the same as in the game.
Everything made here lands in PARTS; ship() writes it out with normals, colours, a material number and baked shade."""
import bpy,bmesh,math,json,struct,random
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
pi=math.pi;Q=1
# material numbers, as the shader knows them
PAINTF,MATTE,GLASS,CHROME,HEAD,TAIL,SIREN,LIT,PAINT,AMBER,PLASTIC,ALLOY,LENS,PAINT2,TYRE=range(15)
MATS={};PARTS=[];REF={}
def reset():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    for m in list(bpy.data.meshes):bpy.data.meshes.remove(m)
    PARTS.clear();REF.clear();bpy.context.view_layer.update()
def mat(c,k):
    n=f'{c}|{k}'
    if n not in MATS or n not in bpy.data.materials:
        m=bpy.data.materials.new(n);h=c.lstrip('#');m['c']=[int(h[i:i+2],16)/255 for i in(0,2,4)];m['k']=k;MATS[n]=m;m.use_fake_user=True
    return MATS[n]
def curve(P,x):
    n=len(P);i=0
    while i<n-2 and x>P[i+1][0]:i+=1
    a,b=P[i][:2];c,d=P[i+1][:2];h=c-a;t=min(1,max(0,(x-a)/h))
    def s(j):
        if j<1 or j>n-2:return 0
        u=(P[j][1]-P[j-1][1])/(P[j][0]-P[j-1][0]);v=(P[j+1][1]-P[j][1])/(P[j+1][0]-P[j][0]);return 0 if u*v<=0 else 2*u*v/(u+v)
    e=(d-b)/h if i==0 else s(i);f=(d-b)/h if i==n-2 else s(i+1);q=t*t;k=q*t
    return(2*k-3*q+1)*b+(k-2*q+t)*h*e+(3*q-2*k)*d+(k-q)*h*f
def crom(P,n,closed=False):
    """Smooth line through points, n steps between each pair."""
    P=[np.array(p,float) for p in P];m=len(P);o=[]
    for i in range(m if closed else m-1):
        g=lambda j:P[j%m] if closed else P[min(m-1,max(0,j))]
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for k in range(n):t=k/n;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed:o.append(P[-1])
    return o
def obj(V,F,m,ref=False,keep=True,flip=True):
    me=bpy.data.meshes.new('m');me.from_pydata([tuple(map(float,v)) for v in V],[],F);o=bpy.data.objects.new('o',me);bpy.context.collection.objects.link(o);me.materials.append(m)
    if flip:
        b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
    me.shade_smooth()
    if ref:mark(o)
    if keep:PARTS.append(o)
    return o
def mark(o):
    """Remember this smooth surface: whatever is cut out of it keeps its shading."""
    me=o.data;V=[v.co.copy() for v in me.vertices];F=[tuple(p.vertices) for p in me.polygons];REF[o.name]=[(BVHTree.FromPolygons(V,F),V,F,[v.normal.copy() for v in me.vertices])];return o
def drop(o):
    if o in PARTS:PARTS.remove(o)
    bpy.data.objects.remove(o,do_unlink=True)
def dup(o,keep=False):
    n=o.copy();n.data=o.data.copy();bpy.context.collection.objects.link(n)
    if o.name in REF:REF[n.name]=REF[o.name]
    if keep:PARTS.append(n)
    return n
def cut(a,b,op='DIFFERENCE',rm=True,solver='MANIFOLD'):
    for x in(b if isinstance(b,list) else[b]):
        md=a.modifiers.new('b','BOOLEAN');md.operation=op;md.object=x;md.solver=solver
        try:md.material_mode='TRANSFER'
        except Exception:pass
        bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get()));a.modifiers.clear()
        if len(me.polygons)<1 and op!='INTERSECT':print('CUT LOST',a.name)
        else:a.data=me
        if rm:drop(x)
    return a
# ---- outlines
def rnd(P,r,n=None):
    """Polygon with rounded corners; r one radius or one for each corner."""
    n=n or(5 if Q else 2);m=len(P);o=[]
    for i,p in enumerate(P):
        R=r[i] if isinstance(r,(list,tuple)) else r;p=np.array(p,float);a=np.array(P[i-1],float)-p;b=np.array(P[(i+1)%m],float)-p;la,lb=np.linalg.norm(a),np.linalg.norm(b);a/=la;b/=lb;R=min(R,la*.48,lb*.48)
        if R<1e-4:o.append(p);continue
        for k in range(n+1):t=k/n;o.append((1-t)**2*(p+a*R)+2*t*(1-t)*p+t*t*(p+b*R))
    return o
def grow(P,d):
    m=len(P);A=sum(P[i][0]*P[(i+1)%m][1]-P[(i+1)%m][0]*P[i][1] for i in range(m));s=1 if A>0 else -1;o=[]
    for i in range(m):
        a=np.array(P[i-1],float);p=np.array(P[i],float);b=np.array(P[(i+1)%m],float);u=p-a;v=b-p;u=u/(np.linalg.norm(u)+1e-9);v=v/(np.linalg.norm(v)+1e-9);n1=np.array([u[1],-u[0]]);n2=np.array([v[1],-v[0]]);n=n1+n2;n/=max(.35,np.linalg.norm(n)**2/2);o.append(p+s*d*n)
    return o
AX={'z':lambda u,v,w:(u,v,w),'x':lambda u,v,w:(w,v,u),'y':lambda u,v,w:(u,w,v)}
def prism(P,ax,a,b,m,keep=False):
    """Outline pushed along an axis. ax z: points are (x,y); x: (z,y); y: (x,z)."""
    n=len(P);f=AX[ax];V=[f(p[0],p[1],a) for p in P]+[f(p[0],p[1],b) for p in P];return obj(V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,keep=keep)
def tubering(P,ax,a,b,m,w):
    A,B=grow(P,w/2),grow(P,-w/2);n=len(P);f=AX[ax];V=[f(*p,z) for z in(a,b) for L in(A,B) for p in L];F=[]
    for i in range(n):
        j=(i+1)%n;F+=[(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)]
    return obj(V,F,m,keep=False)
SLOT=None
def seam(o,P,ax,a,b,w=.0045,closed=True):
    """A panel gap: a narrow slot cut into the shell."""
    if not Q:return o
    m=mat('#050505',MATTE)
    if closed:return cut(o,tubering(P,ax,a,b,m,w))
    P=[np.array(p,float) for p in P];L=[];R=[]
    for i,p in enumerate(P):
        t=P[min(i+1,len(P)-1)]-P[max(i-1,0)];t/=np.linalg.norm(t);n=np.array([-t[1],t[0]])*w/2;L.append(p+n);R.append(p-n)
    return cut(o,prism(L+R[::-1],ax,a,b,m))
def patch(src,P,ax,a,b,m,off=.0015,keep=True):
    """The piece of a surface inside an outline, as its own skin lying just proud of it (or sunk, if off is negative)."""
    o=dup(src);o.data=o.data.copy();z=mat('#ff00ff',99);cut(o,prism(P,ax,a,b,z),'INTERSECT');me=o.data;ids=[i for i,x in enumerate(me.materials) if x and x.get('k')==99]
    b_=bmesh.new();b_.from_mesh(me);bmesh.ops.delete(b_,geom=[f for f in b_.faces if f.material_index in ids],context='FACES')
    ref=REF[src.name][0]
    for v in b_.verts:v.co+=nor(ref,v.co)*off
    b_.to_mesh(me);b_.free();me.materials.clear();me.materials.append(m)
    for p in me.polygons:p.material_index=0
    REF[o.name]=REF[src.name];o['off']=abs(off)+.004
    if keep:PARTS.append(o)
    return o
def nor(ref,co):
    t,V,F,N=ref;l,n,i,d=t.find_nearest(co);f=F[i];w=poly_3d_calc([V[k] for k in f],l);s=Vector((0,0,0))
    for k,q in zip(f,w):s+=N[k]*q
    return s.normalized()
def hit(o,p,d):
    r=REF[o.name][0][0].ray_cast(Vector(p),Vector(d));return r[0]
def paint(o,m,test):
    """Give the faces that pass a test another material."""
    me=o.data;me.materials.append(m);k=len(me.materials)-1
    for p in me.polygons:
        if test(p.center,p.normal):p.material_index=k
    return o
# ---- solids
def loft(R,m,ref=False,keep=True,caps=True,closed=True):
    n=len(R[0]);V=[p for r in R for p in r];F=[];e=n if closed else n-1
    for j in range(len(R)-1):
        for i in range(e):k=(i+1)%n;F.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    if caps:F+=[tuple(range(n)),tuple(range(len(V)-1,len(V)-1-n,-1))]
    return obj(V,F,m,ref,keep)
def lathe(P,m,n=None,ax='z',at=(0,0,0),keep=True,closed=False,wob=None):
    """Profile of (radius, along) turned round an axis."""
    n=n or(40 if Q else 14);V=[];F=[];c=len(P)
    for i in range(n):
        a=i/n*2*pi;C,S=math.cos(a),math.sin(a)
        for j,(r,t) in enumerate(P):
            if wob:r+=wob(i,j)
            p={'z':(C*r,S*r,t),'x':(t,C*r,S*r),'y':(C*r,t,S*r)}[ax];V.append((p[0]+at[0],p[1]+at[1],p[2]+at[2]))
    for i in range(n):
        k=(i+1)%n
        for j in range(c if closed else c-1):l=(j+1)%c;F.append((i*c+j,i*c+l,k*c+l,k*c+j))
    if not closed:
        for j in(0,c-1):
            if P[j][0]>1e-4:F.append(tuple(i*c+j for i in range(n)))
    o=obj(V,F,m,keep=False,flip=False);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5);bmesh.ops.dissolve_degenerate(b,dist=1e-6,edges=b.edges);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free();o.data.shade_smooth()
    if keep:PARTS.append(o)
    return o
def tube(P,r,m,n=None,closed=False,step=None,keep=True):
    n=n or(10 if Q else 5);step=step or(5 if Q else 2);P=crom(P,step,closed) if len(P)>2 else[np.array(p,float) for p in P];R=[];N=len(P);u=None
    for i,p in enumerate(P):
        t=P[(i+1)%N if closed else min(N-1,i+1)]-P[i-1 if closed else max(0,i-1)];t/=np.linalg.norm(t)+1e-12
        if u is None:u=np.cross(t,[0,1,0] if abs(t[1])<.9 else[1,0,0])
        u=u-t*u.dot(t);u/=np.linalg.norm(u);v=np.cross(t,u);q=r[min(len(r)-1,int(i/(N-1)*(len(r)-1)+.5))] if isinstance(r,(list,tuple)) else r;R.append([tuple(p+q*(math.cos(a)*u+math.sin(a)*v)) for a in np.linspace(0,2*pi,n,endpoint=False)])
    if closed:R.append(R[0])
    return loft(R,m,keep=keep,caps=not closed)
def slab(w,h,d,at,m,r=.02,rot=None,keep=True,seg=None):
    """Box with soft edges."""
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Diagonal((w,h,d,1)));r=min(r,.49*min(w,h,d))
    if r>.0005:bmesh.ops.bevel(bm,geom=bm.edges[:]+bm.verts[:],offset=r,segments=seg or(3 if Q else 1),profile=.5,affect='EDGES',clamp_overlap=True)
    M=Matrix.Translation(at)
    if rot:M=M@Matrix.Rotation(rot[1],4,'Y')@Matrix.Rotation(rot[2],4,'Z')@Matrix.Rotation(rot[0],4,'X')
    bm.transform(M);me=bpy.data.meshes.new('s');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('s',me);bpy.context.collection.objects.link(o);me.materials.append(m);me.shade_smooth()
    if keep:PARTS.append(o)
    return o
def ball(at,r,m,n=None,keep=True):
    r=(r,r,r) if isinstance(r,(int,float)) else r;n=n or(20 if Q else 8);bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=max(4,n*2//3),radius=1,matrix=Matrix.Translation(at)@Matrix.Diagonal((*r,1)));me=bpy.data.meshes.new('b');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('b',me);bpy.context.collection.objects.link(o);me.materials.append(m);me.shade_smooth()
    if keep:PARTS.append(o)
    return o
def move(o,T):o.data.transform(T);return o
def mirror(*L):
    """The same again on the other side."""
    out=[]
    for o in L:
        n=dup(o,True);n.data.transform(Matrix.Diagonal((1,1,-1,1)));n.data.flip_normals();REF.pop(n.name,None)
        if o.name in REF:mark_mirror(o,n)
        out.append(n)
    return out
def mark_mirror(o,n):
    t,V,F,N=REF[o.name][0];f=lambda v:Vector((v.x,v.y,-v.z));V=[f(v) for v in V];F=[tuple(reversed(q)) for q in F];REF[n.name]=[(BVHTree.FromPolygons(V,F),V,F,[f(v) for v in N])]
def both(f):
    k=len(PARTS);f();return mirror(*PARTS[k:])
def text(s,size,at,face,m,depth=.0015,align='CENTER',bold=.0):
    """Raised letters. face: +x, -x, +z or -z is the side they are read from."""
    if not Q:return None
    c=bpy.data.curves.new('t','FONT');c.body=s;c.size=size;c.extrude=depth;c.align_x=align;c.align_y='CENTER';c.resolution_u=2;c.offset=bold;o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o,do_unlink=True)
    n=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(n);me.materials.clear();me.materials.append(m);me.transform(Matrix.Translation(at)@Matrix.Rotation({'+z':0,'-z':pi,'+x':pi/2,'-x':-pi/2}[face],4,'Y'));PARTS.append(n);return n
# ---- things most vehicles have
BLK=lambda:mat('#17181a',PLASTIC)
def plate(x,y,z,face,s='RJ14 CA 4821',bg='#ecebe4',fg='#101114',w=.42,h=.1,tilt=0):
    d=1 if face=='+x' else -1;slab(.012,h+.03,w+.03,(x,y,z),BLK(),.006);slab(.012,h,w,(x+d*.004,y,z),mat(bg,PLASTIC),.004);text(s,.082,(x+d*.0112,y,z),face,mat(fg,MATTE),.0008,bold=.0008)
def bowl(at,r,d=1,depth=.06,tilt=0,m=None):
    """Lamp reflector with its bulb; d is the way it shines along x."""
    lathe([(r,0),(r*.93,-depth*.28*1),(r*.7,-depth*.68),(r*.35,-depth*.95),(.0005,-depth)] if d>0 else[(r,0),(r*.93,depth*.28),(r*.7,depth*.68),(r*.35,depth*.95),(.0005,depth)],m or mat('#e9ecee',HEAD),24 if Q else 10,'x',at);ball((at[0]-d*depth*.45,at[1],at[2]),(.02,r*.2,r*.2),mat('#ffffff',HEAD),10 if Q else 5)
def lampring(at,r,m=None,d=1,t=.016):
    lathe([(r*.96,-.03*d),(r+t,-.028*d),(r+t*1.15,-.006*d),(r+t*.6,.008*d),(r,.004*d)],m or mat('#dfe3e6',CHROME),32 if Q else 12,'x',at,closed=True)
def lens(at,r,d=1,bulge=.025,m=None):
    P=[(r*math.cos(a),d*bulge*math.sin(a)) for a in np.linspace(0,pi/2,6 if Q else 3)];P[-1]=(.0005,P[-1][1]);o=lathe(P,m or mat('#ffffff',LENS),32 if Q else 12,'x',at)
    return o
def seat(at,w=.5,h=.62,c='#2b2a2c',rest=True,lean=.16,m=None):
    x,y,z=at;m=m or mat(c,MATTE);slab(.52,.15,w,(x+.05,y,z),m,.05,(0,0,.06));slab(.14,h,w*.94,(x-.22-h*lean*.4,y+h*.5,z),m,.055,(0,0,lean))
    if rest:slab(.09,.17,w*.55,(x-.24-h*lean*1.1,y+h+.13,z),m,.04,(0,0,lean))
def wheelpart(o):o['wheel']=1;return o
def tyre(r,t,m=None,rim=.66,groove=4,knob=0):
    """Tyre with a rounded shoulder, sidewall ring, grooves round it and cuts across the shoulder."""
    a=rim*r;b=(r-a);P=[(a-.004,-t*.78),(a+b*.06,-t*.86),(a+b*.32,-t*1.0),(a+b*.36,-t*1.012),(a+b*.4,-t*1.0),(a+b*.66,-t*.985),(a+b*.88,-t*.9),(a+b*.965,-t*.78)]
    top=[]
    if Q and groove:
        w=t*1.5/groove
        for i in range(groove):z0=-t*.75+i*w;top+=[(r-.002 if i in(0,groove-1) else r,z0+w*.0),(r-.002 if i in(0,groove-1) else r,z0+w*.8),(r-.009,z0+w*.84),(r-.009,z0+w*.97)] if i<groove-1 else[(r-.002,z0),(r-.002,z0+w)]
    else:top=[(r,-t*.7),(r,t*.7)]
    P=P+top+[(p,-q) for p,q in P[::-1]];n=len(P);N=72 if Q else 18;wob=None
    if Q:wob=lambda i,j:(-.007 if i%2 and(6<=j<=9 or n-10<=j<=n-7) else 0)-(knob if i%4<2 and 8<=j<n-8 else 0)
    return lathe(P,m or mat('#1b1b1c',TYRE),N,'z',closed=True,wob=wob)
def disc(r,d,m,z=0,n=None,at=(0,0),hole=0):
    return lathe([(hole or .0005,z-d/2),(r,z-d/2),(r,z+d/2),(hole or .0005,z+d/2)],m,n,'z',(at[0],at[1],0),closed=bool(hole))
def rimbarrel(r,t,m,lip=.02,rim=.66):
    a=r*rim;return lathe([(a,-t*.8),(a*.93,-t*.7),(a*.9,-t*.2),(a*.88,t*.35),(a*.93,t*.62),(a,t*.78),(a+.006,t*.86),(a-.004,t*.88),(a*.95,t*.72),(a*.86,t*.4),(a*.84,t*.3),(a*.86,-t*.2)],m,48 if Q else 16,closed=True)
def nuts(r,z,n=5,m=None,s=.011):
    if Q:
        for i in range(n):a=i/n*2*pi+.3;lathe([(.0005,z),(s,z),(s,z+.014),(s*.6,z+.02),(.0005,z+.02)],m or mat('#9aa0a4',CHROME),6,'z',(math.cos(a)*r,math.sin(a)*r,0))
# ---- out it goes
def arrays(L,ao=True,floor=True):
    """One list of corners for all pieces, welded where everything agrees."""
    bv=None
    if ao:
        V=[];F=[]
        for o in L:
            ks=[m.get('k') if m else 0 for m in o.data.materials];b=len(V);V+=[v.co.copy() for v in o.data.vertices];F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons if ks[p.material_index if p.material_index<len(ks) else 0] not in(GLASS,LENS)]
        bv=BVHTree.FromPolygons(V,F)
    dirs=[];nr=28 if Q else 14
    for i in range(nr):u=(i+.5)/nr;a=i*2.39996;s=math.sqrt(u);dirs.append((s*math.cos(a),s*math.sin(a),math.sqrt(1-u)))
    seen={};P=[];I=[];aoc={}
    for o in L:
        me=o.data;ref=REF.get(o.name);tol=o.get('off',.0025);me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(38));me.calc_loop_triangles();cn=me.corner_normals;ms=[(tuple(m['c']),m['k']) if m else((1,0,1),0) for m in me.materials];VV=me.vertices;done={}
        for tr in me.loop_triangles:
            c,k=ms[min(tr.material_index,len(ms)-1)]
            for vi,li in zip(tr.vertices,tr.loops):
                co=VV[vi].co;n=Vector(cn[li].vector)
                if ref and k!=MATTE:
                    q=done.get(vi)
                    if q is None:
                        l,_,_,d=ref[0][0].find_nearest(co);q=done[vi]=(nor(ref[0],co) if d<tol else 0)
                    if q and q.dot(tr.normal)>.6:n=q
                kk=(round(co.x*4000),round(co.y*4000),round(co.z*4000),round(n.x*40),round(n.y*40),round(n.z*40),k,c)
                j=seen.get(kk)
                if j is None:
                    j=seen[kk]=len(P);A=1.
                    if ao and k not in(GLASS,LENS):
                        ak=kk[:6]
                        if ak not in aoc:
                            t=n.orthogonal().normalized();b=n.cross(t);h=0;s=co+n*.004
                            for d in dirs:
                                D=t*d[0]+b*d[1]+n*d[2];r=bv.ray_cast(s,D,.7)
                                if r[0] is not None:h+=1-.75*r[3]/.7
                                elif floor and D.y<-.05:h+=.55*max(0,1-(co.y/-D.y)/1.6)
                            aoc[ak]=max(0,1-h/nr)
                        A=aoc[ak]
                    P.append((co.x,co.y,co.z,n.x,n.y,n.z,*c,k,A))
                I.append(j)
    return P,I
def ship(path,parts,info):
    """parts: name -> list of pieces. File: length, header, then for each part positions, normals, colours, material, shade, triangles."""
    H={'info':info,'parts':{}};B=b''
    for n,L in parts.items():
        P,I=arrays(L);a=np.array(P,float);nv=len(P);H['parts'][n]=[len(B),nv,len(I)]
        B+=np.round(a[:,:3]*3600).astype('<i2').tobytes();B+=b'\0'*(-len(B)%4);B+=np.round(a[:,3:6]*32767).astype('<i2').tobytes();B+=b'\0'*(-len(B)%4)
        B+=np.concatenate([np.clip(np.round(a[:,6:9]*255),0,255),a[:,9:10],np.clip(np.round(a[:,10:11]*255),0,255)],1).astype('u1').tobytes();B+=b'\0'*(-len(B)%4);B+=np.array(I,'<u4' if nv>65535 else '<u2').tobytes();B+=b'\0'*(-len(B)%4);print('PART',n,nv,len(I)//3)
    h=json.dumps(H).encode();h+=b' '*(-len(h)%4)
    with open(path,'wb') as f:f.write(struct.pack('<I',len(h))+h+B)
