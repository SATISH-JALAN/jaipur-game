"""Composes and renders the background music. python tools/music/make.py OUT_DIR [track ...]   (needs numpy, scipy, ffmpeg)
Nothing is sampled. Each instrument is a physical-style model:
 - plucked strings: a stack of partials whose brightness slides downward as the note dies, which is what a curved sitar bridge does ("jawari")
 - flute: a few partials with breath noise, slow vibrato and gliding pitch
 - tabla: the loaded right drum rings at whole-number ratios (C. V. Raman, 1920); the left drum bends its pitch under the hand
 - room: a decaying stereo noise tail, convolved"""
import sys,subprocess,numpy as np
from scipy.signal import fftconvolve,butter,sosfilt
SR=44100;SA=146.83;R=np.random.default_rng(7);hz=lambda n:SA*2**(n/12)
def bp(x,a,b):return sosfilt(butter(2,[a,b],'bandpass',fs=SR,output='sos'),x)
def pitch(n,dur,bend=()):
    """bend: (time, semitones) points, joined smoothly"""
    t=np.arange(int(dur*SR))/SR;c=np.full(t.size,float(n))
    if bend:
        T=[0]+[b[0] for b in bend];S=[0]+[b[1] for b in bend];u=np.interp(t,T,S);k=int(.045*SR);u=np.convolve(np.pad(u,(k,k),'edge'),np.hanning(2*k+1)/np.hanning(2*k+1).sum(),'valid')[:t.size];c=c+u
    return t,hz(c)
def string(n,dur,v=1,bend=(),buzz=1.,tau=1.5,H=26,pos=.13,attack=.0018):
    t,f=pitch(n,dur,bend);ph=2*np.pi*np.cumsum(f)/SR;f0=f[0];H=int(min(H,15000/f0));o=np.zeros(t.size);B=.00006
    for h in range(1,H+1):
        a=abs(np.sin(np.pi*h*pos))/h**.75;d=tau/(1+.09*h**1.15)*(220/f0)**.35;centre=2+14*np.exp(-t/(.28+.1*tau)) ;j=1+buzz*1.9*np.exp(-((h-centre)/3.2)**2)
        o+=a*j*np.exp(-t/d)*np.sin(ph*h*np.sqrt(1+B*h*h)+R.uniform(0,6.28)*.3)
    o*=np.minimum(1,t/attack);e=int(.012*SR);o[:e]+=bp(R.normal(size=e*4),900,5000)[:e]*np.hanning(e)*.9;o[-600:]*=np.linspace(1,0,600);return o*v*.16
def flute(n,dur,v=1,bend=(),vib=.22):
    t,f=pitch(n,dur,bend);w=np.minimum(1,np.maximum(0,(t-.35)/.5));f=f*2**(vib*w*np.sin(2*np.pi*5.1*t+R.uniform(0,6))/12);ph=2*np.pi*np.cumsum(f)/SR;env=np.minimum(1,t/.075)*np.minimum(1,(dur-t)/.11)*(1+.1*np.sin(2*np.pi*4.9*t));o=np.sin(ph)+.42*np.sin(2*ph+.4)*env+.2*np.sin(3*ph)+.07*np.sin(4*ph);nz=bp(R.normal(size=t.size),max(300,f.mean()*.9),min(9000,f.mean()*3.2));return(o+nz*(.16+.5*np.exp(-t/.05)))*env*v*.15
def bowed(n,dur,v=1,bend=()):
    t,f=pitch(n,dur,bend);f=f*2**(.16*np.sin(2*np.pi*5.6*t)*np.minimum(1,t/.4)/12);ph=2*np.pi*np.cumsum(f)/SR;o=sum(np.sin(h*ph)/h**.95*(1+1.4*np.exp(-((h*f.mean()-1150)/420)**2)+.9*np.exp(-((h*f.mean()-2700)/600)**2)) for h in range(1,int(min(24,11000/f.mean()))));env=np.minimum(1,t/.12)*np.minimum(1,(dur-t)/.16);return(o+bp(R.normal(size=t.size),1500,6000)*.04)*env*v*.085
def reed(n,dur,v=1):
    t,f=pitch(n,dur);env=np.minimum(1,t/.05)*np.minimum(1,(dur-t)/.07);o=0
    for c in(-.035,.04): ph=2*np.pi*np.cumsum(f*2**(c/12))/SR;o=o+sum(np.sin(h*ph)/h**1.05*(1.25 if h%2 else .8) for h in range(1,int(min(18,9000/f.mean()))))
    return o*env*v*.055
