# dress one person, let the cloth fall, photograph them
import sys;sys.path.insert(0,'C:/projects/tests/tools-blender/scripts')
from people import *
import hair,dress,garb,time
from cast import WEAR
np=hair.np;V=Vector;sm=hair.sm
for k in sys.argv[sys.argv.index('--')+1:]:
    t0=time.time();bpy.ops.wm.open_mainfile(filepath=R+f'work/{k}_hair.blend');b=bpy.data.objects[k];Hd=hair.Head(b);C=CAST[k];D_=WEAR[k];bn={x.name:x for x in b.parent.data.bones};H_=bn['head'].tail_local.z;S_=H_/1.75
    for n in b.data.materials[0].node_tree.nodes:
        if n.type=='TEX_IMAGE' and '_skin' in n.image.filepath:n.image=img(R+f'work/{k}_skin2.png')
    w=C['sex']=='f';A=V(bn['upperarm_l'].head_local);Wr=V(bn['hand_l'].head_local);El=V(bn['lowerarm_l'].head_local);l1=(El-A).length;l2=(Wr-El).length;al=l1+l2;neck=V(bn['neck_01'].head_local);waist=bn['spine_01'].head_local.z;hip=bn['thigh_l'].head_local.z
    def along(q):
        d=(q-A).dot((El-A).normalized())
        return d if d<l1 else l1+max(0,(q-El).dot((Wr-El).normalized()))
    def off(q):
        d=(El-A).normalized();return (q-A-d*max(0,(q-A).dot(d))).length
    def M(n,r=.85):
        p=R+f'work/{k}_{n}.png';return mat(k+'_'+n,p,r,bump=p,bs=.12,spec=.2)
    mats=lambda n,r=.85:[M(n,r)]+([M(n+'_b',.6)] if D_[n]['b'] else []);obs=[];log=[]
    cols=lambda *o:[x for x in o if x]
    def shirt(p,sl,zc,nr,nz):
        q=V((abs(p.x),p.y,p.z));nk=(math.hypot(q.x/nr,(q.z-neck.z-.012*S_)/(nz if q.y<neck.y+.02 else nz*.8))-1)*.09;return min(q.z-zc if q.x<A.x*1.35 or along(q)<l1*.3 else 1,nk,al*sl-along(q),neck.z+.05*S_-q.z if q.x<nr else 1)
    collide=lambda o:0
    if 'suit' in D_:
        o=asset(b,'clothes','male_casualsuit03');put(o,mat('suit',R+'work/arjun_suit.png',.86,nrm=R+'work/arjun_suit_n.png',spec=.25,color=(.9,.7,.35)))
    low=skirt=None
    if 'low' in D_:
        ez=D_['low'].get('ease',.02);zt=waist+.02*S_;za=.075*S_
        low=garb.cut(b,Hd,'low',lambda p:min(zt-p.z,p.z-za,.36*S_-abs(p.x)),mats('low'),lambda q:.007+ez*sm(0,.25,zt-q.z)*(1-.55*sm(.45,.05,q.z/S_)*0),relax=16,bw=.006)
        dress.simulate(low,b,24,{v.index:1 for v in low.data.vertices if v.co.z>zt-.03 or v.co.z<za+.012},mass=.2,stiff=9,bend=.3,gap=.005,slack=.05);log.append(('low',round(time.time()-t0)))
    if 'skirt' in D_:
        q=D_['skirt'];skirt,S,Rn=dress.lehenga(b,Hd,(M('skirt'),M('skirt_b',.6)),waist+.015,q.get('h',.045)*H_,r1=q['r']*S_,pleats=24);dress.simulate(skirt,b,22,{i:1 for i in range(S*2)},mass=.35,stiff=12,bend=1.2);skirt.name='skirt';log.append(('skirt',round(time.time()-t0)))
    if 'top' in D_:
        q=D_['top'];zh=q['hem']*H_;zc=hip+.055*S_;nr=(.074 if not w else .1)*S_*(1.12 if C['m']['weight']>.7 else 1);nz=(.05 if not w else .1)*S_
        f=lambda p:shirt(p,q['sleeve'],zc,nr,nz);ease=.017 if w else .017
        top=garb.cut(b,Hd,'top',f,mats('top'),lambda p:ease+(.012*sm(.2,1,along(V((abs(p.x),p.y,p.z)))/(al*q['sleeve'])) if abs(p.x)>A.x+.03 else .004*sm(neck.z,waist,p.z)),relax=34 if w else 12,skirt=(zh,(.075 if w else .05)*S_,max(6,int((zc-zh)/.02))),collar=0 if w else .02*S_)
        pin={v.index:1 for v in top.data.vertices if (v.co.z>A.z+.012 and abs(v.co.x)<A.x+.02) or abs(along(V((abs(v.co.x),v.co.y,v.co.z)))-al*q['sleeve'])<.02 and abs(v.co.x)>A.x*1.4}
        dress.simulate(top,b,34,pin,mass=.22,stiff=10,bend=.25,gap=.005,others=cols(skirt,low),slack=.05 if not w else .03);log.append(('top',round(time.time()-t0)))
    over=cols(low,skirt,bpy.data.objects.get('top'))
    if 'vest' in D_:
        zc=hip+.03*S_
        def f(p):
            q=V((abs(p.x),p.y,p.z));arm=min(math.hypot((q.x-A.x-.01)/.9,(q.z-A.z+.03)*.55)-.05*S_,(A.x+.012-q.x) if q.z>A.z-.16*S_ else off(q)-.085*S_) if q.x>A.x-.09 else 1;op=q.x-(.008+max(0,(q.z-(neck.z-.24*S_))*.2)) if q.y<neck.y+.0 else 1;return min(shirt(p,9,zc,.09*S_*(1.1 if C['m']['weight']>.7 else 1),.05*S_),arm,op)
        T=BVHTree_=None;from mathutils.bvhtree import BVHTree
        t=bpy.data.objects['top'].data;tb=BVHTree.FromPolygons([v.co for v in t.vertices],[tuple(p.vertices) for p in t.polygons])
        ve=garb.cut(b,Hd,'vest',f,[M('vest',.6)],lambda p:.024,relax=8,bw=.008)
        for v in ve.data.vertices:
            n=Hd.bvh.find_nearest(v.co);h=tb.ray_cast(n[0]+n[1]*.001,n[1],.06)[0]
            if h:v.co=h+n[1]*.0065
        be={}
        cnt={}
        for p in ve.data.polygons:
            for e in p.edge_keys:cnt[e]=cnt.get(e,0)+1
        for (a,c),n in cnt.items():
            if n==1:be.setdefault(a,[]).append(c);be.setdefault(c,[]).append(a)
        for _ in range(14):
            nw={i:(ve.data.vertices[q[0]].co+ve.data.vertices[q[1]].co)/2 for i,q in be.items() if len(q)==2}
            for i,c in nw.items():ve.data.vertices[i].co=ve.data.vertices[i].co.lerp(c,.5)
        ve.data.update();s2=ve.modifiers.new('s','LAPLACIANSMOOTH');s2.iterations=2;s2.lambda_factor=.2;so=ve.modifiers.new('t','SOLIDIFY');so.thickness=.005;so.offset=1;over.append(ve)
        bt=[]
        for i in range(5):
            z=hip+.07*S_+i*.052*S_;h=garb.BVHTree.FromPolygons([v.co for v in ve.data.vertices],[tuple(p.vertices) for p in ve.data.polygons]).ray_cast(V((.018,-1,z)),V((0,1,0)))[0]
            if h:bt.append(dress.ball(h+V((0,-.006,0)),.0065,8,(1,.6,1)))
        gold=mat('gold',rough=.3,color=(.83,.55,.2));dress.fuse(bt,'gold',gold)
    if 'sash' in D_:
        t=bpy.data.objects['vest'].data;tb=garb.BVHTree.FromPolygons([v.co for v in t.vertices],[tuple(p.vertices) for p in t.polygons]);tt=bpy.data.objects['top'].data;t2=garb.BVHTree.FromPolygons([v.co for v in tt.vertices],[tuple(p.vertices) for p in tt.polygons]);vs=[];fs=[];us=[];n=72;m=10;z0=hip+.09*S_
        for i in range(n+1):
            a=i/n*math.tau;d=V((math.sin(a),-math.cos(a),0));hh=[x for zz in(-.03,0,.04) for y in(tb,t2) for h in[y.ray_cast(V((0,-.01,z0+zz)),d,.32)[0]] if h for x in[(h-V((0,-.01,h.z))).length]];r=max(hh)+.008
            for j in range(m+1):u=j/m;vs.append(tuple(V((0,-.01,z0-.05+u*.1+.008*math.sin(a*2)))+d*(r+.007*math.sin(u*math.pi)+.0035*math.sin(u*math.tau*2.5+a))));us.append((i/n*6,u*.9))
        for i in range(n):
            for j in range(m):q=i*(m+1)+j;fs.append((q,q+m+1,q+m+2,q+1))
        b0=len(vs);fr=min(vs,key=lambda p:p[1])[1]
        for i in range(25):
            for j in range(9):u=j/8-.5;t_=i/24;vs.append((-.06+u*(.05+.05*t_),fr-.012-.006*math.sin(u*12)-.012*t_,z0+.0-t_*.42));us.append((u*.6,t_*2.6))
        for i in range(24):
            for j in range(8):q=b0+i*9+j;fs.append((q,q+1,q+10,q+9))
        dress.link('sash',vs,fs,us,M('sash'))
    if 'shawl' in D_:
        du,pins=dress.dupatta(b,Hd,(M('shawl',.95),M('shawl_b',.8)),A.x*.6,hip-.16*S_,hip-.05*S_,.25*S_);du.name='shawl'
        for v in du.data.vertices:v.co+=V((0,(-.03 if v.co.y<neck.y else .03),.02))
        dress.simulate(du,b,50,{i:1 for i in pins},mass=.35,stiff=10,bend=.6,gap=.013,others=over);log.append(('shawl',round(time.time()-t0)))
    if 'scarf' in D_:
        du,pins=dress.dupatta(b,Hd,(M('scarf'),M('scarf_b',.6)),A.x*.52,waist-.28*S_,waist-.16*S_,.17*S_);du.name='scarf'
        for v in du.data.vertices:v.co+=V((0,(-.02 if v.co.y<neck.y else .02),.012))
        dress.simulate(du,b,40,{i:1 for i in pins},mass=.2,stiff=10,bend=.5,gap=.011,others=over);log.append(('scarf',round(time.time()-t0)))
    if 'veil' in D_:
        v0=0;ve,pins=garb.veil(b,Hd,mats('veil'),waist,wid=.42*S_/.9,back=.98*S_/.9);dress.simulate(ve,b,170,pins,mass=.3,stiff=7,bend=.03,gap=.012,others=over,air=1);print('VEIL',len(pins),len(ve.data.vertices),flush=True);log.append(('veil',round(time.time()-t0)))
    if 'suit' not in D_:q=asset(b,'clothes','toigo_flats');put(q,mat('shoe',rough=.55,color=(.3,.03,.04) if w else (.16,.07,.03)))
    else:q=asset(b,'clothes','shoes04');put(q,mat('shoe',found(D+'clothes/shoes04'),.5,color=(.3,.2,.14)))
    bpy.context.scene.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=R+f'work/{k}_dress.blend');print('DRESS',k,log,round(time.time()-t0),flush=True)
