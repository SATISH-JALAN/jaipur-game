"""Sculpt, paint and groom the twelve faces, plus hands. Reads MakeHuman's CC0 data from ./d, writes assets/people.
   python tools/people/bake.py OUT [name ...]"""
import sys,os,json,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np;from PIL import Image,ImageDraw,ImageFilter;from scipy.ndimage import gaussian_filter as gf,map_coordinates,distance_transform_edt
import mh;from mh import *;from looks import PEOPLE
OUT=sys.argv[1];only=sys.argv[2:];mh.D=os.environ.get('MH_DATA',mh.D)
V,T,F=load();B=F['body'];Q=np.array([[a[0] for a in f] for f in B]);QT=np.array([[a[1] for a in f] for f in B]);tri=lambda q:np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
ALL=tri(Q);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));hexc=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)])/255.
gs=lambda x,s:np.exp(-(x/s)**2)
def shape(p):
    W=V.copy();s=p['sex'];o=p.get('old',0);c=p.get('child',0)
    for r,w in zip(('caucasian','asian','african'),p['mix']):
        for a,k in(('young',(1-o)*(1-c)),('old',o*(1-c)),('child',c)):
            if k*w:apply(W,f'macrodetails/{r}-{s}-{a}',k*w)
    f=p.get('fat',0)
    if f and not c:
        for a,k in(('young',1-o),('old',o)):apply(W,f'macrodetails/universal-{s}-{a}-averagemuscle-{"max" if f>0 else "min"}weight',abs(f)*k*.6)
    for n,w in p.get('t',[]):apply(W,n,w)
    for q in 'lr':apply(W,f'eyes/{q}-eye-height2-incr',.3*o if s=='male' else .08*o)
    if p.get('smile'):apply(W,'expression/units/caucasian/mouth-corner-puller',p['smile']*.55)
    return W
REF=shape(dict(sex='male',mix=(.6,.15,.25)))
J=lambda W,n:np.mean([W[a[0]] for f in F['joint-'+n] for a in f],0)
u=T[QT][:,:,0].mean(1);v=T[QT][:,:,1].mean(1);isl=(u>.63)&(v>.14)&(REF[Q][:,:,1].min(1)>6.3)&(np.abs(REF[Q][:,:,0]).max(1)<1.3);nk=(v>.865)&(u>.24)&(u<.52)&(REF[Q][:,:,1].min(1)>5.9)&(np.abs(REF[Q][:,:,0]).max(1)<1.25)
# ---------- atlas: head island on top, neck strip below
AW,AH=768,1536
def atlas(t,neck):
    return np.stack([(t[:,0]-.24)/.28,(t[:,1]-.86)/.12*.11],-1) if neck else np.stack([(t[:,0]-.638)/.36,(t[:,1]-.145)/.68*.88+.12],-1)
pairs={};vid=[];uv=[];idx=[]
for sel,neck in((isl,0),(nk,1)):
    for q,t in zip(tri(Q[sel]),tri(QT[sel])):
        for a,b in zip(q,t):
            k=(a,b)
            if k not in pairs:pairs[k]=len(vid);vid.append(a);uv.append(atlas(T[b][None],neck)[0])
            idx.append(pairs[k])
vid=np.array(vid);uv=np.array(uv);idx=np.array(idx).reshape(-1,3);R=REF[vid];RN=normals(REF,ALL)[vid]
PX=np.stack([uv[:,0]*AW,(1-uv[:,1])*AH],-1);im,mk=raster(PX[idx],np.concatenate([R,RN],1)[idx],AW,AH)
near=distance_transform_edt(~mk,return_distances=False,return_indices=True);im=im[near[0],near[1]];X,Y,Z=im[...,0],im[...,1],im[...,2];NX,NY,NZ=im[...,3],im[...,4],im[...,5]
print('atlas',len(vid),'verts',len(idx),'tris')
rng=np.random.default_rng(7)
def band(lo,hi,seed):
    n=np.random.default_rng(seed).normal(size=(AH,AW));n=gf(n,lo)-gf(n,hi);return n/n.std()
