# Paint the scalp dark under the hair, and stubble on a jaw.
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
k=sys.argv[1];z=np.load(f'work/{k}_uv.npz');P,F,U=z['P'],z['F'],z['U'];N=2048;rng=np.random.default_rng(1)
w=np.zeros(len(P));w[z['scalp']]=1;top=P[z['scalp']][:,2].max();lip=set(z['lips'].tolist());m=np.zeros(len(P))
if k=='arjun':
    y0=P[:,1].min();x,y,h=P[:,0],P[:,1],top-P[:,2];hd=h<.27;m=np.where(hd&(h>.135)&(y<.0)&(y>-.2),1,0)*np.clip((h-.135)/.02,0,1)*np.clip((.245-h)/.03,0,1)
    ck=np.clip((h-(.165-np.clip((np.abs(x)-.045)/.03,0,1)*.05))/.02,0,1);m=m*np.maximum(ck,(np.abs(x)<.032)*(h>.142)*.9);m[list(lip)]=0;m[z['ears']]=0
def ras(a,bl):
    im=Image.new('F',(N,N),0);d=ImageDraw.Draw(im)
    for f,u in zip(F,U):
        s=a[f]
        if s.max()>0:
            n=6
            q=[(p[0]*N,(1-p[1])*N) for p in u];d.polygon(q,fill=float(s.mean()))
    return np.asarray(im.convert('F').resize((512,512),Image.BILINEAR).filter(ImageFilter.GaussianBlur(bl)).resize((N,N),Image.BICUBIC))if False else np.asarray(Image.fromarray((np.asarray(im)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(bl)),np.float32)/255
a=np.asarray(Image.open(f'work/{k}_skin.png'),np.float32)/255
n1=np.asarray(Image.fromarray((rng.random((N,N))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)),np.float32)/255;n1=(n1-n1.mean())/n1.std()
s=ras(w,14)[...,None];e=np.clip((s+n1[...,None]*.1-.42)/.3,0,1);a=a*(1-e*.88)+np.array([.055,.04,.032])*e*.88
b=ras(m,12)[...,None];dots=np.clip((n1[...,None]-.2)/2.2,0,1);a=a*(1-b*(.24+.34*dots)*np.array([.92,.96,1.0]))
Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'work/{k}_skin2.png')
