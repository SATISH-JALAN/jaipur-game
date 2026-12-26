import sys;sys.path.insert(0,'C:/projects/tests/tools-blender/scripts')
from people import *
import hair,dress,time
V=Vector;k=sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=R+f'work/{k}_hair.blend');b=bpy.data.objects[k];Hd=hair.Head(b);t0=time.time()
c=bpy.context.preferences.addons['cycles'].preferences;c.compute_device_type='OPTIX';c.get_devices()
for d in c.devices:d.use=d.type=='OPTIX'
s=bpy.context.scene;s.cycles.samples=32;bn={x.name:x for x in b.parent.data.bones};gz=lambda n:np.mean([Hd.P[i][2] for i in hair.verts_in(b,n,.5)]);np=hair.np
if k=='arjun':
    o=asset(b,'clothes','male_casualsuit03');put(o,mat('suit',R+'work/arjun_suit.png',.86,nrm=R+'work/arjun_suit_n.png',spec=.25));q=asset(b,'clothes','shoes04');put(q,mat('shoe',found(D+'clothes/shoes04'),.5,color=(.55,.36,.24)))
else:
    zn=gz('nipple');neck=V(bn['neck_01'].head_local);A,B=V(bn['upperarm_l'].head_local),V(bn['upperarm_l'].tail_local);ax=(B-A).normalized();al=(B-A).length;print('Z',zn,neck,A,al,bn['pelvis'].head_local,bn['spine_01'].head_local)
    def f(p):
        q=V((abs(p.x),p.y,p.z));low=q.z-(zn-.078);nk=(math.hypot(q.x/.098,(q.z-neck.z-.012)/(.125 if q.y<neck.y+.02 else .15))-1)*.1;arm=al*.52-(q-A).dot(ax);return min(low if q.x<A.x+.02 else 1,nk,arm,neck.z+.035-q.z)
    gold=mat('gold',rough=.28,color=(.83,.55,.2));gold.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1
    ruby=mat('ruby',rough=.12,color=(.42,.01,.04));pearl=mat('pearl',rough=.25,color=(.85,.8,.7));lac=mat('lac',rough=.2,color=(.5,.02,.05));red=[];J=dress.jewels(b,Hd,bn,gold,ruby,pearl,neck,red)
    for q,n,m in zip((*J,red),('gold','ruby','pearl','bangles','bindi'),(gold,ruby,pearl,lac,lac)):dress.fuse(q,n,m)
    q=asset(b,'clothes','toigo_flats');put(q,mat('shoe',rough=.45,color=(.3,.03,.04)))
    M=lambda n,r=.7:mat(n,R+f'work/{n}.png',r,bump=R+f'work/{n}.png',bs=.25,spec=.35)
    bo=M('border',.5);ch=dress.fitted(b,Hd,'choli',f,M('choli',.55),bo,relax=14)
    # skirt: hang it on the body, then let gravity work
    zw=bn['spine_01'].head_local.z+.015;le,S,Rn=dress.lehenga(b,Hd,(M('lehenga',.75),bo),zw,.035);arm=[m for m in b.modifiers if m.type=='ARMATURE']
    dress.simulate(le,b,26,{i:1 if i<S*2 else .0 for i in range(S*2)},mass=.35,stiff=12,bend=1.2);print('SKIRT',round(time.time()-t0,1))
    du,pins=dress.dupatta(b,Hd,(M('dupatta',.7),bo),.098,zw-.32,zw-.18,.19);dress.simulate(du,b,45,{i:1 for i in pins},mass=.2,stiff=10,bend=.5,gap=.012,others=(le,));print('DUP',round(time.time()-t0,1))
    v2=du.modifiers.new('sub','SUBSURF');v2.levels=v2.render_levels=1
s.view_settings.exposure=-.75;s.frame_set(1);z=headz(dict(rig=b.parent));s.render.resolution_x=640;s.render.resolution_y=960
shot(k+'_full',(.9,-4.2,1.25),(0,0,.86),70);shot(k+'_half',(-.55,-1.75,1.45),(0,0,1.28),62);shot(k+'_rear',(1.3,3.9,1.3),(0,0,.86),70)
bpy.ops.wm.save_as_mainfile(filepath=R+f'work/{k}_dress.blend')
