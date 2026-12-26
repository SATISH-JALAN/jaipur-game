"""Street clothes for the crowd: the draped garments of the twelve, moved onto the crowd's own standing pose (arms and legs hanging straight), with soft shade baked in.
Each corner carries id, limb and how strongly it follows the limb; the game's shader does the walking."""
import sys;sys.path.insert(0,'C:/projects/tests/tools-blender/scripts')
from people import *
import json,struct,hair
from mathutils import kdtree,Matrix
from mathutils.bvhtree import BVHTree
np=hair.np;V=Vector;sm=hair.sm
TYPES=dict(woman=[('savitri',('skirt','top','veil'),1)],saree=[('nalini',('skirt','top','scarf'),1)],kameez=[('aarti',('low','top','scarf'),1)],kurta=[('kishan',('low','top','vest5'),1),('yusuf',('shawl6',),0)],shirt=[('harish',('suit',),1),('kishan',('vest5',),0)])
SX=dict(woman=.146,saree=.146,kameez=.15,kurta=.168,shirt=.168);CTY={5121:'u1',5123:'u2',5125:'u4',5126:'f4',5120:'i1',5122:'i2'};N_={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def glb(k):
    b=open(R+f'work/out/{k}.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);d=b[28+n:]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c=N_[a['type']];return np.frombuffer(d,'<'+CTY[a['componentType']],a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    jn=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']];o={}
    for nd in j['nodes']:
        if 'mesh' not in nd:continue
        for p in j['meshes'][nd['mesh']]['primitives']:
            A=p['attributes'];q=acc(A['POSITION']).astype(float);w=acc(A['WEIGHTS_0']).astype(float);w/=w.sum(1,keepdims=True);o[nd['name'].split('.')[0]]=dict(P=np.stack([q[:,0],-q[:,2],q[:,1]],1),F=acc(p['indices']).reshape(-1,3).astype(int),J=acc(A['JOINTS_0']),W=w,U=acc(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else None)
    return o,jn
def weld(P,F,J,W):
    k={};m=[];keep=[]
    for i,p in enumerate(np.round(P,5)):
        t=tuple(p)
        if t not in k:k[t]=len(keep);keep.append(i)
        m.append(k[t])
    F=np.array(m)[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])];return P[keep],F,J[keep],W[keep]
