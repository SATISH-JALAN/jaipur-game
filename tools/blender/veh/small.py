"""Three wheelers and two wheelers."""
import kit;from kit import *;from cars import tub,house,wire,steel,alloy,wiper
CANVAS=15
def warp(o,f):
    me=o.data
    for v in me.vertices:v.co=Vector(f(*v.co))
    me.update();mark(o);return o
def shell(P,w,t,m,n=None,bow=0,keep=True):
    """Curved sheet: a line in x,y (dense enough) given width along z and a thickness. w may change along it."""
    P=crom(P,4 if kit.Q else 2);N=len(P);k=n or(9 if kit.Q else 5);R=[]
    for i,p in enumerate(P):
        d=P[min(N-1,i+1)]-P[max(0,i-1)];d/=np.linalg.norm(d);q=np.array([-d[1],d[0]]);W=w(i/(N-1)) if callable(w) else w;zs=np.linspace(-1,1,k)
        a=[(*(p+q*(bow*(1-z*z))),z*W) for z in zs];b=[(*(p+q*(bow*(1-z*z)-t)),z*W) for z in zs[::-1]];R.append(a+b)
    return loft(R,m,keep=keep)
def guard(cx,cy,r,a0,a1,w,m,bow=.03,t=.004):
    """Mudguard over a wheel, angles in degrees from straight ahead."""
    return shell([(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,9 if kit.Q else 5)][::-1],w,t,m,bow=bow)
def glasspane(P,frame,x,tilt,m=None,r=.02,bow=.05):
    """Upright pane, outline in (z,y), leaning back by tilt, with a round frame."""
    f=lambda z,y:(x-(y-P[0][1])*tilt+bow*(1-(z/.6)**2),y,z);q=rnd(P,.05);zs=[p[0] for p in q];n=len(q);c=(sum(zs)/n,sum(p[1] for p in q)/n);R=[[f(c[0]+(p[0]-c[0])*t,c[1]+(p[1]-c[1])*t) for p in q] for t in(1,.66,.33,.03)]
    loft(R,m or mat('#0d1513',GLASS),caps=False)
    if frame:tube([f(*p) for p in q][::2 if kit.Q else 1],r,frame,8 if kit.Q else 4,closed=True,step=2 if kit.Q else 1)
    return f
def lampset(x,y,r,ring=None,d=1,z=0):bowl((x,y,z),r*.96,d,r*.7);lens((x+.004*d,y,z),r,d,r*.22);lampring((x+.004*d,y,z),r,ring,d,r*.14)
def bars(x,y,w,h=.0,back=.1,m=None,grip=True):
    m=m or mat('#c9ced2',CHROME);tube([(x,y,0),(x,y+h,w*.35),(x-back*.4,y+h,w*.7),(x-back,y+h,w)],.011,m);tube([(x,y,0),(x,y+h,-w*.35),(x-back*.4,y+h,-w*.7),(x-back,y+h,-w)],.011,m)
    if grip:
        for s in(-1,1):tube([(x-back*.75,y+h,s*(w-.12)),(x-back*1.06,y+h,s*(w+.02))],.0165,mat('#111112',MATTE),10);tube([(x-back*.35,y+h-.004,s*(w-.15)),(x+.0,y+h-.012,s*(w-.08)),(x-back*.5+.035,y+h-.012,s*(w+.01))],.0055,mat('#b9bec2',CHROME),6)
def stalk(x,y,z,s,h=.2,r=.055,out=.05):
    tube([(x,y,z),(x+.01,y+h*.6,z+s*out*.5),(x,y+h,z+s*out)],.0055,mat('#1a1a1b',PLASTIC),6);o=ball((x,y+h+r*.5,z+s*out),(.018,r*.85,r*1.25),mat('#1a1a1b',PLASTIC),16 if kit.Q else 7);q=[(z+s*out+r*1.1*math.cos(t),y+h+r*.5+r*.72*math.sin(t)) for t in np.linspace(0,2*pi,18 if kit.Q else 7,endpoint=False)];prism(q,'x',x-.021,x-.014,mat('#b9c6cc',CHROME),True)
