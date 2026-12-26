"""Eight light heads that share one mesh, and a hand, for the background crowd. python crowd.py OUT"""
import sys;from bake import *;import heapq;from looks import S
K='#a86f4a'
KIN=dict(
 w1=dict(sex='female',old=.08,mix=(.66,.16,.18),skin=K,hair='#17100d',brow='#1c1411',kohl=.7,smile=.45,t=[('head/head-oval',.5)]),
 w2=dict(sex='female',old=.42,mix=(.56,.14,.30),skin=K,hair='#211814',brow='#241a16',kohl=.6,smile=.3,fat=.6,t=[('head/head-round',.6),('nose/nose-scale-horiz-incr',.35),*S('cheek/#-cheek-volume-incr',.6)]),
 w3=dict(sex='female',old=.9,mix=(.6,.1,.3),skin=K,hair='#8f8983',brow='#5a504a',kohl=.2,smile=.4,fat=-.1,t=[('mouth/mouth-laugh-lines-in',.7),*S('eyes/#-eye-bag-incr',.6),('nose/nose-point-down',.3)]),
 w4=dict(sex='female',old=.2,mix=(.5,.3,.2),skin=K,hair='#17100d',brow='#1c1411',kohl=.9,smile=.15,fat=-.3,t=[*S('cheek/#-cheek-bones-incr',.6),('head/head-triangular',.35),('nose/nose-hump-incr',.3)]),
 m1=dict(sex='male',old=.08,mix=(.62,.18,.2),skin=K,tache=('#17110e',.5),hair='#14100e',brow='#17110e',stubble=.55,smile=.4,t=[('head/head-oval',.3)]),
 m2=dict(sex='male',old=.5,mix=(.58,.1,.32),skin=K,tache=('#2a211d',1.2),hair='#2a2320',brow='#2a211d',stubble=.35,smile=.25,fat=.5,t=[('head/head-square',.5),('nose/nose-scale-horiz-incr',.45),('neck/neck-double-incr',.5)]),
 m3=dict(sex='male',old=.88,mix=(.66,.08,.26),skin=K,tache=('#a39d95',1.2),hair='#a39d95',brow='#77706a',stubble=.5,smile=.2,fat=-.3,t=[('nose/nose-hump-incr',.6),*S('cheek/#-cheek-volume-decr',.5),*S('eyes/#-eye-bag-incr',.7)]),
 m4=dict(sex='male',old=.22,mix=(.5,.2,.3),skin=K,beard=('#17110e',.9),tache=('#17110e',.8),hair='#14100e',brow='#14100e',smile=.3,fat=-.15,t=[('nose/nose-point-down',.3),('chin/chin-width-incr',.4)]))
def simplify(P,I,goal,weight,lock):
    """Quadric half-edge collapse; keeps original vertices so uvs and normals survive."""
    n=len(P);fs=[list(t) for t in I];alive=[True]*len(fs);vf=[set() for _ in range(n)];K=np.zeros((n,4,4))
    for k,t in enumerate(fs):
        a,b,c=P[t];m=np.cross(b-a,c-a);l=np.linalg.norm(m)
        for q in t:vf[q].add(k)
        if l<1e-12:continue
        m/=l;p=np.append(m,-m@a);
        for q in t:K[q]+=np.outer(p,p)*l*weight[q]
    ph=np.c_[P,np.ones(n)];cost=lambda a,b:float(ph[b]@(K[a]+K[b])@ph[b])+1e-9*np.sum((P[a]-P[b])**2)*weight[a];h=[];ver=[0]*n
    def push(a):
        for q in {x for k in vf[a] for x in fs[k]}-{a}:
            if not lock[a]:heapq.heappush(h,(cost(a,q),a,q,ver[a],ver[q]))
            if not lock[q]:heapq.heappush(h,(cost(q,a),q,a,ver[q],ver[a]))
    for a in range(n):push(a)
    left=len(fs)
    while left>goal and h:
        _,a,b,va,vb=heapq.heappop(h)
        if va!=ver[a] or vb!=ver[b] or not vf[a]:continue
        bad=False
        for k in vf[a]:
            if b in fs[k]:continue
            t=fs[k];o=np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]]);u_=[b if x==a else x for x in t];w=np.cross(P[u_[1]]-P[u_[0]],P[u_[2]]-P[u_[0]])
            if o@w<=.15*np.linalg.norm(o)*np.linalg.norm(w):bad=True;break
        if bad:continue
        for k in list(vf[a]):
            if b in fs[k]:
                for x in fs[k]:vf[x].discard(k)
                alive[k]=False;left-=1
            else:fs[k]=[b if x==a else x for x in fs[k]];vf[b].add(k)
        vf[a]=set();K[b]+=K[a];ver[a]+=1;ver[b]+=1;push(b)
    return np.array([t for t,o in zip(fs,alive) if o])
