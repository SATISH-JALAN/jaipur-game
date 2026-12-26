"""Second step after crowd.py: paints moustaches, beards and fuller brows onto the crowd sheet. python groom.py OUT"""
import sys;from bake import *
W0,H0=512,1024;p=OUT+'/crowd.jpg';im=np.asarray(Image.open(p)).astype(float)/255;im=im.copy()
st=gf(np.random.default_rng(4).normal(size=(AH,AW)),(1.0,3.2));st/=st.std()          # hairs lie along the lip
LOOK=[(5,'#2a211d',1.2,0),(6,'#a39d95',1.25,.42),(7,'#17110e',.9,1.)]
rs=lambda m:np.asarray(Image.fromarray(m.astype('float32')).resize((W0,H0),3))
for i in range(8):
    x,y=(i%4)*W0,(i//4)*H0;w=i<4;b,_=browmask(X,Y,w);b=gf(b*front*(Z>1),1.2);m=b*(.5 if w else .62);c=hexc('#5a504a' if i==2 else '#77706a' if i==6 else '#17110e');t=im[y:y+H0,x:x+W0]
    k=np.clip(rs(m*(.85+.2*st)),0,1)[...,None];t[:]=t*(1-k)+c*k
    HC=['#17100d','#211814','#8f8983','#17100d','#14100e','#2a2320','#a39d95','#14100e'][i];H=ss(-.02,.1,hairline(X,Y,Z,w))*(1-EAR);sb=sideburn(X,Y,Z);sh=(.72+.1*np.clip(rs(st),-1,1))[...,None]
    if not w:bl=np.stack([gf(t[...,c],14) for c in range(3)],-1);k=np.clip(rs(gf((sb>.05).astype(float),9)),0,1)[...,None]*.8;t[:]=t*(1-k)+bl*k       # soften the sideburn's edge
    k=np.clip(rs(gf(H.astype(float),1.5)),0,1)[...,None]*.85;t[:]=t*(1-k)+hexc(HC)*sh*k
    if i==4:       # the youngest face is clean-shaven: boys use it too
        q=np.maximum(beardmask(X,Y,Z),tachemask(X,Y,.6)*(Z>1.2)).astype(float);q=gf(np.clip(gf(q,5)*1.6,0,1),3)*(1-LIP);k=np.clip(rs(q),0,1)[...,None]*.86;t[:]=t*(1-k)+np.array([.72,.49,.345])*(1+.02*rs(st))[...,None]*k
    for j,h,s,bd in LOOK:
        if j!=i:continue
        q=tachemask(X,Y,min(s,1.2))*(Z>1.2);q=np.maximum(q,0)
        if bd:q=np.maximum(q,beardmask(X,Y,Z)*bd)
        q=gf(q.astype(float),1.6)*(1-LIP*.9)*np.clip(.78+.24*st,0,1)*(.75 if s<.6 else .97);k=np.clip(rs(q),0,1)[...,None];sh=(.8+.28*np.clip(rs(st),-1,1.5))[...,None];t[:]=t*(1-k)+hexc(h)*sh*k
Image.fromarray((np.clip(im,0,1)*255).astype('uint8')).save(p,quality=86,subsampling=0);print('groomed')