def auto():
    G=mat('#ffffff',PAINT);H=mat('#ffffff',CANVAS);bk=BLK();dk=mat('#1b1b1c',PLASTIC);ch=mat('#cdd2d6',CHROME);red=mat('#6a1f1d',MATTE)
    # nose shell, hollow behind
    cp=[(0,0),(.62,0),(.86,.01),(.96,.08),(1,.3),(1,.55),(.985,.75),(.95,.88),(.88,.96),(.78,1)]
    N=dict(x0=.42,x1=1.40,R0=.02,R1=.50,n0=8,n1=2.2,y0=.6,y1=.74,c0=0,c1=.62,belt=[(.4,1.0),(.8,1.03),(1.0,1.03),(1.4,.99)],wide=[(.4,.60),(.8,.585),(1.05,.52),(1.4,.46)],sill=[(.4,.30),(.95,.32),(1.4,.46)],crown=.02,cp=cp)
    T=tub(N,G);src=dup(T);cut(T,prism(rnd([(.2,-.52),(.2,.52),(.80,.50),(1.02,.36),(1.06,0),(1.02,-.36),(.80,-.50)],.08),'y',.37,1.4,mat('#1d1c1b',MATTE)))
    cut(T,prism([(1.02+.30*math.cos(a),.24+.30*math.sin(a)) for a in np.linspace(0,2*pi,30,endpoint=False)],'z',-.11,.11,mat('#0a0a0b',MATTE)))
    seam(T,rnd([(-.27,.52),(-.30,.98),(.30,.98),(.27,.52)],.08),'x',1.0,2);tube([(hit(src,(3,.90,z),(-1,0,0)).x+.002,.90,z) for z in np.linspace(-.40,.40,9)],.009,ch,8,step=2)
    lampset(1.408,.765,.085);guard(1.02,.24,.285,-8,168,.062,G,.028)
    for s in(-1,1):
        h=hit(src,(3,.80,s*.33),(-1,0,0));lathe([(.045,-.02),(.047,.012),(.034,.024),(.0005,.028)],mat('#d9791a',AMBER),20 if kit.Q else 8,'x',(h.x-.002,.80,s*.33));tube([(1.02,.24,s*.075),(.96,.36,s*.085),(.93,.62,s*.08)],.017,bk,8);tube([(1.02,.24,s*.075),(.90,.27,s*.085)],.02,mat('#54585b',ALLOY),8)
    text('CNG',.055,(hit(src,(1.0,.66,3),(0,0,-1)).x,.62,hit(src,(1.0,.62,3),(0,0,-1)).z+.004),'+z',mat('#e9e6da',MATTE)) if False else None
    # floor, sills and running boards
    slab(1.55,.07,1.22,(-.18,.345,0),mat('#201f1e',MATTE),.02)
    for s in(-1,1):slab(1.05,.10,.05,(-.03,.345,s*.61),G,.02);slab(1.02,.012,.055,(-.03,.40,s*.605),mat('#8f9498',ALLOY),.004)
    for i in range(9 if kit.Q else 0):slab(.9,.006,.012,(0,.384,-.4+i*.1),mat('#0f0f10',MATTE),.002)
    # tail: engine bay with louvres
    E=dict(x0=-1.42,x1=-.42,R0=.16,R1=.03,n0=3.2,n1=8,y0=.68,y1=.6,c0=.10,c1=0,belt=[(-1.42,.99),(-.9,1.02),(-.4,.98)],wide=[(-1.42,.63),(-.9,.65),(-.4,.645)],sill=[(-1.42,.36),(-.9,.34),(-.4,.34)],crown=.012,cp=cp);B=tub(E,G);bs=dup(B)
    for s in(-1,1):cut(B,prism([(-.98+.292*math.cos(a),.24+.292*math.sin(a)) for a in np.linspace(0,2*pi,36,endpoint=False)],'z',s*.42,s*1,mat('#0a0a0b',MATTE)));guard(-.98,.24,.30,-12,192,.035,dk,.004).data.transform(Matrix.Translation((0,0,s*.63)))
    if kit.Q:
        for i in range(6):cut(B,prism(rnd([(-.25,.60+i*.032),(.25,.60+i*.032),(.25,.614+i*.032),(-.25,.614+i*.032)],.005),'x',-2,-1.33,mat('#060606',MATTE)))
        for s in(-1,1):
            for i in range(4):cut(B,prism(rnd([(-.80,.72+i*.035),(-.58,.72+i*.035),(-.58,.734+i*.035),(-.80,.734+i*.035)],.005),'z',s*.58,s*1,mat('#060606',MATTE)))
    seam(B,rnd([(-.34,.50),(-.34,.90),(.34,.90),(.34,.50)],.05),'x',-2,-1.30)
    patch(bs,[(-1.5,.925),(-.3,.925),(-.3,.955),(-1.5,.955)],'z',-2,2,mat('#d9ab1e',PAINTF),.0015) if kit.Q else 0
    for s in(-1,1):
        x=hit(bs,(-3,.74,s*.47),(1,0,0)).x;slab(.05,.20,.115,(x-.012,.74,s*.47),bk,.018);slab(.02,.085,.09,(x-.036,.785,s*.47),mat('#96141a',TAIL),.012);slab(.02,.06,.09,(x-.036,.70,s*.47),mat('#d9791a',AMBER),.012);slab(.012,.25,.17,(-1.24,.20,s*.53),mat('#141414',MATTE),.004)
    tube([(-1.40,.40,-.56),(-1.49,.41,-.50),(-1.50,.41,0),(-1.49,.41,.50),(-1.40,.40,.56)],.02,bk,10);plate(-1.445,.50,0,'-x','RJ14 PC 7263','#d9b21e');text('HORN  PLEASE',.062,(hit(bs,(-3,.955,0),(1,0,0)).x-.012,.955,0),'-x',mat('#efe9d6',MATTE)) if False else None
    # canvas: a shell over three hoops, sagging a little between them, open at the front and sides
    S=dict(yb=1.0,yt=1.85,xf=[(1.0,1.0),(1.72,.93)],xr=[(1.0,-1.385),(1.35,-1.35),(1.62,-1.22),(1.72,-1.10)],w=[(1.0,.648),(1.4,.65),(1.72,.615)],bf=.05,br=.035,rc=.13,rt=.13,ex=1.0,dome=.035,wf=.96,wr=.95);C=house(S,0,H,True);cut(C,house(S,.014,mat('#3b342b',MATTE),keep=False,low=.2));hoop=[-1.0,-.52,.22,.92]
    def sag(x,y,z):
        k=1
        for a,b in zip(hoop,hoop[1:]):
            if a<x<b:k=abs(math.cos((x-a)/(b-a)*pi))
        d=(1-k**1.0)*.013*min(1,max(0,(y-1.05)/.2));w=.0028*math.sin(x*41+y*17+z*9)*math.sin(y*23-z*13);return(x+(w if x<-1.1 else 0),y-(d+w if y>1.72 else 0),z-math.copysign((d+w if abs(z)>.55 and y<1.8 else 0),z))
    warp(C,sag);lip=mat('#2a241c',MATTE)
    cut(C,prism(rnd([(-.50,.9),(-.50,1.60),(-.42,1.665),(.84,1.665),(1.5,1.665),(1.5,.9)],[0,.10,.05,0,0,0]),'z',-2,2,lip));cut(C,prism([(-2,.9),(2,.9),(2,1.665),(-2,1.665)],'x',.45,3,lip));cut(C,prism(rnd([(-.30,1.27),(-.30,1.52),(.30,1.52),(.30,1.27)],.04),'x',-3,-1,lip));prism(rnd([(-.31,1.26),(-.31,1.53),(.31,1.53),(.31,1.26)],.04),'x',-1.352,-1.348,mat('#1a211f',GLASS),True)
    for s in(-1,1):cut(C,prism(rnd([(-1.05,1.24),(-.66,1.24),(-.66,1.52),(-.98,1.52)],.05),'z',s*.5,s*1,lip))
    if kit.Q:
        for y in(1.035,1.10):tube([(-.49,y,.655),(-1.18,y,.655),(-1.36,y,.56),(-1.395,y,0),(-1.36,y,-.56),(-1.18,y,-.655),(-.49,y,-.655)],.0035,lip,5,step=6)
        for i in range(9):ball((-1.40+.0*i,1.06,-.48+i*.12),.009,ch,8)
        for i in range(17):
            z=-.56+i*.07;c=['#a3242a','#e6dcc2','#236b4a','#d49a1c'][i%4];lathe([(.0005,-.05),(.012,-.045),(.007,-.012),(.0005,0)],mat(c,MATTE),7,'y',(.945-.05*(z/.6)**2+.03,1.655,z))
    # hoops and pillars
    for s in(-1,1):tube([(.90,1.0,s*.565),(.885,1.35,s*.59),(.87,1.67,s*.595)],.019,bk,10);tube([(-.505,.98,s*.635),(-.505,1.62,s*.635)],.016,bk,10);tube([(-.48,.90,s*.645),(.0,.90,s*.65),(.38,.90,s*.62),(.42,.84,s*.60)],.012,ch,10);tube([(-.45,1.655,s*.625),(.86,1.655,s*.60)],.012,bk,8)
    tube([(.90,1.655,-.60),(.935,1.66,0),(.90,1.655,.60)],.014,bk,8)
    f=glasspane([(-.54,1.045),(.54,1.045),(.56,1.64),(-.56,1.64)],bk,.955,.11,r=.016,bow=.055);tube([f(.02,1.06),f(-.10,1.20),f(-.22,1.36)],.0055,mat('#0b0b0c',PLASTIC),5);tube([f(-.08,1.26),f(-.34,1.44)],.006,mat('#070707',MATTE),5)
    p=f(0,1.585);slab(.004,.075,1.02,(p[0]+.004,1.60,0),mat('#1f6b3d',MATTE),.0015,(0,0,.11));text('JAIPUR  AUTO',.052,(p[0]+.0095,1.60,0),'+x',mat('#efe9d6',MATTE))
    for s in(-1,1):stalk(.93,1.10,s*.585,s,.17,.06,.10)
    # driver's place
    slab(.36,.11,.50,(.24,.665,0),red,.045);slab(.08,.26,.44,(.05,.86,0),red,.035,(0,0,.12));slab(.30,.22,.42,(.24,.50,0),dk,.03);slab(.16,.12,.92,(.98,.99,0),dk,.045);lathe([(.0005,.03),(.05,.03),(.056,.02),(.056,0)],mat('#d9ddd8',PLASTIC),20 if kit.Q else 8,'y',(.93,1.045,.0));tube([(.88,.40,0),(.80,.98,0)],.022,bk,10);bars(.80,.99,.29,.02,.13,bk);slab(.10,.15,.12,(.90,1.13,-.36),mat('#c9b54a',PLASTIC),.012);slab(.004,.05,.08,(.848,1.15,-.36),mat('#2a0a08',LIT),.001)
    # passengers' bench with rolled edge and seams
    slab(.50,.15,1.12,(-.30,.665,0),red,.055);slab(.13,.50,1.14,(-.60,.98,0),red,.05,(0,0,.14));slab(.42,.24,1.10,(-.33,.49,0),dk,.02)
    for z in(-.36,-.12,.12,.36):tube([(-.055,.70,z),(-.10,.743,z),(-.48,.743,z)],.0045,mat('#431210',MATTE),5) if kit.Q else 0
    tube([(-.98,.24,-.5),(-.98,.24,.5)],.025,bk,8);slab(.38,.22,.40,(-1.0,.36,0),mat('#3a3d3f',ALLOY),.04);tube([(-1.1,.27,.2),(-1.42,.25,.30)],.022,mat('#6b5a4a',ALLOY),8);drop(src);drop(bs)
