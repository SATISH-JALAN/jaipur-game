# photographic skin for the eight crowd faces: keep the painted brows, lids, moustaches and hair, change the rest
import numpy as np
from PIL import Image,ImageFilter
D='home/extensions/.user/user_default/mpfb/data/skins/';lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,1)**(1/2.4)-.055)
src={}
for s,n in(('m','male'),('f','female')):
    for i,d in enumerate(('young','middleage','old')):a=lin(np.asarray(Image.open(f'{D}{d}_caucasian_{n}/{d}_lightskinned_{n}_diffuse.png').convert('RGB').resize((2048,2048)),np.float32)/255);src[s,i]=np.clip(a/np.median(a[300:1500:7,300:1700:7].reshape(-1,3),0),0,3)
old=np.asarray(Image.open('work/crowd_old.jpg').convert('RGB'),np.float32)/255;K=lin(np.array([0xa8,0x6f,0x4a])/255)
AGE=[('f',(1,0,0)),('f',(.3,.7,0)),('f',(0,.3,.7)),('f',(1,0,0)),('m',(1,0,0)),('m',(.2,.8,0)),('m',(0,.2,.8)),('m',(.7,.3,0))]
def warp(im,ax,bx,ay,by):return np.asarray(Image.fromarray(im).transform((512,1024),Image.AFFINE,(1/ax,0,-bx/ax,0,1/ay,-by/ay),Image.BICUBIC))
g=lambda a:np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)),np.float32)
def edge(a):
    a=g(a);return np.hypot(np.gradient(a,axis=0),np.gradient(a,axis=1))
best=(-1,);t=edge(old[:1024,1024:1536].mean(2));wd=(slice(330,580),slice(215,440));base=(np.clip(srgb(src['f',2].mean(2)*.35),0,1)*255).astype(np.uint8)
p=[.743,283-1716*.743,.658,263-768*.658]
for step in(8,4,2,1):
    for _ in range(3):
        for i,d in((1,step),(3,step),(0,step*.004),(2,step*.004)):
            for s in(-2,-1,1,2):
                q=list(p);q[i]+=d*s
                if i in(0,2):c=1770 if i==0 else 1056;q[i+1]-=d*s*c
                e=edge(warp(base,*q).astype(np.float32)/255);v=np.corrcoef(e[wd].ravel(),t[wd].ravel())[0,1]
                if v>best[0]:best=(v,q)
        p=list(best[1])
print('FIT',best)
out=np.zeros_like(old)
for i,(s,w) in enumerate(AGE):
    y,x=i//4*1024,i%4*512;o=old[y:y+1024,x:x+512];r=sum(a*src[s,j] for j,a in enumerate(w) if a);R=np.dstack([warp(r[...,c],*p) for c in range(3)]);R=np.clip(np.nan_to_num(R,nan=1.),0,3);lum=R.mean(2,keepdims=True);n=srgb(np.clip(K*(lum+(R-lum)*.8)**1.1,0,1))
    # the photographs have a shaved scalp: there, and outside the head, the old sheet stays
    L=o.mean(2);sk=srgb(K).mean();Y,X=np.mgrid[0:1024,0:512];keep=np.clip((sk*.74-L)/(sk*.22),0,1);grey=(np.ptp(o,2)<.05)*1.;keep=np.maximum(keep,grey);keep=np.asarray(Image.fromarray((keep*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)),np.float32)/255
    lips=(o[...,0]-o[...,1]>.24)&(X>340);keep=np.where(lips&(L>.12),0,keep)
    face=np.clip((X-185)/40,0,1)*np.clip((480-X)/30,0,1)*np.clip((Y-215)/30,0,1)*np.clip((690-Y)/30,0,1)*(1-keep)
    flat=srgb(K)*(.55+.45*np.clip(L/np.median(L[(L>.4*sk)]),0,1.4))[...,None];b=np.where((keep>.5)[...,None],o,o*.25+flat*.75);f=face[...,None];out[y:y+1024,x:x+512]=b*(1-f)+n*f
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save('C:/projects/tests/jaipur/assets/people/crowd.jpg',quality=88);Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).resize((1200,1200)).save('work/c.jpg')
