"""Geometry field calibration. The original art and generated maps stay unmodified."""
D=pixels(depth)[:,:,0]
def readz(x,y):
    return D[np.clip(np.int32(y*D.shape[0]/H),0,D.shape[0]-1),np.clip(np.int32(x*D.shape[1]/W),0,D.shape[1]-1)]
def blur(v,n,count=1):
    for _ in range(count):
        for ax in (0,1):
            q=np.moveaxis(v,ax,0)
            ar=np.pad(q,((n+1,n),(0,0)),mode='edge').cumsum(axis=0,dtype='d')
            v=np.moveaxis(((ar[2*n+1:]-ar[:-(2*n+1)])/(2*n+1)).astype('f'),0,ax)
    return v
def ellipse(x,y,cx,cy,a,b,ang=0.):
    u=x-cx;v=y-cy
    l=cos(rad(ang));m=sin(rad(ang))
    return np.sqrt(((l*u+m*v)/a)**2+((l*v-m*u)/b)**2)
def capsule(x,y,x0,y0,x1,y1):
    a,b=x1-x0,y1-y0
    t=np.clip(((x-x0)*a+(y-y0)*b)/(a*a+b*b),0,1)
    return np.sqrt((x-x0-t*a)**2+(y-y0-t*b)**2)
def insidepoly(x,y,poly):
    result=np.zeros(x.shape,dtype=bool)
    for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
        if d!=b:result^=((y<b)!=(y<d)) & (x < (y-b)*(c-a)/(d-b)+a)
    return result
cards=[
    [(120,2789),(183,2719),(232,2892),(171,2959)],
    [(1985,2709),(2074,2575),(2087,2611),(1998,2747)],
    [(1916,3175),(1982,3107),(1982,3257),(1914,3322)],
    [(854,3676),(878,3580),(962,3693),(937,3779)]]
zones=[
    [(1578,1665),(1690,1680),(1753,1861),(1811,1887),(1880,1828),(1990,1874),(1978,1965),(2206,1966),(2200,2054),(1902,2189),(1565,2131)],
    [(144,3041),(239,3016),(358,3290),(542,3106),(611,3190),(547,3418),(434,3457),(488,3563),(417,3638),(282,3623),(221,3437),(153,3340)],
    [(1671,3830),(1811,3745),(1886,3728),(1911,3587),(2018,3379),(2120,3425),(2114,3632),(2268,3547),(2308,4036),(1841,4070)]]
def anchored(x,y):
    z=readz(x,y)
    # Broad, feathered replacement only directly beneath the seven animated silhouettes.
    area=np.zeros(x.shape,bool)
    for poly in zones+cards:area |= insidepoly(x,y,poly)
    support=blur(area.astype('f'),4,2)
    cover=smoothstep((support-.0002)*25.)
    cover=blur(cover,3,2)
    cover=smoothstep(cover*1.21)
    # The plate lies behind the physical birds. Diffuse boundary height onto their footprints.
    valid=1.-np.maximum(cover,smoothstep((z-.84)*14)*area)
    low=blur(z*valid,23,3)/np.maximum(.00001,blur(valid,23,3))
    low=np.where(low<.01,.43,low)
    substrate=z*(1-cover)+low*cover
    # Suppress height spikes on confetti and very steep silhouettes.
    medium=blur(substrate,7,3)
    wide=blur(substrate,17,3)
    base=.63*medium+.37*wide
    # Reinforce a single plane along the shaft, gilded tip, and hand.
    rod=capsule(x,y,2124,341,1923,1500)
    lock=smoothstep((145-rod)/112)
    jewel=smoothstep((1.28-ellipse(x,y,2128,311,176,117,-25))/.56)
    hand=smoothstep((1.51-ellipse(x,y,2054,811,174,148,-16))/.73)
    arm=smoothstep((190-capsule(x,y,1287,1199,1948,857))/150)
    face=smoothstep((1.28-ellipse(x,y,873,1053,261,264,30))/.47)
    apex=smoothstep((1.38-ellipse(x,y,1024,599,196,215,19))/.79)
    stiff=np.maximum.reduce((lock,hand,jewel))
    base=base*(1-.63*arm)+.63*arm*(.72+.084*np.clip((x-1260)/700,0,1))
    base=base*(1-.97*stiff)+.97*stiff*.815
    base=base*(1-.6*face)+.6*face*(.787+.042*np.maximum(0,1-ellipse(x,y,855,1000,330,380)**2))
    base=base*(1-.28*apex)+.28*apex*.72
    influence=.26*(1-cover)*(1-.99*stiff)*(1-.53*arm)*(1-.51*face)
    dist=np.minimum(np.minimum(x,W-x),np.minimum(y,H-y))
    edge=smoothstep(dist/181.)
    # Lock the outer boundary to the metal bezel; floating details have separate geometry.
    weight=influence*edge
    bias=(base*(1-influence)-.50)*edge
    # Hide residual ghost normals in exposed negative space. Match the face to its painted highlights.
    damp=(1-cover*.99)*(1-.22*face)
    return np.stack((weight,bias,edge),2),np.stack((cover,damp,face),2),base
