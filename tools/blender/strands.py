# The picture every hair card uses: 4 locks side by side, root at the top, thinning to separate tips.
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
S=2048;rng=np.random.default_rng(4);col=np.zeros((S,S),np.float32);al=Image.new('L',(S,S),0);co=Image.new('L',(S,S),90);da=ImageDraw.Draw(al);dc=ImageDraw.Draw(co)
W=S//4
for c,(n,wv,sp) in enumerate([(230,8,.50),(170,14,.62),(110,18,.8),(60,22,1)]):
    for i in range(n):
        x0=W*(.5+(rng.random()-.5)*.86);tip=S*(1-abs(rng.normal(0,.16+.2*(abs(x0/W-.5)*2)**2)));tip=max(S*.35,min(S-2,tip));ph=rng.random()*6.28;am=wv*rng.random();x1=W/2+(x0-W/2)*(.55+.35*rng.random())+rng.normal(0,W*.05)
        P=[]
        for t in np.linspace(0,1,40):P.append((c*W+np.clip(x0+(x1-x0)*t**1.6+am*np.sin(t*5+ph)*t,3,W-4),t*tip))
        v=int(np.clip(rng.normal(150,46),45,255))
        for j in range(39):
            w=max(1,int(round((5.2 if c<2 else 4.4)*(1-.75*(j/39)**2))));da.line([P[j],P[j+1]],fill=255,width=w);dc.line([P[j],P[j+1]],fill=int(v*(.72+.28*min(1,j/9))),width=w)
bg=co.filter(ImageFilter.GaussianBlur(14));a=np.asarray(al);k=np.where(a>0,np.asarray(co),np.asarray(bg)).astype(np.uint8)
im=Image.merge('RGBA',[Image.fromarray(k)]*3+[al]).resize((1024,1024),Image.LANCZOS);im.save('work/strands.png')
