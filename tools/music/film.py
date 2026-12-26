"""The soundtrack of the gameplay film: 58 bars at 100 beats a minute, one section per part of the story. python tools/music/film.py OUT.wav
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
bow=lambda n,d,v,B:bowed(n,d,v,B);low=lambda n,d,v=.6:string(n,d,v,(),2.1,3.4,34,.31,.006)
def drone(a,n,v=.4):
    for i in range(int(n*4/1.5)):put(low((-5,0,0,-12)[i%4],4.5,v*(1.1 if i%4==3 else .8)),at(a)+i*b*1.5,(-.4,-.1,.1,.4)[i%4],.35)
# 0-3 a stranger arrives
put(hit(.8),0,0,.5);drone(0,3,.42);mel('0>7:3 5:1',0,0,fi,.2,.7);mel(A1,1,0,tq(.8));mel(A2,2,0,tq(.8));put(riser(BAR*.5,.6),at(2,2),0,.3)
# 3-6 the stall: room for his voice
for i,p in enumerate((A1,A2,A1)):mel(p,3+i,0,tq(.5))
groove(3,3,(0,0,-2),s='............x...',h='..x...x...x...x.',v=.45,roll=False);taal(T,'dha te na te',at(3),b,3,.45);put(riser(BAR,1),at(5),0,.3)
# 6-7 new clothes with the first money
SH=-33
put(hit(.8),at(39),0,.4);groove(39,1,(3,),v=.8,dh=.35);mel(A3,39)
SH=1
# from here to the jump everything is one bar later than written
# 6-8 the auto
put(hit(1.),at(6),0,.4);groove(6,2,(0,3),v=1,dh=.55);mel(A1,6);mel(A3,7);mel('12:1 10:1 9:1 7:1',7,0,rd,.3,.3)
# 8-13 ten places
put(hit(1.05),at(8),0,.4);groove(8,5,(0,-4,-2,3,-2),k='x.....x.x.....x.',v=.98,dh=.75)
for i in range(1,10):put(hit(.42 if i%2 else .55),at(8,i*2),0,.3)
for i,p in enumerate(('12:.75 12:.25 15:.5 14:.5 12:1 10:1','8:.75 8:.25 12:.5 10:.5 8:1 7:1','10:.75 10:.25 14:.5 12:.5 10:1 9:1','15:.75 15:.25 19:.5 17:.5 15:1 14:1','14:.5 12:.5 10:.5 9:.5 7:.5 9:.5 10:1')):mel(p,8+i,0,rd,-.12,.28);mel(p,8+i,0,tq(.7),.3,.25);mel(['12:4','8:4','10:4','15:4','14:4'][i],8+i,0,lambda n,d,v,B:flute(n,d,v*.6,B),.35,.6)
for i in range(20):put(clap(.4),at(8,i)+b/2,.4*(-1)**i,.3)
put(riser(BAR*.5,.8),at(12,2),0,.3)
# 13-17 the people of the lane
put(hit(.9),at(13),0,.45);groove(13,4,(0,-2,-4,-2),k='x.........x.....',s='............x...',h='x.x.x.x.x.x.x.x.',v=.8,dh=.4,roll=False)
for c in range(4):
    for i in(0,1,2):put(dhol('D',.8),at(13+c,i),-.3+.3*i,.25);put(low([0,3,7][i],3,.5),at(13+c,i),-.3+.3*i,.35)
for i,p in enumerate((A1,'0:.5 3:.5 5:.5 7:.5 10:1 7:1','-4:.5 0:.5 3:.5 7:.5 8:1 7:1',A4)):mel(p,13+i,0,tq(.75))
# 17-19 the letter: everything warm goes out of the room
put(hit(.8),at(17),0,.8);put(sub(-4,4.4,.7),at(17),0,0);put(sub(-5,4.4,.7),at(18),0,0);mel('0:2 1:2',17,0,bow,.3,.55);mel('0:1.5 -1:.5 -4:2',18,0,bow,.3,.55)
for i in range(8):put(low(-12 if i%2 else 0,3,.32),at(17)+i*b,.25*(-1)**i,.5)
put(riser(BAR*.75,.9),at(18,1),0,.3)
# 19-20 the building site
put(hit(1.2),at(19),0,.7);put(sub(1,2.3,.9),at(19),0,0);mel('1:1 0:1 -4:2',19,0,bow,-.2,.5);mel('13:2 12:2',19,0,bow,.35,.4)
for i in range(8):put(dhol('D' if i%4==0 else 'k',.35+.07*i),at(19)+i*b/2,.3*(-1)**i,.2)
# 20-22 the stakes
put(hit(1.),at(20),0,.4);groove(20,2,(3,-2),v=1,dh=.8);mel(A3,20);mel(A4,21);put(riser(BAR,1),at(21),0,.3)
# 22-25 racing Monty: the start falls 2.6 s in
for i in range(4):put(kick(.9),at(22)+.2+i*.6,0,.1)
mel('0:.25 0:.25 0:.25 0:.25 1:.25 1:.25 1:.25 1:.25 3:.25 3:.25 3:.25 3:.25 5:.25 5:.25 7:.25 7:.25',22)
R1='0:.25 3:.25 5:.25 7:.25 5:.25 3:.25 5:.25 3:.25 0:.25 3:.25 5:.25 7:.25 10:.5 7:.5';R2='12:.25 10:.25 9:.25 7:.25 9:.25 7:.25 5:.25 3:.25 5:.25 3:.25 2:.25 0:.25 -2:.5 0:.5'
put(hit(1.1),at(23),0,.4);groove(23,4,(0,-2,-4,-2),k='x..x..x.x..x..x.',h='xxxxxxxxxxxxxxxx',v=1.03,dh=.7)
for i in range(4):mel(R1 if i%2==0 else R2,23+i)
mel('7:2 10:2',24,0,rd,.3,.3);put(hit(.7),at(25),0,.3);put(hit(.7),at(26),0,.3);mel('12:3 10:1',25,0,rd,.3,.3);mel('15:2 12:2',26,0,rd,.3,.3)
# 27-29 the wall: a roll that never lands
for i in range(32):v=.45+.5*(i/32);put(dhol('D' if i%4==0 else 'k',v*(1 if i%2==0 else .7)),at(27)+i*b/4,.3*(-1)**i,.2)
groove(27,2,(0,1),k='x...x...x...x...',s='................',v=.9,roll=True)
for i,p in enumerate(('0:1 -:.5 3:.5 1:2','4:.5 5:.5 7:.5 8:.5 10:.5 12:.5 13:1')):mel(p,27+i,0,rd,.25,.35)
# 29-31 kites
taal(T,'dha te+te na te dhin te na te+re',at(29),b,1,.8);groove(29,2,(-4,-2),k='x.......x.......',s='............x...',h='..x...x...x...x.',v=.6,roll=False);mel('7:1 10:1 12:2',29,0,fi,.2,.6);mel('14:.5 12:.5 10:1 9:.5 7:1.5',30,0,fi,.2,.6);mel('0:.5 7:.5 3:.5 7:.5 5:.5 7:.5 3:.5 0:.5',30,0,sant,-.4,.4);put(riser(BAR*.5,.8),at(30,2),0,.3)
# 31-33 borrowing a truck
put(hit(.9),at(31),0,.4);groove(31,2,(0,3),k='x...x...x...x...',s='..x...x...x...x.',v=.9,dh=.7);mel('0:.5 -:.5 0:.5 3:.5 5:.5 3:.5 0:1',31,0,rd,-.1,.25);mel('5:.5 -:.5 5:.5 7:.5 9:.5 7:.5 5:1',32,0,rd,-.1,.25);mel(A2,32)
# 33-35 the police: flat second, no rest
put(hit(1.1),at(33),0,.4);groove(33,2,(0,1),k='x..x..x.x..x..x.',h='xxxxxxxxxxxxxxxx',v=1.05,dh=.75)
for i in range(2):mel(['0:.25 0*:.25 12:.25 0*:.25 1:.25 0*:.25 10:.25 0*:.25 0:.25 0*:.25 12:.25 8:.25 7:.25 0*:.25 1:.25 0*:.25','0:.25 1:.25 4:.25 5:.25 7:.25 8:.25 10:.25 12:.25 13:.25 12:.25 10:.25 8:.25 7:.25 5:.25 4:.25 1:.25'][i],33+i)
mel('12:3 13:1',33,0,bow,.35,.4);mel('13:2 12:2',34,0,bow,.35,.4)
# 35-37 caught: one stroke, and quiet
put(hit(.7),at(35),0,.6);put(hit(1.25),at(35,2.4),0,.9);put(low(-12,5,.7),at(35,2.4),0,.8);put(low(0,5,.4),at(36,1),.2,.8);mel('7>5:2 3:2',36,0,fi,.2,.9)
# 37-39 up over the city, and down to Diya
for i in range(3):put(hit(.55+.1*i),at(37)+.4+i*.62,0,.45)
mel('12>14:2 15:1 14:1',37,0,fi,.3,.8);mel('12:1 14:1 15:2',38,0,fi,.3,.8)
for i in range(6):put(low([-12,0,7][i%3],4,.38),at(37)+i*1.3*b,.3*(-1)**i,.4)
put(riser(BAR*.9,1.1),at(38),0,.4)
SH=0
# 40-42 the jump: run-up, silence in the air, landing
put(hit(.8),at(40),0,.6);put(riser(BAR*.8,1.1),at(40),0,.3);put(string(12,5,.7,((.3,-12),),2,3.5,34,.31),at(40,.2),0,.8);mel('12>19:3 19>12:3',40,.5,fi,.2,.9)
put(hit(1.05),at(41,1.4),0,.5);groove(41,1,(0,),k='.......x..x..x.x',s='............x..x',h='.......x.x.xxx.xx',v=.95,roll=False)
# 42-43 pots, 43-44 the deed
groove(42,1,(3,),v=1,dh=.8);mel(A3,42);put(hit(.9),at(42),0,.35);put(hit(1.),at(43),0,.5);groove(43,1,(1,),k='x..x..x.x..x..x.',s='................',h='xxxxxxxxxxxxxxxx',v=.85);mel('0:.25 1:.25 4:.25 5:.25 7:.25 8:.25 10:.25 12:.25 13:1 12:1',43);mel('13:2 12:2',43,0,bow,.35,.4)
# 44-46 plain ink
put(hit(.6),at(44),0,.7);drone(44,2,.36);mel('0:1 4:1 7:2',44,0,fi,.2,.8);mel('9:1 7:1 12:2',45,0,fi,.2,.8);put(riser(BAR*.6,1),at(45,1.6),0,.3)
# 46-50 the last race: the start falls 2.6 s in
put(hit(1.),at(46),0,.4)
for i in range(4):put(kick(.95),at(46)+.2+i*.6,0,.1);put(dhol('D',.9),at(46)+.2+i*.6,.2*(-1)**i,.2)
mel('0:.25 0:.25 0:.25 0:.25 1:.25 1:.25 1:.25 1:.25 3:.25 3:.25 3:.25 3:.25 5:.25 5:.25 7:.25 7:.25',46);mel('0:4',46,0,bow,.3,.4)
put(hit(1.2),at(47),0,.4);groove(47,3,(0,-4,-2),k='x..x..x.x..x..x.',h='xxxxxxxxxxxxxxxx',v=1.1,dh=.9)
for i in range(3):mel(R1 if i%2==0 else R2,47+i);mel(['12:2 15:2','12:1 14:1 15:2','14:1 15:1 17:1 19:1'][i],47+i,0,rd,.3,.35);mel(['0:4','-4:4','-2:4'][i],47+i,0,bow,-.3,.4)
put(riser(BAR,1.2),at(49),0,.3)
# 50-51 won
put(hit(1.2),at(50)+.35,0,.5);mel('0:.5 4:.5 7:.5 12:2.5',50,.5,tq(1),-.1,.5);mel('12:1 16:2',50,1,fi,.2,.6);groove(50,1,(0,),v=.75)
# 51-55 a year of festivals: the wedding band
F1='7:.5 9:.25 7:.25 5:.5 4:.5 5:.25 4:.25 2:.5 0:1';F2='0:.25 2:.25 4:.5 5:.5 7:.5 9:.25 10:.25 9:.5 7:1';F3='12:.5 12:.25 14:.25 12:.5 10:.5 9:.25 10:.25 9:.25 7:.25 5:.5 7:.5'
put(hit(1.1),at(51),0,.4);groove(51,4,(0,5,-2,0),k='x...x...x...x...',v=1.05,dh=1)
for i,p in enumerate((F1,F3,F2,F3)):mel(p,51+i,0,rd,-.15,.3);mel(p,51+i,0,tq(.75),.3,.25);mel(['12:4','14:2 12:2','16:3 14:1','12:4'][i],51+i,0,lambda n,d,v,B:flute(n,d,v*.7,B),.35,.6)
for i in range(16):put(clap(.5),at(51,i)+b/2,.4*(-1)**i,.3)
# 55-58 home
put(hit(.8),at(55),0,.8);drone(55,2,.42);mel(A1,55,0,tq(.75));mel(A2,56,0,tq(.75));mel('4:1 7:1 12:2',56,0,fi,.2,.8);put(hit(1.),at(56),0,.7);put(low(-12,6,.7),at(57),0,.7);put(low(0,6,.6),at(57),.2,.7);mel('7>12:3',57,0,fi,.2,.8)
n=int(1.5*SR);t=np.arange(n)/SR;o=[]
for c in(0,1):ir=bp(R.normal(size=n),220,6500)*np.exp(-t/.26)*np.minimum(1,t/.01);ir/=np.sqrt((ir**2).sum());o.append(T.dry[c]+fftconvolve(T.wet[c],ir)[:T.dry.shape[1]])
x=np.array(o)[:,:int(58*BAR*SR)];x=sosfilt(butter(2,30,'highpass',fs=SR,output='sos'),x);q=np.concatenate(([0],np.cumsum((x**2).mean(0))));loud=np.sqrt(np.maximum(0,(q[SR:]-q[:-SR])/SR));x*=.2/np.percentile(loud,85);x=np.tanh(x*1.25)/1.1;k=int(.6*SR);x[:,-k:]*=np.linspace(1,0,k)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-ar','48000','-c:a','pcm_s16le',sys.argv[1]],stdin=subprocess.PIPE);p.communicate(x.T.astype('<f4').tobytes());print('ok',x.shape[1]/SR,'peak',np.abs(x).max(),'rms per bar',[round(float(np.sqrt((x[:,int(i*BAR*SR):int((i+1)*BAR*SR)]**2).mean())),2) for i in range(58)])
