"""Camera orbits, light choreography and compositing."""
def moviepath(scene,name):
    render=scene.render
    render.image_settings.media_type='VIDEO'
    render.image_settings.file_format='FFMPEG'
    render.image_settings.color_mode='RGB'
    render.ffmpeg.format='MPEG4';render.ffmpeg.codec='H264'
    render.ffmpeg.constant_rate_factor='CUSTOM'
    render.ffmpeg.custom_constant_rate_factor=15
    render.ffmpeg.ffmpeg_preset='GOOD';render.ffmpeg.audio_codec='NONE'
    render.ffmpeg.gopsize=30;render.ffmpeg.use_autosplit=False
    render.filepath='//renders/'+name+'_'
    render.use_file_extension=True
def cam(title,project):
    data=bpy.data.cameras.new(title)
    data.type=project;data.sensor_fit='VERTICAL';data.sensor_height=36.
    data.passepartout_alpha=1.;data.display_size=.26;data.clip_end=110
    return put(title,data,camcol)
camera=cam('A   /   镀金卡面   ·   长焦','PERSP')
fullcam=cam('B   /   竖屏壁纸   ·   正交','ORTHO')
pivot=put('A   /   卡面运镜',None,camcol)
wallpivot=put('B   /   满幅运镜',None,camcol)
camera.parent=pivot;camera.location.z=27.
fullcam.parent=wallpivot;fullcam.location.z=22.
S.camera=camera
for part,axis,source,label in ((pivot,1,1,pan),(pivot,0,0,tilt),(camera,2,2,roll)):
    driver(part,'rotation_euler',axis,'phase*amp*0.017453292519943295',[('phase',rig,'rotation_euler[%d]'%source),('amp',rig,prop(label))])
for f in range(1,F+2,4):
    p=phase(f);x=sin(p);c=cos(p);push=(1-c)/2
    rig.rotation_euler=(.82*sin(2*p)+.30*x,x,.82*x-.31*sin(2*p))
    key(rig,f,'rotation_euler')
    camera.data.lens=27.*36/(8*(1.151-.026*push+.061*x*x))
    camera.data.shift_x=.0052*x
    key(camera.data,f,'lens','shift_x')
    wallpivot.rotation_euler=(rad(3.6)*sin(p*2),rad(11.5)*x,rad(1.0)*sin(p-.26))
    wallpivot.location=(.012*sin(2*p),.09*push,0.)
    key(wallpivot,f,'location','rotation_euler')
    fullcam.data.ortho_scale=8*(.973-.033*push-.028*x*x-.010*sin(p-.26)**2)
    key(fullcam.data,f,'ortho_scale')
def lamp(name,w,h,spec,gain=None,gloss=False,spot=False):
    ld=bpy.data.lights.new(name,'SPOT' if spot else 'AREA')
    ld.use_shadow=False
    o=put(name,ld,lightcol)
    o.rotation_mode='QUATERNION'
    if spot:
        ld.spot_size=rad(35.)
        ld.spot_blend=.989
        ld.shadow_soft_size=.44
        o.scale=(.63,4.32,1.)
    else:
        ld.shape='RECTANGLE';ld.size=w;ld.size_y=h
    if gloss:ld.diffuse_factor=0.
    ld.specular_factor=spec
    ld.volume_factor=0.
    if gain:
        o['灯光曲线']=1.
        o.id_properties_ui('灯光曲线').update(min=0.,max=3000.,description='基础功率乘以总控的增益')
        driver(ld,'energy',-1,'intensity*gain',[('intensity',o,prop('灯光曲线')),('gain',rig,prop(gain))])
    return o
keylight=lamp('01   金橙   ·   绕行主光',3.64,3.57,.76)
fill=lamp('02   天青   ·   漫射补光',4.15,4.80,.55)
ruby=lamp('03   洋红   ·   右轮廓',1.2,4.53,.72,color_gain)
ice=lamp('04   冰蓝   ·   左轮廓',.94,4.68,.75,color_gain)
foot=lamp('05   月华   ·   裙摆底光',3.3,1.47,.7)
foil=lamp('06   金箔   ·   竖向条形灯',.56,3.84,.96,shine_gain,True)
gem=lamp('07   王冠   ·   横向条形灯',2.14,.26,.97,shine_gain,True)
spot=lamp('08   追光   ·   斜向扫过',0.,0.,.42,sweep_gain,spot=True)
def lerp(a,b,x):return tuple(i+(j-i)*x for i,j in zip(a,b))
def pose(o,f,xyz,target,energy,col,twist):
    o.location=xyz
    vec=(Vector(target)-o.location).normalized()
    right=vec.cross(Vector((0,1,0))).normalized()
    up=right.cross(vec).normalized()
    q=Matrix((right,up,-vec)).transposed().to_quaternion() @ Quaternion((0,0,1),rad(twist))
    if f>1 and o.rotation_quaternion.dot(q)<0:q.negate()
    o.rotation_quaternion=q
    o.data.color=col
    key(o,f,'location','rotation_quaternion')
    key(o.data,f,'color')
    if '灯光曲线' in o:
        o['灯光曲线']=energy;key(o,f,prop('灯光曲线'))
    else:
        o.data.energy=energy;key(o.data,f,'energy')