def n3(f,seed,k=14):
    r=np.random.default_rng(seed);o=np.zeros_like(X)
    for _ in range(k):
        d=r.normal(size=3);d*=f*r.uniform(.6,1.6)/np.linalg.norm(d);o+=np.sin(X*d[0]+Y*d[1]+Z*d[2]+r.uniform(0,6.3))
    return o/np.sqrt(k/2)
PORE=band(.6,1.6,1);FINE=band(1.2,3.5,2);MOT=n3(9,3);MOT2=n3(26,4);BLOT=n3(4,5)
# ---------- masks in reference space (decimetres)
EX,EY,MY=.297,8.18,7.48;ax=np.abs(X)
def hairline(x,y,z,woman=False):
    yy=[7.35,7.5,7.7,7.78,8.27,8.33,8.5,8.68,8.8,8.88,8.95,9.05];zz=[-.6,-.1,.16,.28,.33,.84,.9,.97,1.08,1.22,1.42,3]
    if woman:yy=[7.3,7.5,7.7,7.78,8.27,8.33,8.5,8.63,8.70,8.76,8.82,8.92];zz=[-.6,0,.2,.3,.36,.93,1.0,1.08,1.18,1.30,1.45,3]
    return np.interp(y,yy,zz)-z
def sideburn(x,y,z):return ss(7.86,7.98,y)*(1-ss(8.3,8.36,y))*ss(.58,.64,z)*(1-ss(.76,.84,z))*(np.abs(x)>.5)
def browmask(x,y,woman,w=1.):
    a=(np.abs(x)-.085)/.40;c=8.335+.075*np.sin(np.clip(a,0,1)*2.15)-.035*np.clip(a,0,1)**3+(.012 if woman else 0);h=(.030 if woman else .043)*w*(1-.62*np.clip(a,0,1)**1.4)
    return ss(-.02,.06,a)*(1-ss(.93,1.02,a))*(1-ss(.65,1.05,np.abs(y-c)/h)),a
def tachemask(x,y,k):
    a=np.abs(x);t=7.665-.04*(a/.25)**2-.10*np.clip((a-.2)/.12,0,1);b=7.575-.045*(a/.2)**2-.06*np.clip((a-.2)/.12,0,1);return ss(b-.012,b+.02,y)*(1-ss(t-.02,t+.015,y))*(1-ss(.25+.05*k,.29+.06*k,a))*ss(.0,.02,a+.008)
def beardmask(x,y,z):
    a=np.abs(x);top=np.interp(a,[0,.14,.24,.32,.45,.6,.72],[7.33,7.32,7.42,7.52,7.66,7.86,8.02]);low=np.interp(z,[.5,.8,1.1,1.5],[7.4,7.15,6.95,6.9]);side=ss(.42,.55,z)
    m=(1-ss(top-.05,top+.03,y))*ss(low-.05,low+.06,y)*side;g=(a>.2)&(a<.34);return np.maximum(m,ss(.2,.25,a)*(1-ss(.33,.38,a))*(1-ss(7.55,7.64,y))*ss(7.2,7.3,y)*side)