def unit(v):return v/ (np.linalg.norm(v)+1e-12)
def frame(d,x):x=unit(x-d*x.dot(d));return np.stack([d,x,np.cross(d,x)],1)
def turn(a,b):return np.array(V(a).rotation_difference(V(b)).to_matrix())
def fitter(bn,x0,jn):
    """a map per bone from the person's rest pose to the crowd's standing pose"""
    H=lambda n:np.array(bn[n].head_local);T={};hz,sz,nz=H('thigh_l')[2],H('upperarm_l')[2],H('neck_01')[2];ez=bn['head'].tail_local.z;S=1.7/ez;zz=[0,hz,sz,nz,H('head')[2],ez];tz=[0,.875,1.33,1.415,1.475,1.70];sx=x0/H('upperarm_l')[0]
    cy=H('upperarm_l')[1]
    def torso(p):
        z=np.interp(p[:,2],zz,tz);u=np.clip((z-1.1)/.2,0,1);w=S*(1-u)+min(S,sx)*u;return np.stack([p[:,0]*w,(p[:,1]-cy*u)*S,z],1)
    for n in jn:T[n]=torso
    down=np.array([0,0,-1.])
    for s,g in(('l',1),('r',-1)):
        A,E,Wr=H('upperarm_'+s),H('lowerarm_'+s),H('hand_'+s);tA,tE,tW=np.array([g*x0,0,1.32]),np.array([g*x0,0,1.045]),np.array([g*x0,0,.812]);rs=.94
        def limb(a,b,ta,tb,Rm):
            d=unit(b-a);k=np.linalg.norm(tb-ta)/np.linalg.norm(b-a)
            def f(p):
                q=p-a;l=q@d;q=q-np.outer(l,d);return ta+(np.outer(l*k,d)+q*S*rs)@Rm.T
            return f
        P={f:[H(f'{f}_0{i}_{s}') for i in(1,2,3)]+[np.array(bn[f'{f}_03_{s}'].tail_local)] for f in('index','middle','ring','pinky','thumb')}
        h=unit(P['middle'][0]-Wr);ac=P['pinky'][0]-P['index'][0];ac=unit(ac-h*ac.dot(h));n=np.cross(h,ac)
        if sum((unit(P[f][3]-P[f][2])-unit(P[f][1]-P[f][0])).dot(n) for f in('index','middle','ring','pinky'))<0:n=-n
        Rh=turn(h,down);pn=Rh@n;want=unit(np.array([-g,.3,0]));an=math.atan2(pn[0]*want[1]-pn[1]*want[0],pn[:2]@want[:2]);Z=lambda a:np.array(Matrix.Rotation(a,3,'Z'));Rh=Z(an)@Rh
        T['upperarm_'+s]=limb(A,E,tA,tE,turn(unit(E-A),down));fo=turn(unit(Wr-E),down);T['lowerarm_'+s]=limb(E,Wr,tE,tW,Z(an*.6)@fo);hs=S*1.0
        hand=lambda p,Rh=Rh,Wr=Wr,tW=tW:tW+(p-Wr)*hs@Rh.T;T['hand_'+s]=hand
        for i,(f,cu,sp) in enumerate((('index',(.2,.34,.2),-.07),('middle',(.27,.42,.24),-.015),('ring',(.34,.46,.26),.04),('pinky',(.4,.46,.26),.1))):
            q=P[f][0];t=0
            for j in range(3):
                t+=cu[j];r=unit(P[f][j+1]-P[f][j]);d=unit(h*math.cos(t)+n*math.sin(t)+ac*sp);M=frame(d,ac)@frame(r,ac).T;T[f'{f}_0{j+1}_{s}']=lambda p,M=M,q=q,o=P[f][j],hand=hand:hand(q+(p-o)@M.T);q=q+M@(P[f][j+1]-P[f][j])
        q=P['thumb'][0]
        for j,c in enumerate(((.74,.52,.42),(.93,.2,.3),(.95,.02,.32))):
            r=unit(P['thumb'][j+1]-P['thumb'][j]);M=turn(r,unit(h*c[0]-ac*c[1]+n*c[2]));T[f'thumb_0{j+1}_{s}']=lambda p,M=M,q=q,o=P['thumb'][j],hand=hand:hand(q+(p-o)@M.T);q=q+M@(P['thumb'][j+1]-P['thumb'][j])
        a,b,c=H('thigh_'+s),H('calf_'+s),H('foot_'+s);ta,tb,tc=np.array([g*.08,-.0,.86]),np.array([g*.08,-.01,.44]),np.array([g*.08,.012,.085]);rs=1
        T['thigh_'+s]=limb(a,b,ta,tb,turn(unit(b-a),unit(tb-ta)));T['calf_'+s]=limb(b,c,tb,tc,turn(unit(c-b),unit(tc-tb)))
        T['foot_'+s]=T['ball_'+s]=lambda p,c=c,tc=tc:tc+(p-c)*S
    return T,torso
def apply(P,J,W,T,jn):
    o=np.zeros_like(P)
    for i in range(J.shape[1]):
        for b in np.unique(J[:,i]):
            m=(J[:,i]==b)&(W[:,i]>0)
            if m.any():o[m]+=T[jn[b]](P[m])*W[m,i:i+1]
    return o
def share(J,W,jn,pre):
    ok=np.array([n.startswith(pre) for n in jn]);return (ok[J]*W).sum(1)
ARM=('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky');LEG=('thigh','calf','foot','ball')
def obj(P,F,uv,rig):
    m=bpy.data.meshes.new('q');m.from_pydata([tuple(p) for p in P],[],[tuple(int(i) for i in f) for f in F]);l=m.uv_layers.new(name='u');fv=np.array([m.loops[i].vertex_index for i in range(len(m.loops))])
    l.data.foreach_set('uv',np.asarray(uv,float)[fv].ravel() if len(uv)==len(P) else np.asarray(uv,float).ravel())
    a=m.attributes.new('w','FLOAT','POINT');a.data.foreach_set('value',np.asarray(rig,float));o=bpy.data.objects.new('q',m);bpy.context.scene.collection.objects.link(o)
    for p in m.polygons:p.use_smooth=True
    return o
