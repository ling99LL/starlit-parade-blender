"""Read the evaluated Blender scene, render neutral RGB frames with starlit.c.
Example from project root: blender -b --factory-startup -t 4 *.blend --python-exit-code 1 -P scripts/cpu.py -- --cache CACHE --scene card
"""
import os, sys, time, math, ctypes as C, argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import bpy
import numpy as np

ap=argparse.ArgumentParser()
ap.add_argument('--cache',type=Path,required=True)
ap.add_argument('--dll',type=Path)
ap.add_argument('--scene',choices=['card','wall','both'],default='both')
ap.add_argument('--scale',type=float,default=1.)
ap.add_argument('--frames',type=str,default='1:240')
ap.add_argument('--jobs',type=int,default=4)
args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
def trace(*s):print(*s,flush=True)
lib=C.CDLL(str((args.dll or args.cache/'starlit.dll').resolve()))
def ptr(v):return C.c_void_p(v.ctypes.data)
def f32(x):return np.ascontiguousarray(x,dtype='f')
def data(group,key,dim,typ='f'):
    a=np.empty((len(group),dim),dtype=typ)
    group.foreach_get(key,a.ravel())
    return a
def vec3(obj):return tuple(obj)[:3]
def texture(im):
    w,h=im.size[:]
    a=np.empty((h,w,4),'f')
    im.pixels.foreach_get(a.ravel())
    if im.colorspace_settings.name=='sRGB':
        # The packed JPG and PNG use an 8-bit display-encoded buffer.
        frac=np.arange(256,dtype='f')/255.
        lut=np.where(frac<.04045,frac/12.92,((frac+.055)/1.055)**2.4)
        for start in range(0,h,64):
            b=a[start:start+64,:,:3]
            b[:]=lut[np.rint(b*255).astype('uint8')]
    lib.texture(int(im.name[:2]),w,h,ptr(a))
    trace('Texture',im.name[:2],w,h,im.colorspace_settings.name)
    return a
buffers=[texture(im) for im in bpy.data.images if im.name[:2] in ('01','03','04','05')]

def mat_info(m):
    if m.name[:2] in ('01','02','03'):return (int(m.name[:2]),0,0,0,1,0,0,0)
    for n in m.node_tree.nodes:
        if n.type=='EMISSION':
            typ=6 if '焰火' in m.name else 5 if '夜空' in m.name else 4
            return (typ,*vec3(n.inputs[0].default_value),n.inputs[1].default_value,0,0,0)
        if n.type=='BSDF_PRINCIPLED':
            def v(s):return n.inputs[s].default_value
            return (7,*vec3(v('Base Color')),v('Emission Strength'),v('Metallic'),v('Roughness'),v('Specular IOR Level'))
    raise ValueError(m.name)
def lamp(o):
    d=o.data
    m=o.matrix_world
    x,y,z=m.to_3x3().normalized().transposed()
    if d.type=='SPOT':
        cut=math.cos(d.spot_size*.5)
        blend=1./max(1e-5,(1-cut)*d.spot_blend)
        sc=m.to_scale()
        x*=sc.z/sc.x
        y*=sc.z/sc.y
        r=d.shadow_soft_size**2
    else:cut=blend=0;r=(d.size**2+d.size_y**2)/12
    return [*m.translation,*(c*d.energy for c in d.color),*x,*y,*z,d.diffuse_factor,d.specular_factor,r,cut,blend]
def frame_iterator(spec):
    for part in spec.split(','):
        a,*b=map(int,part.split(':'))
        yield from range(a,(b[0] if b else a)+1)
