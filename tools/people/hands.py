"""Forearm and hand from the same CC0 body: relaxed and gripping, for men and women, plus a detail map and a henna map."""
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bake import *
def bend(P,o,a,t):
    c,s=np.cos(t)[:,None],np.sin(t)[:,None];q=P-o;return o+q*c+np.cross(a,q)*s+a*(q@a)[:,None]*(1-c)
def build(sex,grip,old=.2):
    W=shape(dict(sex=sex,old=old,mix=(.6,.15,.25)));j=lambda n:J(W,n);h,el=j('l-hand'),j('l-elbow');fj=[[j(f'l-finger-{f}-{k}') for k in(1,2,3,4)] for f in range(1,6)]
    y=-(fj[2][0]-h);y/=np.linalg.norm(y);x=fj[1][0]-fj[4][0];x-=y*(x@y);x/=np.linalg.norm(x);pn=np.cross(x,y)    # x: towards the thumb side, pn: palm or back
    palm=pn if (fj[2][3]-fj[2][0])@pn>0 else -pn
    # which vertices
    ax_=(h-el);L=np.linalg.norm(ax_);ax_/=L;s=(W-el)@ax_;hs=(u>.36)&(u<.80)&(v<.21)&(W[Q][:,:,0].mean(1)>0)&(np.linalg.norm(W[Q].mean(1)-h,axis=1)<2.3)&(u>.565);perp=np.linalg.norm((W-el)-s[:,None]*ax_,axis=1);fs=(v>.5)&(u<.80)&(W[Q][:,:,0].min(1)>1.5)&(s[Q].min(1)>-.16*L)&(s[Q].max(1)<1.12*L)&(perp[Q].max(1)<1.0)&~hs
    P=W.copy()
    ids=np.unique(Q[hs]);p=P[ids];best=np.full(len(ids),9.);who=np.full(len(ids),-1);seg=lambda a,b,p:np.linalg.norm(p-(a+np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1)[:,None]*(b-a)),axis=1)
    for f in range(5):
        for k in range(3):
            d=seg(fj[f][k],fj[f][k+1],p);m=d<best;best[m]=d[m];who[m]=f
    for f in range(5):
        dp=seg(h,fj[f][0],p);m=(dp<best-.02)&(((p-fj[f][0])@(fj[f][1]-fj[f][0]))<0);who[m&(who==f)]=-1
    ang=[[.05,.1,.1],[.10,.16,.1],[.15,.2,.12],[.2,.24,.14],[.26,.28,.16]] if not grip else [[.35,.55,.5],[1.02,1.30,.7],[1.12,1.35,.75],[1.18,1.38,.75],[1.22,1.38,.75]]
    tip={}
    # close the fingers up: MakeHuman's rest pose is splayed
    for f,q in((1,-.10),(2,-.02),(3,.07),(4,.17)):
        m=who==f;o=fj[f][0].copy();g=fj[f][2]-o;g/=np.linalg.norm(g);t=((p-o)@g)[m];sgn=np.sign(np.cross(palm,g)@x);p[m]=bend(p[m],o,palm,-q*sgn*ss(-.12,.12,t)*-1)
        for k in(1,2,3):fj[f][k]=bend(fj[f][k][None],o,palm,np.array([q*sgn]))[0]
    for f in range(5):
        js=[q.copy() for q in fj[f]];m=who==f;d=js[2]-js[0];a=np.cross(d,palm);a/=np.linalg.norm(a)
        if f==0:a=np.cross(d,-x*.55+palm*.85);a/=np.linalg.norm(a)
        for k in(2,1,0):
            g=js[k+1]-js[k];g/=np.linalg.norm(g);t=((p-js[k])@g);p[m]=bend(p[m],js[k],a,(ang[f][k]*ss(-.10,.10,t))[m]);
    P[ids]=p
    f=.0925 if sex=='female' else .096;R3=np.stack([x,y,palm],0)
    if np.linalg.det(R3)<0:R3[0]*=-1
    fw=lambda A,o:(A-o)@R3.T*f
    # forearm frame: along the arm, same palm
    yy=-ax_;xx=x-yy*(x@yy);xx/=np.linalg.norm(xx);zz=np.cross(xx,yy);zz=zz if zz@palm>0 else -zz;RF=np.stack([xx,yy,zz],0)
    return W,P,hs,fs,h,el,L,lambda A:fw(A,h),lambda A:(A-el)@RF.T*(.25/L),fj,x,y,palm,who,ids,np.linalg.det(np.stack([x,y,palm]))