def W_auto():steel(.24,.055,'#a9a59a','#8f9498',6,.6,.30)
def erick():
    P=mat('#ffffff',PAINT);R2=mat('#ffffff',PAINT2);ch=mat('#c6cbcf',CHROME);bk=BLK();ye=mat('#b98a1c',MATTE);st=mat('#9aa0a4',ALLOY);cp=[(0,0),(.7,0),(.9,.01),(.975,.07),(1,.25),(1,.5),(1,.72),(.98,.87),(.93,.955),(.84,1)]
    N=dict(x0=.60,x1=1.36,R0=.02,R1=.34,n0=8,n1=2.6,y0=.6,y1=.72,c0=0,c1=.42,belt=[(.6,.98),(1.0,1.04),(1.36,1.0)],wide=[(.6,.54),(1.0,.52),(1.36,.44)],sill=[(.6,.36),(1.36,.42)],crown=.015,cp=cp);T=tub(N,P);src=dup(T);cut(T,prism(rnd([(.4,-.47),(.4,.47),(.95,.44),(1.0,0),(.95,-.44)],.06),'y',.42,1.5,mat('#1d1c1b',MATTE)));cut(T,prism([(1.05+.34*math.cos(a),.27+.34*math.sin(a)) for a in np.linspace(0,2*pi,30,endpoint=False)],'z',-.12,.12,mat('#0a0a0b',MATTE)))
    x=hit(src,(3,.80,0),(-1,0,0)).x;lampset(x+.02,.80,.085);patch(src,rnd([(-.36,.56),(-.36,.66),(.36,.66),(.36,.56)],.03),'x',.9,3,mat('#d9d2c0',PAINTF),.002);text('GANPATI',.075,(hit(src,(3,.61,.0),(-1,0,0)).x+.004,.61,0),'+x',mat('#8d1a1a',MATTE));guard(1.05,.27,.315,0,165,.06,bk,.02)
    for s in(-1,1):
        h=hit(src,(3,.86,s*.28),(-1,0,0));lathe([(.036,-.02),(.038,.01),(.025,.022),(.0005,.025)],mat('#d9791a',AMBER),16 if kit.Q else 7,'x',(h.x,.86,s*.28));tube([(1.05,.27,s*.075),(.98,.55,s*.085),(.95,.75,s*.07)],.016,st,8);seam(T,[(.62,.70),(1.0,.71),(1.36,.66)],'z',s*.3,s*1,closed=False)
    # pan, side panels, batteries under the seats
    slab(2.05,.07,1.10,(-.36,.40,0),mat('#6f7477',ALLOY),.012);slab(1.9,.008,1.02,(-.34,.44,0),mat('#26262a',MATTE),.002)
    for s in(-1,1):
        q=prism(rnd([(-1.38,.36),(-1.38,.80),(-.80,.80),(-.70,.47),(.62,.47),(.62,.36)],[.03,.06,.05,.05,.01,.01]),'z',s*.535,s*.558,P,True);seam(q,[(-1.36,.44),(.62,.42)],'z',s*.5,s*.7,closed=False,w=.006);slab(1.0,.03,.10,(.02,.36,s*.60),st,.008);guard(-.9,.27,.315,-5,185,.045,bk,.008).data.transform(Matrix.Translation((0,0,s*.52)))
        for x0 in(-1.32,-.30,.86):tube([(x0,.44,s*.545),(x0,1.74,s*.555)],.016,ch,10)
        tube([(-1.32,1.02,s*.55),(-.30,1.02,s*.55)],.012,ch,8);tube([(-1.32,.90,s*.55),(-.30,.90,s*.55)],.009,ch,8);tube([(-1.32,1.735,s*.555),(.86,1.735,s*.555)],.014,ch,8);stalk(.98,1.12,s*.5,s,.16,.055,.10)
    # roof: moulded skin with ribs, valance and fringe
    F=dict(yb=1.75,yt=1.86,xf=[(1.75,1.15),(1.8,1.14)],xr=[(1.75,-1.42),(1.8,-1.41)],w=[(1.75,.66),(1.8,.655)],bf=.07,br=.03,rc=.12,rt=.075,ex=1.0,dome=.03,wf=.97,wr=.98);D=house(F,0,R2,True);cut(D,house(F,.012,mat('#cfc9ba',MATTE),keep=False,low=.2))
    for i in range(5 if kit.Q else 0):tube([(-1.2,1.885,-.4+i*.2),(-.2,1.897,-.4+i*.2),(.9,1.882,-.4+i*.2)],.009,R2,6)
    if kit.Q:
        for s in(-1,1):
            for i in range(34):c=['#d9ab1e','#e9e1cc','#236b4a','#a3242a'][i%4];x0=-1.30+i*.07;prism([(x0,1.755),(x0+.066,1.755),(x0+.033,1.70)],'z',s*.655,s*.658,mat(c,MATTE),True)
    f=glasspane([(-.50,1.07),(.50,1.07),(.50,1.70),(-.50,1.70)],bk,1.02,.10,r=.014,bow=.04);tube([f(.0,1.08),f(-.16,1.34)],.0055,mat('#0b0b0c',PLASTIC),5)
    # benches facing each other
    for x0,l in((-1.12,1),(-.12,-1)):
        slab(.36,.11,1.02,(x0,.735,0),ye,.04);slab(.30,.26,1.0,(x0,.56,0),mat('#55595c',ALLOY),.01);slab(.09,.40,1.02,(x0-l*.20,1.01,0),ye,.035,(0,0,.10*l))
        for z in(-.34,0,.34):slab(.012,.36,.006,(x0-l*.155,1.0,z),mat('#6b4d10',MATTE),.002) if kit.Q else 0
    slab(.30,.09,.42,(.44,.635,0),bk,.035);slab(.24,.2,.36,(.44,.50,0),bk,.02);slab(.12,.10,.82,(1.0,1.03,0),bk,.04);tube([(.93,.42,0),(.82,1.0,0)],.018,bk,8);bars(.82,1.01,.29,.02,.12,ch)
    for s in(-1,1):slab(.03,.09,.13,(-1.40,.66,s*.44),mat('#96141a',TAIL),.012);slab(.03,.05,.13,(-1.40,.58,s*.44),mat('#d9791a',AMBER),.012)
    slab(.04,.30,1.06,(-1.385,.62,0),P,.015);tube([(-1.38,.40,-.52),(-1.47,.40,-.46),(-1.47,.40,.46),(-1.38,.40,.52)],.018,ch,10);plate(-1.412,.72,0,'-x','RJ14 ER 0418','#3f8f4a','#f2f2ea');tube([(-.9,.27,-.5),(-.9,.27,.5)],.028,bk,8);slab(.24,.2,.24,(-.9,.29,.1),mat('#4a4d50',ALLOY),.05);drop(src)
