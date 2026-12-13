"""Use inside Blender 5.3 with a packed .blend open. Pass output folder and mode."""
import bpy, sys, gc, math, hashlib
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
target=Path(args[0]).resolve() if args else Path(bpy.data.filepath).parent/'renders'
target.mkdir(parents=True,exist_ok=True)
mode=args[1] if len(args)>1 else 'preflight'
assert mode in ['preflight','verify','qa','card','wall','all','study']
ctx=bpy.context
scenes=sorted(bpy.data.scenes,key=lambda sc:sc.name)
assert len(scenes)==2
card,wall=scenes
images=[im for im in bpy.data.images if im.packed_file]
assert len(images)==5
for im in images:
    print('IMAGE',im.filepath,im.size[:],im.colorspace_settings.name,im.packed_file.size)
    assert im.filepath.replace(chr(92),'/').startswith('//maps/')
    assert im.colorspace_settings.name==('sRGB' if im.name[:2] in ('01','05') else 'Non-Color')
assert not bpy.data.libraries
def active(s):
    ctx.window.scene=s
    s.frame_set(1)
    ctx.view_layer.update()
    return s.render
hero=next(o for o in card.objects if '插画浮雕' in o.name)
mod=hero.modifiers[0]
def control(i,v):
    getattr(mod.properties.inputs,'Socket_'+str(i)).value=v
    hero.update_tag();ctx.view_layer.update()
def preflight(s):
    r=active(s)
    print('SCENE',s.name,s.camera.name,r.filepath,r.resolution_x,r.resolution_y,r.fps)
    assert r.engine=='BLENDER_EEVEE' and r.fps==30 and s.frame_end==240
    assert sum(o.type=='LIGHT' for o in s.objects)==8
    assert not list(mod.node_warnings) and hero.dimensions.z>.35
    assert getattr(mod.properties.inputs,'Socket_2').value.name.startswith('02')
    assert len([ob for ob in s.objects if ob.type=='MESH' and ob.data.shape_keys])==3
    assert all(ob.name in ctx.view_layer.objects for ob in s.objects if ob.type=='LIGHT')
    assert r.filepath.replace(chr(92),'/').startswith('//renders/')
    assert all(not o.animation_data or all(c.driver.is_valid and c.driver.is_simple_expression for c in o.animation_data.drivers) for o in [*s.objects,*bpy.data.lights])
    def pose(fr):
        s.frame_set(fr)
        return [v for o in s.objects for row in o.matrix_world for v in row] + [ld.energy for ld in bpy.data.lights]
    first=pose(1);last=pose(241)
    diff=max(abs(a-b) for a,b in zip(first,last))
    assert diff < .001, diff
    s.frame_set(61)
    if s==card:
        assert abs(math.degrees(s.camera.parent.rotation_euler.y)-18)<.01
    print('SEAM pose max error',diff,flush=True)
for s in scenes:preflight(s)
active(card)
control(3,0.)
assert hero.dimensions.z<.00001
control(3,.51)
assert hero.dimensions.z>.35
def still(s,f,name,percent=100,samples=16):
    r=active(s)
    r.resolution_percentage=percent;s.eevee.taa_render_samples=samples
    r.image_settings.media_type='IMAGE'
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB';r.image_settings.compression=28
    r.filepath=str(target/(name+'.png'));s.frame_set(f)
    bpy.ops.render.render(write_still=True,scene=s.name)
    # Hash the IDAT chunks independently of file date and ancillary metadata.
    data=Path(r.filepath).read_bytes()
    pos=8;hsh=hashlib.sha256()
    while pos<len(data):
        n=int.from_bytes(data[pos:pos+4],'big')
        if data[pos+4:pos+8]==b'IDAT':hsh.update(data[pos+8:pos+8+n])
        pos+=12+n
    return hsh.hexdigest()
def movie(s,name):
    r=active(s)
    r.filepath=str(target/(name+'.mp4'))
    if Path(r.filepath).exists():raise FileExistsError(r.filepath)
    print('BEGIN',s.name,r.filepath,r.frame_path(),s.eevee.taa_render_samples,flush=True)
    bpy.ops.render.render(animation=True,scene=s.name)
    print('DONE',s.name,flush=True)
if mode in ['card','all']:movie(card,'Starlit-Parade-Card')
if mode in ['wall','all']:movie(wall,'Starlit-Parade-Wallpaper')
if mode in ['verify','qa']:
    for sc,tag in [(card,'card'),(wall,'wall')]:
        a=still(sc,1,tag+'001',60,8)
        b=still(sc,241,tag+'241',60,8)
        print('LOOP IDAT',sc.name,a==b,a,b,flush=True)
        if mode=='qa':
            for fr in ([98,155,187] if sc==card else [61,171,221]):
                still(sc,fr,tag+str(fr),63,10)
    if mode=='verify':
        still(card,11,'Starlit-Parade',100,32)
        still(wall,38,'Starlit-Vertical',100,32)
        control(7,1.)
        still(card,56,'Relief-study',70,20)
if mode=='study':
    # Isolate the material and height field, with no metal, foreground cut-outs or sparkle passes.
    for layer in card.view_layers[0].layer_collection.children:
        if layer.name.startswith(('02','04')):layer.exclude=True
    r=active(card)
    r.resolution_percentage=50
    card.eevee.taa_render_samples=10
    control(7,1.)
    movie(card,'Starlit-Clay')
print('CHECKS PASSED',flush=True)
