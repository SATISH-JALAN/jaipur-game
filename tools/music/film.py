"""The soundtrack of the gameplay film: 58 bars at 100 beats a minute, one section per scene. python tools/music/film.py OUT.wav
Uses the instruments of make.py, plus a deep drum bass, hats, a snare and risers. Nothing is sampled."""
import sys,subprocess,numpy as np,make as M
from make import *
b=.6;BAR=4*b;T=Track(58*BAR)
SH=0
def at(bar,beat=0):return (bar+SH)*BAR+beat*b
def sub(n,d,v=1,slide=None):
    t=np.arange(int(d*SR))/SR;f=hz(n-24)*(1+1.6*np.exp(-t/.018));
    if slide is not None:f=f*2**((slide-n)/12*np.clip((t-d*.55)/.12,0,1))
    o=np.sin(2*np.pi*np.cumsum(f)/SR);o=np.tanh(o*2.1)*np.exp(-t/(d*.8+.15))*np.minimum(1,t/.002)*np.minimum(1,(d-t)/.03);return o*v*.34
def kick(v=1):
    t=np.arange(int(.34*SR))/SR;o=np.sin(2*np.pi*np.cumsum(47+150*np.exp(-t/.022))/SR)*np.exp(-t/.12);o[:200]+=R.normal(size=200)*np.linspace(.5,0,200);return np.tanh(o*1.8)*v*.42
def snare(v=1):
    n=int(.26*SR);t=np.arange(n)/SR;return(bp(R.normal(size=n),900,9000)*np.exp(-t/.06)*1.1+np.sin(2*np.pi*190*t)*np.exp(-t/.05)*.8)*v*.26
def hat(v=1,op=0):n=int((.22 if op else .05)*SR);return bp(R.normal(size=n),7500,15000)*np.exp(-np.arange(n)/SR/(.07 if op else .014))*v*.16
def riser(d,v=1):
    n=int(d*SR);t=np.linspace(0,1,n);x=R.normal(size=n);return(bp(x,400,2500)*(1-t)+bp(x,2500,11000)*t)*t**2.2*v*.3
def hit(v=1):
    n=int(2.6*SR);t=np.arange(n)/SR;return(np.sin(2*np.pi*np.cumsum(38+70*np.exp(-t/.06))/SR)*np.exp(-t/.7)*1.3+bp(R.normal(size=n),120,2400)*np.exp(-t/.28)*.5)*v*.42
def back(d):return riser(d,.8)
def put(x,t,pan=0,send=.12):T.put(x,t,pan,send)
def groove(a,n,bass,k='x...x..x..x.....',s='....x.......x...',h='x.xxx.xxx.xxx.xx',v=1,roll=True,dh=0):
    for c in range(n):
        for i in range(16):
            t=at(a+c,i/4)
            if k[i]=='x':put(kick(v),t,0,.04)
            if s[i]=='x':put(snare(v),t,.04,.25);put(clap(.7*v),t,-.1,.3)
            if h[i]=='x':put(hat((.9 if i%4==2 else .55)*v),t,.3,.06)
            if dh and 'D.k.k.D.D.k.k.kk'[i]!='.':put(dhol('D+k t'[0] if 'D.k.k.D.D.k.k.kk'[i]=='D' else 'k',dh),t,.25 if i%2 else -.2,.2)
        if roll and c%2==1:
            for j in range(6):put(hat(.5+.08*j),at(a+c,3+j/6),.3,.06)
        r=bass[c%len(bass)];put(sub(r,1.15,v),at(a+c),0,0);put(sub(r,.5,v*.85),at(a+c,1.75),0,0);put(sub(r+(0 if c%2 else 3),.95,v*.95,r if c%2==0 else None),at(a+c,2.5),0,0)