W0,P0,hs,fs,h,el,L,FH,FF,fj,x,y,palm,who,ids,det=build('male',0);print('hand faces',hs.sum(),'forearm',fs.sum(),'det',det,'uv',T[QT[hs]].min((0,1)),T[QT[hs]].max((0,1)))
lo,hi=T[QT[hs]].min((0,1)),T[QT[hs]].max((0,1))
def index(sel,uvf):
    pr={};a=[];b=[];ix=[]
    for q,t in zip(tri(Q[sel]),tri(QT[sel])):
        for i,k in zip(q,t):
            if (i,k) not in pr:pr[(i,k)]=len(a);a.append(i);b.append(uvf(i,T[k]))
            ix.append(pr[(i,k)])
    return np.array(a),np.array(b),np.array(ix).reshape(-1,3)
HV,HU,HI=index(hs,lambda i,t:[(t[0]-lo[0])/(hi[0]-lo[0])*.98+.01,(t[1]-lo[1])/(hi[1]-lo[1])*.80+.01])
fl,fh=T[QT[fs]].min((0,1)),T[QT[fs]].max((0,1));FV,FU,FI=index(fs,lambda i,t:[(t[0]-fl[0])/(fh[0]-fl[0])*.98+.01,(t[1]-fl[1])/(fh[1]-fl[1])*.15+.84])
O={'hand':[len(HV),len(HI)],'fore':[len(FV),len(FI)]};buf=HI.astype('<u2').tobytes()+FI.astype('<u2').tobytes();buf+=b'\0'*(-len(buf)%4);buf+=(HU*65535).astype('<u2').tobytes()+(FU*65535).astype('<u2').tobytes()
for sx in('male','female'):
    for g in(0,1):
        W,P,_,_,h_,el_,L_,fH,fF,*_r=build(sx,g,.45);N=normals(P,ALL);p=fH(P[HV]);nn=fH(P[HV]+N[HV])-p;nn/=np.linalg.norm(nn,axis=1,keepdims=True);buf+=i16(p*2e4)+(nn*32000).astype('<i2').tobytes()
    N=normals(W,ALL);p=fF(W[FV]);nn=fF(W[FV]+N[FV])-p;nn/=np.linalg.norm(nn,axis=1,keepdims=True);buf+=i16(p*2e4)+(nn*32000).astype('<i2').tobytes()
    print(sx,'hand',fH(P[HV]).min(0),fH(P[HV]).max(0),'fore',p.min(0),p.max(0))
open(OUT+'/hands.bin','wb').write(buf);json.dump(O,open(OUT+'/hands.json','w'))
# ---------- detail map (multiplies the skin colour) and henna
S=512;NN=normals(W0,ALL);loc=(W0-h);C3=np.stack([loc@x,-(loc@y),loc@palm,NN@palm,NN@x],1);fid=np.full(len(V),-1.);fid[ids]=who
def tipinfo():
    a=np.zeros((len(V),3))
    for i,w_ in zip(ids,who):
        if w_<0:a[i]=[-9,0,0];continue
        g=fj[w_][3]-fj[w_][2];l=np.linalg.norm(g);g=g/l;d=W0[i]-fj[w_][2];bx=np.cross(g,palm if w_ else palm*.75-x*.6);bx/=np.linalg.norm(bx);nb=np.cross(bx,g);a[i]=[(d@g)/l,(d@bx),NN[i]@nb]
    return a
TI=tipinfo();px=np.stack([HU[:,0]*S,(1-HU[:,1])*S],-1);A=np.concatenate([C3[HV],TI[HV],fid[HV][:,None]],1);im,mk=raster(px[HI],A[HI],S,S);ne=distance_transform_edt(~mk,return_distances=False,return_indices=True);im=im[ne[0],ne[1]]
X,Y,Zp,PN,XN,tt,tb,tn,fi=[im[...,k] for k in range(9)]
def nb(lo,hi,s):
    n=np.random.default_rng(s).normal(size=(S,S));n=gf(n,lo)-gf(n,hi);return n/n.std()
