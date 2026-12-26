# Write the pictures the game loads. Skin under clothes is painted flat: nobody will see it.
import numpy as np,sys
from PIL import Image,ImageDraw,ImageFilter
O='C:/projects/tests/jaipur/assets/bodies/';W='work/'
def normal(im,k):
    h=np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(.8)),np.float32)/255;dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;n=np.dstack([-dx,dy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);return Image.fromarray(((n*.5+.5)*255).astype(np.uint8))
for k in('arjun','diya'):
    z=np.load(W+k+'_uv.npz');g=set(np.load(W+k+'_gone.npy').tolist());im=Image.open(W+k+'_skin2.png').convert('RGB');N=2048;m=Image.new('L',(N,N));d=ImageDraw.Draw(m)
    for f,u in zip(z['F'],z['U']):
        if all(int(i) in g for i in f):d.polygon([(p[0]*N,(1-p[1])*N) for p in u],fill=255)
    a=np.asarray(im);flat=Image.new('RGB',(N,N),tuple(int(x) for x in np.median(a[300:1500:9,300:1700:9].reshape(-1,3),0)));im.paste(flat,(0,0),m);im.save(O+k+'_skin.jpg',quality=88);normal(Image.open(W+k+'_bump.png'),2.2).save(O+k+'_skin_n.jpg',quality=86)
Image.open(W+'arjun_suit.png').save(O+'arjun_suit.jpg',quality=88);Image.open(W+'arjun_suit_n.png').resize((1024,1024),Image.LANCZOS).save(O+'arjun_suit_n.jpg',quality=88);Image.open(W+'suit_mask.png').resize((1024,1024),Image.LANCZOS).save(O+'arjun_suit_m.png')
for n in('choli','lehenga','border','dupatta'):Image.open(W+n+'.png').save(O+n+'.jpg',quality=88);normal(Image.open(W+n+'.png'),1.1).save(O+n+'_n.jpg',quality=84)
Image.open(W+'strands.png').save(O+'strands.png',optimize=True)
D='home/extensions/.user/user_default/mpfb/data/eyes/materials/brown_eye.png';Image.open(D).convert('RGBA').resize((512,512),Image.LANCZOS).save(O+'eye.png')
import shutil,os
for f in('arjun.glb','diya.glb','moves.bin','moves.json'):shutil.copy(W+'out/'+f,O+f)
print({f:os.path.getsize(O+f)//1024 for f in sorted(os.listdir(O))})
