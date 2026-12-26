"""Mixes the film: python tools/film/mix.py WORK_DIR   Music from score.wav, the game's own recorded sound cut the same way as the picture, and moves of air on the cuts."""
import sys,json,re,subprocess,pathlib,numpy as np
from scipy.signal import butter,sosfilt
W=pathlib.Path(sys.argv[1]);SR=48000;R=np.random.default_rng(3);BAR=2.4;HERE=pathlib.Path(__file__).parent
D=json.loads(subprocess.run(['node',str(HERE/'cut.js')],capture_output=True).stdout.decode('utf8'));CUT=[tuple(c[:4]) for c in D['LIST']];OFF=[(c[5] if len(c)>5 and c[5] else 0)/60 for c in D['LIST']];VOICE=D['VOICE']
END=CUT[-1][1]+CUT[-1][2];N=int(END*BAR*SR)
def read(f):
    b=subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;return np.frombuffer(b,'<f4').reshape(-1,2).astype(np.float64)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'bandpass',fs=SR,output='sos'),x,axis=0)
m=read(W/'score.wav')[:N];music=np.zeros((N,2));music[:len(m)]=m
where={};first={}
for f in sorted(W.glob('raw/sound-*.json')):
    raw=np.fromfile(f.with_suffix('.f32'),'<f4').reshape(-1,2).astype(np.float64)
    for c in json.loads(f.read_text()):(where if f.stem.startswith('sound-v') else first)[c['name']]=(raw,c['t0'],c['n'])
# the sound was recorded twice: when filming, and again with nobody talking. These scenes went a little differently the second time, so they keep
# their first sound: from the start if nobody talks in it, or from the second at which the last passer-by has finished
KEEP=dict(stakes=0)
for c,t in KEEP.items():
    raw,t0,k=first[c];n=int(k/60*SR);a=raw[int(t0*SR):int(t0*SR)+n].copy()
    if t:
        R2,T0,_=where[c];b=R2[int(T0*SR):int(T0*SR)+n];m=min(len(a),len(b));g=np.clip((np.arange(m)/SR-t)/.5+.5,0,1)[:,None];a=a[:m]*np.sqrt(g)+b[:m]*np.sqrt(1-g)
    where[c]=(a,0,k)
# how loud the game is in each scene, against the music
LEVEL=dict(walk=.6,talk=1.,shop=.6,chai=.6,swap=.3,letter=.25,site=.5,stakes=.9,derby=.85,two=.85,truck=.75,deed=.8,aarti=.2,final=.85,climb=.9,won=.6,home=.3,**{'tour_'+k:.35 for k in 'roofs chaupar johari jantar palace jal fort albert mela patrika'.split()},bike=.95,race=.85,jump=.95,pots=.85,chase=.95,bust=1.,well=.9,kite=.6,holi=.7,teej=.7,ravan=.9,diwali=.9,rani=.85,passed=.6)
game=np.zeros((N,2));duck=np.ones(N)
def fade(x,a=.03,b=.08):
    i,k=int(a*SR),int(b*SR);x[:i]*=np.linspace(0,1,i)[:,None];x[-k:]*=np.linspace(1,0,k)[:,None];return x
for (c,b,n,tr),o in zip(CUT,OFF):
    if c not in where:print('no sound for',c);continue
    raw,t0,k=where[c];s=int((t0+o)*SR);x=raw[s:s+int(n*BAR*SR)].copy();rms=np.sqrt((x**2).mean());g=min(9,.075/max(rms,1e-4))*LEVEL.get(c,.8);x=fade(np.tanh(x*g*1.1)/1.1);i=int(b*BAR*SR);game[i:i+len(x)]+=x;print(f'{c:7} rms {rms:.4f} gain {g:.2f}')
    ev=json.loads((W/f'raw/{c}/hud.json').read_text(encoding='utf8'))['ev']
    for e in ev:
        if e[0]/60<o:continue
        if e[1]=='say' and e[4]:a=i+int((e[0]/60-o)*SR);d=int(min(6.9,.45+len(e[3])/14.5)*SR);duck[a:min(a+d,i+int(n*BAR*SR))]=.3
        if e[1]=='over':a=i+int((e[0]/60-o)*SR);duck[a:i+int(n*BAR*SR)]=np.minimum(duck[a:i+int(n*BAR*SR)],.6)