back=ss(.1,-.35,PN);pal=1-ss(-.1,.35,-PN);por=nb(.7,2,1);big=nb(8,22,2);col=np.ones((S,S,3))*(1+.05*big+.03*por)[...,None];hgt=por*.8+.4*nb(1.5,4,5)
def mul(m,k):col.__imul__(1+(np.array(k)-1)*np.clip(m,0,1)[...,None])
mul(pal,(1.14,1.08,1.06))
sg=np.sign(np.median(tn[(back>.8)&(tt>.2)]));nail=ss(.22,.32,tt)*(1-ss(1.05,1.22,tt))*(1-ss(.055,.072,np.abs(tb)))*ss(.45,.7,tn*sg)*(tt>-1);mul(nail,(1.22,1.10,1.06));mul(np.clip(gf(nail,2.2)-nail,0,1)*2.2,(.55,.45,.42));mul(nail*ss(.98,1.08,tt),(1.12,1.18,1.2))
for f in range(5):
    for k in range(1 if f else 1,3):
        o=fj[f][k]-h;d=np.sqrt((X-o@x)**2+(Y+(o@y))**2);mul(gs(d,.075)*back,(.76,.68,.64));g=fj[f][k+1]-fj[f][k-1];g/=np.linalg.norm(g);al=(X-o@x)*(g@x)+(Y+(o@y))*-(g@y)*1.;ln=sum(gs(al-q,.007) for q in(-.03,0,.03))*gs(d,.09);mul(ln*.6,(.62,.52,.5));hgt-=3*ln
    o=fj[f][0]-h
    if f:mul(gs(np.sqrt((X-o@x)**2+(Y+(o@y))**2),.1)*back,(.86,.8,.76))
for a,b_,c in((.02,.25,.05),(-.10,.1,-.03),(.13,.4,.02)):vn=gs(X-a-.05*np.sin(Y*6+b_*9)-c*Y,.014)*ss(.15,.35,Y)*(1-ss(.75,.95,Y))*back;hgt+=2.2*vn;mul(vn*.5,(.90,.95,.97))
for q,(cx,cy,r) in enumerate(((.2,.35,.32),(-.28,.95,.55),(-.2,.72,.45))):cr=gs(np.hypot(X-cx,Y-cy)-r,.012)*pal*(Y<.95);hgt-=3*cr;mul(cr*.6,(.66,.52,.48))
hgt=np.where((np.arange(S)<.18*S)[:,None],por*.8,hgt);hgt=gf(hgt,.6);gy,gx=np.gradient(hgt);k=.3;n=np.stack([-gx*k,gy*k,np.ones_like(gx)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);n8=((n*.5+.5)*255).astype('uint8');n8[...,2]=((.62-.25*nail+.05*por)*255).clip(0,255)
# henna: a mandala, a trailing vine and capped fingertips
c=.62;r=np.hypot(X-.02,Y-c);th=np.arctan2(X-.02,Y-c);hen=np.zeros((S,S))
hen=np.maximum.reduce([ss(.05,.04,r),gs(r-.09,.008)*1.,gs(r-.17-.018*np.cos(th*8),.009),gs(r-.235-.028*np.abs(np.cos(th*6)),.010),(ss(.028,.02,np.hypot(r-.13,(np.mod(th*8/6.283,1)-.5)*.13)))])*(Y<1.02)
vine=np.maximum(gs(X-.05*np.sin(Y*15),.009),ss(.024,.016,np.hypot(X-.05*np.sin(Y*15)-.045*np.sign(np.cos(Y*30)),np.mod(Y,.105)-.052)))*(Y<.36);cuff=np.maximum(gs(Y+.02,.012),gs(Y+.09,.01));tipc=ss(.25,.32,tt)*(tt>-1)*(1-nail*.8)
ringy=np.zeros((S,S))
for f in range(1,5):
    for k in(0,1):
        a,b_=fj[f][k],fj[f][k+1];g=(b_-a)/np.linalg.norm(b_-a);al=(X-(a-h)@x)*(g@x)+(Y+(a-h)@y)*-(g@y)
        for q in((.18,.24,.30) if k==0 else(.1,.16)):ringy=np.maximum(ringy,gs(al-q,.008)*(np.round(fi)==f)*(tt<.25))
hen=np.clip(np.maximum.reduce([hen,vine,cuff,tipc,ringy]),0,1);hen=gf(hen,.5);strip=ss(.19*S,.17*S,np.arange(S))[:,None];hen*=1-strip;col[:]=col*(1-strip[...,None])+(1+.04*big+.02*por)[...,None]*strip[...,None]
Image.fromarray((np.clip(col/1.35,0,1)*255).astype('uint8')).save(OUT+'/hand.jpg',quality=90,subsampling=0);Image.fromarray(n8).save(OUT+'/hand_n.jpg',quality=90,subsampling=0)
hc=col*(1-hen[...,None]*.82)+np.array([.62,.24,.14])*hen[...,None]*.82;Image.fromarray((np.clip(hc/1.35,0,1)*255).astype('uint8')).save(OUT+'/hand_henna.jpg',quality=90,subsampling=0)