def thin(o,n):
    m=o.data;m.calc_loop_triangles();c=len(m.loop_triangles)
    if c>n:q=o.modifiers.new('d','DECIMATE');q.ratio=n/c;q.use_collapse_triangulate=True
    bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=bpy.data.meshes.new_from_object(e);m.calc_loop_triangles();P=np.array([v.co for v in m.vertices]);L=np.array([t.loops for t in m.loop_triangles]);vi=np.array([l.vertex_index for l in m.loops]);U=np.zeros(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',U);w=np.zeros(len(P));m.attributes['w'].data.foreach_get('value',w);N=np.zeros(len(m.loops)*3);m.corner_normals.foreach_get('vector',N)
    o.modifiers.clear();return P,vi[L],U.reshape(-1,2)[L],w,N.reshape(-1,3)[L]
out={};blob=b''
for ty,src in TYPES.items():
    pieces=[]   # id, limb, opt, P,F,uv,w
    for k,parts,skin in src:
        G,jn=glb(k);bpy.ops.wm.open_mainfile(filepath=R+f'work/{k}_dress.blend');bn={x.name:x for x in bpy.data.objects[k].parent.data.bones};T,torso=fitter(bn,SX[ty],jn);hz=bn['thigh_l'].head_local.z
        def put_(P,F,uv,J,W,id_,opt=0,limbs=True,flat=False):
            Q=torso(P) if flat else apply(P,J,W,{n:(torso if id_ in(1,3) and n.startswith(LEG) else f) for n,f in T.items()},jn);x=Q[:,0];a=share(J,W,jn,ARM) if limbs else np.zeros(len(P));l=share(J,W,jn,LEG) if id_ in(2,5,0) and limbs else np.zeros(len(P))
            if id_==1 and ty in('woman','saree'):k_=np.clip((1.0-Q[:,2])/.09,0,1)*(a<.02);Q=Q*np.stack([1+.13*k_,1+.16*k_,np.ones(len(Q))],1)
            if id_==3 and ty=='shirt':Q=Q*[1.05,1,1]+np.stack([0*x,np.sign(Q[:,1]+.01)*.014,0*x],1)
            if id_==3.2 and ty=='woman':k_=np.clip((Q[:,2]-1.44)/.08,0,1);Q=(Q-[0,-.03,1.56])*np.stack([1+.1*k_,1+.05*k_,1+.04*k_],1)+[0,-.03,1.56]
            # each face belongs to one limb, or to the trunk
            fa,fl,fx=a[F].max(1),l[F].max(1),x[F].mean(1)
            for nm,sel in(('arm',fa>.02),('leg',(fa<=.02)&(fl>.02)),('trunk',(fa<=.02)&(fl<=.02))):
                for s in((1,-1) if nm!='trunk' else(0,)):
                    m=sel&((fx*s>0) if s else True)
                    if not m.any():continue
                    ids=np.unique(F[m]);z=-np.ones(len(P),int);z[ids]=range(len(ids));Fm=np.nonzero(m)[0];u=uv[ids] if len(uv)==len(P) else uv.reshape(-1,3,2)[Fm].reshape(-1,2);w=(a if nm=='arm' else l if nm=='leg' else np.ones(len(P)))[ids];pieces.append([id_,nm,s,opt,Q[ids],z[F[m]],u,w])
        for part in parts:
            opt=int(part[-1]) if part[-1].isdigit() else 0;g=part.rstrip('0123456789')
            if g=='suit':
                P,F,J,W=weld(*[G['suit'][q] for q in'PFJW']);par=list(range(len(P)))
                def fd(a):
                    while par[a]!=a:par[a]=par[par[a]];a=par[a]
                    return a
                for f in F:par[fd(f[1])]=fd(f[0]);par[fd(f[2])]=fd(f[0])
                rt=np.array([fd(i) for i in range(len(P))])
                Lw=share(J,W,jn,LEG);groups={}
                for r in np.unique(rt):
                    m=rt==r;groups.setdefault(2 if P[m][:,2].min()<.4 else 1,[]).append(r)
                for id_,rs in groups.items():
                    m=np.isin(rt,rs);ids=np.nonzero(m)[0];z=-np.ones(len(P),int);z[ids]=range(len(ids));f=z[F[m[F].all(1)]];Pp=P[ids];Q=apply(Pp,J[ids],W[ids],T,jn);uv=np.stack([np.arctan2(Q[:,0],-Q[:,1])/math.tau+.5,(Q[:,2]-.45)/1.0],1);put_(Pp,f,uv,J[ids],W[ids],id_)
                continue
            o=bpy.data.objects[g]
            for m in list(o.modifiers):o.modifiers.remove(m)
            me=o.data;me.calc_loop_triangles();P=np.array([v.co for v in me.vertices]);F=np.array([t.vertices for t in me.loop_triangles])
            sr=[G[n] for n in(g,g+'_edge') if n in G];SP=np.concatenate([q['P'] for q in sr]);SJ=np.concatenate([q['J'] for q in sr]);SW=np.concatenate([q['W'] for q in sr]);t=kdtree.KDTree(len(SP));[t.insert(p,i) for i,p in enumerate(SP)];t.balance();nn=[t.find(p)[1] for p in P];J,W=SJ[nn],SW[nn]
            if g=='veil':uv=np.array([(i%63/62,1-(i//63)/64*1.) for i in range(len(P))]);uv[:,1]=1-uv[:,1];put_(P,F,uv,J,W,3.2,opt,False)
            elif g in('scarf','shawl'):
                n=np.array([(i%37/36,(i//37)/70) for i in range(len(P))]);uv=np.stack([.5+(n[:,0]-.5)*.6,np.minimum(n[:,1],1-n[:,1])*2],1);put_(P,F,uv,J,W,2.3 if ty=='saree' else 3.2 if ty=='kameez' else 2,opt,False)
            elif g=='skirt':
                S=24*8;uv=[]
                for f in F:
                    c=[i%S for i in f];wr=max(c)-min(c)>S/2;uv+=[((i%S+(S if wr and i%S<S/2 else 0))/S,1-(i//S)/34) for i in f]
                put_(P,F,np.array(uv),J,W,2.2,opt,False,True)
            else:
                a=share(J,W,jn,ARM);Q=apply(P,J,W,{n:(torso if g!='low' and n.startswith(LEG) else f) for n,f in T.items()},jn);uv=[]
                for f in F:
                    if a[f].max()>.5:c=Q[f];sg=np.sign(c[:,0].mean());uv+=[((math.atan2(p[0]-sg*SX[ty],p[1])/math.tau+.5)*.9,(1.32-p[2])/.5) for p in c]
                    else:
                        c=Q[f];an=[math.atan2(p[0],-p[1])/math.tau+.5 for p in c]
                        if max(an)-min(an)>.5:an=[q+1 if q<.5 else q for q in an]
                        if g=='low':c=Q[f];sg=np.sign(c[:,0].mean());an=[math.atan2(p[0]-sg*.08,p[1])/math.tau for p in c];an=[q+1 if max(an)-min(an)>.5 and q<0 else q for q in an]
                        uv+=[(q,(p[2]-.45)/1.0) for q,p in zip(an,c)]
                put_(P,F,np.array(uv),J,W,dict(top=1,low=2,vest=3)[g],opt)
        if skin:
            P,F,J,W=weld(*[G['skin'][q] for q in'PFJW']);hd=share(J,W,jn,('head',));z=P[:,2]
            m=(hd[F].max(1)<.75)&(z[F].min(1)<bn['head'].head_local.z+.01);F=F[m];ids=np.unique(F);r=-np.ones(len(P),int);r[ids]=range(len(ids));put_(P[ids],r[F],np.zeros((len(ids),2))+.5,J[ids],W[ids],5)
            # the chest just inside the neckline, whole, so that no gap shows between collar and skin
            b_=bpy.data.objects[k];sh_=hair.shape(b_);bd=hair.verts_in(b_,'body');nz_=bn['neck_01'].head_local.z;ff=[list(p.vertices) for p in b_.data.polygons if all(i in bd and nz_-.17<sh_[i][2]<nz_+.012 and abs(sh_[i][0])<.105 for i in p.vertices)];ff=np.array([(f[0],f[j],f[j+1]) for f in ff for j in range(1,len(f)-1)])
            nr_=np.zeros_like(sh_);c_=np.cross(sh_[ff[:,1]]-sh_[ff[:,0]],sh_[ff[:,2]]-sh_[ff[:,0]]);[np.add.at(nr_,ff[:,j],c_) for j in range(3)];ids=np.unique(ff);r=-np.ones(len(sh_),int);r[ids]=range(len(ids));Pc=sh_[ids]-nr_[ids]/np.linalg.norm(nr_[ids],axis=1)[:,None]*.0035;print('CHEST',k,len(ff));put_(Pc,r[ff],np.zeros((len(ids),2))+.5,np.zeros((len(ids),4),int),np.zeros((len(ids),4)),5,0,False,True)
            q=G['shoe'];P,F,J,W=weld(*[q[x] for x in'PFJW']);put_(P,F,np.zeros((len(P),2))+.5,J,W,0)
    # shade: how much sky each point sees
    bpy.ops.wm.read_factory_settings(use_empty=True);base=[q for q in pieces if not q[3]];AP=[];AF=[]
    for q in base:n=sum(len(p) for p in AP);AP.append(q[4]);AF+=[tuple(int(i)+n for i in f) for f in q[5]]
    bv=BVHTree.FromPolygons([V(p) for p in np.concatenate(AP)],AF);rg=np.random.default_rng(1);dirs=[unit(d) for d in rg.normal(size=(28,3))]
    bud=dict(near={1:(2600,900),2:(0,1300),2.2:(3400,0),3.2:(3600,0),2.3:(1700,0),3:(1700,0),5:(500,1500),0:(0,330)},far={1:(230,60),2:(0,90),2.2:(210,0),3.2:(200,0),2.3:(90,0),3:(120,0),5:(24,60),0:(0,24)})
    for lod in('near','far'):
        PP=[];NN=[];UU=[];CC=[];RR=[];cnt=0
        for id_,nm,s,opt,P,F,uv,w in pieces:
            b=bud[lod].get(id_) or (900,300);n=b[0 if nm=='trunk' else 1] or b[0] or b[1];n=n if opt!=6 else n*(1.3 if lod=='near' else 1)
            if nm!='trunk' and id_ in(1,) :n=b[1]
            o=obj(P,F,uv,w);Q,T3,U3,ww,N3=thin(o,int(n));bpy.data.objects.remove(o)
            # normals must face out
            ao=[]
            vn=np.zeros_like(Q)
            for c in range(3):np.add.at(vn,T3[:,c],N3[:,c])
            cen=np.array([0,0,0.]) if nm=='trunk' else np.array([s*(SX[ty] if nm=='arm' else .08),0,0]);rad=Q-cen;rad[:,2]=0
            if id_ in(2.2,3.2,2.3,1,3) or opt:
                if (vn*rad).sum()<0:vn=-vn;N3=-N3;T3=T3[:,::-1];U3=U3[:,::-1];N3=N3[:,::-1]
            for p,n_ in zip(Q,vn):
                n_=unit(n_);k_=0;tot=0
                for d in dirs:
                    c=d@n_
                    if c<0:d=-d;c=-c
                    tot+=c;k_+=c*(bv.ray_cast(V(p+n_*.004),V(d),.22)[0] is None)
                ao.append(.42+.58*(k_/tot)**.8)
            ao=np.array(ao);
            if id_==5 and nm=='trunk':ao=.86+.14*ao
            x=(SX[ty] if nm=='arm' else 0);kk={'woman':.3,'saree':.45,'kameez':.85,'kurta':.8,'shirt':.8}[ty];lk={'woman':.4,'saree':.4,'kameez':.4,'kurta':.38,'shirt':.44}[ty]
            sw=0 if nm=='trunk' else s*(kk if nm=='arm' else lk);pv=0 if nm=='trunk' else 1+x if nm=='arm' else .86;ii=T3.ravel();q=Q[ii];PP.append(np.stack([q[:,0],q[:,2],-q[:,1]],1));nn=N3.reshape(-1,3);NN.append(np.stack([nn[:,0],nn[:,2],-nn[:,1]],1));UU.append(U3.reshape(-1,2));CC.append(ao[ii]);RR.append(np.stack([np.full(len(ii),id_),np.full(len(ii),sw),(pv+10*np.floor(np.clip(ww[ii],0,1)*100)) if nm!='trunk' else np.zeros(len(ii)),np.full(len(ii),opt)],1));cnt+=len(T3)
        PP,NN,UU,CC,RR=[np.concatenate(x) for x in(PP,NN,UU,CC,RR)];e=dict(n=len(PP),at=len(blob));blob+=(np.clip(PP,-1.6,1.9)*17000).astype('<i2').tobytes()+(UU*8000).clip(-32000,32000).astype('<i2').tobytes()+(NN*127).astype('i1').tobytes()+(CC*255).clip(0,255).astype('u1').tobytes();blob+=b'\0'*(-len(blob)%4)
        e['rig']=len(blob);
        # rig values repeat a lot: a table and an index
        tb,ix=np.unique(np.round(RR,3),axis=0,return_inverse=True);e['tab']=[[round(float(v),3) for v in r] for r in tb];blob+=ix.ravel().astype('<u2').tobytes();blob+=b'\0'*(-len(blob)%4);out[ty+'_'+lod]=e;print('CROWD',ty,lod,cnt,len(tb),[ (q[0],q[1],q[3]) for q in pieces][:0],PP.min(0).round(2),PP.max(0).round(2),flush=True)
O='C:/projects/tests/jaipur/assets/people/';open(O+'street.bin','wb').write(blob);json.dump(out,open(O+'street.json','w'));print('CROWD bytes',len(blob))
