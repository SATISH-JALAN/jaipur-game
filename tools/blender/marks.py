# where jewellery, glasses and turbans sit on each head
import sys;sys.path.insert(0,'C:/projects/tests/tools-blender/scripts')
from people import *
import hair,json
np=hair.np;V=Vector;out={};g=lambda p:[round(p[0],4),round(p[2],4),round(-p[1],4)]
for k in['arjun','diya',*CAST]:
    bpy.ops.wm.open_mainfile(filepath=R+f'work/{k}_base.blend');b=bpy.data.objects[k];Hd=hair.Head(b);P=Hd.P;bn={x.name:x for x in b.parent.data.bones};ear=hair.verts_in(b,'ears',.3)
    lobe=min((V(P[i]) for i in ear if P[i][0]>0),key=lambda q:q.z+abs(q.y+.05)*.2);e=[o for o in bpy.data.objects if o.name.startswith('eyes')][0];E=hair.shape(e);E=E[E[:,0]>0];eye=(E.min(0)+E.max(0))/2;eyef=E[:,1].min()
    fr=lambda x,z:Hd.bvh.ray_cast(V((x,-1,z)),V((0,1,0)))[0];br=fr(0,eye[2]+.022);bridge=fr(0,eye[2]-.002);tz=max((q for q in(fr(0,eye[2]-.03-i*.001) for i in range(25)) if q),key=lambda q:-q.y);nos=fr(.0125*(P[list(Hd.sc)][:,0].max()/.075),tz.z-.003)
    z=eye[2]+.055;w=[Hd.bvh.ray_cast(V((s,Hd.c.y,z)),V((-s,0,0)))[0].x for s in(1,)][0];f=Hd.bvh.ray_cast(V((0,-1,z)),V((0,1,0)))[0].y;bk=Hd.bvh.ray_cast(V((0,1,z)),V((0,-1,0)))[0].y
    A,B=V(bn['lowerarm_l'].head_local),V(bn['lowerarm_l'].tail_local);ax=(B-A).normalized();e1=ax.cross(V((0,0,1))).normalized();e2=ax.cross(e1);c=A.lerp(B,.86);r=[(Hd.bvh.ray_cast(c+d*.09,-d)[0]-c).length for a in range(12) for d in[e1*math.cos(a/6*math.pi)+e2*math.sin(a/6*math.pi)]]
    nk=V(bn['neck_01'].head_local);out[k]=dict(lobe=g(lobe),eye=g((eye[0],eyef,eye[2])),brow=g(br),bridge=g(bridge),nostril=g(nos),top=round(float(Hd.top),4),half=round(w,4),front=round(-f,4),back=round(-bk,4),band=round(z,4),wrist=round(max(r),4),neck=g(nk),h=round(bn['head'].tail_local.z,3));print('MARK',k,out[k])
json.dump(out,open('C:/projects/tests/jaipur/assets/bodies/marks.json','w'))
