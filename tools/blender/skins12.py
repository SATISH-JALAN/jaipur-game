import sys,numpy as np
sys.path.insert(0,'scripts')
from PIL import Image,ImageFilter
from cast import CAST
D='home/extensions/.user/user_default/mpfb/data/skins/'
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)
hx=lambda h:lin(np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]))
src={}
for s,n in(('m','male'),('f','female')):
    for i,(d,f) in enumerate((('young','young'),('middleage','middleage'),('old','old'))):
        im=Image.open(f'{D}{d}_caucasian_{n}/{f}_lightskinned_{n}_diffuse.png').convert('RGB').resize((2048,2048));a=lin(np.asarray(im,np.float32)/255).astype(np.float32);m=np.median(a[300:1500:7,300:1700:7].reshape(-1,3),0);src[s,i]=np.clip(a/m,0,3)
for k in sys.argv[1:] or CAST:
    c=CAST[k];r=sum(w*src[c['sex'],i] for i,w in enumerate(c['sk']) if w);lum=r.mean(2,keepdims=True);out=hx(c['skin'])*(lum+(r-lum)*.8)**1.13;Image.fromarray((srgb(np.clip(out,0,1))*255).astype(np.uint8)).save(f'work/{k}_skin.png')
    L=Image.fromarray((np.clip(srgb(np.clip(r*.6,0,1)).mean(2),0,1)*255).astype(np.uint8));h=np.asarray(L,np.float32)-np.asarray(L.filter(ImageFilter.GaussianBlur(9)),np.float32);Image.fromarray(np.clip(h*3+128,0,255).astype(np.uint8)).save(f'work/{k}_bump.png');print(k,end=' ')
