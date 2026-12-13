"""Rebuild the two scenes in Blender 5.3 from the five files in ../maps/."""
import bpy, sys, math, time, os, random, warnings
from pathlib import Path
from math import pi, tau, sin, cos, radians as rad, sqrt, exp
from mathutils import Euler, Vector, Quaternion, Matrix
import numpy as np
warnings.filterwarnings('ignore',category=DeprecationWarning)
script=Path(__file__).resolve().parent
root=script.parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def run(name):
    p=script/(name+'.py')
    exec(compile(p.read_text(encoding='utf-8-sig'),p.name,'exec'),globals())
def log(*a): print('STAR',*a,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
ctx=bpy.context
S=ctx.scene
r=S.render
S.name='01   星幕巡游   /   立体绘卡'
S.frame_start=1
F=240
S.frame_end=F
S.sync_mode='FRAME_DROP'
r.engine='BLENDER_EEVEE'
r.resolution_percentage=100
r.resolution_x=1080
r.resolution_y=1920
r.fps=30
r.fps_base=1.
r.pixel_aspect_x=r.pixel_aspect_y=1.
r.filter_size=1.16
# Suppress path and frame stamps in encoded media and still metadata.
for opt in dir(r):
    if opt.startswith('use_stamp_') or opt=='use_stamp':
        if isinstance(getattr(r,opt),bool):setattr(r,opt,False)
S.eevee.taa_samples=10
S.eevee.taa_render_samples=24
S.eevee.use_shadows=False
S.eevee.use_raytracing=False
S.eevee.use_fast_gi=False
S.view_settings.view_transform='Khronos PBR Neutral'
S.view_settings.look='None'
S.view_settings.exposure=.13
S.world=bpy.data.worlds.new('夜空 · 蓝')
S.world.use_nodes=True
worldsky=next(n for n in S.world.node_tree.nodes if n.type=='BACKGROUND')
worldsky.inputs[0].default_value=(.044,.055,.117,1)
worldsky.inputs[1].default_value=.18
rnd=random.Random(152028950)
def coll(name,col):
    c=bpy.data.collections.new(name)
    S.collection.children.link(c)
    c.color_tag='COLOR_%02d'%col
    return c
def put(name,data,col,parent=None):
    o=bpy.data.objects.new(name,data)
    col.objects.link(o)
    if parent:o.parent=parent
    if data is None:
        o.empty_display_type='PLAIN_AXES'
        o.empty_display_size=.25
    return o
camcol=coll('00   │   运镜与灯光控制',4)
artcol=coll('01   │   插画浮雕',1)
birdcol=coll('02   │   前景 · 白鸽与扑克牌',2)
framecol=coll('03   │   镀金画框与珐琅',3)
sparkcol=coll('04   │   烟火与星芒',6)
lightcol=coll('05   │   舞台灯光',5)
backcol=coll('06   │   星轨舞台',8)
def img(fn,name,raw):
    p=root/'maps'/fn
    a=bpy.data.images.load(str(p),check_existing=False)
    a.name=name
    a.colorspace_settings.name='Non-Color' if raw else 'sRGB'
    a.pack()
    assert a.packed_file.data==p.read_bytes()
    a.filepath_raw='//maps/'+fn
    for pf in a.packed_files:pf.filepath=a.filepath_raw
    return a
art=img('152028950_p0.jpg','01   原画   ·   152028950',False)
depth=img('depth.png','02   深度   ·   白近黑远',True)
normal=img('normal.png','03   法线   ·   绿色向上',True)
rough=img('roughness.png','04   粗糙度   ·   深色光滑',True)
plate=img('clean.png','05   遮挡补底   ·   飞鸟与牌背后',False)
W,H=art.size
assert (W,H)==(2268,4032)
U=H/8.
def pixels(im):
    w,h=im.size
    a=np.empty(w*h*4,'f')
    im.pixels.foreach_get(a)
    return a.reshape(h,w,4)[::-1,:,:3].copy()
def nd(t,tp,label,x,y,w=164):
    a=t.nodes.new(tp)
    a.name=a.label=label;a.location=(x,y);a.width=w;a.select=False
    return a
def wire(t,a,i,b,j):
    t.links.new(a.outputs[i],b.inputs[j])
    return b
def material(name):
    a=bpy.data.materials.new(name)
    if not a.use_nodes:a.use_nodes=True
    a.node_tree.nodes.clear()
    return a,a.node_tree
def linked(t,node):
    out=nd(t,'ShaderNodeOutputMaterial','输出',node.location.x+310,node.location.y)
    wire(t,node,0,out,0)
def emitmat(name,rgb,power=1):
    m,t=material(name)
    n=nd(t,'ShaderNodeEmission','自发光',0,0)
    n.inputs[0].default_value=(*rgb,1)
    n.inputs[1].default_value=power
    linked(t,n)
    return m
def metalmat(name,rgb,met,roughness,amb=.1):
    m,t=material(name)
    n=nd(t,'ShaderNodeBsdfPrincipled','镀层',0,0,238)
    n.inputs['Base Color'].default_value=(*rgb,1)
    n.inputs['Metallic'].default_value=met
    n.inputs['Roughness'].default_value=roughness
    n.inputs['Emission Color'].default_value=(*rgb,1)
    n.inputs['Emission Strength'].default_value=amb
    linked(t,n)
    return m
def calc(t,label,op,x,y,a=None,b=None):
    n=nd(t,'ShaderNodeMath',label,x,y);n.operation=op
    if a is not None:n.inputs[0].default_value=a
    if b is not None:n.inputs[1].default_value=b
    return n
def mix(t,label,op,x,y,f=1):
    n=nd(t,'ShaderNodeMixRGB',label,x,y)
    n.blend_type=op;n.inputs[0].default_value=f
    return n
def tex(t,label,im,x,y):
    n=nd(t,'ShaderNodeTexImage',label,x,y,204)
    n.image=im;n.interpolation='Linear';n.extension='EXTEND'
    return n
def attr(t,label,name,x,y):
    n=nd(t,'ShaderNodeAttribute',label,x,y)
    n.attribute_name=name
    return n
def socket(t,io,tp,name,val=None,lo=None,hi=None,hint=''):
    q=t.interface.new_socket(name=name,in_out=io,socket_type='NodeSocket'+tp)
    if lo is not None:q.min_value=lo;q.max_value=hi
    if val is not None:q.default_value=val
    q.description=hint
    if hasattr(q,'force_non_field') and io=='INPUT':q.force_non_field=True
    return q
def mesh(name,col,xyz,faces,mat=None,uv=None,attributes=(),smooth=True):
    me=bpy.data.meshes.new(name)
    v=np.asarray(xyz,'f').reshape(-1,3)
    f=np.asarray(faces,'i')
    me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
    me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype='i'))
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    me.update(calc_edges=True)
    if uv is not None:
        me.uv_layers.new(name='Print UV').uv.foreach_set('vector',np.asarray(uv,'f').reshape(-1,2)[f.ravel()].ravel())
    for key,tp,vv in attributes:
        a=me.attributes.new(key,tp,'POINT')
        a.data.foreach_set({'FLOAT_VECTOR':'vector','FLOAT':'value','FLOAT_COLOR':'color'}[tp],np.asarray(vv,'f').ravel())
    me.update()
    o=put(name,me,col)
    if mat:me.materials.append(mat)
    return o
