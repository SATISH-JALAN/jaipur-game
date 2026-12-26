# one tiling picture per garment
import sys,math,numpy as np
sys.path.insert(0,'scripts')
from PIL import Image,ImageDraw,ImageFilter
from cast import CAST,WEAR
rng=np.random.default_rng(3);hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]);rgb=lambda h,k=1:tuple(int(int(h[i:i+2],16)*k) for i in(1,3,5))+(255,)
def fl(d,x,y,r,a,b,leaf):
    d.line([(x,y),(x,y+r*2.5)],fill=leaf,width=max(1,int(r*.22)));[d.ellipse([x+s*r*.75-r*.5,y+r*1.22,x+s*r*.75+r*.5,y+r*1.78],fill=leaf) for s in(-1,1)]
    for i in range(6):t=i/6*math.tau;d.ellipse([x+math.cos(t)*r*.72-r*.42,y+math.sin(t)*r*.72-r*.42,x+math.cos(t)*r*.72+r*.42,y+math.sin(t)*r*.72+r*.42],fill=a)
    d.ellipse([x-r*.34,y-r*.34,x+r*.34,y+r*.34],fill=b)
def draw(d,S,c,m,p):
    M=rgb(m);D=rgb(m,.62)
    if p=='buti':
        for i in range(3):
            for j in range(3):
                for q in(0,1):fl(d,(i+.25+q*.5)*S/3%S,(q/2+j+.18)*S/3,S*.026,M,rgb(c),D)
    elif p=='bandhani':
        for i in range(16):
            for j in range(16):
                u,v=i%8-3.5,j%8-3.5;r=math.hypot(u,v)
                if abs(r-3)<.55 or r<1.2:x,y,e=(i+.5)*S/16,(j+.5)*S/16,S*.0105;d.ellipse([x-e,y-e,x+e,y+e],fill=M);d.ellipse([x-e*.35,y-e*.35,x+e*.35,y+e*.35],fill=rgb(c,.6))
    elif p=='stripe':
        for i in range(12):d.rectangle([(i+.4)*S/12,0,(i+(.55 if i%3 else .8))*S/12,S],fill=M if i%3==0 else D)
    elif p=='brocade':
        for i in range(6):
            for j in range(6):
                x,y=(i+(j%2)/2+.25)*S/6%S,(j+.5)*S/6;r=S*.05;d.polygon([(x,y-r*1.5),(x+r*1.5,y),(x,y+r*1.5),(x-r*1.5,y)],outline=D,width=max(1,S//300));fl(d,x,y,r*.42,M,rgb(c),D)
def border(d,S,b):
    A,B=rgb('#d9ab50'),rgb('#f6dd98');d.rectangle([0,0,S,S],fill=rgb(b))
    for y0,h in((.03,.06),(.3,.03),(.66,.03),(.88,.09)):d.rectangle([0,S*y0,S,S*(y0+h)],fill=A)
    for i in range(6):
        x=(i+.5)*S/6;fl(d,x,S*.47,S*.045,B,rgb(b,.6),A);d.polygon([(x-S*.07,S*.29),(x+S*.07,S*.29),(x,S*.12)],fill=A);d.polygon([(x-S*.07,S*.7),(x+S*.07,S*.7),(x,S*.85)],fill=A)
def save(n,c,f,N=512,ss=3):
    t=Image.new('RGBA',(N*ss,N*ss));f(ImageDraw.Draw(t),N*ss);t=np.asarray(t.resize((N,N),Image.LANCZOS),np.float32)/255;y,x=np.mgrid[0:N,0:N]
    wv=.5+.25*np.sin(x*math.pi/2)*np.cos(y*math.pi/2)+.5*(np.asarray(Image.fromarray((rng.random((N,N))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)),np.float32)/255-.5)
    slub=np.asarray(Image.fromarray((rng.random((N,N))*255).astype(np.uint8)).resize((N,N*8)).crop((0,0,N,N)).filter(ImageFilter.GaussianBlur(1.2)),np.float32)/255-.5
    o=hx(c)*np.ones((N,N,1));o=o*(1-t[...,3:])+t[...,:3]*t[...,3:];o*=(.9+.2*wv+.1*slub)[...,None];Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(f'work/{n}.png')
for k in sys.argv[1:] or WEAR:
    for g,o in WEAR[k].items():
        save(f'{k}_{g}',o['c'],(lambda d,S,o=o:draw(d,S,o['c'],o['m'],o['p'])) if o['m'] else (lambda d,S:0))
        if o['b']:save(f'{k}_{g}_b',o['b'],lambda d,S,o=o:border(d,S,o['b']))