def W_erick():wire(.27,.05,.05,28)
def scooter():
    P=mat('#ffffff',PAINT);bk=BLK();dk=mat('#222224',PLASTIC);ch=mat('#c9ced2',CHROME);al=mat('#8f9498',ALLOY);sk=mat('#151414',MATTE);cp=[(0,0),(.5,.02),(.78,.10),(.93,.26),(1,.48),(.98,.68),(.88,.86),(.70,.96),(.5,1)]
    B=dict(x0=-.86,x1=-.12,R0=.34,R1=.10,n0=2.0,n1=2.4,y0=.71,y1=.56,c0=.55,c1=.25,belt=[(-.86,.80),(-.5,.80),(-.12,.74)],wide=[(-.86,.15),(-.55,.185),(-.3,.18),(-.12,.145)],sill=[(-.86,.56),(-.62,.46),(-.35,.40),(-.12,.34)],crown=.0,cp=cp);T=tub(B,P);src=dup(T);cut(T,prism([(-.58+.265*math.cos(a),.22+.265*math.sin(a)) for a in np.linspace(0,2*pi,30,endpoint=False)],'z',-1,1,mat('#0a0a0b',MATTE)))
    for s in(-1,1):seam(T,[(-.86,.655),(-.6,.60),(-.36,.50),(-.2,.38)],'z',s*.05,s*1,closed=False);seam(T,[(-.86,.765),(-.5,.755),(-.12,.70)],'z',s*.05,s*1,closed=False,w=.006);patch(src,rnd([(-.72,.68),(-.70,.71),(-.40,.70),(-.42,.67)],.008),'z',s*.03,s*1,ch,.003) if kit.Q else 0
    # seat in two steps, piping
    S=dict(x0=-.80,x1=-.08,R0=.12,R1=.12,n0=2.4,n1=2.2,y0=.83,y1=.80,c0=.3,c1=.35,belt=[(-.8,.905),(-.6,.90),(-.42,.865),(-.25,.86),(-.08,.85)],wide=[(-.8,.12),(-.5,.150),(-.3,.145),(-.08,.105)],sill=[(-.8,.785),(-.4,.78),(-.08,.755)],crown=.012,cp=[(0,0),(.8,0),(.95,.08),(1,.35),(.97,.65),(.86,.88),(.66,.98)]);tub(S,sk)
    # leg shield, front apron, floor board
    sh=[(.24,.345),(.33,.39),(.40,.55),(.44,.75),(.455,.93)];shell(sh,lambda t:.175+.055*math.sin(min(1,t*1.15)*pi*.62),.012,dk,bow=-.012);A=dict(yb=.42,yt=1.0,xf=[(.42,.52),(.6,.60),(.8,.605),(.95,.58)],xr=[(.42,.40),(.6,.44),(.95,.47)],w=[(.42,.17),(.6,.225),(.8,.215),(.95,.15)],bf=.045,br=.0,rc=.05,rt=.05,ex=.4,dome=.01,wf=.86,wr=.98);F=house(A,0,P,True);fs=dup(F)
    for s in(-1,1):
        L=rnd([(s*.075,.72),(s*.10,.79),(s*.20,.83),(s*.21,.76),(s*.15,.71)],.018);patch(fs,L,'x',.5,2,mat('#d9791a',AMBER),.003);seam(F,[(s*.05,.42),(s*.065,.72),(s*.05,1.0)],'x',.53,2,closed=False)
    text('SHAAN',.036,(hit(fs,(3,.60,0),(-1,0,0)).x+.003,.62,0),'+x',ch)
    slab(.52,.045,.34,(.06,.345,0),P,.02);slab(.46,.010,.29,(.06,.371,0),mat('#101011',MATTE),.003)
    for i in range(6 if kit.Q else 0):slab(.42,.006,.012,(.06,.378,-.115+i*.046),mat('#232325',MATTE),.002)
    # handlebar cowl with lamp and meter
    C=dict(x0=.36,x1=.655,R0=.14,R1=.17,n0=2,n1=2.1,y0=1.02,y1=.99,c0=.35,c1=.35,belt=[(.36,1.085),(.5,1.10),(.655,1.06)],wide=[(.36,.12),(.5,.155),(.655,.125)],sill=[(.36,.955),(.5,.915),(.655,.92)],crown=.004,cp=cp);O=tub(C,P);os_=dup(O);L=rnd([(-.085,.935),(-.10,.99),(-.07,1.045),(.07,1.045),(.10,.99),(.085,.935)],.03);patch(os_,L,'x',.5,2,mat('#ffffff',LENS),-.001);cut(O,prism(L,'x',.585,2,mat('#dfe3e6',HEAD)));ball((.605,.99,0),(.014,.02,.02),mat('#ffffff',HEAD),10)
    slab(.10,.012,.17,(.415,1.086,0),dk,.005,(0,0,.45));lathe([(.0005,.004),(.036,.004),(.038,0)],mat('#d9ddd8',PLASTIC),18 if kit.Q else 7,'y',(.41,1.094,0));bars(.45,1.035,.32,.0,.06,bk)
    for s in(-1,1):stalk(.44,1.05,s*.20,s,.17,.05,.08)
    # front wheel: guard, links; engine, belt case, silencer with shield, stand
    guard(.62,.22,.25,-5,150,.055,P,.022)
    for s in(-1,1):tube([(.62,.22,s*.062),(.555,.44,s*.058),(.51,.62,s*.03)],.014,bk,8);tube([(.62,.22,s*.062),(.535,.235,s*.07)],.018,al,8)
    slab(.40,.15,.10,(-.36,.275,.115),al,.045);slab(.26,.05,.012,(-.38,.29,.17),dk,.005);slab(.20,.18,.14,(-.30,.33,-.02),mat('#6a6e71',ALLOY),.03)
    for i in range(6 if kit.Q else 0):slab(.012,.15,.15,(-.36+i*.022,.36,-.05),al,.003)
    tube([(-.26,.25,-.08),(-.36,.20,-.13),(-.46,.235,-.155)],.014,mat('#8a7a68',CHROME),8);tube([(-.44,.235,-.155),(-.52,.25,-.16),(-.78,.315,-.17),(-.83,.33,-.172)],[.02,.048,.05,.034],mat('#2a2a2c',PLASTIC),16);slab(.26,.05,.014,(-.63,.29,-.215),ch,.006,(0,0,-.24));tube([(-.18,.30,.06),(-.22,.03,.15)],.009,bk,6);tube([(-.58,.24,.10),(-.62,.60,.11)],.018,mat('#a3242a',PAINTF),10)
    # tail
    x=hit(src,(-3,.72,0),(1,0,0)).x;patch(src,rnd([(-.10,.70),(-.09,.765),(.09,.765),(.10,.70)],.02),'x',-3,-.6,mat('#96141a',TAIL),.004)
    for s in(-1,1):patch(src,rnd([(s*.105,.705),(s*.10,.76),(s*.15,.755),(s*.155,.71)],.012),'x',-3,-.55,mat('#d9791a',AMBER),.004)
    tube([(-.60,.855,-.145),(-.80,.875,-.14),(-.885,.88,0),(-.80,.875,.14),(-.60,.855,.145)],.012,ch,10);shell([(-.78,.60),(-.87,.53),(-.905,.40)],.075,.006,bk);plate(-.905,.52,0,'-x','RJ14 SK 2280','#ecebe4',w=.26,h=.085) if False else None;slab(.008,.09,.24,(-.905,.50,0),mat('#ecebe4',PLASTIC),.004,(0,0,.25));text('RJ14 SK 2280',.034,(-.911,.50,0),'-x',mat('#101114',MATTE),.001);drop(src);drop(fs);drop(os_)
