"""The painted truck and the city bus."""
import kit;from kit import *
from cars import house,cabin,arches,mirrors,handle,wiper,insides,steel,duals
from cars2 import at,side,line
from small import lampset,CANVAS,warp,guard
F=['#e9dcbc','#d49a1c','#a8262b','#236b4a','#d98a9e','#ece8dc','#1d5c7a']
def petals(x,y,z,r,a,b,c,face,n=8,k=3):
    """Hand-painted flower: two tones on every petal, a ring and a heart. face +x -x +z -z."""
    if not Q_():n=5;k=1
    d={'+x':(1,0),'-x':(-1,0),'+z':(1,1),'-z':(-1,1)}[face]
    def put(P,m,h):
        L=[]
        for u,v in P:L.append((x+d[0]*h,y+v,z+u) if d[1]==0 else(x+u,y+v,z+d[0]*h))
        o=obj(L,[tuple(range(len(L)))],m,flip=False);me=o.data;w=Vector((d[0],0,0)) if d[1]==0 else Vector((0,0,d[0]))
        if me.polygons[0].normal.dot(w)<0:me.flip_normals()
    def oval(cx,cy,ra,rb,t,q=10):return[(cx+ra*math.cos(e)*math.cos(t)-rb*math.sin(e)*math.sin(t),cy+ra*math.cos(e)*math.sin(t)+rb*math.sin(e)*math.cos(t)) for e in np.linspace(0,2*pi,min(q,8) if Q_() else 5,endpoint=False)]
    for i in range(n):
        t=i/n*2*pi;put(oval(math.cos(t)*r*.62,math.sin(t)*r*.62,r*.38,r*.21,t),mat(a,MATTE),.001)
        if k>1:put(oval(math.cos(t)*r*.55,math.sin(t)*r*.55,r*.24,r*.10,t),mat(b,MATTE),.002)
    put(oval(0,0,r*.27,r*.27,0,14),mat(c,MATTE),.003)
    if k>2:put(oval(0,0,r*.14,r*.14,0,10),mat(a,MATTE),.004)
Q_=lambda:kit.Q
def leafy(x,y,z,r,c,face):
    for s in(-1,1):petals(x+(s*r if face[1]=='z' else 0),y,z+(s*r if face[1]=='x' else 0),r*.45,c,c,c,face,3,1)
