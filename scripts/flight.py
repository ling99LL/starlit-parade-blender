"""Physical foreground planes, feather relief and two-wing articulated poses."""
def flymaterial(bird):
    m,t=material('02   /   白鸽 · 珠光羽缘' if bird else '03   /   纸牌 · 光面')
    pic=tex(t,'原画 · 局部',art,-756,510)
    mid=nd(t,'ShaderNodeBsdfPrincipled','珍珠光' if bird else '纸面',112,525,230)
    diffuse=mix(t,'原彩','MULTIPLY',-260,432)
    diffuse.inputs[2].default_value=(.60,.53,.47,1.) if bird else (.56,.52,.59,1.)
    wire(t,pic,0,diffuse,1)
    wire(t,diffuse,0,mid,'Emission Color')
    mid.inputs['Emission Strength'].default_value=1.
    mid.inputs['Roughness'].default_value=.49 if bird else .33
    mid.inputs['Specular IOR Level'].default_value=.27
    wire(t,pic,0,mid,'Base Color')
    t.nodes.active=pic;pic.select=True
    if bird:
        # The topological trim follows the ink. A narrow coverage ramp filters feather edges.
        nrm=tex(t,'羽片方向',normal,-735,186)
        nm=mix(t,'羽片高光','MIX',-462,104,.57)
        nm.inputs[1].default_value=(.5,.5,1.,1.)
        wire(t,nrm,0,nm,2)
        pt=nd(t,'ShaderNodeNormalMap','物体空间',-229,145)
        pt.space='OBJECT'
        wire(t,nm,0,pt,'Color');wire(t,pt,0,mid,'Normal')
        alpha=attr(t,'羽缘柔化','Down',-240,-101)
        wire(t,alpha,'Fac',mid,'Alpha')
        m.surface_render_method='DITHERED'
    for sock in mid.inputs:
        if not sock.is_linked and sock.name not in {'Roughness','Emission Strength'}:sock.hide=True
    linked(t,mid)
    return m
