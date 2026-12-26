# Fabrics: printed on the free shirt pattern pieces, or tiled for the garments I drape.
import sys,math,numpy as np
from PIL import Image,ImageDraw,ImageFilter
D=sys.argv[1];rng=np.random.default_rng(3)
hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
def tile(N,n,draw,ss=2):
    t=Image.new('RGBA',(N*ss,N*ss));d=ImageDraw.Draw(t);draw(d,N*ss);return np.asarray(t.resize((N,N),Image.LANCZOS),np.float32)/255
def flower(d,x,y,r,c1,c2,leaf=None):
    if leaf:
        d.line([(x,y),(x,y+r*2.5)],fill=leaf,width=max(1,int(r*.22)))
        for s in(-1,1):d.ellipse([x+s*r*.75-r*.5,y+r*1.5-r*.28,x+s*r*.75+r*.5,y+r*1.5+r*.28],fill=leaf)
    for i in range(6):
        a=i/6*math.tau;d.ellipse([x+math.cos(a)*r*.72-r*.42,y+math.sin(a)*r*.72-r*.42,x+math.cos(a)*r*.72+r*.42,y+math.sin(a)*r*.72+r*.42],fill=c1)
    d.ellipse([x-r*.36,y-r*.36,x+r*.36,y+r*.36],fill=c2)
def weave(N,s=1):
    y,x=np.mgrid[0:N,0:N];return .5+.25*np.sin(x*math.pi/2)*np.cos(y*math.pi/2)+.25*np.asarray(Image.fromarray((rng.random((N,N))*255).astype(np.uint8)).resize((N,N)).filter(ImageFilter.GaussianBlur(1)),np.float32)/255
# --- Arjun: shirt and trousers, on the MakeHuman pattern (CC0)
P=D+'/clothes/male_casualsuit03/male_casualsuit03_'
a=np.asarray(Image.open(P+'diffuse.png').convert('RGB'),np.float32)/255;ao=np.asarray(Image.open(P+'ao.png').convert('L'),np.float32)/255;N=2048;y,x=np.mgrid[0:N,0:N]
mk=Image.fromarray(((a.sum(2)>.02)*255).astype(np.uint8)).filter(ImageFilter.MinFilter(9))
for q in((556,585),(1316,585)):ImageDraw.floodfill(mk,q,128)
sh=np.asarray(Image.fromarray(((np.asarray(mk)==128)*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(21)))==0
L=a.mean(2);mu=.37;tr=np.clip((L-mu)*.55+1,.72,1.18)[...,None]*hx('#cdbf9f');red=np.clip((a[...,0]-a[...,2]*1.05)/.4,0,1)
def bt(d,S):
    for q in range(2):
        for i in range(2):flower(d,(i+.25+q*.5)*S/2,(q+.22)*S/2,S*.043,(226,233,232,255),(196,72,52,255),(150,186,196,255))
    for i in range(4):
        for j in range(4):
            if (i+j)%2==0:d.ellipse([(i+.5)*S/4-S*.006,(j+.5)*S/4-S*.006,(i+.5)*S/4+S*.006,(j+.5)*S/4+S*.006],fill=(160,190,200,255))
T=tile(128,0,bt,4);T=np.tile(T,(16,16,1));base=hx('#2c4f6e')*np.ones((N,N,1));pr=base*(1-T[...,3:])+T[...,:3]*T[...,3:]*.95
pr=pr*(.9+.2*weave(N)[...,None]);btn=((a.min(2)>.6)&sh)[...,None]
out=np.where(sh[...,None],np.where(btn,hx('#e8dcc0'),pr),tr)*(.62+.38*np.clip(ao+ (ao<.02)*1,0,1)[...,None])
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save('work/arjun_suit.png')
Image.open(P+'normal.png').convert('RGB').resize((2048,2048),Image.LANCZOS).save('work/arjun_suit_n.png')
# --- Diya
G=(222,176,84,255);G2=(248,222,150,255)
def sv(n,bg,dr,N=512,ss=3,k=1):
    t=tile(N,0,dr,ss);o=hx(bg)*np.ones((N,N,1));o=o*(1-t[...,3:])+t[...,:3]*t[...,3:];o*=(.88+.24*weave(N)[...,None]);Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(f'work/{n}.png')
sv('choli','#14503c',lambda d,S:[flower(d,(i+.25+q*.5)*S/3%S,(q/2+j+.25)*S/3,S*.03,G,G2,(180,140,60,255)) for i in range(3) for j in range(3) for q in(0,1)])
def bandh(d,S):
    for i in range(16):
        for j in range(16):
            x,y=(i+.5)*S/16,(j+.5)*S/16;u,v=i%8-3.5,j%8-3.5;r=math.hypot(u,v)
            if abs(r-3)<.55 or r<1.2:
                e=S*.0105;d.ellipse([x-e,y-e,x+e,y+e],fill=(250,214,120,255));d.ellipse([x-e*.35,y-e*.35,x+e*.35,y+e*.35],fill=(160,28,30,255))
sv('lehenga','#a31f24',bandh)
def border(d,S):
    d.rectangle([0,0,S,S],fill=(24,48,92,255))
    for y0,h in((.02,.05),(.30,.03),(.66,.03),(.90,.08)):d.rectangle([0,S*y0,S,S*(y0+h)],fill=G)
    for i in range(6):
        x=(i+.5)*S/6;flower(d,x,S*.49,S*.05,G,(196,40,50,255));d.polygon([(x-S*.075,S*.29),(x+S*.075,S*.29),(x,S*.1)],fill=(196,60,40,255));d.polygon([(x-S*.075,S*.7),(x+S*.075,S*.7),(x,S*.87)],fill=(214,150,50,255))
    for i in range(48):d.ellipse([(i+.5)*S/48-S*.006,S*.94-S*.006,(i+.5)*S/48+S*.006,S*.94+S*.006],fill=(120,70,20,255))
sv('border','#18305c',border)
sv('dupatta','#d98a1e',lambda d,S:[flower(d,(i+.25+q*.5)*S/4%S,(q/2+j+.25)*S/4,S*.017,(250,232,180,255),(180,40,40,255)) for i in range(4) for j in range(4) for q in(0,1)])
# where the shirt is, where its print is, and its shading: lets the game dye it
Image.fromarray((np.dstack([sh*1.,T[...,3]*sh*(1-btn[...,0]),np.clip(ao+(ao<.02)*1,0,1)*.38+.62])*255).astype(np.uint8)).save('work/suit_mask.png')