def lights(f):
    p=phase(f)
    x=sin(p);c=cos(p)
    cool=pulse(p,78,.69)
    rubyglow=pulse(p,172,.60)
    orchid=pulse(p,264,.64)
    pearl=pulse(p,354,.58)
    a=sin(p-.92+.24*sin(2*p));b=cos(p-.92+.24*sin(2*p))
    hue=lerp((1.,.764,.62),(.39,.698,1.),cool)
    hue=lerp(lerp(hue,(1.,.639,.426),rubyglow),(.84,.625,1.),orchid)
    pose(keylight,f,(4.24*a,3.14+1.65*b,4.75-.29*a*a),(-.4,1.11,.11),(181+127*a*a+16*b)*(1-.238*cool-.30*orchid+.09*pearl),hue,-21+23*x)
    hue=lerp((.57,.747,1.),(.26,.774,1.),cool)
    hue=lerp(lerp(hue,(1.,.553,.77),.57*rubyglow),(.411,.503,1.),orchid)
    pose(fill,f,(-4.78*sin(p-.57),.77-2.76*cos(p-.77),5.39-.59*a*a),(.02,.17,0.),(102+76*a*a)*(1+.749*cool+.61*orchid-.32*rubyglow),hue,27-35*c)
    pose(ruby,f,(4.13+.66*sin(p+.3),.36+2.95*sin(2*p+.38),1.44+.48*cos(2*p-.83)),(.86,.1,.1),34+97*orchid+72*rubyglow+30*pearl,lerp((1.,.053,.118),(1.,.06,.396),orchid),18*c)
    pose(ice,f,(-4.36+.70*cos(p-.27),.55+3.11*cos(2*p-.49),1.84+.67*sin(2*p-.8)),(-1.09,.22,0),26+134*cool+102*orchid,lerp((.042,.652,1.),(.158,.224,1.),orchid),-12*x)
    bottom=lerp(lerp((.62,.728,1.),(.882,.238,.513),orchid),(1.,.53,.264),rubyglow)
    pose(foot,f,(2.71*sin(2*p+.91),-4.94+.49*c,3.42+.42*x),(0,-2.34,0),73+61*(.5+.5*cos(2*p-.33))+23*cool,bottom,7*sin(2*p))
    color=lerp(lerp((1.,.827,.546),(.49,.905,1.),cool),(1.,.641,.944),orchid)
    pose(foil,f,(5.27*sin(p-.51),2.25+2.14*cos(2*p-.17),4.16+.62*c),(0,1.03,.14),161+115*(.5+.5*sin(3*p-.44)),color,-21+24*x)
    pose(gem,f,(4.02*cos(2*p+.83),.24+4.37*sin(2*p+.83),4.11),(.08,.18,.12),119+70*(.5+.5*cos(3*p+.29)),lerp((.631,.786,1.),(1.,.686,.491),rubyglow),-13-25*sin(p-.43))
    xs=4.64*sin(p-.50);ys=.44+1.32*cos(p-.46)
    pose(spot,f,(xs+1.46,ys+1.69,4.68),(xs,ys,.04),(768+171*sin(2*p-.23))*(1.-.31*pulse(p,208,.38)),lerp((1.,.672,.329),(.264,.849,1.),.5-.5*c),-27+7*cos(p))
for f in range(1,F+2,4):lights(f)
for act in bpy.data.actions:
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    if not len(fc.modifiers):fc.modifiers.new('CYCLES')
                    fc.update()
for label,f in [('金色序幕',1),('城堡焰火',21),('冰蓝 · 右摆',61),('暖红 · 推近',121),('烟火再起',149),('紫夜 · 左摆',181),('回到序幕',241)]:S.timeline_markers.new(label,frame=f)
def glow(s):
    ct=bpy.data.node_groups.new('星幕   /   光晕','CompositorNodeTree')
    s.compositing_node_group=ct
    s.render.use_compositing=True
    s.render.compositor_device='GPU'
    s.render.compositor_precision='AUTO'
    src=nd(ct,'CompositorNodeRLayers','EEVEE',-357,223,214)
    hal=nd(ct,'CompositorNodeGlare','珠光与烟花',-30,223,229)
    hal.inputs['Type'].default_value='Fog Glow'
    hal.inputs['Quality'].default_value='High'
    hal.inputs['Threshold'].default_value=1.12
    hal.inputs['Smoothness'].default_value=.23
    hal.inputs['Strength'].default_value=.20
    hal.inputs['Size'].default_value=.25
    socket(ct,'OUTPUT','Color','Image')
    out=nd(ct,'NodeGroupOutput','成片',329,223)
    wire(ct,src,0,hal,0);wire(ct,hal,0,out,0)
glow(S)
S.frame_set(1)
ctx.view_layer.update()
log('light + cameras')