birdmaterial=flymaterial(True)
cardmaterial=flymaterial(False)
def bird(idx,cx,cy,ox,oy,axis,wing,beat,dx,dy,z0,stage):
    poly=zones[idx]
    xmin,ymin=np.min(poly,axis=0)-10
    xmax,ymax=np.max(poly,axis=0)+10
    x,y=np.meshgrid(np.arange(xmin,min(W-1,xmax),2,dtype='f')+.5,np.arange(ymin,min(H-1,ymax),2,dtype='f')+.5)
    ny,nx=x.shape
    r,g,b=A[y.astype('i'),x.astype('i')].transpose(2,0,1)
    d=readz(x,y)
    p=blur(insidepoly(x,y,poly).astype('f'),6)
    # Select the warm ivory silhouettes on the original. Depth separates them from the pale sky.
    near=blur(smoothstep((d-.817)/.085),2)
    feather=(r>.895)&(g>.765)&(b>.676)&((r-b)<.32)
    if idx==2:feather &= ((r>.948)&(g>.865)&(b>.789))|(near>.85)
    if idx==1:
        wingtip=insidepoly(x,y,[(373,3356),(440,3280),(489,3212),(552,3148),(557,3251),(521,3384),(426,3433)])
        near=np.maximum(near,wingtip.astype('f'))
    white=feather&(near>.14)&(p>.08)
    hit=blur(white.astype('f'),3)
    goldoutline=(r>.84)&(g>.42)&(b<.74)&(r-g>.117)&(g-b>.132)
    core=(white | (goldoutline&(near>.39)&(hit>.085)) | ((hit>.51)&(near>.6))) & (near>.1)
    for _ in range(2):
        den=blur(core.astype('f'),2)
        core=(core&(den>.245))|(den>.55)
    # Keep just the connected body, tail and wings; omit detached pinpoints.
    from collections import deque
    queue=deque([tuple(np.unravel_index(np.argmin((x-cx)**2+(y-cy)**2+(1-core)*1e7),x.shape))])
    connected=np.zeros_like(core)
    while queue:
        j,k=queue.popleft()
        if not (0<=j<ny and 0<=k<nx) or connected[j,k] or not core[j,k]:continue
        connected[j,k]=True
        queue.extend(((j-1,k),(j+1,k),(j,k-1),(j,k+1)))
    coverage=smoothstep((blur(connected.astype('f'),1)-.24)/.47)
    # At the bottom and right trim, finish the partial wing in 3D rather than advancing its cut edge.
    if idx==2:
        coverage*=smoothstep(np.minimum((W-x)/9,(H-y)/9))
    mask=(coverage>0.)
    keep=mask[1:,:-1] | mask[:-1,:-1] | mask[1:,1:] | mask[:-1,1:]
    faces=grid(ny,nx)[keep.ravel()]
    used=np.zeros(x.size,bool)
    used[faces]=1;ids=np.flatnonzero(used)
    faces=(used.cumsum(dtype='i')-1)[faces]
    x=x.ravel()[ids];y=y.ravel()[ids];alpha=coverage.ravel()[ids]
    ar=rad(axis)
    u=(x-cx)*cos(ar)+(y-cy)*sin(ar)
    v=-(x-cx)*sin(ar)+(y-cy)*cos(ar)
    side=np.sign(v)
    length=np.clip(abs(v)-wing*.098,0,None)
    span=np.clip(length/wing,0,1)
    hinge=smoothstep(length/(wing*.36))
    bulge=(.032*np.exp(-(u/(wing*.59))**2-(v/(wing*.25))**2)+.006*np.sin(u/wing*9)*span)
    def pose(beat):
        phi=hinge*(.18+beat*.56+.11*np.sin(u/wing*2.7))*np.where(side<0.,1.,.84)
        vv=v+side*length*(np.cos(phi)-1)
        uu=u-.058*length*beat*span
        zz=bulge+length/U*np.sin(phi)
        return np.stack(((uu*cos(ar)-vv*sin(ar))/U,-(uu*sin(ar)+vv*cos(ar))/U,zz),1).astype('f')
    uv=np.stack((x/W,1-y/H),1)
    o=mesh(['白鸽 I   ·   牵引蓝丝','白鸽 II   ·   掠过帷幕','白鸽 III   ·   近景转向'][idx],birdcol,pose(0),faces,birdmaterial,uv,[('Down','FLOAT',alpha)])
    o.shape_key_add(name='展翼')
    poses=[]
    for keyname,mult in [('抬翼',1),('下拍',-1)]:
        sk=o.shape_key_add(name=keyname)
        sk.data.foreach_set('co',pose(mult).ravel())
        poses.append(sk)
    for fr in range(1,F+2,4):
        p=phase(fr)
        swing=sin(p*beat+stage+.49*sin(p+stage))
        value=(swing+.105*sin(2*p*beat+2*stage))*.913
        for sk,vv in zip(poses,(max(0.,value),max(0.,-value))):
            sk.value=vv;key(sk,fr,'value')
        o.location=pixel(ox+dx*sin(p+stage),oy+dy*sin(2*p+stage+.37)+dy*.35*cos(p),z0+.056*cos(p+stage))
        o.rotation_euler=(rad(7)*sin(2*p+stage),rad(8)*cos(p+stage),rad(4)*sin(p+stage-.4))
        key(o,fr,'location','rotation_euler')
    log(o.name,'verts',len(ids),'origin',cx,cy)
    return o
A=pixels(art)
birds=[bird(0,1781,2026,1777,2029,-29,281,3,20,16,.40,.1),
       bird(1,330,3371,324,3366,53,313,4,40,41,.459,1.53),
       bird(2,1971,3835,1965,3814,23,395,3,30,28,.575,3.7)]
del A
def playing_card(idx,poly):
    pts=np.array(poly,dtype='f')
    pivot=pts.mean(axis=0)
    inset=[.968,.91,.953,.957][idx]
    xy=(pts-pivot)/U
    xy[:,1]*=-1.
    uv=(pts-pivot)*inset+pivot
    uv[:,0]/=W;uv[:,1]=1.-uv[:,1]/H
    vertices=np.column_stack((xy,np.zeros(4)))
    ob=mesh('单牌 0%d   ·   '%(idx+1)+['梅花','斜光','朱红','牌背'][idx],birdcol,vertices,[(0,3,2,1)],cardmaterial,uv,smooth=False)
    ob.data.materials.append(gold)
    wall=ob.modifiers.new('镀金纸芯','SOLIDIFY')
    wall.thickness=.005;wall.offset=-1.
    wall.material_offset_rim=1
    bevel=ob.modifiers.new('圆润金边','BEVEL')
    bevel.width=.0018;bevel.segments=2;bevel.material=1
    for fr in range(1,F+2,4):
        p=phase(fr)
        q=p+(.33,1.52,2.73,4.7)[idx]
        ob.location=pixel(pivot[0]+sin(q)*[41,34,48,58][idx],pivot[1]+[39,45,37,50][idx]*cos(2*q-.6),[.384,.347,.344,.496][idx]+.083*cos(q-.2))
        ob.rotation_euler=(.31*cos(2*q),.48*sin(q+.37)+.12*cos(2*q),.205*sin(2*q+.1))
        key(ob,fr,'location','rotation_euler')
    return ob
floats=[playing_card(i,c) for i,c in enumerate(cards)]
log('foreground done')