def truck():
    P=mat('#ffffff',PAINT);T2=mat('#ffffff',PAINT2);bk=BLK();dk=mat('#0c0c0d',MATTE);ch=mat('#cfd4d8',CHROME);st=mat('#4a4c4e',ALLOY);cr=mat('#e9dcbc',PAINTF);wd=mat('#6b4427',MATTE)
    # cab: upright, round at the corners
    S=dict(yb=.64,yt=2.62,xf=[(.64,3.10),(1.0,3.14),(1.45,3.12),(1.56,3.06),(2.35,2.90),(2.5,2.86)],xr=[(.64,1.60),(2.5,1.60)],w=[(.64,1.04),(1.2,1.07),(2.4,1.03)],bf=.07,br=.0,rc=.17,rt=.13,ex=1.0,dome=.03,wf=.985,wr=.995)
    sd=rnd([(2.86,1.66),(2.72,2.33),(1.92,2.33),(1.92,1.66)],[.05,.07,.05,.04]);ws=rnd([(-.90,1.64),(.90,1.64),(.86,2.36),(-.86,2.36)],.07);A,B,G=cabin(S,P,sd,[rnd([(2.82,1.68),(2.69,2.31),(1.95,2.31),(1.95,1.68)],.04)],ws,rnd([(-.55,1.75),(.55,1.75),(.55,2.2),(-.55,2.2)],.05));src=dup(A)
    slab(.03,.72,.06,(2.985,2.0,0),bk,.008,(0,0,.21));arches(A,[2.1],.58,.48,1.05,.4,lip=bk)
    for s in(-1,1):seam(A,rnd([(2.88,1.0),(2.88,1.62),(2.72,2.42),(1.82,2.42),(1.82,1.18),(2.40,1.18),(2.62,1.0)],[.05,.03,.08,.06,.05,.08,.05]),'z',s*.7,s*1.4,w=.006)
    # face: grille, painted eyes, lamps in chrome, heavy steel bumper
    g=rnd([(-.62,.90),(-.62,1.22),(.62,1.22),(.62,.90)],.05);cut(A,prism(g,'x',3.02,5,dk));line(src,[(p[0],p[1]) for p in g]+[tuple(g[0])],ch,.013,.004)
    for i in range(6 if kit.Q else 3):y=.93+i*(.05 if kit.Q else .11);tube([(at(src,y,z)-.004,y,z) for z in np.linspace(-.59,.59,7)],.009,ch,6,step=1)
    text('JAI  JAIPUR',.13,(at(src,1.41,0)+.004,1.42,0),'+x',cr,.003,bold=.003)
    for s in(-1,1):
        x=at(src,1.02,s*.80);lampset(x+.012,1.02,.115,None,1,s*.80);x=at(src,.80,s*.80);slab(.03,.075,.20,(x,.80,s*.80),mat('#d9791a',AMBER),.014)
        # big mirrors, step, wheel guard, side flowers, peacock-blue lower band
        tube([(2.84,2.30,s*1.03),(3.02,2.32,s*1.30),(3.02,1.70,s*1.30),(2.92,1.55,s*1.06)],.012,bk,8);slab(.05,.42,.20,(3.02,1.98,s*1.31),bk,.022);slab(.004,.37,.165,(2.993,1.98,s*1.31),mat('#b9c6cc',CHROME),.002)
        slab(.36,.05,.16,(2.72,.52,s*.98),st,.01);slab(.30,.05,.12,(1.72,.66,s*.95),st,.01) if False else None;patch(src,[(1.55,1.22),(3.3,1.22),(3.3,1.30),(1.55,1.30)],'z',s*.5,s*1.4,cr,.0015);patch(src,[(1.55,1.315),(3.3,1.315),(3.3,1.335),(1.55,1.335)],'z',s*.5,s*1.4,mat('#a8262b',PAINTF),.0015);petals(2.22,1.47,s*(1.0745),.12,'#e9dcbc','#d98a9e','#d49a1c','+z' if s>0 else '-z')
        handle(A,1.98,1.42,ch);tube([(1.66,1.0,s*1.09),(1.66,1.9,s*1.09)],.013,ch,8)
    slab(.13,.26,2.16,(3.255,.60,0),bk,.04);slab(.02,.10,2.0,(3.325,.60,0),mat('#d49a1c',MATTE),.006)
    for i in range(14 if kit.Q else 0):prism([(-.97+i*.14,.55),(-.90+i*.14,.55),(-.86+i*.14,.65),(-.93+i*.14,.65)],'x',3.336,3.338,mat('#101010',MATTE),True)
    plate(3.345,.47,0,'+x','RJ14 GB 7711','#d9b21e');wiper(G,1.70,.72,.20,2.02);wiper(G,1.70,-.10,-.62,2.02)
    # painted crown board over the windscreen, tinsel and black tassels against the evil eye
    c=[(-1.05,2.60),(-1.05,2.92),(-.80,3.0),(-.42,2.96),(0,3.10),(.42,2.96),(.80,3.0),(1.05,2.92),(1.05,2.60)];prism(rnd(c,.06),'x',2.62,2.665,T2,True);line_=[(2.672,y,z) for z,y in rnd(c,.06)];tube(line_,.012,mat('#d49a1c',PAINTF),6,closed=True,step=1)
    for i in range(7):petals(2.668,2.76+.05*(i==3),-.84+i*.28,.115 if i!=3 else .15,F[(i*2)%5],F[(i*2+1)%7],F[(i+3)%7],'+x')
    slab(.05,.10,2.0,(2.93,2.50,0),mat('#a8262b',MATTE),.01,(0,0,.2));text('MERA  BHARAT  MAHAN',.085,(2.968,2.505,0),'+x',cr,.001,bold=.002)
    if kit.Q:
        for i in range(27):z=-.88+i*.0677;lathe([(.0005,-.09-.02*(i%2)),(.014,-.08),(.009,-.02),(.0005,0)],mat(F[i%5],MATTE),6,'y',(3.02,2.43,z))
        for s in(-1,1):tube([(3.2,.47,s*.95),(3.24,.30,s*.97),(3.22,.16,s*.96)],[.02,.035,.006],mat('#0b0b0b',MATTE),8)
    # chassis, tank, tool box, axles, springs, shaft
    for s in(-1,1):slab(5.6,.20,.08,(-.35,.80,s*.42),st,.01)
    slab(.9,.42,.42,(.30,.62,.78),mat('#6a6d70',ALLOY),.12);slab(.05,.44,.44,(.10,.62,.78),bk,.12);slab(.05,.44,.44,(.50,.62,.78),bk,.12);slab(.8,.36,.36,(.30,.64,-.80),bk,.03);tube([(2.1,.48,-.8),(2.1,.48,.8)],.06,st,10);tube([(-1.9,.48,-.7),(-1.9,.48,.7)],.09,st,12);ball((-1.9,.48,0),(.22,.21,.20),st);tube([(1.5,.66,0),(-1.7,.52,0)],.045,st,8);slab(1.0,.5,.6,(2.2,.90,0),dk,.1)
    for s in(-1,1):
        for x in(2.1,-1.9):
            for i in range(4 if kit.Q else 2):w=.62-.11*i;tube([(x-w,.66-i*.018+.05*(1-i*.2),s*.52),(x,.60-i*.024,s*.52),(x+w,.66-i*.018+.05*(1-i*.2),s*.52)],.012,st,5)
        guard(-1.9,.48,.60,20,160,.25,bk,.0,.01).data.transform(Matrix.Translation((0,0,s*.88)))if True else None;slab(.02,.52,.48,(-2.56,.42,s*.86),mat('#141414',MATTE),.006);text('GOOD' if s>0 else 'LUCK',.13,(-2.572,.40,s*.86),'-x',cr,.001,bold=.003)
    # load body: planks on a frame, painted panels, rail and chains
    slab(4.76,.10,2.14,(-.95,.95,0),wd,.012)
    for s in(-1,1):
        f='+z' if s>0 else '-z'
        for i in range(6 if kit.Q else 1):h=.215 if kit.Q else 1.32;slab(4.72,h-.012,.05,(-.95,1.11+i*.222+(0 if kit.Q else .55),s*1.055),P,.006)
        for i in range(6):slab(.07,1.42,.06,(-3.27+i*.928,1.66,s*1.10),wd if i in(0,5) else T2,.012);[ball((-3.27+i*.928,1.08+j*.42,s*1.133),.013,ch,8) for j in range(4 if kit.Q else 0)]
        for i in range(5):
            x=-2.806+i*.928;c=['#1d5c7a','#c79216','#236b4a','#7d2238','#e0d3b2'][i];prism(rnd([(x-.36,1.18),(x-.36,1.98),(x+.36,1.98),(x+.36,1.18)],.10),'z',s*1.081,s*1.086,mat(c,PAINTF),True);tube([(px,py,s*1.088) for px,py in rnd([(x-.36,1.18),(x-.36,1.98),(x+.36,1.98),(x+.36,1.18)],.10)],.008,mat(F[(i+1)%4],PAINTF),5,closed=True,step=1)
            petals(x,1.58,s*1.088,.27,F[(i+5)%7],F[(i+2)%7],F[(i+1)%7],f,10)
            for dx in(-.25,.25):
                for dy in(-.29,.29):petals(x+dx,1.58+dy,s*1.088,.075,F[(i+3)%7],F[(i+1)%7],'#d49a1c',f,5,1) if kit.Q else 0
        tube([(-3.30,2.44,s*1.08),(1.42,2.44,s*1.08)],.022,st,8);slab(4.76,.06,.075,(-.95,2.38,s*1.075),T2,.01)
        for i in range(40 if kit.Q else 0):x=-3.26+i*.118;prism([(x,2.345),(x+.10,2.345),(x+.05,2.26)],'z',s*1.112,s*1.114,mat(F[i%5],MATTE),True)
        slab(4.3,.13,.03,(-1.0,.84,s*1.06),mat('#d49a1c',PAINTF),.006);text('BLOW  HORN      KEEP  DISTANCE      USE  DIPPER  AT  NIGHT',.085,(-1.0,.84,s*1.077),f,mat('#7d1a1a',MATTE),.001,bold=.002)
    slab(.07,1.42,2.14,(1.42,1.66,0),P,.02);slab(.06,1.36,2.10,(-3.31,1.66,0),P,.02);prism(rnd([(-.94,1.62),(-.94,2.16),(.94,2.16),(.94,1.62)],.09),'x',-3.352,-3.342,mat('#7d2238',PAINTF),True);text('HORN',.21,(-3.354,2.03,-.52),'-x',cr,.001,bold=.004);text('PLEASE',.21,(-3.354,2.03,.45),'-x',cr,.001,bold=.004);text('OK',.30,(-3.354,1.79,0),'-x',mat('#d49a1c',MATTE),.001,bold=.006);tube([(-3.354,y,z) for z,y in rnd([(-.94,1.62),(-.94,2.16),(.94,2.16),(.94,1.62)],.09)],.009,mat('#d49a1c',PAINTF),5,closed=True,step=1)
    for i in range(6):petals(-3.346,1.33,-.85+i*.34,.13,F[i%5],F[(i+2)%7],F[(i+3)%7],'-x')
    petals(-3.354,1.80,-.55,.12,'#e9dcbc','#d98a9e','#d49a1c','-x');petals(-3.354,1.80,.55,.12,'#e9dcbc','#d98a9e','#d49a1c','-x')
    slab(.12,.14,2.1,(-3.33,.78,0),bk,.02)
    for s in(-1,1):slab(.04,.16,.34,(-3.40,.80,s*.80),bk,.01);slab(.02,.10,.14,(-3.425,.80,s*.88),mat('#96141a',TAIL),.01);slab(.02,.10,.12,(-3.425,.80,s*.72),mat('#d9791a',AMBER),.01)
    plate(-3.40,.80,0,'-x','RJ14 GB 7711','#d9b21e')
    # load: sacks under a tied sheet
    r=random.Random(4)
    for i in range(7):
        for j in range(3):o=ball((-2.95+i*.63+r.uniform(-.05,.05),2.42+r.uniform(-.03,.05),-.66+j*.66),(.36,.20,.33),mat(['#b39a70','#a68a5e','#c2ad84'][(i+j)%3],MATTE),16 if kit.Q else 6);b=o.data;
    TT=dict(yb=2.40,yt=2.78,xf=[(2.4,1.0),(2.7,.85)],xr=[(2.4,-1.5),(2.7,-1.35)],w=[(2.4,1.0),(2.7,.88)],bf=.02,br=.02,rc=.2,rt=.16,ex=1.2,dome=.03);C=house(TT,0,mat('#3f5a52',MATTE),True);warp(C,lambda x,y,z:(x,y+(.035*math.sin(x*7.1)*math.sin(z*6.3)+.02*math.sin(x*17+z*11) if y>2.5 else 0),z+.02*math.sin(x*13)*(1 if abs(z)>.6 else 0)))
    for x in(-1.0,-.2,.6):tube([(x,2.40,-1.07),(x+.03,2.62,-.98),(x,2.80,-.5),(x+.02,2.83,0),(x,2.80,.5),(x+.03,2.62,.98),(x,2.40,1.07)],.010,mat('#a68a5e',MATTE),5)
    slab(1.2,.10,1.9,(2.2,.98,0),bk,.02);slab(.34,.26,1.9,(2.78,1.50,0),mat('#26221f',MATTE),.06)
    for s in(-1,1):seat((2.02,1.12,s*.52),.62,.62,'#7d2238',True)
    T=Matrix.Translation((2.50,1.72,.52))@Matrix.Rotation(-.75,4,'Z')@Matrix.Rotation(pi/2,4,'X');o=lathe([(.24+.015*math.cos(a),.015*math.sin(a)) for a in np.linspace(0,2*pi,8,endpoint=False)],bk,32 if kit.Q else 12,closed=True);move(o,T);move(slab(.46,.05,.02,(0,0,0),bk,.01),T);drop(src)
