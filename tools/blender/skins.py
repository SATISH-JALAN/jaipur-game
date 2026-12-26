# Tone the CC0 skins to Rajasthani complexions, keeping their pores, veins and creases.
import sys,numpy as np
from PIL import Image,ImageFilter
D,O=sys.argv[1:3]
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)
hx=lambda h:lin(np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]))
S=dict(arjun=('young_caucasian_male/young_lightskinned_male_diffuse.png','#8f5c3c',1.14),diya=('young_caucasian_female/young_lightskinned_female_diffuse.png','#a87048',1.12))
for k,(f,c,g) in S.items():
    im=Image.open(f'{D}/skins/{f}').convert('RGB');a=lin(np.asarray(im,np.float32)/255)
    m=np.median(a[300:1500:7,300:1700:7].reshape(-1,3),0);r=np.clip(a/m,0,3)
    lum=r.mean(2,keepdims=True);out=hx(c)*(lum+(r-lum)*.8)**g
    q=(srgb(np.clip(out,0,1))*255).astype(np.uint8);Image.fromarray(q).save(f'{O}/{k}_skin.png')
    # fine relief from the photograph: what is darker than its surroundings is a pore or a crease
    L=im.convert('L');h=np.asarray(L,np.float32)-np.asarray(L.filter(ImageFilter.GaussianBlur(9)),np.float32);h=np.clip(h*3+128,0,255);Image.fromarray(h.astype(np.uint8)).save(f'{O}/{k}_bump.png');print(k,m)
