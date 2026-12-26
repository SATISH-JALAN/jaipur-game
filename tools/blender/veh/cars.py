"""Closed cars: a tub that swells and rounds off, a hollow glasshouse standing on it, and everything a coachbuilder adds."""
import kit;from kit import *
CP=[(0,0),(.66,0),(.86,.004),(.945,.05),(.982,.2),(.996,.42),(1,.6),(.99,.76),(.968,.875),(.925,.955),(.85,1.0)]
def tub(s,m,ref=True,d=0):
    """s: x0,x1 ends; belt,wide,sill curves; R0,R1 length of the rounded ends; n0,n1 how square they are; y0,y1 height they close at; c0,c1 how much narrower."""
    x0,x1=s['x0'],s['x1'];R0,R1=s['R0'],s['R1'];nm=30 if kit.Q else 13;ne=16 if kit.Q else 6;X=[]
    for i in range(ne):a=i/ne*pi/2;X.append((x0+R0*(1-math.sin(a)*1)))
    X=sorted(X);X=[x0+R0*(1-math.cos(i/ne*pi/2)) for i in range(ne)]+[x0+R0+(x1-R1-x0-R0)*i/nm for i in range(nm)]+[x1-R1*(1-math.sin(i/ne*pi/2)) for i in range(ne+1)]
    cp=s.get('cp',CP);cr=s.get('crown',.05);R=[]
    for x in X:
        b,w,y=curve(s['belt'],x),curve(s['wide'],x),curve(s['sill'],x);k=1;c=0;ym=0
        if x<x0+R0:q=(x0+R0-x)/R0;k=max(.02,(1-q**s['n0']))**(1/s['n0']);c=s['c0'];ym=s['y0']
        elif x>x1-R1:q=(x-x1+R1)/R1;k=max(.02,(1-q**s['n1']))**(1/s['n1']);c=s['c1'];ym=s['y1']
        if k<1:b=ym+(b-ym)*k;y=ym+(y-ym)*k;w*=1-c*(1-k)
        fl=0
        for a in s.get('axles',[]):fl=max(fl,s.get('flare',0)*math.exp(-((x-a)/s['Ra'])**4*.55))
        h=b-y;crn=cr(x) if callable(cr) else cr;crn*=k;L=[(z*(w+fl*math.sin(min(1,max(0,v*1.15))*pi)**.7),y+v*h) for z,v in cp]+[(w*.62,b+crn*.5),(w*.33,b+crn*.86),(0,b+crn)]
        H=crom(L,3 if kit.Q else 1);H=[(p[0],p[1]) for p in H];R.append([(x,q,p) for p,q in H]+[(x,q,-p) for p,q in H[-2:0:-1]])
    return loft(R,m,ref)