def mel(p,a,beat=0,play=sitar,pan=-.22,send=.34):melody(T,play,p,at(a,beat),b,pan,send)
A1='0:.5 0*:.25 3:.75 5:.5 3:.5 0:.5 -2:1';A2='0:.5 0*:.25 3:.75 7:.5 5>3:.5 2:.5 0:1';A3='7:.5 7*:.25 10:.75 9:.5 7:.5 5:.5 7:1';A4='12:.5 10:.5 9:.5 7:.5 5>3:.75 2:.25 0:1'
tq=lambda v:(lambda n,d,V,B:string(n,max(d,1.4),V*v,B,1.25,1.25));fi=lambda n,d,v,B:flute(n,d,v*.9,B);rd=lambda n,d,v,B:reed(n,d*.96,v)
# 0-4 the front of the Hawa Mahal
put(hit(.8),0,0,.5)
for i,n in enumerate((-5,0,0,-12)*4):put(string(n,4.5,.42*(1.1 if i%4==3 else .8),(),2.1,3.,34,.31,.006),i*b,[-.4,-.1,.1,.4][i%4],.35)
mel('0>7:3 5:1',0,0,fi,.2,.7)
for i,p in enumerate((A1,A2)):mel(p,1+i)
groove(2,1,(0,),v=.8);put(riser(BAR,1.1),at(2),.0,.3)
# 3-8 the tour: a hit on every second beat, a new place each time
put(hit(1.1),at(3),0,.4);groove(3,5,(0,-4,-2,3,-2),k='x.....x.x.....x.',v=1.02,dh=.8)
for i in range(1,10):put(hit(.42 if i%2 else .55),at(3,i*2),0,.3)
for i,p in enumerate(('12:.75 12:.25 15:.5 14:.5 12:1 10:1','8:.75 8:.25 12:.5 10:.5 8:1 7:1','10:.75 10:.25 14:.5 12:.5 10:1 9:1','15:.75 15:.25 19:.5 17:.5 15:1 14:1','14:.5 12:.5 10:.5 9:.5 7:.5 9:.5 10:1')):mel(p,3+i,0,rd,-.12,.32);mel(p,3+i,0,tq(.75),.3,.25);mel(['0:4','-4:4','-2:4','3:4','-2:4'][i].replace('4:4','8:4') if 0 else ['12:4','8:4','10:4','15:4','14:4'][i],3+i,0,lambda n,d,v,B:flute(n,d,v*.6,B),.35,.6)
for i in range(20):put(clap(.4),at(3,i)+b/2,.4*(-1)**i,.3)
put(riser(BAR,1),at(7),0,.3)
# 8-13 the people: half the weight, a drum stop for each face
put(hit(1.),at(8),0,.45);groove(8,5,(0,0,-2,-4,-2),k='x.........x.....',s='............x...',h='x.x.x.x.x.x.x.x.',v=.9,dh=.45,roll=False)
for c in range(5):
    for i in ((0,2) if c==0 else (0,1,2)):put(dhol('D',.9),at(8+c,i),-.3+.3*i,.25);put(string([0,3,7][i],3,.5,(),2.1,3.,34,.31,.006),at(8+c,i),-.3+.3*i,.35)