def work(mode,pool):
    directory=args.cache/mode
    directory.mkdir(parents=True,exist_ok=True)
    ctx=bpy.context
    s=next(s for s in bpy.data.scenes if s.name.startswith('01' if mode=='card' else '02'))
    ctx.window.scene=s
    s.frame_set(1)
    ctx.view_layer.update()
    g=ctx.evaluated_depsgraph_get()
    w=int(s.render.resolution_x*args.scale);h=int(s.render.resolution_y*args.scale)
    mats=list(bpy.data.materials)
    table=np.zeros((len(mats),8),'f')
    objs=[];light=[];tris=[];animated={}
    nv=0;look=[1,.92,0,1]
    for ob in ctx.view_layer.objects:
        if ob.hide_render:continue
        if ob.type=='LIGHT':
            light.append(ob)
            continue
        if ob.type not in {'CURVE','MESH'}:continue
        eo=ob.evaluated_get(g)
        m=eo.data if ob.type=='MESH' else eo.to_mesh()
        if not len(m.vertices):continue
        m.calc_loop_triangles()
        ids=[]
        for mat in m.materials:
            j=mats.index(mat.original)
            table[j]=mat_info(mat)
            if table[j,0]==6:animated[j]=mat.original
            ids.append(j)
        kind=int(table[ids[0],0])
        a=np.zeros((len(m.vertices),8),'f')
        a[:,:3]=data(m.vertices,'co',3)
        if kind<=3:
            uv=data(m.uv_layers.active.uv,'vector',2)
            a[data(m.loops,'vertex_index',1,'i').ravel(),3:5]=uv
        if kind==1:
            a[:,5:8]=data(m.attributes['Plate mask'].data,'vector',3)
            look=tuple(m.attributes['Look'].data[0].color)
            trace('Relief',a.shape,a[:,2].min(),a[:,2].max(),'Look',look)
        if kind==7 and m.polygons[0].use_smooth and ob.matrix_world.is_identity:
            a[:,3:6]=data(m.vertices,'normal',3)
            a[:,6]=1.
        if kind==2:a[:,5:6]=data(m.attributes['Down'].data,'value',1)
        if kind in (5,6):
            a[:,3:6]=data(m.attributes['Aurora' if kind==5 else 'Tail'].data,'color',4)[:,:3]
        tri=data(m.loop_triangles,'vertices',3,'i')+nv
        idx=data(m.loop_triangles,'material_index',1,'i')
        fi=np.column_stack((tri,np.array(ids,'i')[idx]))
        order={5:0,1:1,7:2,2:3,3:3,4:4,6:5}[kind]
        tris.append((order,fi))
        objs.append((ob,nv,a,kind==2 or '衔起' in ob.name))
        nv+=len(a)
        if ob.type=='CURVE':eo.to_mesh_clear()
    tri=np.vstack([x[1] for x in sorted(tris,key=lambda p:p[0])])
    assert tri.dtype==np.int32 and tri.flags['C_CONTIGUOUS']
    trace(mode,w,h,'objects',len(objs),'lamps',len(light),'verts',nv,'triangles',len(tri))
    assert len(light)==8
    bands=range((h+15)//16)
    offsets=np.empty(len(bands)+1,'i')
    entries=np.empty(len(tri)*3+500000,'i')
    linear=np.empty((h,w,4),'f')
    coarse=np.empty(((h+7)//8,(w+7)//8,4),'f')
    rgb=np.empty((h,w,3),'uint8')
    lib.init(w,h,nv,ptr(tri),ptr(table),ptr(offsets),ptr(entries),ptr(linear))
    t0=time.monotonic()
    count=0
    for fr in frame_iterator(args.frames):
        to=directory/f'{fr:04}.rgb'
        if to.exists() and to.stat().st_size==rgb.nbytes:continue
        t=time.monotonic()
        s.frame_set(fr)
        g=ctx.evaluated_depsgraph_get()
        cam=s.camera.evaluated_get(g)
        m=cam.matrix_world
        proj=f32(cam.calc_matrix_camera(g,x=w,y=h)@m.inverted())
        cp=f32([*m.translation,*m.to_3x3().transposed()[2],float(cam.data.type=='PERSP'),*look,2**s.view_settings.exposure])
        lamps=f32([lamp(o.evaluated_get(g)) for o in light])
        for j,mat in animated.items():
            table[j]=mat_info(mat.evaluated_get(g))
        lib.setup(ptr(cp),len(light),ptr(lamps))
        for ob,n,a,dyn in objs:
            eo=ob.evaluated_get(g)
            if dyn:
                me=eo.data if ob.type=='MESH' else eo.to_mesh()
                a[:,:3]=data(me.vertices,'co',3)
                if ob.type=='CURVE':eo.to_mesh_clear()
            wm=f32(eo.matrix_world)
            lib.project(n,len(a),ptr(a),ptr(wm),ptr(proj))
        total=lib.bins(len(tri),len(entries))
        assert total>0,total
        list(pool.map(lib.draw,bands))
        lib.bloom(ptr(coarse),coarse.shape[1],coarse.shape[0])
        list(pool.map(lambda i:lib.finish(i,ptr(rgb)),bands))
        tmp=to.with_suffix('.raw')
        rgb.tofile(tmp)
        tmp.replace(to)
        count+=1
        trace(mode,fr,'%.3f s (mean %.3f)'%(time.monotonic()-t,(time.monotonic()-t0)/count))
with ThreadPoolExecutor(args.jobs) as pool:
    for which in (['card','wall'] if args.scene=='both' else [args.scene]):work(which,pool)
