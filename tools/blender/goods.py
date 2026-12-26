# cloth for what the shops sell
import sys,io
s=open('scripts/cloth12.py',encoding='utf8').read();exec(s[:s.index('for k in sys.argv[1:]')])
G=[('#23346e','#c8d4f0','buti'),('#b3202e','#f0c14a','bandhani'),('#f0e8da',None,None),('#7d5a44','#c9a98a','stripe'),('#df7f12','#fff0c8','leheriya'),('#1d6a5c','#f5b52a','buti'),('#6d1f2c','#d9a441','brocade')]
O='C:/projects/tests/jaipur/assets/bodies/'
def lehr(d,S,m):
    M=rgb(m)
    for i in range(-8,9):
        for q,h in((0,.035),(.055,.012)):
            y=lambda x:(i+x*2)/8*S+q*S+math.sin(x*math.tau*2)*S*.02
            p=[j/60 for j in range(61)];d.polygon([(x*S,y(x)) for x in p]+[(x*S,y(x)+h*S) for x in p[::-1]],fill=M)
def jpg(n):Image.open(f'work/{n}.png').save(O+n+'.jpg',quality=86)
for c,m,p in G:
    n='fab_'+c[1:];save(n,c,(lambda d,S:0) if not m else (lambda d,S:lehr(d,S,m)) if p=='leheriya' else (lambda d,S:draw(d,S,c,m,p)));jpg(n)
for c in('#d8342a','#a8323a','#4a3326'):
    n='fabb_'+c[1:];save(n,c,lambda d,S:border(d,S,c),N=256);jpg(n)