ny,nx=865,487
Y,X=np.indices((ny,nx),dtype='f')
X*=W/(nx-1);Y*=H/(ny-1)
weights,patch,base=anchored(X,Y)
def get_height(x,y):
    i=int(round(y*(ny-1)/H));j=int(round(x*(nx-1)/W))
    b=weights[i,j]
    return float((b[0]*base[i,j]+b[1])*.51)
# Ink UV and height coordinates remain independent for non-destructive experiments.
uv=np.stack((X/W,1-Y/H),2)
xyz=np.stack(((X-W*.5)/U,(H*.5-Y)/U,np.zeros_like(X)),2)
hero=mesh('01   星幕巡游   ·   插画浮雕',artcol,xyz,grid(ny,nx),uv=uv,attributes=[
    ('Relief guide','FLOAT_VECTOR',weights),('Plate mask','FLOAT_VECTOR',patch)])
log('grid',len(hero.data.vertices),'mask',round(patch[:,:,0].mean(),3))
def displacement():
    g=bpy.data.node_groups.new('01   星幕   /   高度与笔触','GeometryNodeTree')
    g.is_modifier=True
    socket(g,'INPUT','Geometry','Geometry')
    socket(g,'OUTPUT','Geometry','Geometry')
    socket(g,'INPUT','Image','深度贴图',depth,hint='非彩色。白近黑远。')
    socket(g,'INPUT','Float','浮雕高度',.51,0,1.2,'设为 0 时画面齐平。高度含边界约束和远近层级。')
    socket(g,'INPUT','Int','平滑次数',64,1,200,'调整近处细节的深度过渡。')
    socket(g,'INPUT','Float','受光比例',1.,0,1,'设为 0 可查看原画配色。')
    socket(g,'INPUT','Float','法线强度',.92,0,1,'UV 对齐后，以画面正向为基准混合。')
    socket(g,'INPUT','Float','白模对照',0.,0,1,'在纯色材质上观察法线和粗糙度。')
    socket(g,'INPUT','Float','粗糙度影响',1.,0,1,'设为 0 可对照统一粗糙度。')
    gi=nd(g,'NodeGroupInput','画面设置',-1060,565,188)
    for i in range(4,8):gi.outputs[i].hide=True
    uv=nd(g,'GeometryNodeInputNamedAttribute','印刷定位',-1050,212)
    uv.data_type='FLOAT_VECTOR';uv.inputs['Name'].default_value='Print UV'
    sample=nd(g,'GeometryNodeImageTexture','01   读取深度',-801,235,190)
    sample.inputs['Image'].default_value=depth
    sample.interpolation='Linear';sample.extension='EXTEND'
    wire(g,gi,1,sample,'Image');wire(g,uv,'Attribute',sample,'Vector')
    av=nd(g,'GeometryNodeBlurAttribute','02   平滑深度',-548,255)
    av.data_type='FLOAT'
    wire(g,sample,0,av,'Value');wire(g,gi,3,av,'Iterations')
    guide=nd(g,'GeometryNodeInputNamedAttribute','刚性区域与边缘',-562,-10,195)
    guide.data_type='FLOAT_VECTOR';guide.inputs['Name'].default_value='Relief guide'
    sep=nd(g,'ShaderNodeSeparateXYZ','权重与低频高度',-310,0)
    wire(g,guide,0,sep,0)
    detail=calc(g,'03   恢复局部高度','MULTIPLY_ADD',-76,261)
    wire(g,av,0,detail,0);wire(g,sep,0,detail,1);wire(g,sep,1,detail,2)
    gain=calc(g,'04   浮雕幅度','MULTIPLY',136,294)
    wire(g,detail,0,gain,0);wire(g,gi,2,gain,1)
    axis=nd(g,'ShaderNodeCombineXYZ','局部 Z 轴',365,294)
    wire(g,gain,0,axis,2)
    pos=nd(g,'GeometryNodeSetPosition','05   几何置换',590,565)
    wire(g,gi,0,pos,0);wire(g,axis,0,pos,'Offset')
    ctrl=nd(g,'NodeGroupInput','材质设置',354,-24)
    for i in range(4):ctrl.outputs[i].hide=True
    look=nd(g,'FunctionNodeCombineColor','光影 · 法线 · 白模 · 粗糙',586,-24,215)
    for i in range(4):wire(g,ctrl,i+4,look,i)
    save=nd(g,'GeometryNodeStoreNamedAttribute','06   写入材质控制',869,565,213)
    save.data_type='FLOAT_COLOR';save.domain='POINT';save.inputs['Name'].default_value='Look'
    wire(g,pos,0,save,0);wire(g,look,0,save,'Value')
    out=nd(g,'NodeGroupOutput','输出',1147,565)
    wire(g,save,0,out,0)
    mod=hero.modifiers.new('星幕   /   几何与光影','NODES')
    mod.node_group=g
    getattr(mod.properties.inputs,'Socket_2').value=depth
    hero.update_tag()
    return mod