face=ss(.75,1.0,Z)*ss(6.95,7.1,Y);front=ss(.1,.35,NZ)
lipT=7.575-.012*gs(X,.03)+.014*gs(ax-.065,.05)-.085*(ax/.25)**2.2;lipB=7.352+.105*(ax/.25)**2.4
LIP=(ss(lipB-.012,lipB+.014,Y)*(1-ss(lipT-.012,lipT+.010,Y))*(1-ss(.235,.262,ax))*(Z>1.2)).astype(np.float32);LIP=gf(LIP,1.2)
SEAM=gs(Y-(MY+.006-.01*(ax/.2)**2),.012)*(ax<.25)*(Z>1.2)
ed=np.sqrt(((ax-EX)/.17)**2+((Y-EY)/.105)**2);ORB=np.exp(-np.maximum(ed-.75,0)**2/.35)*(Z>.9);CREASE=gs(Y-(8.262-.9*(ax-.29)**2*1.6),.012)*(np.abs(ax-.3)<.15)*(Z>1.1)
LASHLINE=np.exp(-np.abs(np.sqrt(((ax-EX)/.145)**2+((Y-EY+.004)/.052)**2)-1)/.13)*(Z>1.1)
NOSE=gs(X,.17)*ss(7.66,7.76,Y)*(1-ss(7.95,8.2,Y))*(Z>1.5);NOST=gs((ax-.085),.05)*gs(Y-7.735,.03)*(NY<-.15)*(Z>1.45)
CHEEK=gs(ax-.42,.2)*gs(Y-7.9,.2)*(Z>.8);EAR=gf(((ax>.7)&(Z<.75)&(Y>7.7)&(Y<8.35)).astype(np.float32),5)
def lines(old):
    """wrinkle depth map: forehead, crow's feet, smile lines, under-eye"""
    h=np.zeros_like(X);wob=.012*n3(7,31)
    for y0,a in((8.60,.8),(8.70,1.),(8.80,.7)):h+=a*gs(Y-y0-.02*np.cos(X*7)-wob,.0085)*(1-ss(.3,.55,ax))
    for s in(-1,1):h+=.6*gs(X-s*.05-.02*(Y-8.4)*s,.009)*gs(Y-8.38,.07)
    for i,a in enumerate((-.42,-.1,.24,.5)):
        dx,dy=ax-.5,Y-8.19;r=np.hypot(dx,dy);h+=.8*gs(np.arctan2(dy,dx)-a-wob*3,.05+.01*i)*ss(.02,.06,r)*(1-ss(.12,.24,r))*(dx>0)
    nl=.20+.16*ss(7.8,7.35,Y)*0+np.interp(Y,[7.3,7.45,7.6,7.8],[.345,.34,.285,.2])-.2;h+=1.5*gs(ax-nl-wob,.014)*ss(7.33,7.45,Y)*(1-ss(7.72,7.82,Y))
    for k,a in((.0,1),(.045,.6)):h+=a*.7*gs(Y-(8.085-k-.25*(ax-.29)*(ax-.29)*-6)-wob,.009)*(np.abs(ax-.28)<.15)
    for y0 in(6.95,6.75,6.55):h+=.8*gs(Y-y0-.05*np.cos(X*5)-wob*2,.014)*(NZ>.0)*(Z<1.1)
    return h*(Z>.35)*(old)