def modal(fr,am,ta,dur,bend=0,noise=.2,nf=(800,6000)):
    t=np.arange(int(dur*SR))/SR;o=sum(a*np.exp(-t/d)*np.sin(2*np.pi*f*(t+bend*np.exp(-t/.05)*.05)) for f,a,d in zip(fr,am,ta));e=int(.02*SR);nz=bp(R.normal(size=SR//5),*nf)[:e*3];o[:nz.size]+=nz*np.exp(-np.arange(nz.size)/SR/.006)*noise*3;return o*np.minimum(1,t/.0007)
D0=hz(12)
def tabla(b,v=1):
    dur=.9
    if b in('na','ta'):o=modal([D0,2*D0,3*D0,4*D0,5*D0],[.25,1,.75,.35,.2],[.12,.34,.26,.18,.12],dur,0,.35)
    elif b=='tin':o=modal([D0,2*D0,3*D0],[.9,.55,.2],[.5,.3,.2],dur,0,.12)
    elif b in('te','re','ki'):o=modal([D0*1.4,D0*2.7,D0*3.9],[.5,.3,.2],[.035,.025,.02],.25,0,.5,(500,4500))
    elif b in('ge','dha','dhin'):
        t=np.arange(int(dur*SR))/SR;f=74+30*np.exp(-t/.045)+16*np.minimum(1,t/.22)*np.exp(-t/.5);ph=2*np.pi*np.cumsum(f)/SR;o=(np.sin(ph)+.3*np.sin(2*ph)*np.exp(-t/.1))*np.exp(-t/.33)*np.minimum(1,t/.002)*1.25;o[:900]+=bp(R.normal(size=900),150,900)*np.hanning(900)*.5
        if b!='ge':q=tabla('na' if b=='dha' else 'tin',.8)/.22;o[:q.size]+=q[:o.size]
    return o*v*.22
def dhol(b,v=1):
    t=np.arange(int(.7*SR))/SR
    if b=='D':f=62+58*np.exp(-t/.03);o=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.2)*1.5;o[:1200]+=bp(R.normal(size=1200),200,1800)*np.hanning(1200)*.8
    else:o=modal([330,515,745,1010],[.8,.7,.4,.3],[.09,.07,.05,.04],.5,0,.8,(1200,8000))[:t.size]*(.8 if b=='k' else .5)
    return o*v*.3
def clap(v=1):
    o=np.zeros(int(.3*SR))
    for d in(0,.009,.021):i=int(d*SR);n=int(.16*SR);o[i:i+n]+=bp(R.normal(size=n),900,3400)*np.exp(-np.arange(n)/SR/.028)
    return o*v*.3
def shaker(v=1):n=int(.09*SR);return bp(R.normal(size=n),5000,12000)*np.hanning(n)*v*.12
class Track:
    def __init__(s,sec):s.D=sec;n=int((sec+4)*SR);s.dry=np.zeros((2,n));s.wet=np.zeros((2,n))
    def put(s,x,t,pan=0,send=.3):
        i=int((t+R.normal(0,.0035))*SR);i=max(0,i);x=x[:max(0,s.dry.shape[1]-i)];a=(pan+1)*np.pi/4
        for c,g in((0,np.cos(a)),(1,np.sin(a))):s.dry[c,i:i+x.size]+=x*g;s.wet[c,i:i+x.size]+=x*g*send
    def done(s,out,size=1.9,level=.115):
        n=int(size*SR);t=np.arange(n)/SR;o=[]
        for c in(0,1):ir=bp(R.normal(size=n),180,5200)*np.exp(-t/(size/5.5))*np.minimum(1,t/.012);ir/=np.sqrt((ir**2).sum());o.append(s.dry[c]+fftconvolve(s.wet[c],ir)[:s.dry.shape[1]])
        x=np.array(o);x=sosfilt(butter(2,38,'highpass',fs=SR,output='sos'),x);x*=level/np.sqrt((x**2).mean());x=np.tanh(x*1.15)/1.15;k=int(1.2*SR);x[:,-k:]*=np.linspace(1,0,k);x[:,:900]*=np.linspace(0,1,900)
        p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-codec:a','libmp3lame','-b:a','112k',out],stdin=subprocess.PIPE);p.communicate(x.T.astype('<f4').tobytes());print(out,'length',round(s.D,3),'peak',round(float(np.abs(x).max()),2),flush=True)
def tanpura(T,first=7,v=.5,gap=1.05):
    pat=[first-12,0,0,-12];t=0;i=0
    while t<T.D-.5:T.put(string(pat[i%4],5.2,v*(1.1 if i%4==3 else .8),buzz=2.1,tau=3.4,H=34,pos=.31,attack=.006),t,[-.45,-.1,.15,.45][i%4],.35);t+=gap*(1.35 if i%4==3 else 1);i+=1
def melody(T,play,notes,t0,beat,pan=0,send=.4,**k):
    """notes: 'degree:beats' in semitones from Sa; a>b glides, ~ shakes, - rests, * plays softly"""
    t=t0
    for w in notes.split():
        n,_,d=w.partition(':');d=float(d or 1)*beat;soft=.62 if '*' in n else 1;n=n.replace('*','')
        if n!='-':
            sh='~' in n;n=n.replace('~','');p=[float(q) for q in n.split('>')];b=[]
            if len(p)>1:
                st=d/len(p)
                for i,q in enumerate(p[1:],1):b+=[(st*i-.03,p[i-1]-p[0]),(st*i+.1,q-p[0])]
            if sh:b=[(d*x/8,(.0 if x%2 else 1.0)) for x in range(1,8)]+[(d,0)]
            ln=max(d*1.03,k.get('ring',0) or d*1.03);T.put(play(p[0],ln,soft*R.uniform(.88,1.05),b),t,pan,send)
        t+=d
    return t
def taal(T,bols,t0,beat,cycles,v=1,kit=tabla,fill=None,pan=.12):
    b=bols.split();L=len(b)
    for c in range(cycles):
        q=fill.split() if fill and c%4==3 else b
        for i,x in enumerate(q):
            for j,y in enumerate(x.split('+')):
                if y!='-':T.put(kit(y,v*R.uniform(.82,1.05)*(1.15 if i==0 else 1)),t0+(c*L+(i+j/len(x.split('+')))*(L/len(q)))*beat,pan*(-1 if y in('ge','D') else 1),.16)
    return t0+cycles*L*beat
sitar=lambda n,d,v,b:string(n,max(d,1.5),v,b,1.25,1.25)
sant=lambda n,d,v,b:string(n,2.3,v,b,.15,1.1,18,.21,.0008)
fl=lambda n,d,v,b:flute(n,d,v,b);bo=lambda n,d,v,b:bowed(n,d,v,b);oud=lambda n,d,v,b:string(n,max(d,.9),v*1.2,b,.35,.6,16,.2)
low=lambda n,d,v,b:string(n,max(d,.7),v*1.5,b,.2,.55,12,.25)
def dawn():
    # Bhairav: the flat second and sixth sway. Flute alone over the drone
    T=Track(92);tanpura(T,7,.55);b=.92;t=7*b*.5
    for p in('0:2 -:.5 1~:2.5 0:2 -:1','4:1 5:1 7:1.5 8~:2.5 7:2 -:1','7*:.5 5*:.5 4:1.5 5>4:1 1~:2.5 0:3 -:1.5','7:1 8:1 11:1 12:3 -:.5 13~:2 12:2.5 -:1','12:.7 11:.8 8~:2.3 7:2 5:.7 4:1.3 -:.6','5>4:1.2 1~:2.6 0:4 -:1.5','4:1 5>7:1.6 8~:2 7:1.2 5>4:1.4 1~:2.4 0:4'):t=melody(T,fl,p,t,b,-.15,.55)
    t=20*b
    while t<88:T.put(sant(R.choice([0,7,12,-5]),2,.28,()),t,.5,.6);t+=R.choice([3,4,5])*b
    return T,2.6
def day():
    # Brindavani Sarang, the raga of noon: 0 2 5 7 10(11). Sitar and tabla in eight
    b=60/104;T=Track(8*b*22);tanpura(T,7,.33,b*2)
    A='0:1 2:1 5:1 7:1 5>2:1.5 -:.5 2:1 0:1';A2='-2:.5 0:.5 2:1 5:.5 7:.5 5:1 2~:1.5 0:.5 -2:1 0:1';B='7:1 10:.5 12:1.5 11:.5 12:.5 14:1 12:1 10:1 7:1';B2='12:.5 14:.5 17>14:1 12:.5 10:.5 7:1 5:.5 7:.5 5>2:1 0:2';C='7:.5 7*:.5 5:.5 7:.5 10:.5 7:.5 5:.5 2:.5 5:.5 5*:.5 2:.5 0:.5 -2:.5 0:.5 2:1'
    t=2*8*b
    for i,p in enumerate([A,A2,A,C,B,B2,B,B2,A,A2,C,A,None,None,B,B2,C,A2,A,A]):
        if p:melody(T,sitar,p,t+i*8*b,b,-.25,.32)
    for i in(12,13):melody(T,fl,['7:2 10:1 12:3 10:1 7:1','5:1 7:1 5>2:2 0:3 -:1'][i-12],t+i*8*b,b,.3,.5)
    for i in(4,6,14):melody(T,fl,'12*:6 -:2',t+i*8*b,b,.35,.5)
    taal(T,'dha ge na+te tin na ki dhin na',2*8*b,b,20,.95,fill='dha te+te dha te+te dhin+na dha+na dhin+na dha');return T,1.6
def evening():
    # Yaman: raised fourth, all calm. Bowed strings answer the sitar
    b=60/76;T=Track(8*b*14);tanpura(T,11,.42,b*1.5);t=8*b
    P=[('s','-1:1 2:1 4:2 6>4:1 2:1 0:2'),('b','4:1 6:1 7:3 6>4:1.5 2:1.5'),('s','6:1 9:1 11:1 12:3 -:2'),('b','14:1.5 12:.5 11:2 9:1 7:3'),('s','9:.5 11:.5 9:.5 7:.5 6:.5 4:1.5 2:1 4>2:1 0:2'),('b','4:2 6:1 9:2 7:3'),('s','11:.5 12:.5 14:1 16>14:1.5 12:.5 11:1 9:1 11:2'),('b','12:3 11:1 9:1 7:1 6>4:2'),('s','4:.5 6:.5 7:1 4:1 2:1 -1:1 2>0:1 0:2'),('b','2:1 4:1 6:1 7:1 4:2 2:1 0:1'),('s','-1:1 2:1 4:2 2:1 -1:.5 0:2.5')]
    for i,(k,p) in enumerate(P):melody(T,sitar if k=='s' else bo,p,t+i*8*b,b,-.25 if k=='s' else .28,.45)
    taal(T,'dhin na dhin dhin na tin na dhin',2*8*b,b,11,.62,fill='dhin na dhin te+te na tin na+na dhin+na');return T,2.3
def night():
    # Malkauns: five notes, no second or fifth. Santoor, few and far between
    T=Track(96);tanpura(T,5,.5,1.2);b=.78;t=5
    for p in('0:1 3:1 5:2 3*:1 0:2 -:2','-2:1 0:1 3:3 5>3:1.5 0:2.5 -:2','5:1 8:1 10:2 8:1 5:2 -:3','8*:.5 10*:.5 12:3 10:1 8:1 5:3 -:3','12:1 15>12:2 10:1 8:2 5:1 3:2 -:3','3:1 5:1 8>5:2 3:1 0:4 -:3','-4:1 -2:1 0:5 -:3','5:1 3:1 0:1 -2:1 0:5'):t=melody(T,sant,p,t,b,-.2,.65)
    for q,p in((14,'0:6 -2>0:5'),(44,'5:5 3:2 0:6'),(74,'8:3 5:3 3>0:6')):melody(T,lambda n,d,v,bb:flute(n,d,v*.55,bb),p,q,b,.35,.7)
    return T,3
def folk():
    # A Rajasthani wedding street: reed and dhol, major with a teasing flat seventh
    b=60/132;T=Track(8*b*32);A='7:1 9:.5 7:.5 5:1 4:1 5:.5 4:.5 2:1 0:2';B='0:.5 2:.5 4:1 5:1 7:1 9:.5 10:.5 9:1 7:2';C='12:1 12:.5 14:.5 12:1 10:1 9:.5 10:.5 9:.5 7:.5 5:1 7:1';E='4:.5 5:.5 7:.5 5:.5 4:1 2:1 4:.5 2:.5 0:.5 -1:.5 0:2'
    S=[None,None,A,E,A,E,B,E,B,E,C,E,C,E,A,E,None,None,B,C,B,E,A,E,C,C,B,E,A,E,A,E]
    for i,p in enumerate(S):
        if p:
            melody(T,lambda n,d,v,bb:reed(n,d*.96,v),p,i*8*b,b,-.2,.3)
            if i>9:melody(T,oud,p,i*8*b,b,.3,.25)
            if i%8>3:melody(T,lambda n,d,v,bb:flute(n+12,d,v*.5,bb),p,i*8*b,b,.35,.4)
        for q in(0,3,4,6):T.put(low([0,0,7,0][[0,3,4,6].index(q)]-24+(5 if p in(C,) and q>3 else 0),b,.55,()),(i*8+q)*b,0,.1)
    taal(T,'D+t k+t D+k t+k D+t k+D -+D k+t',0,b,32,.9,dhol,'D+k k+k D+k D+k D+D k+k D+k k+k',.2)
    for i in range(32*4):
        if i>7:T.put(clap(.55 if i%2 else .3),(i*2+1)*b,.4*(-1)**i,.3)
    return T,1.3
def chase():
    # Low plucked pattern in seven-beat unease, straightened to eight; drums close, flute shrieks far off
    b=60/152;T=Track(16*b*14)
    r=['0 0* 12 0* 1 0* 10 0* 0 0* 12 8 7 0* 1 0*','0 0* 12 0* 1 0* 13 0* 12 10 8 7 5 4 1 0*','5 5* 17 5* 6 5* 13 5* 5 5* 12 10 8 7 5 4','0 1 4 5 7 8 10 12 13 12 10 8 7 5 4 1']
    for c in range(14):
        k=[0,1,0,1,2,1,0,3,0,1,2,1,0,3][c]
        melody(T,lambda n,d,v,bb:low(n-24,d,v*.8,bb),' '.join(x+':.5' for x in r[k].split()*2),c*16*b,b,0,.08)
        if c>1:melody(T,sitar,' '.join(x+':.5' for x in r[k].split()),c*16*b+(8*b if c%2 else 0),b,-.35,.2)
        if c in(4,5,10,11):melody(T,bo,'12:6 13:2 12:3 10:1 8:4' if c%2==0 else '7:4 8:2 7:2 5:2 4:2 1:2 0:2',c*16*b,b,.35,.45)
        if c in(7,13):melody(T,lambda n,d,v,bb:flute(n+12,d,v*.8,bb),'12:3 13>12:3 10:2 8:4 7:4',c*16*b,b,.45,.6)
        for i in range(32):T.put(shaker(.9 if i%4==2 else .5),(c*16+i/2)*b,.5,.1)
    taal(T,'D k+k D+D k D k+t D k+k',0,b,28,1.05,dhol,'D+D k+k D+k k+k D+D D+D k+k k+k',.18);taal(T,'- te+te - na+te - te+te na te+re',32*b,b,24,.7);return T,.9
def road():
    # For driving: Kafi, easy and rolling
    b=60/112;T=Track(8*b*28);tanpura(T,7,.22,b*2);A='7:1 5:.5 3:.5 5:1 7:1 10:1 9:.5 7:.5 5:2';B='0:.5 2:.5 3:1 5:.5 3:.5 2:1 3:.5 2:.5 0:1 -2:1 0:1';C='12:1.5 10:.5 9:.5 10:.5 9:.5 7:.5 5:.5 7:.5 9:1 7:2';E='3:.5 5:.5 7:.5 9:.5 10:1 12:1 14>12:1 10:.5 9:.5 7:2'
    S=[None,None,A,B,A,B,C,E,C,B,A,B,None,None,C,E,C,B,A,B,E,B,E,C,A,B,A,B];bass=[0,0,0,-2,-4,-4,-2,-2]
    for i,p in enumerate(S):
        if p:melody(T,oud if i%4<2 else sitar,p,i*8*b,b,-.28,.28)
        if p and i in(6,7,14,15,20,21,22,23):melody(T,fl,p,i*8*b,b,.32,.42)
        if i in(12,13):melody(T,fl,'12:3 10:1 9:2 7:2' if i==12 else '10:1 9:1 7:2 5:1 3:1 5:2',i*8*b,b,.2,.5)
        r=bass[i%8]
        for q,n in((0,0),(1.5,0),(3,7),(4,12),(5.5,7),(7,0)):T.put(low(r-24+n,b,.7,()),(i*8+q)*b,.05,.08)
        for q in range(16):T.put(shaker(.75 if q%4==2 else .35),(i*8+q/2)*b,.45,.1)
    taal(T,'dha na+te ge+na te dha+te na dhin na',8*b,b,27,.9,fill='dha+te te+te dha+te te+te dhin+na ge+na dhin+na ge');return T,1.2
if __name__=='__main__':
    A=dict(dawn=dawn,day=day,evening=evening,night=night,folk=folk,chase=chase,road=road)
    for n in sys.argv[2:] or A:T,s=A[n]();T.done(f'{sys.argv[1]}/{n}.mp3',s)