def W_scooter():
    tyre(.22,.045);al=mat('#2b2c2e',ALLOY);rimbarrel(.22,.045,al)
    for i in range(6):
        a=i/6*2*pi;P=[]
        for u,w,z in((.028,.017,.030),(.08,.010,.026),(.14,.014,.020)):C,S=math.cos(a+u),math.sin(a+u);P.append([(C*u-S*w,S*u+C*w,-z),(C*u-S*w,S*u+C*w,z),(C*u+S*w,S*u-C*w,z),(C*u+S*w,S*u-C*w,-z)])
        loft(P,al)
    lathe([(.0005,-.055),(.045,-.05),(.055,-.02),(.05,.03),(.03,.045),(.0005,.05)],mat('#8f9498',ALLOY),24 if kit.Q else 9)
def bullet():
    P=mat('#ffffff',PAINT);bk=BLK();bl=mat('#0f0f10',PAINTF);ch=mat('#d3d8db',CHROME);al=mat('#a9aeb2',ALLOY);lea=mat('#3a2317',MATTE);gold=mat('#c79a3a',PAINTF)
    # teardrop tank with knee pads and a hand-drawn line
    cp=[(0,0),(.55,.0),(.82,.06),(.95,.22),(1,.45),(.965,.66),(.84,.84),(.62,.96),(.42,1)];K=dict(x0=-.05,x1=.52,R0=.32,R1=.20,n0=1.7,n1=2.1,y0=.80,y1=.87,c0=.75,c1=.45,belt=[(-.05,.90),(.2,.965),(.4,.985),(.52,.96)],wide=[(-.05,.13),(.15,.150),(.35,.165),(.52,.145)],sill=[(-.05,.745),(.2,.735),(.52,.76)],crown=.008,cp=cp);T=tub(K,P);src=dup(T)
    for s in(-1,1):
        patch(src,rnd([(.02,.80),(.05,.87),(.20,.885),(.23,.82),(.18,.785)],.03),'z',s*.02,s*1,mat('#101010',MATTE),.005);seamline=[(.02,.915),(.18,.945),(.36,.94),(.455,.89),(.44,.82),(.30,.775),(.27,.80)]
        L=[hit(src,(x,y,s*2),(0,0,-s)) for x,y in seamline];L=[(p.x,p.y,p.z+s*.0008) for p in L if p]
        if len(L)>3 and kit.Q:tube(L,.0022,gold,5,step=4)
        h=hit(src,(.345,.875,s*2),(0,0,-s));text('BAHADUR',.036,(.345,.872,h.z+s*.0015),'+z' if s>0 else '-z',gold)
    lathe([(.0005,.026),(.028,.026),(.036,.016),(.036,0)],ch,24 if kit.Q else 9,'y',(.30,.985,0))
    # frame
    for A in([(.52,.98,0),(.56,.80,0),(.50,.40,0),(.42,.20,0),(.05,.185,0),(-.14,.22,0)],[(.50,.78,0),(.05,.735,0),(-.12,.70,0),(-.16,.22,0)]):tube(A,.017,bl,10)
    for s in(-1,1):tube([(-.05,.735,s*.05),(-.40,.745,s*.10),(-.80,.755,s*.105)],.012,bl,8);tube([(-.14,.25,s*.09),(-.42,.29,s*.115),(-.68,.31,s*.115)],.016,bl,8);tube([(-.16,.30,s*.08),(-.36,.60,s*.10),(-.44,.745,s*.10)],.011,bl,8)
    # forks with gaiters, rear shocks with springs
    for s in(-1,1):
        tube([(.72,.31,s*.078),(.635,.62,s*.082)],.026,al,12);tube([(.64,.60,s*.082),(.595,.78,s*.083)],[.03,.034,.031],mat('#151515',MATTE),12);tube([(.595,.78,s*.083),(.535,1.0,s*.083)],.021,bl,10);tube([(-.68,.33,s*.135),(-.655,.45,s*.133)],.018,ch,10);tube([(-.60,.72,s*.128),(-.585,.77,s*.128)],.016,ch,8)
        if kit.Q:
            n=9;L=[];a=np.array([-.655,.44]);b=np.array([-.60,.725])
            for i in range(n*8+1):t=i/(n*8);q=a+(b-a)*t;w=t*n*2*pi;L.append((q[0]+.024*math.cos(w),q[1],s*.13+.024*math.sin(w)))
            tube(L,.0045,ch,5,step=1)
        tube([(-.655,.44,s*.13),(-.60,.725,s*.13)],.012,bl,8);ball((.60,.80,s*.17),(.03,.026,.026),mat('#d9791a',AMBER),14 if kit.Q else 7);tube([(.58,.80,s*.09),(.60,.80,s*.15)],.007,ch,6)
        ball((-.80,.70,s*.15),(.03,.026,.026),mat('#d9791a',AMBER),14 if kit.Q else 7);tube([(-.78,.71,s*.09),(-.80,.70,s*.13)],.007,ch,6)
    slab(.06,.03,.22,(.545,.985,0),al,.012);slab(.06,.03,.21,(.585,.80,0),al,.012)
    # headlamp in its nacelle
    lathe([(.0005,-.13),(.05,-.12),(.09,-.08),(.108,-.03),(.112,0)],P,30 if kit.Q else 11,'x',(.70,.895,0));lampset(.702,.895,.103);lathe([(.0005,.006),(.028,.006),(.03,0)],mat('#d9ddd8',PLASTIC),18 if kit.Q else 7,'y',(.61,1.0,0));bars(.52,1.03,.34,.045,.13,ch)
    for s in(-1,1):stalk(.47,1.08,s*.27,s,.15,.05,.04)
    guard(.72,.31,.342,8,168,.058,P,.024);guard(-.68,.31,.350,18,196,.068,P,.026)
    for s in(-1,1):tube([(.72,.31,s*.07),(.94,.555,s*.055)],.0055,ch,5);tube([(.72,.31,s*.07),(.49,.52,s*.055)],.0055,ch,5);tube([(-.68,.31,s*.12),(-.98,.47,s*.065)],.0065,ch,5)
    # saddle and pillion pad
    S=dict(x0=-.40,x1=.02,R0=.10,R1=.20,n0=2.2,n1=1.9,y0=.83,y1=.80,c0=.25,c1=.6,belt=[(-.4,.90),(-.2,.865),(.02,.85)],wide=[(-.4,.135),(-.25,.135),(.02,.07)],sill=[(-.4,.79),(.02,.76)],crown=.012,cp=[(0,0),(.8,0),(.96,.1),(1,.38),(.96,.7),(.82,.92),(.6,.99)]);tub(S,lea);S2=dict(S,x0=-.80,x1=-.42,R1=.10,c1=.2,y0=.88,y1=.87,belt=[(-.8,.93),(-.42,.925)],wide=[(-.8,.115),(-.42,.12)],sill=[(-.8,.825),(-.42,.82)]);tub(S2,lea)
    # side boxes with a line and badge
    for s in(-1,1):
        b=ball((-.23,.56,s*.12),(.135,.115,.05),P,24 if kit.Q else 9);tube([(-.23+.112*math.cos(a),.56+.092*math.sin(a),s*(.12+.031)) for a in np.linspace(0,2*pi,20,endpoint=False)],.002,gold,4,closed=True,step=1) if kit.Q else 0;text('350',.05,(-.23,.56,s*.1715),'+z' if s>0 else '-z',gold)
    # engine: cases, finned barrel and head, pushrod tubes, carburettor, pipe
    lathe([(.0005,-.10),(.10,-.10),(.128,-.075),(.13,0),(.128,.075),(.10,.10),(.0005,.10)],al,32 if kit.Q else 12,'z',(.20,.345,0));slab(.26,.17,.17,(.02,.335,0),al,.05);lathe([(.0005,0),(.105,0),(.118,-.012),(.118,-.03)],mat('#c3c8cb',CHROME),30 if kit.Q else 11,'z',(.20,.345,.135));lathe([(.0005,0),(.075,0),(.09,-.014),(.09,-.03)],mat('#c3c8cb',CHROME),26 if kit.Q else 10,'z',(-.0,.335,.12));lathe([(.0005,0),(.09,0),(.10,.012),(.10,.03)],mat('#c3c8cb',CHROME),26 if kit.Q else 10,'z',(.19,.345,-.13))
    for i in range(11 if kit.Q else 5):
        y=.455+i*(.021 if kit.Q else .05);w=.20-.03*(i>7);slab(w,.007 if kit.Q else .02,.19,(.20-.004*i,y,0),al,.003 if kit.Q else 0)
    slab(.13,.26,.125,(.19,.58,0),mat('#6d7174',ALLOY),.02);slab(.15,.05,.13,(.165,.70,0),al,.018);tube([(.255,.42,.05),(.225,.68,.05)],.011,ch,8);tube([(.285,.42,.05),(.245,.68,.05)],.011,ch,8);slab(.09,.09,.07,(.04,.60,-.02),mat('#7f8386',ALLOY),.02);tube([(.0,.60,-.02),(-.10,.59,-.04)],.03,mat('#141414',MATTE),12)
    tube([(.26,.66,-.05),(.36,.64,-.10),(.41,.50,-.125),(.39,.33,-.135),(.28,.235,-.145),(.05,.225,-.15),(-.20,.23,-.155)],.021,mat('#cbb79a',CHROME),14);tube([(-.18,.23,-.155),(-.30,.235,-.16),(-.42,.245,-.165),(-.80,.275,-.172),(-1.0,.292,-.175),(-1.06,.297,-.176)],[.022,.034,.048,.05,.04,.02],ch,20)
    tube([(-.10,.24,.15),(-.10,.24,.23)],.009,ch,6);tube([(.10,.23,-.17),(.10,.23,-.25)],.012,mat('#141414',MATTE),8);tube([(.10,.23,.13),(.10,.23,.24)],.012,mat('#141414',MATTE),8);tube([(-.05,.21,.08),(-.16,.02,.20)],.010,bl,6);slab(.62,.10,.012,(-.36,.30,.125),bl,.005)
    # tail lamp, plate
    slab(.05,.085,.075,(-1.005,.575,0),mat('#101010',PAINTF),.02);lathe([(.0005,-.032),(.022,-.028),(.036,-.012),(.038,.004)],mat('#96141a',TAIL),22 if kit.Q else 9,'x',(-1.03,.58,0));slab(.008,.10,.26,(-1.045,.455,0),mat('#ecebe4',PLASTIC),.004,(0,0,.12));text('RJ14 BL 0350',.036,(-1.052,.455,0),'-x',mat('#101114',MATTE),.001);drop(src)
def W_bullet():wire(.31,.05,.075,36)
WHEELS={'auto':[(1.02,0,.24,'auto'),(-.98,.53,.24,'auto'),(-.98,-.53,.24,'auto')],'erick':[(1.05,0,.27,'erick'),(-.9,.52,.27,'erick'),(-.9,-.52,.27,'erick')],'scooter':[(.62,0,.22,'scooter'),(-.58,0,.22,'scooter')],'bullet':[(.72,0,.31,'bullet'),(-.68,0,.31,'bullet')]}
