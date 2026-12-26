import bpy,json,math,sys,numpy as np
from mathutils import Quaternion as Q,Vector as V
R='C:/projects/tests/tools-blender/';bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=R+'x/anim/Animation Library[Standard]/Godot/AnimationLibrary_Godot_Standard.glb')
rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for t in list((rig.animation_data or rig.animation_data_create()).nla_tracks):rig.animation_data.nla_tracks.remove(t)
N={'pelvis':'hips','spine_01':'spine.001','spine_02':'spine.002','spine_03':'spine.003','neck_01':'neck','head':'head'}
for s in 'lr':
    S=s.upper()
    N.update({f'clavicle_{s}':f'shoulder.{S}',f'upperarm_{s}':f'upper_arm.{S}',f'lowerarm_{s}':f'forearm.{S}',f'hand_{s}':f'hand.{S}',f'thigh_{s}':f'thigh.{S}',f'calf_{s}':f'shin.{S}',f'foot_{s}':f'foot.{S}',f'ball_{s}':f'toe.{S}'})
    for f in('index','middle','ring','pinky'):
        for i in(1,2,3):N[f'{f}_0{i}_{s}']=f'f_{f}.0{i}.{S}'
    for i in(1,2,3):N[f'thumb_0{i}_{s}']=f'thumb.0{i}.{S}'
B=list(N);pb={b:rig.pose.bones['DEF-'+N[b]] for b in B};MW=rig.matrix_world.to_quaternion();yup=lambda q:(q.x,q.z,-q.y,q.w);vy=lambda v:(v.x,v.z,-v.y)
r0={b:(MW@pb[b].bone.matrix_local.to_quaternion()).normalized() for b in B};dirs={b:[round(x,4) for x in vy(r0[b]@V((0,1,0)))] for b in B}
hip=(rig.matrix_world@pb['pelvis'].bone.head_local).z;toe=lambda s:(rig.matrix_world@pb['ball_'+s].head)
C=dict(idle='Idle_Loop',talk='Idle_Talking_Loop',walk='Walk_Loop',stroll='Walk_Formal_Loop',jog='Jog_Fwd_Loop',sprint='Sprint_Loop',jump='Jump_Loop',swim='Swim_Fwd_Loop',tread='Swim_Idle_Loop',drive='Driving_Loop',sit='Sitting_Idle_Loop',sittalk='Sitting_Talking_Loop',punch='Punch_Cross',dance='Dance_Loop',kneel='Fixing_Kneeling')
out={'bones':B,'dirs':dirs,'hip':hip,'clips':{}};data=[];off=0;sc=bpy.context.scene;fps=sc.render.fps;print('FPS',fps,'HIP',hip,[a.name for a in bpy.data.actions][:4],{b:dirs[b] for b in('upperarm_l','thigh_l','foot_l','spine_01')})
for n,a in C.items():
    a=[x for x in bpy.data.actions if x.name.split('_Armature')[0]==a or x.name==a][0];rig.animation_data.action=a
    try:rig.animation_data.action_slot=a.slots[0]
    except Exception as e:print('slot',e)
    f0,f1=a.frame_range;m=max(2,round((f1-f0)/fps*30));prev={};feet=[]
    for i in range(m+1):
        t=f0+(f1-f0)*i/m;sc.frame_set(int(t),subframe=t-int(t));row=[]
        h=rig.matrix_world@pb['pelvis'].head;row+=[h.x/hip,(h.z-hip)/hip,-h.y/hip,0]
        for b in B:
            q=(MW@pb[b].matrix.to_quaternion()).normalized()@r0[b].inverted()
            if b in prev and prev[b].dot(q)<0:q.negate()
            prev[b]=q.copy();row+=yup(q)
        data.append(row);feet.append([(toe('l').y,toe('l').z),(toe('r').y,toe('r').z)])
    dt=(f1-f0)/fps/m;low=min(z for f in feet for _,z in f);sp=[(feet[i+1][s][0]-feet[i][s][0])/dt for i in range(m) for s in(0,1) if feet[i][s][1]<low+.025 and feet[i+1][s][1]<low+.025];sp=sorted(sp);v=float(np.median(sp)) if sp else 0
    out['clips'][n]=dict(at=off,n=m+1,sec=round((f1-f0)/fps,4),v=round(v,3));off+=m+1;print('CLIP',n,out['clips'][n])
A=np.array(data,np.float32);(np.clip(np.round(A*16000),-32767,32767).astype('<i2')).tofile(R+'work/out/moves.bin');json.dump(out,open(R+'work/out/moves.json','w'),separators=(',',':'));print('SIZE',A.shape,A.nbytes//2048,'KB')
