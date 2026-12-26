import bpy
b=bpy.data.objects['arjun'];g=[v.name for v in b.vertex_groups];print('G',len(g),[x for x in g if not x.startswith('joint')])
def cen(n):
    i=b.vertex_groups[n].index;c=[v.co for v in b.data.vertices if any(q.group==i and q.weight>.5 for q in v.groups)]
    return (len(c),[round(min(x[k] for x in c),3) for k in range(3)],[round(max(x[k] for x in c),3) for k in range(3)]) if c else 0
for n in('scalp','helper-hair','helper-tights','helper-skirt','body','ears','Scalp'):
    if n in g:print('BB',n,cen(n))
print('SK',len(b.data.shape_keys.key_blocks) if b.data.shape_keys else 0,'MOD',[m.name for m in b.modifiers],'MAT',tuple(b.matrix_world.translation),[ (x.name,tuple(round(c,3) for c in x.head_local),tuple(round(c,3) for c in x.tail_local)) for x in b.parent.data.bones if x.name in('head','neck_01','upperarm_l','lowerarm_l','hand_l','thigh_l','calf_l','foot_l','pelvis','spine_03','clavicle_l')])