# the story, spoken: recorded lines laid over the picture, with everything else drawn back a little
speech=np.zeros((N,2));under=np.ones(N)
for v in VOICE:
    y=read(W/f"vo/{v['id']}.wav").copy();y=fade(y,.006,.03);y=y-sosfilt(butter(2,70,fs=SR,output='sos'),y,axis=0)*0
    q=np.sqrt((y[np.abs(y).max(1)>.02]**2).mean());y=np.tanh(y*(.235/q));a=int(v['at']*SR);y=y[:N-a];speech[a:a+len(y)]+=y;p0,p1=max(0,a-int(.14*SR)),a+len(y)+int(.12*SR);under[p0:p1]=.20;duck[p0:p1]=.27
under=sosfilt(butter(1,3.2,fs=SR,output='sos'),under-1)+1
k=int(.18*SR);duck=np.convolve(np.pad(duck,(k//2,k-k//2-1),'edge'),np.hanning(k)/np.hanning(k).sum(),'valid')[:N] if False else sosfilt(butter(1,3.2,fs=SR,output='sos'),duck-1)+1
air=np.zeros((N,2))
def put(x,t,g=1,pan=(0,0)):
    i=int(t*SR);
    if i<0:x=x[-i:];i=0
    x=x[:N-i];p=np.linspace(pan[0],pan[1],len(x));air[i:i+len(x),0]+=x*g*np.cos((p+1)*np.pi/4);air[i:i+len(x),1]+=x*g*np.sin((p+1)*np.pi/4)
def whoosh(d=.62,lo=350,hi=5200):
    n=int(d*SR);t=np.linspace(0,1,n);x=R.normal(size=n);e=np.exp(-((t-.45)/.17)**2);k=np.exp(-((t-.45)/.13)**2);return(bp(x,lo,lo*3)*(1-k)+bp(x,hi/4,hi)*k)*e*.55
def thud():
    n=int(.9*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*np.cumsum(44+90*np.exp(-t/.03))/SR)*np.exp(-t/.22)*.6
def crackle():
    n=int(.36*SR);x=np.zeros(n);i=0
    while i<n:d=int(R.uniform(.008,.05)*SR);f=R.choice([90,180,420,1300,3100]);x[i:i+d]=np.sign(np.sin(2*np.pi*f*np.arange(min(d,n-i))/SR))*R.choice([0,.12,.2]);i+=d
    return x
for c,b,n,tr in CUT[1:]:
    t=b*BAR
    if c.startswith('cast:'):
        for i in range(3 if c.count(',')==2 else 2):put(whoosh(.4,500,7000),t+i*(.6 if c.count(',')==2 else 1.2)-.12,.5,(-.6+.6*i,-.5+.6*i))
    if tr.startswith('whip'):put(whoosh(),t-.3,.8,(.8,-.8) if tr=='whipL' else (-.8,.8))
    if tr in('zoom','spin'):put(whoosh(.7,250,6500),t-.33,.95);put(thud(),t,.7)
    if tr=='flash':put(thud(),t,.9);put(whoosh(.8,500,8000)[::-1],t-.1,.5)
    if tr=='glitch':put(crackle(),t-.05,.9);put(thud(),t,.8)
    if tr in('kite','paint'):put(whoosh(.8,300,3600),t-.12,.6,(-.4,.4))
x=music*duck[:,None]*.8+game*under[:,None]+air*.42+speech;x=np.tanh(x*1.05);x[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.2:LRA=9','-ar','48000','-c:a','pcm_s16le',str(W/'mix.wav')],stdin=subprocess.PIPE);p.communicate(x.astype('<f4').tobytes());print('mixed',N/SR,'s')
