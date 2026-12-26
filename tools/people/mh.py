import numpy as np,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'makehuman-data')
def load():
    V=[];T=[];F={};g=None
    for l in open(D+'/3dobjs__base.obj'):
        if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '):T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '):g=l.split()[1];F.setdefault(g,[])
        elif l.startswith('f '):F[g].append([[int(y or 0)-1 for y in x.split('/')[:2]] for x in l.split()[1:]])
    return np.array(V),np.array(T),F
_c={}
def target(n):
    if n not in _c:
        i=[];d=[]
        for l in open(D+'/targets__'+n.replace('/','__')+'.target'):
            if l[0]=='#' or not l.strip():continue
            a=l.split();i.append(int(a[0]));d.append([float(x) for x in a[1:4]])
        _c[n]=(np.array(i,int),np.array(d).reshape(-1,3))
    return _c[n]
def apply(V,n,w):
    i,d=target(n);
    if len(i):V[i]+=d*w
def raster(P2,A,w,h,Z=None):
    """P2: tris x3x2 pixel coords; A: tris x3xC attributes; returns image HxWxC and mask"""
    C=A.shape[2];im=np.zeros((h,w,C),np.float32);zb=np.full((h,w),-1e9,np.float32);mk=np.zeros((h,w),bool)
    for k in range(len(P2)):
        p=P2[k];x0,y0=np.floor(p.min(0)).astype(int);x1,y1=np.ceil(p.max(0)).astype(int)
        x0=max(x0,0);y0=max(y0,0);x1=min(x1,w-1);y1=min(y1,h-1)
        if x1<x0 or y1<y0:continue
        a,b,c=p;d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-9:continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
        u=((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/d;v=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/d
        e=-1e-3 if Z is not None else -.02
        m=(u>=e)&(v>=e)&(u+v<=1-e)
        if not m.any():continue
        l=np.stack([1-u-v,u,v],-1)
        if Z is not None:
            z=l@Z[k];s=zb[y0:y1+1,x0:x1+1];m&=z>s;s[m]=z[m]
        im[y0:y1+1,x0:x1+1][m]=(l@A[k])[m];mk[y0:y1+1,x0:x1+1]|=m
    return im,mk
def normals(V,tri):
    n=np.zeros_like(V);a,b,c=V[tri[:,0]],V[tri[:,1]],V[tri[:,2]];f=np.cross(b-a,c-a)
    for i in range(3):np.add.at(n,tri[:,i],f)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