def house(s,d,m,ref=False,keep=True,skin=False,low=0):
    """Glasshouse from rings laid flat, one above the other. d shrinks it."""
    yb,yt=s['yb'],s['yt'];rt=s.get('rt',.09);R=[];n=9 if kit.Q else 4;hs=[yb-low]+[yb+(yt-rt-yb)*i/n for i in range(n+1)];nc=7 if kit.Q else 3
    def ring(xf,xr,w,y,rc,bf,br):
        P=[];q=5 if kit.Q else 2;ns=10 if kit.Q else 4
        def corner(cx,cz,a0):
            return[(cx+rc*math.cos(a0+k/q*pi/2),cz+rc*math.sin(a0+k/q*pi/2)) for k in range(q+1)]
        zf=w*s.get('wf',.94);zr=w*s.get('wr',.92)
        A=corner(xf-rc,zf-rc,0);B=corner(xr+rc,zr-rc,pi/2);side=[(A[-1][0]+(B[0][0]-A[-1][0])*t,A[-1][1]+(B[0][1]-A[-1][1])*t+(w-(zf+(zr-zf)*t))*math.sin(t*pi)**.8) for t in[(i+1)/(ns+1) for i in range(ns)]]
        H=A+side+B;H=[(x+bf*(1-(z/zf)**2) if x>xf-rc*1.01 else x-br*(1-(z/zr)**2) if x<xr+rc*1.01 else x,z) for x,z in H]
        nf=5 if kit.Q else 2;fr=[(xf+bf*(1-(z/zf)**2),z) for z in[(zf-rc)*(i/nf) for i in range(nf)]];rr=[(xr-br*(1-(z/zr)**2),z) for z in[(zr-rc)*(1-(i+1)/nf) for i in range(nf)]]
        H=fr+H+rr;return[(x,y,z) for x,z in H]+[(x,y,-z) for x,z in H[-2:0:-1]]
    f=lambda y:(curve(s['xf'],y),curve(s['xr'],y),curve(s['w'],y));rc=s.get('rc',.09)
    for y in hs:
        xf,xr,w=f(max(y,yb));R.append(ring(xf-d,xr+d,w-d,y,max(.02,rc-d),s.get('bf',.09),s.get('br',.05)))
    xf,xr,w=f(yt-rt)
    for i in range(1,nc+1):
        a=i/nc*pi/2;e=rt*(1-math.cos(a));R.append(ring(xf-d-e*s.get('ex',1.5),xr+d+e*s.get('ex',1.5),w-d-e,yt-rt+(rt-d)*math.sin(a),max(.02,rc-d+e*.2),s.get('bf',.09)*.9,s.get('br',.05)))
    top=R[-1];cx=sum(p[0] for p in top)/len(top);cw=s.get('dome',.035)
    for t in(.8,.55,.28,.04):R.append([(cx+(p[0]-cx)*t,top[0][1]+cw*(1-t*t),p[2]*t) for p in top])
    return loft(R,m,ref,keep,caps=not skin)
def cabin(s,mp,side,black,ws,rw,inner='#1a1a1c',tint='#ffffff',roof=None):
    """side: outline of the whole side opening; black: the panes inside it; ws, rw: windscreen and back window as (z,y)."""
    dk=mat('#101012',PLASTIC);A=house(s,0,mp,True);cut(A,house(s,.022,mat(inner,MATTE),keep=False,low=.2));xm=(curve(s['xf'],s['yb'])+curve(s['xr'],s['yb']))/2
    lip=mat('#0c0c0d',MATTE);cut(A,prism(side,'z',-2,2,lip));cut(A,prism(ws,'x',xm,7,lip))
    if rw:cut(A,prism(rw,'x',-7,xm-.0,lip))
    B=house(s,.006,dk,True);cut(B,house(s,.03,mat(inner,MATTE),keep=False,low=.2))
    for p in black:cut(B,prism(p,'z',-2,2,lip))
    cut(B,prism(grow(ws,-.028),'x',xm,7,lip))
    if rw:cut(B,prism(grow(rw,-.026),'x',-7,xm,lip))
    G=house(s,.014,mat('#0d1513',GLASS),True,skin=True);return A,B,G
def arches(o,ax,Ra,r,w,depth=.36,lip=None,fl=0,m=None):
    """Wheel wells, with a rolled lip."""
    m=m or mat('#0a0a0b',MATTE)
    for a in ax:
        for s in(-1,1):
            P=[(a+Ra*math.cos(t),r+Ra*math.sin(t)) for t in np.linspace(0,2*pi,44 if kit.Q else 16,endpoint=False)];cut(o,prism(P,'z',s*(w-depth),s*(w+.4),m))
            if lip:
                ref=REF[o.name][0][0];L=[]
                for t in np.linspace(-.28,pi+.28,26 if kit.Q else 9):
                    x,y=a+(Ra+.004)*math.cos(t),r+(Ra+.004)*math.sin(t);h=ref.ray_cast(Vector((x,y,s*2)),Vector((0,0,-s)))
                    if h[0]:L.append((x,y,h[0].z-s*.006))
                if len(L)>3:tube(L,.011,lip,8 if kit.Q else 4,step=1)