for i,p in enumerate((A1,'0:.5 3:.5 5:.5 7:.5 10:1 7:1','-2:.5 2:.5 5:.5 7:.5 9:1 5:1','-4:.5 0:.5 3:.5 7:.5 8:1 7:1',A4)):mel(p,8+i)
put(riser(BAR*.5,.8),at(12,2),0,.3)
SH=9
# 4-9 talk and shop: room for the voices
for i,p in enumerate((A1,A2,A1,A2,A4)):mel(p,4+i,0,tq(.62))
groove(4,3,(0,0,-2),s='............x...',h='..x...x...x...x.',v=.5,roll=False);groove(7,2,(3,-2),v=.75);put(riser(BAR),at(8),0,.3);taal(T,'dha te na te',at(4),b,3,.5)
# 9-14 the auto
put(hit(),at(9),0,.4);groove(9,3,(0,3,-2),v=1,dh=.55)
for i,p in enumerate((A1,A3,A4)):mel(p,9+i)
for i in(1,):mel('12:1 10:1 9:1 7:1',9+i,0,rd,.3,.3)
SH=7
# 14-17 across the city: a hit under each pull of the camera (they fall .62 s apart from .55 s in)
t0=at(14)+.55
for i in range(3):put(hit(.75),t0+i*.62,0,.4)
put(riser(1.5,1.1),t0+1.86,0,.5);
for i in range(3):put(hit(.75-.05*i),t0+1.86+1.5+i*.62,0,.4)
mel('12>14:2 15:1 14:1 12:2 10:2 7:4',14,0,fi,.3,.8)
for i in range(6):put(string([-12,0,7][i%3],4,.35,(),2.1,3.,34,.31,.006),at(14)+i*2*b,.3*(-1)**i,.4)
SH=7
# 17-20 the mountain road
groove(17,2,(-4,0),k='x.......x.x.....',v=.72,roll=False);mel('8:1.5 7:.5 5:1 3:1',17,0,fi,.15,.55);mel('12:2 10:1 7:1',18,0,fi,.15,.55)
for c in(0,1):mel(['-4:.5 0:.5 3:.5 7:.5 3:.5 0:.5 3:.5 7:.5','-2:.5 2:.5 5:.5 9:.5 5:.5 2:.5 5:.5 9:.5','0:.5 3:.5 7:.5 12:.5 7:.5 3:.5 7:.5 12:.5'][c],17+c,0,sant,-.4,.4)
put(riser(BAR),at(18),0,.3)
SH=6
# 20-25 racing Monty: the start falls 1.7 s in
for i in range(4):put(kick(.9),at(20)+i*.6-.1*0,0,.1)
mel('0:.25 0:.25 0:.25 0:.25 1:.25 1:.25 1:.25 1:.25 3:.25 3:.25 3:.25 3:.25 5:.25 5:.25 7:.25 7:.25',20)
put(hit(1.1),at(21),0,.4);groove(21,3,(0,-2,-4),k='x..x..x.x..x..x.',h='xxxxxxxxxxxxxxxx',v=1.05,dh=.7)
R1='0:.25 3:.25 5:.25 7:.25 5:.25 3:.25 5:.25 3:.25 0:.25 3:.25 5:.25 7:.25 10:.5 7:.5'
for i in range(3):mel(R1 if i%2==0 else '12:.25 10:.25 9:.25 7:.25 9:.25 7:.25 5:.25 3:.25 5:.25 3:.25 2:.25 0:.25 -2:.5 0:.5',21+i)
mel('7:2 10:2',22,0,rd,.3,.3);mel('12:3 10:1',23,0,rd,.3,.3)
SH=5
# 25-28 the jump: run-up, silence in the air, landing
put(hit(.8),at(25),0,.6);put(riser(BAR*1.45,1.1),at(25),0,.3);put(string(12,5,.7,((.3,-12),),2,3.5,34,.31),at(25,.2),0,.8);mel('19>12:5',25,.5,fi,.2,.9)
put(hit(1.),at(26,2),0,.5);groove(26,1,(0,),k='........x..x..x.',s='............x..x',h='........x.xxx.xx',v=.9,roll=False)
SH=4
# 28-30 pots
groove(28,2,(3,-2),v=1,dh=.8);mel(A3,28);mel(A4,29);put(riser(BAR,1),at(29),0,.3)
SH=4
# 30-34 the police: flat second, no rest
put(hit(1.1),at(30),0,.4);groove(30,4,(0,1,0,1),k='x..x..x.x..x..x.',h='xxxxxxxxxxxxxxxx',v=1.05,dh=.75)
for i in range(4):mel(['0:.25 0*:.25 12:.25 0*:.25 1:.25 0*:.25 10:.25 0*:.25 0:.25 0*:.25 12:.25 8:.25 7:.25 0*:.25 1:.25 0*:.25','0:.25 1:.25 4:.25 5:.25 7:.25 8:.25 10:.25 12:.25 13:.25 12:.25 10:.25 8:.25 7:.25 5:.25 4:.25 1:.25'][i%2],30+i)
mel('12:3 13:1',31,0,lambda n,d,v,B:bowed(n,d,v,B),.35,.4);mel('13:2 12:2',33,0,lambda n,d,v,B:bowed(n,d,v,B),.35,.4)
SH=4
# 34-36 caught
put(hit(.7),at(34),0,.5);groove(34,1,(0,),v=.6,roll=False);put(hit(1.2),at(35),0,.8);put(string(-12,5,.7,(),2.2,3.6,34,.31),at(35),0,.7)
SH=4
# 36-39 the Well of Death: a drum roll that never lands
for i in range(32):v=.45+.5*(i/32);put(dhol('D' if i%4==0 else 'k',v*(1 if i%2==0 else .7)),at(36)+i*b/4,.3*(-1)**i,.2)
groove(36,2,(0,1),k='x...x...x...x...',s='................',v=.9,roll=True)
for i,p in enumerate(('0:1 -:.5 3:.5 1:2','4:.5 5:.5 7:.5 8:.5 10:.5 12:.5 13:1')):mel(p,36+i,0,rd,.25,.35)
SH=3
# 39-42 kites
taal(T,'dha te+te na te dhin te na te+re',at(39),b,1,.8);groove(39,2,(-4,-2),k='x.......x.......',s='............x...',h='..x...x...x...x.',v=.6,roll=False);mel('7:1 10:1 12:2',39,0,fi,.2,.6);mel('14:.5 12:.5 10:1 9:.5 7:1.5',40,0,fi,.2,.6);mel('0:.5 7:.5 3:.5 7:.5 5:.5 7:.5 3:.5 0:.5',40,0,sant,-.4,.4);put(riser(BAR,1.1),at(40),0,.3)
SH=2
# 42-48 festivals: the wedding band (the third turns major)
F1='7:.5 9:.25 7:.25 5:.5 4:.5 5:.25 4:.25 2:.5 0:1';F2='0:.25 2:.25 4:.5 5:.5 7:.5 9:.25 10:.25 9:.5 7:1';F3='12:.5 12:.25 14:.25 12:.5 10:.5 9:.25 10:.25 9:.25 7:.25 5:.5 7:.5'
put(hit(1.1),at(42),0,.4);groove(42,6,(0,0,5,0,-2,0),k='x...x...x...x...',v=1,dh=1)
for i,p in enumerate((F1,F2,F3,F1,F3,F2)):mel(p,42+i,0,rd,-.15,.3);mel(p,42+i,0,tq(.7),.3,.25)
for i in range(24):put(clap(.5),at(42,i)+b/2,.4*(-1)**i,.3)
put(riser(BAR,1.1),at(47),0,.3)
# 48-52 Diwali: everything
put(hit(1.2),at(48),0,.5);groove(48,4,(0,-2,5,0),v=1.08,dh=.95)
for i,p in enumerate((F3,F2,F3,F1)):mel(p,48+i,0,rd,-.15,.3);mel(p,48+i);mel(['12:4','14:2 12:2','16:3 14:1','12:4'][i],48+i,0,lambda n,d,v,B:flute(n,d,v*.8,B),.35,.6)
# 52-54 mission passed, 54-57 out
put(hit(.9),at(52)+.6,0,.5);mel('0:.5 4:.5 7:.5 12:2.5',52,1,tq(1),-.1,.5);mel('12:1 11:.5 12:2.5',53,0,fi,.2,.6);groove(53,1,(0,),v=.7)
put(hit(1.2),at(54),0,.6);groove(54,1,(0,),v=.85);mel(A1,54);put(hit(.9),at(55),0,.8);put(string(-12,6,.7,(),2,4,34,.31),at(55),0,.7);put(string(0,6,.6,(),2,4,34,.31),at(55),.2,.7);mel('7>12:3',55,0,fi,.2,.8)
n=int(1.5*SR);t=np.arange(n)/SR;o=[]
for c in(0,1):ir=bp(R.normal(size=n),220,6500)*np.exp(-t/.26)*np.minimum(1,t/.01);ir/=np.sqrt((ir**2).sum());o.append(T.dry[c]+fftconvolve(T.wet[c],ir)[:T.dry.shape[1]])
x=np.array(o)[:,:int(58*BAR*SR)];x=sosfilt(butter(2,30,'highpass',fs=SR,output='sos'),x);q=np.concatenate(([0],np.cumsum((x**2).mean(0))));loud=np.sqrt(np.maximum(0,(q[SR:]-q[:-SR])/SR));x*=.2/np.percentile(loud,85);x=np.tanh(x*1.25)/1.1;k=int(.6*SR);x[:,-k:]*=np.linspace(1,0,k)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-ar','48000','-c:a','pcm_s16le',sys.argv[1]],stdin=subprocess.PIPE);p.communicate(x.T.astype('<f4').tobytes());print('ok',x.shape[1]/SR,'peak',np.abs(x).max(),'rms per bar',[round(float(np.sqrt((x[:,int(i*BAR*SR):int((i+1)*BAR*SR)]**2).mean())),2) for i in range(58)])
