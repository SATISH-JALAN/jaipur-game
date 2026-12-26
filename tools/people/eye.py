"""Dark brown iris from MakeHuman's CC0 eye texture. python eye.py OUT"""
import sys,os,numpy as np;from PIL import Image
e=Image.open(os.environ.get('MH_DATA',os.path.join(os.path.dirname(os.path.abspath(__file__)),'makehuman-data'))+'/eyes__materials__brown_eye.png').convert('RGB');s=1024/400;cx,cy,r=117*s,284*s,112*s
a=np.asarray(e.crop((int(cx-r),int(cy-r),int(cx+r),int(cy+r))).resize((256,256),3)).astype(float)/255
y,x=np.mgrid[0:256,0:256];d=np.hypot(x-127.5,y-127.5)/128;iris=np.clip((.43-d)/.03,0,1)[...,None];a=a*(1-iris)+iris*a.mean(2,keepdims=True)*np.array([1.75,1.0,.62])
a*=(1-.45*np.clip((.35-y/256)/.35,0,1))[...,None]*(1-.35*np.clip((d-.55)/.45,0,1))[...,None];Image.fromarray((a.clip(0,1)*255).astype('uint8')).save(sys.argv[1]+'/eye.jpg',quality=92)