def wells(ax,z,Ra,r):pass
def mirrors(x,y,z,m,arm=(-.0,-.05,-.1),s=(.085,.075,.1)):
    def f():
        o=ball((x,y,z),s,m,18 if kit.Q else 8);c=slab(.2,.4,.4,(x-s[0]*.45-.1,y,z),BLK(),0,keep=False);cut(o,c);lathe([(.0005,0),(s[1]*.86,0)],mat('#cfd8dc',CHROME),20 if kit.Q else 8,'x',(x-s[0]*.42,y,z)) if False else None
        q=[(z+s[2]*.86*math.cos(t),y+s[1]*.84*math.sin(t)) for t in np.linspace(0,2*pi,22 if kit.Q else 8,endpoint=False)];prism(q,'x',x-s[0]*.46,x-s[0]*.44,mat('#b9c6cc',CHROME),True);tube([(x+.02,y-.03,z-s[2]*.5),(x+arm[0]+.02,y+arm[1],z+arm[2])],.018,BLK(),8)
    both(f)
def handle(o,x,y,m=None):
    """Pull handle over a small dished recess."""
    if not kit.Q:return
    for s in(-1,1):
        h=REF[o.name][0][0].ray_cast(Vector((x,y,s*2)),Vector((0,0,-s)))
        if not h[0]:continue
        z=h[0].z;b=ball((x,y,z),(.062,.026,.016),mat('#0b0b0c',PLASTIC),16,keep=False);cut(o,b);tube([(x-.085,y+.004,z-s*.004),(x-.06,y+.004,z+s*.014),(x+.06,y+.004,z+s*.014),(x+.085,y+.004,z-s*.004)],[.008,.0095,.0095,.0095,.008],m or mat('#dfe3e6',CHROME),8)
def wiper(G,y0,z0,z1,y1):
    if not kit.Q:return
    P=[]
    for t in(0,.5,1):
        h=REF[G.name][0][0].ray_cast(Vector((4,y0+(y1-y0)*t,z0+(z1-z0)*t)),Vector((-1,0,0)))
        if h[0]:P.append((h[0].x+.022-.006*t,h[0].y,h[0].z))
    if len(P)>2:tube(P,.006,mat('#0b0b0c',PLASTIC),6);tube([(P[1][0]-.006,P[1][1]-.05,P[1][2]),(P[2][0]-.004,P[2][1]+.05,P[2][2]+(z1-z0)*.2)],.0075,mat('#070707',MATTE),6)
def insides(floor,dash,seats,c='#3a3632',wheel=None,back=None):
    x,y,w=dash;m=mat('#1d1d1f',MATTE);slab(.34,.2,w*2,(x,y,0),m,.06);slab(.2,.05,w*2-.06,(x+.1,y+.11,0),m,.025)
    if wheel:
        wx,wy,wz=wheel;T=Matrix.Translation((wx,wy,wz))@Matrix.Rotation(-1.15,4,'Z')@Matrix.Rotation(pi/2,4,'X');o=lathe([(.175+.013*math.cos(a),.013*math.sin(a)) for a in np.linspace(0,2*pi,8,endpoint=False)],mat('#121213',PLASTIC),32 if kit.Q else 12,closed=True);move(o,T);b=slab(.33,.05,.02,(0,0,0),mat('#121213',PLASTIC),.01);move(b,T);b=slab(.07,.07,.05,(0,0,-.02),mat('#121213',PLASTIC),.02);move(b,T)
    for q in seats:seat(*q)
def under(x0,x1,w,y):slab(x1-x0,.1,w*2,((x0+x1)/2,y,0),mat('#0b0b0c',MATTE),.03)
# ---- wheels
def alloy(r,t,c='#b9bec3',n=5,split=True,face='#c9ced2'):
    al=mat(c,ALLOY);tyre(r,t);rimbarrel(r,t,al);disc(r*.4,.02,mat('#6f7478',ALLOY),-t*.05);slab(.07,.1,.05,(r*.36,.02,-t*.02),mat('#8e2a22',PLASTIC),.012);disc(r*.6,.012,mat('#101011',MATTE),-t*.5);R=r*.655
    for i in range(n):
        for j in((-1,1) if split else(0,)):
            a=i/n*2*pi+j*.17;b=i/n*2*pi+j*.04;w0,w1=(.017,.013) if split else(.036,.026);P=[]
            for u in(0,.35,.7,1):
                q=b+(a-b)*u;rr=.05+(R-.05)*u;z=t*(.62-.26*(1-u)**1.5+.1*u*u);w=w0+(w1-w0)*u;C,S=math.cos(q),math.sin(q);P.append([(C*rr-S*w*1.25,S*rr+C*w*1.25,z-.03),(C*rr-S*w,S*rr+C*w,z),(C*rr,S*rr,z+.005),(C*rr+S*w,S*rr-C*w,z),(C*rr+S*w*1.25,S*rr-C*w*1.25,z-.03)])
            loft(P,mat(face,ALLOY))
    lathe([(.0005,t*.5),(.03,t*.5),(.034,t*.44),(.06,t*.4),(.064,t*.3)],mat(face,ALLOY),24 if kit.Q else 10);nuts(.052,t*.36)