OUT=sys.argv[1];meta={};buf=b'';W0,H0=512,1024;sheet=Image.new('RGB',(W0*4,H0*2))
e=np.sort(np.concatenate([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]]),1);ue,ct=np.unique(e,axis=0,return_counts=True);lock=np.zeros(len(vid),bool);lock[np.unique(ue[ct==1])]=True
chin=np.argmin(np.where((np.abs(R[:,0])<.02)&(R[:,2]>1.3)&(R[:,1]<7.3),np.abs(R[:,1]-7.08),9));topv=np.argmax(R[:,1])
PS=[];NS=[];HS=[];eyes=[]
for i,(n,p) in enumerate(KIN.items()):
    w_=p['sex']=='female';W=shape(p);NW=normals(W,ALL);C=W[vid];k=(.226 if w_ else .236)/(C[topv,1]-C[chin,1]);O=np.array([0,C[chin,1],J(W,'neck')[2]]);P=(C-O)*k;N=NW[vid]
    h=hairline(R[:,0],R[:,1],R[:,2],w_);h=np.where((np.abs(R[:,0])>.74)&(R[:,1]<8.4)&(R[:,2]>.25),-1,h);HS.append(np.clip(h*1.6+.35,0,1)*(R[:,1]>7.3))
    q=np.abs(P[:,0])-.064;m=(P[:,1]<.02)&(q>0)&(R[:,1]<7.2);P[m,0]=np.sign(P[m,0])*(.064+q[m]*.4);P[m,1]-=q[m]*.75;PS.append(P);NS.append(N)
    a,_=paint(p,W,tex(cavity(W)[vid][:,None])[...,0]);im_=Image.fromarray(a).resize((W0,H0),3).filter(ImageFilter.UnsharpMask(1.2,70,2));sheet.paste(im_,((i%4)*W0,(i//4)*H0))
    r_=[]
    for g in('helper-l-eye','helper-r-eye'):v_=W[[a[0] for f in F[g] for a in f]];lo,hi=v_.min(0),v_.max(0);r_.append([*((lo+hi)/2-O)*k,(hi-lo)[1]/2*k])
    eyes.append(np.round(r_,4).tolist());print(n,flush=True)
A_=np.mean(PS,0);w=np.where((R[:,2]>1.0)&(R[:,1]>7.1)&(R[:,1]<8.5),7.,1.);w[(np.abs(R[:,0])>.72)&(R[:,1]>7.6)&(R[:,1]<8.4)]=.8;w[(R[:,1]<7.0)]=.5
near=simplify(A_,idx,1900,w,lock);far=simplify(A_,near,230,np.where(w>1,2.,1.),np.zeros(len(A_),bool))
us=np.unique(near);re=np.full(len(A_),-1);re[us]=np.arange(len(us))
def add(b):
    global buf;o=len(buf);buf+=b;buf+=b'\0'*(-len(buf)%4);return o
meta['head']=dict(v=len(us),near=[add(re[near].astype('<u2').tobytes()),len(near)],far=[add(re[far].astype('<u2').tobytes()),len(far)],uv=add((np.clip(uv[us],0,1)*65535).astype('<u2').tobytes()),
 faces=[dict(p=add(i16(P[us]*2e4)),n=add((N[us]*32000).astype('<i2').tobytes()),h=add((h[us]*255).astype('u1').tobytes()),eyes=e,hair=p['hair']) for P,N,h,e,p in zip(PS,NS,HS,eyes,KIN.values())])
print('head',len(us),len(near),len(far))
meta['skin']=K;sheet.save(OUT+'/crowd.jpg',quality=86,subsampling=0)
def put(P,N,I):
    us=np.unique(I);re=np.full(len(P),-1);re[us]=np.arange(len(us));return dict(v=len(us),t=len(I),p=add(i16(P[us]*2e4)),n=add((N[us]*32000).astype('<i2').tobytes()),i=add(re[I].astype('<u2').tobytes()))
h=json.load(open(OUT+'/hands.json'));b=open(OUT+'/hands.bin','rb').read();hv,hi=h['hand'];fv,fi=h['fore'];o=0;HI=np.frombuffer(b,'<u2',hi*3,0).reshape(-1,3);o=hi*6+fi*6;o+=-o%4;o+=(hv+fv)*4
P=np.frombuffer(b,'<i2',hv*3,o).reshape(-1,3)/2e4;N=np.frombuffer(b,'<i2',hv*3,o+hv*6).reshape(-1,3)/32000.
_,wl=np.unique(np.round(P,5),axis=0,return_inverse=True);wl=wl.ravel();first=np.full(wl.max()+1,-1);first[wl[::-1]]=np.arange(hv)[::-1];I=first[wl[HI]];I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]
I=simplify(P,I,420,np.ones(hv),np.zeros(hv,bool));meta['hand']=put(P,N,I);print('hand',len(I))
open(OUT+'/crowd.bin','wb').write(buf);json.dump(meta,open(OUT+'/crowd.json','w'));print(len(buf)//1024,'KB')