def W_truckf():
    steel(.48,.13,'#b9b2a2',None,8,.58);lathe([(.0005,.20),(.07,.20),(.09,.16),(.095,.04)],mat('#7d2238',PAINTF),24 if kit.Q else 9);nuts(.16,.045,8,mat('#8f9498',ALLOY),.017)
def W_truckr():duals(.48,.2)
def bus():
    P=mat('#ffffff',PAINT);C2=mat('#e9dfc8',PAINTF);bk=BLK();dk=mat('#0c0c0d',MATTE);ch=mat('#cfd4d8',CHROME);st=mat('#9aa0a4',ALLOY)
    S=dict(yb=.36,yt=2.93,xf=[(.36,4.20),(.9,4.25),(1.6,4.22),(2.7,4.08)],xr=[(.36,-4.26),(1.2,-4.32),(2.7,-4.26)],w=[(.36,1.14),(.9,1.175),(1.9,1.165),(2.7,1.12)],bf=.07,br=.03,rc=.20,rt=.20,ex=1.0,dome=.02,wf=.985,wr=.985)
    X=[-4.05+i*1.13 for i in range(7)];sd=rnd([(3.94,1.44),(3.86,2.42),(-4.06,2.42),(-4.10,1.44)],[.08,.08,.10,.10]);pan=[rnd([(x+.03,1.47),(x+1.10,1.47),(x+1.10,2.39),(x+.03,2.39)],.05) for x in[-4.05+i*1.13 for i in range(6)]]+[rnd([(2.80,1.47),(3.86,1.47),(3.80,2.39),(2.80,2.39)],.05)]
    ws=rnd([(-1.02,1.18),(1.02,1.18),(.98,2.34),(-.98,2.34)],.09);rw=rnd([(-.86,1.55),(.86,1.55),(.84,2.35),(-.84,2.35)],.09);A,B,G=cabin(S,P,sd,pan,ws,rw,inner='#8f918e');src=dup(A);arches(A,[2.7,-2.3],.575,.46,1.17,.42,lip=bk)
    for s in(-1,1):
        f='+z' if s>0 else '-z'
        patch(src,[(-4.5,1.02),(4.4,1.02),(4.4,1.30),(-4.5,1.30)],'z',s*.5,s*1.5,C2,.0012);patch(src,[(-4.5,.96),(4.4,.96),(4.4,.995),(-4.5,.995)],'z',s*.5,s*1.5,mat('#6d1f3a',PAINTF),.0012);text('JAIPUR  CITY  BUS',.17,(-.35,1.16,s*1.1775),f,mat('#6d1f3a',MATTE),.001,bold=.003)
        for x in(3.55,1.75,1.05,.35,-.35,-1.05,-3.05,-3.75):
            if abs(x-2.7)<.62 or abs(x+2.3)<.62:continue
            for i in range(11 if kit.Q else 0):petals(-3.9+i*.72,1.16,s*1.1775,.0,'#6d1f3a','#6d1f3a','#d49a1c',f,6,1) if False else None
        for x in(1.95,.75,-.45,-1.5,-3.1):seam(A,[(x,.36),(x,.96)],'z',s*.9,s*1.5,closed=False)
        seam(A,[(-1.68,.62),(2.05,.62)],'z',s*.9,s*1.5,closed=False);slab(.6,.04,.02,(.15,.5,s*1.165),dk,.004) if False else None
        for x in X[:-1]:
            if kit.Q:tube([(x+.05,1.98,s*1.158),(x+1.08,1.98,s*1.158)],.010,st,5);tube([(x+.57,1.48,s*1.160),(x+.57,1.98,s*1.160)],.009,st,5);tube([(x+.05,1.60,s*1.10),(x+1.08,1.60,s*1.10)],.008,ch,5);tube([(x+.05,1.72,s*1.10),(x+1.08,1.72,s*1.10)],.008,ch,5)
        # lamps, indicators, mirrors, markers
        x=at(src,.74,s*.78);q=rnd([(s*.58,.64),(s*.58,.84),(s*1.02,.86),(s*1.02,.68)],.06);patch(src,q,'x',2,6,mat('#ffffff',LENS),-.001);cut(A,prism(q,'x',4.02,6,mat('#15161a',PLASTIC)))
        for z in(.68,.88):bowl((at(src,.75,s*z)-.02,.75,s*z),.072,depth=.07)
        patch(src,rnd([(s*.58,.885),(s*.58,.93),(s*1.02,.94),(s*1.02,.895)],.015),'x',2,6,mat('#d9791a',AMBER),.003)
        xr=at(src,1.0,s*.98,-1)
        for y,c,k in((1.20,'#d9791a',AMBER),(1.04,'#96141a',TAIL),(.88,'#96141a',TAIL)):lathe([(.0005,-.035),(.045,-.03),(.062,-.012),(.066,.01)],mat(c,k),24 if kit.Q else 9,'x',(at(src,y,s*.96,-1)-.0,y,s*.96))
        tube([(4.10,2.52,s*1.08),(4.38,2.50,s*1.24),(4.42,2.30,s*1.28)],.016,bk,8);slab(.07,.46,.21,(4.42,2.08,s*1.29),bk,.03);slab(.004,.40,.17,(4.383,2.08,s*1.29),mat('#b9c6cc',CHROME),.002)
        for x in(-3.2,-.2,2.2):slab(.09,.035,.02,(x,.66,s*(side(src,x,.66,1)+.004)),mat('#d9791a',AMBER),.008)
        slab(.02,.40,.36,(-2.95,.28,s*.95),dk,.006)
    # doors on the left: two leaves with long panes
    for x0,x1 in((3.24,3.92),(-.52,.62)):
        sg=-1 if True else 1;m=(x0+x1)/2;seam(A,rnd([(x0,.42),(x0,2.44),(x1,2.44),(x1,.42)],.05),'z',sg*.9,sg*1.6,w=.012);seam(A,[(m,.42),(m,1.44)],'z',sg*.9,sg*1.6,closed=False,w=.014)
        for a,b in((x0,m),(m,x1)):q=rnd([(a+.05,.62),(a+.05,1.36),(b-.05,1.36),(b-.05,.62)],.05);patch(src,q,'z',sg*.5,sg*1.6,mat('#0d1114',GLASS),.003) if False else patch(src,q,'z',sg*.5,sg*1.6,mat('#12181b',CHROME),.002);tube([(a+.09,.8,sg*1.19),(a+.09,1.25,sg*1.19)],.011,mat('#d49a1c',PAINTF),6)
    # destination board, windscreen split and wipers, bumper, rear grille and engine lid
    xb=at(G,2.24,0);slab(.05,.19,1.55,(xb-.045,2.235,0),dk,.01);text('AC-1  BADI CHAUPAR',.125,(xb-.0185,2.235,0),'+x',mat('#ff9a2a',LIT),.001,bold=.002);wiper(G,1.26,.10,-.72,1.78);wiper(G,1.26,.86,.16,1.78)
    line(src,[(z,.60) for z in np.linspace(-1.0,1.0,11)],dk,.007,-.002);patch(src,rnd([(-1.05,.37),(-1.05,.56),(1.05,.56),(1.05,.37)],.03),'x',2,6,bk,.006);patch(src,rnd([(-.42,.66),(-.42,.82),(.42,.82),(.42,.66)],.03),'x',2,6,mat('#0e0e10',PLASTIC),.002);text('SWAGATAM',.09,(at(src,.74,0)+.004,.74,0),'+x',ch,.002,bold=.002);plate(at(src,.47,0)+.012,.47,0,'+x','RJ14 PB 2026','#d9b21e');plate(at(src,.62,0,-1)-.010,.62,0,'-x','RJ14 PB 2026','#d9b21e')
    seam(A,rnd([(-.80,.74),(-.80,1.44),(.80,1.44),(.80,.74)],.06),'x',-6,-4.1);[cut(A,prism(rnd([(-.55,.86+i*.05),(.55,.86+i*.05),(.55,.885+i*.05),(-.55,.885+i*.05)],.008),'x',-6,-4.24,dk)) for i in range(7 if kit.Q else 0)];patch(src,rnd([(-1.05,.37),(-1.05,.54),(1.05,.54),(1.05,.37)],.03),'x',-6,-3,bk,.006);text('KEEP  DISTANCE',.10,(at(src,1.32,0,-1)-.004,1.355,0),'-x',C2,.001,bold=.002)
    slab(2.1,.17,1.5,(-1.3,3.0,0),mat('#cfcabd',PLASTIC),.06);[slab(1.7,.008,.03,(-1.3,3.088,-.5+i*.125),dk,.002) for i in range(9 if kit.Q else 0)];slab(.6,.10,.6,(1.4,2.97,0),mat('#cfcabd',PLASTIC),.04)
    # inside: floor, rows of seats, poles, driver's place, strip lights
    slab(8.3,.08,2.2,(-.05,.86,0),mat('#3f4144',MATTE),.01);slab(8.2,.02,2.1,(-.05,2.80,0),mat('#cfcfca',MATTE),.004)
    for i in range(9):
        x=-3.75+i*.78
        for s in(-1,1):
            if s<0 and(x+.4>-.6 and x-.4<.7):continue
            slab(.42,.08,.86,(x,1.28,s*.64),mat('#7d2a4a',PLASTIC),.03);slab(.07,.62,.86,(x-.22,1.62,s*.64),mat('#7d2a4a',PLASTIC),.03,(0,0,.12));tube([(x-.29,1.95,s*.26),(x-.30,2.0,s*.64),(x-.29,1.95,s*1.02)],.013,mat('#d49a1c',PLASTIC),6)
    for x in(-2.6,-.6,.7,2.2):[tube([(x,.9,s*.24),(x,2.78,s*.24)],.016,mat('#d49a1c',PLASTIC),7) for s in(-1,1)]
    for s in(-1,1):tube([(-3.9,2.5,s*.42),(2.6,2.5,s*.42)],.014,ch,6);slab(6.0,.02,.12,(-.7,2.782,s*.6),mat('#f2efe2',LIT),.004)
    slab(.42,.34,2.0,(3.98,1.12,0),dk,.06);seat((3.25,1.12,.58),.55,.66,'#26282b');T=Matrix.Translation((3.72,1.50,.58))@Matrix.Rotation(-.6,4,'Z')@Matrix.Rotation(pi/2,4,'X');o=lathe([(.24+.015*math.cos(a),.015*math.sin(a)) for a in np.linspace(0,2*pi,8,endpoint=False)],bk,32 if kit.Q else 12,closed=True);move(o,T);move(slab(.46,.05,.02,(0,0,0),bk,.01),T)
    for x in(2.7,-2.3):tube([(x,.46,-.9),(x,.46,.9)],.08,dk,8)
    slab(7.6,.18,1.5,(-.1,.42,0),dk,.02);drop(src)
def W_busf():steel(.46,.13,'#a9aeb2',None,8,.58);lathe([(.0005,.19),(.07,.19),(.09,.15),(.095,.04)],mat('#4a4d50',ALLOY),24 if kit.Q else 9);nuts(.16,.045,8,mat('#8f9498',ALLOY),.017)
WHEELS={'truck':[(2.1,.92,.48,'truckf'),(2.1,-.92,.48,'truckf'),(-1.9,.9,.48,'truckr'),(-1.9,-.9,.48,'truckr')],'bus':[(a,z,.46,'busf') for a in(2.7,-2.3) for z in(1.04,-1.04)]}