def steel(r,t,c='#8b8f93',cap='#d6dadd',holes=8,rim=.66,capr=.34):
    m=mat(c,ALLOY);tyre(r,t,rim=rim);a=r*rim;rimbarrel(r,t,m,rim=rim);P=[(a*.9,t*.3),(a*.8,t*.42),(a*.72,t*.46),(a*.55,t*.3),(a*.4,t*.34),(.0005,t*.34)];o=lathe(P,m,48 if kit.Q else 14)
    if kit.Q:
        for i in range(holes):b=i/holes*2*pi;lathe([(.0005,t*.42),(a*.075,t*.42),(a*.07,t*.45),(.0005,t*.45)],mat('#070707',MATTE),14,'z',(math.cos(b)*a*.735,math.sin(b)*a*.735,.004))
    if cap:lathe([(r*capr,t*.33),(r*capr*.98,t*.42),(r*capr*.8,t*.6),(r*capr*.4,t*.68),(.0005,t*.7)],mat(cap,CHROME),36 if kit.Q else 12)
    nuts(a*.36 if not cap else r*capr*1.18,t*.34,5)
def wire(r,t,hub=.05,n=36,c='#cfd4d8',drum=True):
    ch=mat(c,CHROME);tyre(r,t,rim=.78,groove=3,knob=.0);a=r*.78;lathe([(a+.004,-t*.62),(a-.012,-t*.55),(a-.016,0),(a-.012,t*.55),(a+.004,t*.62),(a+.012,t*.66),(a+.0,t*.4),(a+.0,-t*.4),(a+.012,-t*.66)],ch,56 if kit.Q else 18,closed=True);w=t*1.25
    lathe([(.0005,-w),(.02,-w),(.022,-w*.8),(hub if drum else .03,-w*.72),(hub if drum else .03,-w*.2),(.028,0),(.028,w*.55),(.036,w*.6),(.036,w*.72),(.02,w*.78),(.018,w),(.0005,w)],mat('#a9aeb2',ALLOY),28 if kit.Q else 10)
    k=n if kit.Q else 12
    for i in range(k):q=i/k*2*pi;s=1 if i%2 else -1;e=.42*(1 if i%4<2 else -1);tube([(math.cos(q+e)*.034,math.sin(q+e)*.034,s*w*.62),(math.cos(q)*(a-.014),math.sin(q)*(a-.014),s*t*.12)],.0022,ch,4 if kit.Q else 3)
def duals(r,t):
    k=len(PARTS);steel(r,t*.52,'#b8b2a4',None,8,.6);nuts(r*.2,t*.18,8,None,.016)
    for o in PARTS[k:]:move(o,Matrix.Translation((0,0,t*.55)))
    k=len(PARTS);tyre(r,t*.5,rim=.6)
    for o in PARTS[k:]:move(o,Matrix.Translation((0,0,-t*.55)))
    lathe([(.0005,t*.5),(r*.2,t*.5),(r*.2,t*.75),(r*.12,t*.95),(.0005,t*.97)],mat('#4a4d50',ALLOY),20 if kit.Q else 10)
