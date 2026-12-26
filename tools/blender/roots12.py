# paint scalp in the hair's own colour, and stubble on a jaw
import sys,numpy as np
sys.path.insert(0,'scripts')
from PIL import Image,ImageDraw,ImageFilter
from cast import CAST
N=2048;hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
for k in sys.argv[1:] or CAST:
    C=CAST[k];z=np.load(f'work/{k}_uv.npz');P,F,U=z['P'],z['F'],z['U'];rng=np.random.default_rng(1);w=np.zeros(len(P));w[z['scalp']]=1;m=z['jaw']*C.get('stubble',.4 if 'beard' in C else 0)
    def ras(a,bl):
        im=Image.new('F',(N,N),0);d=ImageDraw.Draw(im)
        for f,u in zip(F,U):
            s=a[f]
            if s.max()>0:d.polygon([(p[0]*N,(1-p[1])*N) for p in u],fill=float(s.mean()))
        return (np.asarray(Image.fromarray((np.asarray(im)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(bl)),np.float32)/255)[...,None]
    a=np.asarray(Image.open(f'work/{k}_skin.png'),np.float32)/255;n=np.asarray(Image.fromarray((rng.random((N,N))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)),np.float32)/255;n=((n-n.mean())/n.std())[...,None]
    e=np.clip((ras(w,14)+n*.1-.42)/.3,0,1)*(.88 if C['style']!='none' else .5);a=a*(1-e)+np.minimum(hx(C['hair'])*.62,.3)*e
    if m.max()>0:
        b=ras(m,12);dots=np.clip((n-.2)/2.2,0,1);grey=sum(hx(C['hair']))>.9;a=a*(1-b*(.3+.42*dots)*np.array([.92,.96,1.]))
        if grey:a=a+b*np.clip((n-1.1)/1.5,0,1)*.35
    Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'work/{k}_skin2.png')