def grid(ny,nx):
    f=np.arange(ny*nx,dtype='i').reshape(ny,nx)[:-1,:-1].ravel()
    return np.stack((f,f+nx,f+nx+1,f+1),1)
def key(o,f,*fields):
    for a in fields:o.keyframe_insert(data_path=a,frame=f)
def phase(f):return tau*(f-1)/F
def smoothstep(x):
    x=np.clip(x,0,1)
    return x*x*(3.-2.*x)
def pulse(p,d,width):
    return exp((cos(p-rad(d))-1)/width**2)
def pixel(x,y,z):
    return ((x-W/2)/U,(H/2-y)/U,z)
def prop(s):return '["'+s+'"]'
def driver(owner,key,idx,expression,params):
    d=(owner.driver_add(key,idx) if idx>=0 else owner.driver_add(key)).driver
    d.type='SCRIPTED'
    for name,obj,dp in params:
        v=d.variables.new();v.name=name;v.type='SINGLE_PROP'
        v.targets[0].id_type='OBJECT';v.targets[0].id=obj;v.targets[0].data_path=dp
    d.expression=expression
rig=put('00   总控   ·   选中后按 N 调节',None,camcol)
rig.location=(0,0,-4)
def ctl(name,value,lo,hi,hint):
    rig[name]=float(value)
    rig.id_properties_ui(name).update(default=float(value),min=float(lo),max=float(hi),description=hint,precision=2)
    return name
pan=ctl('01   水平摆角',18,0,20,'卡牌单侧摆动角度，单位为度。')
tilt=ctl('02   垂直摆角',7,0,9,'上下运镜幅度，单位为度。')
roll=ctl('03   旋转角度',2.45,0,3,'卡牌在画面内的倾斜程度，单位为度。')
color_gain=ctl('04   冷暖轮廓',1,0,2,'两侧彩色轮廓灯的相对亮度。')
shine_gain=ctl('05   珠光反射',1,0,2,'移动条形灯的高光强度。')
sweep_gain=ctl('06   斜向扫光',1,0,2,'聚光灯效果。')
gold=metalmat('金边   /   香槟金',(.96,.539,.183),.77,.235,.29)
pale=metalmat('金边   /   银金',(.99,.79,.454),.64,.21,.4)
bronze=metalmat('金边   /   暗刻',(.255,.072,.018),.71,.34,.21)
blue=metalmat('珐琅   /   午夜蓝',(.013,.014,.047),.48,.27,.3)
red=metalmat('珐琅   /   石榴红',(.60,.008,.025),.44,.24,.42)
cyan=metalmat('珐琅   /   鸢尾蓝',(.015,.102,.64),.49,.24,.49)
run('relief')
run('flight')
run('stage')
run('motion')
run('finish')