def paint(p,W,cav):
    o=p.get('old',0);w=p['sex']=='female';c=p.get('child',0);S=hexc(p['skin']);S=S*1.13;S=S+(S.mean()-S)*.22
    lum=1+.03*MOT+.018*MOT2+.03*BLOT+.022*FINE-.03*np.maximum(PORE,0)*(1-.6*c)
    col=S[None,None]*lum[...,None];mul=lambda m,k:col.__imul__(1+(np.array(k)-1)*np.clip(m,0,1)[...,None])
    mul(CHEEK*.8,(1.10,.97,.93));mul(NOSE*.7,(1.08,.95,.90));mul(EAR*.8,(1.10,.90,.84));mul(ORB*(.55+.45*o),(.80,.73,.72));mul(gs(Y-8.7,.25)*ss(1,1.3,Z),(.97,.94,.92));mul(gs(Y-7.62,.12)*gs(ax-.17,.17)*(Z>1.2)*.6,(.86,.82,.82))
    mul(ss(7.15,6.95,Y)*ss(1.5,1.1,Z),(.86,.84,.83))
    if o>.4:mul(ss(1.1,2.2,n3(20,77+len(p['skin'])+int(S[0]*999)))*face*o*.7,(.74,.68,.66))   # sun spots
    lines_=lines((.25+.95*o)*(.6 if w else 1) if not c else 0);mul(lines_*.36,(.62,.52,.48))
    L=np.array([.80,.52,.47])*S**.8*1.02 if not w else np.array([.80,.40,.43])*S**.72
    cr=.5+.5*np.sin(X*230+3*n3(12,9));lc=L[None,None]*(1+.07*MOT2-.10*cr*(1-ss(0,.24,ax)*.4))[...,None];lc*=np.where(Y>MY,.80,1.)[...,None];col[:]=col*(1-LIP[...,None]*.88)+lc*LIP[...,None]*.88
    mul(SEAM,(.30,.20,.20));mul(CREASE*.75,(.52,.44,.42));mul(NOST,(.22,.15,.14));mul(LASHLINE*(.95 if w else .55),(.30,.24,.24))
    if p.get('kohl'):mul(LASHLINE*p['kohl'],(.12,.10,.10))
    cav=cav*ss(6.75,7.0,Y);mul(np.clip(cav*1.0,0,1)*(1-LIP),(.42,.32,.30));col*=(1+np.clip(-cav,0,1)*.13)[...,None]
    hc=hexc(p.get('hair','#15100e'));H=hairline(X,Y,Z,w)+.018*MOT2+.02*MOT;sc=ss(-.05,.09,H)*(1-EAR);
    if not w:sc=np.maximum(sc,sideburn(X,Y,Z)*.85)
    col[:]=col*(1-sc[...,None]*.9)+(hc*(.75+.25*np.clip(FINE,-1,1))[...,None]*.9)*sc[...,None]*.9
    b,_=browmask(X,Y,w);b=b*front*(Z>1);bc=hexc(p['brow']);k=(.58+.10*np.clip(FINE,-1,1))*gf(b,1.6);col[:]=col*(1-k[...,None])+bc*k[...,None]
    st=np.zeros_like(X)
    if p.get('stubble'):st=np.maximum(beardmask(X,Y,Z),tachemask(X,Y,0)*(Z>1.2))*p['stubble']
    if p.get('beard'):st=np.maximum(st,beardmask(X,Y,Z)*.95)
    if p.get('tache'):st=np.maximum(st,tachemask(X,Y,p['tache'][1])*(Z>1.2)*.9)
    if st.any():
        q=hexc((p.get('beard') or p.get('tache'))[0])*.7;k=st*(1-LIP)*np.clip(.42+.38*PORE,0,.95);col[:]=col*(1-k[...,None])+q*k[...,None]
    ht=.55*PORE*(1-.7*c)*(1-LIP*.8)*(1-.85*sc)+.38*FINE*(.5+.8*o)-3.4*lines_+LIP*(-.9*cr)-1.6*CREASE+.5*MOT2*o;ht=gf(ht,.55);gy,gx=np.gradient(ht);k=.24;n=np.stack([-gx*k,gy*k,np.ones_like(gx)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    # roughness rides in the albedo's alpha-free sibling: oily nose and forehead, wet lips, matte stubble
    ro=.64-.13*NOSE-.07*gs(X,.35)*gs(Y-8.65,.25)*(Z>1.2)-.16*LIP-.06*CHEEK+.06*PORE+.18*np.clip(st,0,1)+.12*sc
    N8=((n*.5+.5)*255).astype('uint8');N8[...,2]=(np.clip(ro,.25,1)*255).astype('uint8')
    return (np.clip(col,0,1)*255).astype('uint8'),N8
adj=None
def cavity(W):
    """creases are where the surface sits below its smoothed self"""
    global adj
    if adj is None:
        from scipy.sparse import coo_matrix,diags
        e=np.concatenate([ALL[:,[0,1]],ALL[:,[1,2]],ALL[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);n=len(V);a=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr();a.data[:]=1;d=np.asarray(a.sum(1)).ravel();adj=diags(1/np.maximum(d,1))@a
    N=normals(W,ALL);o=np.zeros(len(W));S=W.copy()
    for i in range(1,13):
        S=adj@S
        if i in(2,5,12):o+=np.einsum('ij,ij->i',S-W,N)*{2:14,5:9,12:4}[i]
    return adj@o
tex=lambda a:raster(PX[idx],a[idx],AW,AH)[0][near[0],near[1]]
def blades(p,W,NW):
    """Real hairs: thin tapered blades grown from the surface. Returns pos, normal, shade."""
    A=[];r=np.random.default_rng(3);w=p['sex']=='female';ar=np.linalg.norm(np.cross(R[idx[:,1]]-R[idx[:,0]],R[idx[:,2]]-R[idx[:,0]]),axis=1)
    def grow(n,mask,flow,L,wid,col,lift,seg=1,curl=0.,box=None):
        C=R[idx].mean(1);ok=box(C);pr=ar*ok;pr/=pr.sum();k=r.choice(len(idx),n*6,p=pr);b=r.random((len(k),2));b[b.sum(1)>1]=1-b[b.sum(1)>1];b=np.concatenate([1-b.sum(1,keepdims=True),b],1)
        rp=np.einsum('ij,ijk->ik',b,R[idx[k]]);m=mask(rp);g=r.random(len(k))<m;k,b,rp,m=k[g][:n],b[g][:n],rp[g][:n],m[g][:n]
        if not len(k):return
        P=np.einsum('ij,ijk->ik',b,W[vid][idx[k]]);N=np.einsum('ij,ijk->ik',b,NW[vid][idx[k]]);N/=np.linalg.norm(N,axis=1,keepdims=True)
        d=flow(rp)+r.normal(size=P.shape)*.16;d-=N*np.einsum('ij,ij->i',d,N)[:,None];d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;s=np.cross(d,N);l=(L(rp) if callable(L) else L)*r.uniform(.65,1.2,len(k))*(.55+.45*m);l=l[:,None];ww=wid*r.uniform(.7,1.3,len(k))[:,None]
        c=hexc(col)*r.uniform(.62,1.32,len(k))[:,None]
        t1=P+d*l+N*l*lift;P=P-N*.006
        nn=N*.75+s*r.uniform(-.7,.7,len(k))[:,None]+d*.1;nn/=np.linalg.norm(nn,axis=1,keepdims=True)
        if seg==1:q=[P-s*ww,P+s*ww,t1]
        else:
            md=P+d*l*.5+N*l*(lift*.5+.12)+s*l*curl*r.normal(size=(len(k),1));t1=t1+s*l*curl*1.5*r.normal(size=(len(k),1));q=[P-s*ww,P+s*ww,md+s*ww*.8,P-s*ww,md+s*ww*.8,md-s*ww*.8,md-s*ww*.8,md+s*ww*.8,t1]
        q=np.stack(q,1);A.append((q.reshape(-1,3),np.repeat(nn,q.shape[1],0),np.repeat(np.clip(c,0,1),q.shape[1],0)))
    sg=lambda a:np.sign(a[:,0])[:,None]
    def bf(a):
        t=np.clip((np.abs(a[:,0])-.085)/.4,0,1)[:,None];return np.concatenate([np.sign(a[:,:1])*(.25+t),(1.05-1.5*t),-.2*t],1)
    fr=lambda C:(C[:,2]>.9)&(C[:,1]>8.2)&(C[:,1]<8.55)
    o=p.get('old',0);grow(330 if w else 520,lambda a:browmask(a[:,0],a[:,1],w)[0],bf,.055 if w else .072+.02*o,.0033,p['brow'],.10,box=fr)
    mo=lambda C:(C[:,2]>1.1)&(C[:,1]>7.35)&(C[:,1]<7.75)
    if p.get('tache'):
        c,k=p['tache'];grow(int(900*min(k,1.3)),lambda a:tachemask(a[:,0],a[:,1],k),lambda a:np.concatenate([sg(a)*(.35+2.4*np.abs(a[:,:1])/.25),-.75+1.2*np.clip((np.abs(a[:,:1])-.2)/.1,0,1)*(k>1.1),.25-1.2*np.abs(a[:,:1])/.25],1),lambda a:.085*k*(1+(1.7 if k>1.4 else .5 if k>1.1 else .2)*ss(.14,.27,np.abs(a[:,0]))),.0042,c,.22,2,.06,mo)
    bd=lambda C:(C[:,2]>.4)&(C[:,1]<8.05)&(C[:,1]>6.8)
    if p.get('beard'):
        c,k=p['beard'];grow(3400,lambda a:beardmask(a[:,0],a[:,1],a[:,2]),lambda a:np.concatenate([a[:,:1]*-.5,-np.ones((len(a),1)),.45*np.ones((len(a),1))],1),lambda a:.10+.24*ss(7.6,7.1,a[:,1])*ss(.6,1.3,a[:,2]),.0052,c,.38,2,.12,bd)
    elif p.get('stubble',0)>.4:grow(1500,lambda a:beardmask(a[:,0],a[:,1],a[:,2])*.8,lambda a:np.array([[0,-1,.2]])*np.ones((len(a),1)),.022,.0024,p['tache'][0],.3,box=bd)
    crown=np.array([.03,9.15,.25])
    if p.get('barehead'):
        hl=lambda a:hairline(a[:,0],a[:,1],a[:,2],w);
        if w:grow(1500,lambda a:ss(-.05,.02,hl(a))*(1-ss(.1,.22,hl(a))),lambda a:np.array([[0,-.15,-1.]])+np.concatenate([np.sign(a[:,:1])*.6*ss(8.6,9.,a[:,1:2]),-.5*ss(.3,.6,np.abs(a[:,:1])),0*a[:,:1]],1),.16,.0034,p['hair'],.10,2,.05,lambda C:C[:,1]>7.4)
        else:grow(9000,lambda a:np.maximum(ss(-.03,.05,hl(a)),sideburn(a[:,0],a[:,1],a[:,2])),lambda a:np.stack([.35+(a[:,0]-crown[0])*.9,(a[:,1]-crown[1])*.9,(a[:,2]-crown[2])*.75],1),lambda a:.06+.20*ss(8.3,8.9,a[:,1]),.0055,p['hair'],.26,2,.08,lambda C:C[:,1]>7.4)
    elif not w:grow(900,lambda a:np.maximum(ss(-.03,.05,hairline(*a.T)),sideburn(*a.T))*(a[:,1]<8.6),lambda a:np.array([[0,-1,-.45]])*np.ones((len(a),1)),.07,.0045,p['hair'],.12,2,.05,lambda C:(C[:,1]>7.4)&(C[:,1]<8.6))
    return [np.concatenate(z) for z in zip(*A)]
i16=lambda a:np.round(a).astype('<i2').tobytes()
def main():
    os.makedirs(OUT,exist_ok=True);meta={'verts':len(vid),'tris':len(idx),'people':{}};open(OUT+'/head.idx','wb').write(idx.astype('<u2').tobytes());open(OUT+'/head.uv','wb').write((np.clip(uv,0,1)*65535).astype('<u2').tobytes())
    # head bone weight: neck base stays with the chest
    wt=ss(6.35,7.15,R[:,1]+.25*np.clip(.5-R[:,2],0,1)*0);wt[uv[:,1]>.12]=np.maximum(wt[uv[:,1]>.12],ss(6.6,7.2,R[uv[:,1]>.12,1]));hd=[np.where((np.abs(R[:,0])>.74)&(R[:,1]>7.68)&(R[:,1]<8.36)&(R[:,2]>.28)&(R[:,2]<.78),-1,hairline(R[:,0],R[:,1],R[:,2],w)) for w in(False,True)];open(OUT+'/head.hair','wb').write(np.concatenate([(np.clip(h,-.63,.63)*200).round().astype('i1') for h in hd]).tobytes());open(OUT+'/head.w','wb').write((wt*255).astype('u1').tobytes())
    chin=np.argmin(np.where((np.abs(R[:,0])<.02)&(R[:,2]>1.3)&(R[:,1]<7.3),np.abs(R[:,1]-7.08),9));topv=np.argmax(R[:,1])
    ELS=[('l','helper-l-eye'),('r','helper-r-eye')]
    lash=[f for g in F if 'eyelashes' in g for f in F[g]];lq=tri(np.array([[a[0] for a in f] for f in lash]));lt=tri(np.array([[a[1] for a in f] for f in lash]))
    mpath=OUT+'/people.json'
    if only and os.path.exists(mpath):meta=json.load(open(mpath))
    for n,p in PEOPLE.items():
        if only and n not in only:continue
        p['barehead']=n in('yusuf','imran','harish','aarti','meher','rukhsana','nalini','savitri','arjun','diya');W=shape(p);NW=normals(W,ALL);C=W[vid]
        H=C[topv,1]-C[chin,1];hh=.262 if p.get('child') else .226 if p['sex']=='female' else .236;k=hh/H;nz=J(W,'neck')[2];O=np.array([0,C[chin,1],nz])
        loc=lambda a:(a-O)*k                       # metres; y=0 at the chin, z=0 over the neck
        BL=W.copy();[apply(BL,f'expression/units/caucasian/eye-{s}-closure',.93) for s in('left','right')];D=(BL-W)[vid]*k
        a,nm=paint(p,W,tex(cavity(W)[vid][:,None])[...,0])
        Image.fromarray(a).save(f'{OUT}/{n}.jpg',quality=88,subsampling=0);Image.fromarray(nm).resize((AW*2//3,AH*2//3),3).save(f'{OUT}/{n}_n.png' if 0 else f'{OUT}/{n}_n.jpg',quality=88,subsampling=0)
        bp,bn,bc=blades(p,W,NW);b=i16(loc(C)*2e4)+(np.clip(NW[vid],-1,1)*127).astype('i1').tobytes()+(np.clip(D*8000,-127,127)).astype('i1').tobytes()+i16(loc(bp)*2e4)+(bn*127).astype('i1').tobytes()+(bc*255).astype('u1').tobytes()+i16(loc(W[lq.ravel()])*2e4)+(np.clip((T[lt.ravel()]),0,1)*65535).astype('<u2').tobytes()+np.clip((BL-W)[lq.ravel()]*k*8000,-127,127).astype('i1').tobytes()
        open(f'{OUT}/{n}.bin','wb').write(b);e={}
        for s,g in ELS:
            q=W[[a[0] for f in F[g] for a in f]];lo,hi=q.min(0),q.max(0);e[s]=[*loc((lo+hi)/2).round(5).tolist(),round(float((hi-lo)[1]/2*k),5)]
        lm=lambda x,y,zmin=.5:loc(C[np.argmin((R[:,0]-x)**2+(R[:,1]-y)**2+np.where(R[:,2]<zmin,9,0))]).round(4).tolist()
        meta['people'][n]=dict(skin=p['skin'],hairColour=p.get('hair','#15100e'),blades=len(bp),lash=len(lq)*3,eyes=e,k=round(float(k),5),brow=lm(0,8.42),nostril=lm(.15,7.8,1.3),tip=lm(0,7.82,1.5),lobe=loc(C[np.argmin(np.abs(R-np.array([.80,7.76,.52])).sum(1))]).round(4).tolist(),earTop=loc(C[np.argmin(np.abs(R-np.array([.80,8.22,.5])).sum(1))]).round(4).tolist(),top=round(float(hh),4),half=round(float(loc(C)[:,0][R[:,1]>8.5].max()),4),front=round(float(loc(C)[:,2][R[:,1]>8.6].max()),4),back=round(float(loc(C)[:,2][R[:,1]>8.2].min()),4),neck=[round(float(np.abs(loc(C)[:,0][(R[:,1]>6.6)&(R[:,1]<6.8)]).max()),4)])
        print(n,len(b)//1024,'KB',len(bp)//3,'blades',flush=True)
    json.dump(meta,open(mpath,'w'))
if __name__=='__main__':main()