# ---- the hatchback
def car():
    P=mat('#ffffff',PAINT);ch=mat('#dfe3e6',CHROME);bk=BLK();S=dict(x0=-1.86,x1=1.95,R0=.42,R1=.62,n0=2.7,n1=2.35,y0=.60,y1=.50,c0=.16,c1=.27,
     belt=[(-1.9,.97),(-1.2,.985),(-.4,.955),(.5,.925),(.98,.905),(1.35,.85),(1.7,.76),(1.95,.66)],wide=[(-1.9,.79),(-1.2,.822),(0,.815),(1.1,.822),(1.6,.80),(1.95,.76)],sill=[(-1.9,.27),(-1.3,.23),(1.3,.21),(1.95,.21)],crown=lambda x:.035+.03*max(0,min(1,(x-.8)/.5)),axles=[-1.15,1.15],Ra=.355,flare=.022)
    T=tub(S,P);src=dup(T);H=dict(yb=.93,yt=1.50,xf=[(.93,1.12),(1.15,.80),(1.36,.42),(1.45,.24)],xr=[(.93,-1.80),(1.2,-1.72),(1.42,-1.52)],w=[(.93,.775),(1.2,.705),(1.45,.60)],bf=.13,br=.05,rc=.1,rt=.075,dome=.03)
    side=rnd([(.86,.985),(.30,1.375),(-.75,1.40),(-1.33,1.345),(-1.50,1.13),(-1.36,1.02)],[.05,.06,.08,.07,.09,.05]);pan=[rnd([(.60,1.0),(.23,1.355),(-.30,1.372),(-.33,1.005)],.03),rnd([(-.42,1.005),(-.385,1.372),(-.95,1.375),(-1.04,1.015)],.03),rnd([(-1.12,1.03),(-1.03,1.365),(-1.30,1.325),(-1.45,1.13),(-1.34,1.035)],.03)]
    ws=rnd([(-.66,.955),(.66,.955),(.545,1.41),(-.545,1.41)],.06);rw=rnd([(-.60,1.04),(.60,1.04),(.52,1.39),(-.52,1.39)],.07);A,B,G=cabin(H,P,side,pan,ws,rw)
    # openings: cockpit, wheel wells, doors, bonnet, hatch, bumpers, fuel flap
    cut(T,prism(rnd([(.98,-.66),(.98,.66),(-1.62,.62),(-1.62,-.62)],.1),'y',.42,1.4,mat('#1c1b1c',MATTE)));arches(T,S['axles'],.355,.3,.82,lip=P)
    d1=rnd([(.66,.31),(.70,.62),(.66,1.2),(-.355,1.2),(-.355,.31)],[.09,.2,.02,.02,.06]);d2=rnd([(-.365,.31),(-.365,1.2),(-1.16,1.2),(-1.10,.78),(-.80,.42),(-.74,.31)],[.06,.02,.02,.16,.1,.05])
    for s in(-1,1):seam(T,d1,'z',s*.55,s*1.1);seam(T,d2,'z',s*.55,s*1.1);seam(T,[(1.94,.66),(1.62,.655),(1.47,.60),(1.42,.52)],'z',s*.45,s*1.1,closed=False);seam(T,[(-1.44,.55),(-1.52,.63),(-1.95,.66)],'z',s*.45,s*1.1,closed=False);seam(T,rnd([(-1.34,.72),(-1.34,.85),(-1.46,.85),(-1.46,.72)],.03),'z',.55,1.1) if s>0 else 0
    seam(T,rnd([(.98,-.66),(1.20,-.70),(1.60,-.68),(1.80,-.52),(1.84,0),(1.80,.52),(1.60,.68),(1.20,.70),(.98,.66)],.06),'y',.70,1.4,closed=True);seam(T,rnd([(-.60,.52),(-.66,.66),(-.66,1.4),(.66,1.4),(.66,.66),(.60,.52)],.05),'x',-2.4,-1.45)
    # nose: lamps, grille, lower intake, fog lamps
    for s in(-1,1):
        L=rnd([(s*.40,.655),(s*.47,.735),(s*.70,.80),(s*.80,.78),(s*.77,.70),(s*.62,.635)],[.03,.04,.05,.05,.05,.04]);patch(src,L,'x',1.1,3,mat('#ffffff',LENS),-.001);cut(T,prism(L,'x',1.44,3,mat('#1a1b1d',PLASTIC)))
        h=hit(src,(3,.70,s*.52),(-1,0,0));bowl((h.x-.03,.695,s*.515),.043,depth=.07);h2=hit(src,(3,.74,s*.65),(-1,0,0));bowl((h2.x-.035,.735,s*.645),.044,depth=.07);ball((h2.x-.075,.755,s*.735),(.03,.02,.022),mat('#e8861c',AMBER),12)
        F=[(s*.60+.052*math.cos(a),.36+.045*math.sin(a)) for a in np.linspace(0,2*pi,24,endpoint=False)];f=hit(src,(3,.36,s*.60),(-1,0,0));cut(T,prism(F,'x',f.x-.06,3,bk));bowl((f.x-.012,.36,s*.60),.038,depth=.03);lens((f.x-.01,.36,s*.60),.04,1,.012)
        t=rnd([(s*.60,.70),(s*.58,.93),(s*.70,1.0),(s*.84,.95),(s*.84,.70)],.03);patch(src,t,'x',-3,-1.40,mat('#8d1015',TAIL),.004);t2=rnd([(s*.62,.80),(s*.615,.85),(s*.84,.85),(s*.84,.80)],.01);patch(src,t2,'x',-3,-1.42,mat('#d9d4cc',LENS),.006)
    g=rnd([(-.36,.665),(-.30,.60),(.30,.60),(.36,.665)],.025);cut(T,prism(g,'x',1.70,3,mat('#0a0a0b',MATTE)));low=rnd([(-.46,.45),(-.40,.31),(.40,.31),(.46,.45)],.04);cut(T,prism(low,'x',1.74,3,mat('#0a0a0b',MATTE)))
    for y in(.335,.365,.395,.425):
        P0=[(hit(src,(3,y,z),(-1,0,0)).x-.02,y,z) for z in np.linspace(-.40,.40,9)];tube(P0,.0055,bk,5,step=1)
    b=[(hit(src,(3,.633,z),(-1,0,0)).x-.004,.633,z) for z in np.linspace(-.335,.335,9)];tube(b,.011,ch,8,step=1);c=hit(src,(3,.64,0),(-1,0,0));lathe([(.0005,.012),(.03,.012),(.042,.008),(.044,0),(.0005,0)],ch,28,'x',(c.x-.002,.636,0))
    # sills and skirts in bare plastic, side strip, trim
    for s in(-1,1):
        patch(src,[(-.77,.2),(.77,.2),(.77,.285),(-.77,.285)],'z',s*.5,s*1.2,bk,.004);patch(src,rnd([(-1.02,.50),(-.76,.47),(.74,.47),(.74,.515),(-.76,.515),(-1.0,.545)],.008),'z',s*.5,s*1.2,bk,.007) if kit.Q else 0
    patch(src,rnd([(-.62,.27),(-.55,.40),(.55,.40),(.62,.27)],.03),'x',-3,-1.5,bk,.004);handle(T,-.24,.835,P);handle(T,-1.0,.845,P);mirrors(.735,1.035,.885,P,(-.02,-.05,-.12));wiper(G,.985,.12,-.36,1.10);wiper(G,.985,-.36,-.62,1.18) if False else None
    tube([(-1.0,1.50,-.28),(-1.18,1.62,-.28)],.004,bk,5);insides(.4,(.80,.82,.62),[((.06,.58,.35),.5,.60),((.06,.58,-.35),.5,.60),((-.92,.60,0),1.16,.52,'#3a3632',False),((-.92,.60,.36),.01,.52),((-.92,.60,-.36),.01,.52)],wheel=(.52,.93,.35));under(-1.5,1.5,.62,.25)
    slab(.05,.05,.1,(.68,1.36,0),mat('#101012',PLASTIC),.015);plate(hit(src,(3,.52,0),(-1,0,0)).x+.004,.52,0,'+x');plate(hit(src,(-3,.62,0),(1,0,0)).x-.006,.60,0,'-x');text('SWAGAT',.05,(hit(src,(-3,.80,.42),(1,0,0)).x-.004,.80,.42),'-x',ch)
    tube([(-1.5,.25,-.45),(-1.80,.235,-.45)],.024,mat('#8d9194',CHROME),12);drop(src)
W_car=lambda:alloy(.3,.1)
WHEELS={'car':[(1.15,.73,.3,'car'),(1.15,-.73,.3,'car'),(-1.15,.73,.3,'car'),(-1.15,-.73,.3,'car')]}
