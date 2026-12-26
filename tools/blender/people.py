import bpy,importlib,addon_utils,glob,os,math
from mathutils import Vector
R='C:/projects/tests/tools-blender/';N='bl_ext.user_default.mpfb'
addon_utils.enable(N);S=lambda m,c:getattr(importlib.import_module(f'{N}.services.{m}'),c)
H=S('humanservice','HumanService');T=S('targetservice','TargetService');D=S('locationservice','LocationService').get_user_data().replace('\\','/')+'/'
from cast import CAST
RACE=dict(caucasian=.62,asian=.14,african=.24)
W=dict(
 arjun=dict(m=dict(gender=1,age=.53,muscle=.62,weight=.5,proportions=.72,height=.52),hair='short02',brow='mindfront_eyebrows_06',lash='mindfront_eyelashes_01',
  t={'head/head-oval':.35,'nose/nose-hump-incr':.25,'nose/nose-volume-incr':.12,'chin/chin-prominent-incr':.25,'chin/chin-width-incr':.15,'eyes/?-eye-scale-incr':.22,'cheek/?-cheek-bones-incr':.3,'mouth/mouth-lowerlip-volume-incr':.15,'neck/neck-scale-horiz-decr':.1}),
 diya=dict(m=dict(gender=0,age=.5,muscle=.45,weight=.48,proportions=.75,height=.5,cupsize=.5,firmness=.6),hair='braid01',brow='mindfront_eyebrows_10',lash='mindfront_eyelashes_04',
  t={'head/head-oval':.5,'nose/nose-hump-incr':.1,'nose/nose-point-width-decr':.2,'eyes/?-eye-scale-incr':.45,'eyes/?-eye-corner2-up':.2,'mouth/mouth-lowerlip-volume-incr':.3,'mouth/mouth-upperlip-volume-incr':.2,'cheek/?-cheek-bones-incr':.25,'chin/chin-width-decr':.25}))
def wipe():
    bpy.ops.wm.read_factory_settings(use_empty=True);addon_utils.enable(N)
def img(p,data=False):
    i=bpy.data.images.load(p,check_existing=not data)
    if data:i.colorspace_settings.name='Non-Color'
    return i
def mat(name,col=None,rough=.5,alpha=False,bump=None,bs=.1,sss=0,nrm=None,color=None,spec=.5):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec
    def tx(p,d=0):
        n=t.nodes.new('ShaderNodeTexImage');n.image=img(p,d);return n
    if col:
        n=tx(col);out=n.outputs['Color']
        if color:
            q=t.nodes.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type='MULTIPLY';q.inputs[0].default_value=1;t.links.new(out,q.inputs[6]);q.inputs[7].default_value=(*color,1);out=q.outputs[2]
        t.links.new(out,b.inputs['Base Color'])
        if alpha:t.links.new(n.outputs['Alpha'],b.inputs['Alpha'])
    elif color:b.inputs['Base Color'].default_value=(*color,1)
    if bump:
        n=t.nodes.new('ShaderNodeBump');n.inputs['Strength'].default_value=bs;n.inputs['Distance'].default_value=.002;t.links.new(tx(bump,1).outputs['Color'],n.inputs['Height']);t.links.new(n.outputs['Normal'],b.inputs['Normal'])
    if nrm:
        n=t.nodes.new('ShaderNodeNormalMap');t.links.new(tx(nrm,1).outputs['Color'],n.inputs['Color']);t.links.new(n.outputs['Normal'],b.inputs['Normal'])
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(1,.35,.18);b.inputs['Subsurface Scale'].default_value=.006
    return m
def put(o,m):
    o.data.materials.clear();o.data.materials.append(m)
def asset(b,kind,name):
    p=glob.glob(f'{D}{kind}/{name}/*.mhclo')[0];o=H.add_mhclo_asset(p,b,asset_type=kind.capitalize(),subdiv_levels=0,material_type='NONE');o.name=f'{kind}_{name}'
    for q in o.data.polygons:q.use_smooth=True
    return o
def tex(kind,name,end='diffuse.png'):
    return [p for p in glob.glob(f'{D}{kind}/{name}/*.png') if p.lower().endswith(end)][0]
def found(d):
    for m in glob.glob(d+'/*.mhmat'):
        for l in open(m,encoding='utf8',errors='ignore'):
            if l.strip().startswith('diffuseTexture'):
                q=os.path.normpath(os.path.join(d,l.split(None,1)[1].strip()))
                if os.path.exists(q):return q
                g=glob.glob(D+'**/'+os.path.basename(q),recursive=True)
                if g:return g[0]
    return None
def make(k):
    w=W.get(k) or CAST[k];d=T.get_default_macro_info_dict();d.update(w['m']);d['race']=dict(w.get('race',RACE))
    b=H.create_human(macro_detail_dict=d);b.name=k
    for t,v in w['t'].items():
        for s in('lr' if '?' in t else ' '):
            p=f"{R}x/mpfb/data/targets/{t.replace('?',s)}.target.gz"
            if os.path.exists(p):T.load_target(b,p,weight=v)
            else:print('NO TARGET',p)
    rig=H.add_builtin_rig(b,'game_engine')
    for q in b.data.polygons:q.use_smooth=True
    put(b,mat(k+'_skin',R+f'work/{k}_skin.png',.46,bump=R+f'work/{k}_bump.png',bs=.35,sss=.18,spec=.4))
    e=asset(b,'eyes','high-poly');put(e,mat('eye',D+'eyes/materials/brown_eye.png',.08,alpha=True))
    P=dict(body=b,rig=rig,eyes=e)
    for kind,n in(('eyebrows',w['brow']),('eyelashes',w['lash']),*([('hair',w['hair'])] if k in W else [])):
        o=asset(b,kind,n);p=[found(f'{D}{kind}/{n}')]
        print(kind,n,p[0]);put(o,mat(kind,p[0],.42 if kind=='hair' else .7,alpha=bool(p[0]),color=(.12,.085,.07) if kind=='hair' else (.16,.11,.09) if p[0] else (.012,.008,.006),spec=.5));P[kind]=o
    return P
def studio(res=(700,900),samples=48):
    s=bpy.context.scene;s.render.engine='CYCLES';c=bpy.context.preferences.addons['cycles'].preferences;c.compute_device_type='OPTIX';c.get_devices()
    for d in c.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU';s.cycles.samples=samples;s.cycles.use_denoising=True;s.render.resolution_x,s.render.resolution_y=res;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.68,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
    for n,l,e,z,c2 in(('sun',(-2,-3,3.4),260,.7,(1,.86,.68)),('rim',(2.4,2,2.6),160,.6,(1,.75,.55))):
        L=bpy.data.lights.new(n,'AREA');L.energy=e;L.size=z;L.color=c2;o=bpy.data.objects.new(n,L);s.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector((0,0,1.2))-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=30);put(bpy.context.object,mat('floor',rough=.9,color=(.5,.32,.22)))
def shot(name,eye,at,lens=85):
    s=bpy.context.scene
    if not s.camera:
        c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));s.collection.objects.link(c);s.camera=c
    c=s.camera;c.location=eye;c.data.lens=lens;c.rotation_euler=(Vector(at)-Vector(eye)).to_track_quat('-Z','Y').to_euler();s.render.filepath=R+f'work/{name}.png';bpy.ops.render.render(write_still=True)
def headz(P):
    return P['rig'].data.bones['head'].tail_local.z
