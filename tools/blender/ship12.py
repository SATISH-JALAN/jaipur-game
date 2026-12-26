# Pictures for the twelve. Face at full size on top; the rest of the skin small underneath. The same move is made to the model's map in skinuv().
import numpy as np,sys,os,shutil
sys.path.insert(0,'scripts')
from PIL import Image,ImageDraw,ImageFilter
from cast import CAST,WEAR
O='C:/projects/tests/jaipur/assets/bodies/';W='work/';FX=(.634,1.);FY=(.17,.86)
def normal(im,k):
    h=np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(.8)),np.float32)/255;dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;n=np.dstack([-dx,dy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True);return Image.fromarray(((n*.5+.5)*255).astype(np.uint8))
def pack(im):
    N=im.size[0];m=Image.new('RGB',(1024,2048));m.paste(im.crop((int(FX[0]*N),int(FY[0]*N),N,int(FY[1]*N))).resize((1024,1414),Image.LANCZOS),(0,0));m.paste(im.resize((1024,634),Image.LANCZOS),(0,1414));return m
for k in sys.argv[1:] or CAST:
    pack(Image.open(W+k+'_skin2.png').convert('RGB')).resize((768,1536),Image.LANCZOS).save(O+k+'_skin.jpg',quality=88);pack(normal(Image.open(W+k+'_bump.png'),2.2)).resize((512,1024),Image.LANCZOS).save(O+k+'_skin_n.jpg',quality=84)
    for g,o in WEAR[k].items():
        if g=='suit':continue
        Image.open(f'{W}{k}_{g}.png').save(f'{O}{k}_{g}.jpg',quality=86)
        if o['b']:Image.open(f'{W}{k}_{g}_b.png').resize((256,256),Image.LANCZOS).save(f'{O}{k}_{g}_edge.jpg',quality=86)
    if os.path.exists(W+'out/'+k+'.glb'):shutil.copy(W+'out/'+k+'.glb',O)
# one crumpled-cotton relief for every garment: long soft folds, short creases, and the thread itself
n='cotton_n.jpg'
if not os.path.exists(O+n):
    N=512;r=np.random.default_rng(5);y,x=np.mgrid[0:N,0:N]/N*2*np.pi;h=np.zeros((N,N))
    for _ in range(46):
        a,b=r.integers(-9,10),r.integers(-5,6);f=np.hypot(a,b)+.1;h+=np.abs(np.sin(a*x+b*y+r.random()*6.28+.6*np.sin(b*x-a*y)))*1.5/f
    h=(h-h.min())/np.ptp(h);t=.5+.25*np.sin(x*128)*np.cos(y*128);n1=normal(Image.fromarray(((h*.9+t*.1)*255).astype(np.uint8)),3.2);n1.save(O+n,quality=90)
print(sum(os.path.getsize(O+f) for f in os.listdir(O))//1024,'KB total')