mod=displacement()
def surface():
    m,t=material('01   /   星幕 · 画面与局部反射')
    uv=nd(t,'ShaderNodeUVMap','画面 UV',-1610,618)
    uv.uv_map='Print UV'
    pic=tex(t,'01   原画 · sRGB',art,-1358,832)
    alt=tex(t,'05   遮挡补底 · sRGB',plate,-1358,524)
    nm=tex(t,'03   法线 · +Y',normal,-1358,-255)
    rm=tex(t,'04   粗糙度 · 白粗黑滑',rough,-1358,38)
    for a in (pic,alt,nm,rm):wire(t,uv,0,a,0)
    fields=attr(t,'局部轮廓','Plate mask',-1358,292)
    sep=nd(t,'ShaderNodeSeparateXYZ','补底与边界',-1099,278)
    wire(t,fields,'Vector',sep,0)
    color=mix(t,'飞鸟与纸牌下的画面','MIX',-860,716)
    wire(t,sep,0,color,0);wire(t,pic,0,color,1);wire(t,alt,0,color,2)
    settings=attr(t,'控制参数','Look',-1097,485)
    channels=nd(t,'ShaderNodeSeparateColor','受光 / 法线 / 白模',-865,430,195)
    wire(t,settings,0,channels,0)
    clay=mix(t,'白瓷对照','MIX',-609,667)
    clay.inputs[2].default_value=(.57,.61,.69,1)
    wire(t,channels,2,clay,0);wire(t,color,0,clay,1)
    ink=mix(t,'阴影保色','MULTIPLY',-364,867)
    wire(t,clay,0,ink,1)
    ink.inputs[2].default_value=(.33,.322,.403,1.)
    lum=nd(t,'ShaderNodeRGBToBW','原画亮度',-362,439)
    wire(t,clay,0,lum,0)
    spec=nd(t,'ShaderNodeMapRange','保护暗部线条',-141,431,178)
    spec.interpolation_type='SMOOTHSTEP'
    for i,v in enumerate((.012,.36,.018,.405),1):spec.inputs[i].default_value=v
    wire(t,lum,0,spec,0)
    roughcurve=calc(t,'材质分区 · 指数','POWER',-850,-49,None,1.31)
    wire(t,rm,0,roughcurve,0)
    rem=calc(t,'映射至 0.18 – 0.88','MULTIPLY_ADD',-612,-49,None,.70)
    rem.inputs[2].default_value=.18
    wire(t,roughcurve,0,rem,0)
    roughmix=mix(t,'统一与分区','MIX',-366,-49)
    roughmix.inputs[1].default_value=(.51,.51,.51,1.)
    wire(t,settings,'Alpha',roughmix,0);wire(t,rem,0,roughmix,2)
    weight=calc(t,'局部法线保护','MULTIPLY',-610,231)
    wire(t,channels,1,weight,0);wire(t,sep,1,weight,1)
    mixn=mix(t,'法线强度 · +Z','MIX',-352,-315)
    mixn.inputs[1].default_value=(.5,.5,1,1)
    wire(t,weight,0,mixn,0);wire(t,nm,0,mixn,2)
    decoded=nd(t,'ShaderNodeNormalMap','画面空间 · Y 向上',-116,-315,194)
    decoded.space='OBJECT';wire(t,mixn,0,decoded,'Color')
    bs=nd(t,'ShaderNodeBsdfPrincipled','受光颜料',151,720,233)
    bs.inputs['IOR'].default_value=1.46
    bs.inputs['Emission Strength'].default_value=1.
    for a,j in [(clay,'Base Color'),(ink,'Emission Color'),(roughmix,'Roughness'),(spec,'Specular IOR Level'),(decoded,'Normal')]:wire(t,a,0,bs,j)
    for i in bs.inputs:
        if not i.is_linked:i.hide=True
    raw=nd(t,'ShaderNodeEmission','原色',173,916)
    wire(t,color,0,raw,0)
    blend=nd(t,'ShaderNodeMixShader','布光对比',489,786,180)
    wire(t,channels,0,blend,0);wire(t,raw,0,blend,1);wire(t,bs,0,blend,2)
    linked(t,blend)
    t.nodes.active=pic;pic.select=True
    return m
hero.data.materials.append(surface())
log('material')
