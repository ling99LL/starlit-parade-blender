"""Hand-built stepped bezel, rotating brass orbits, jewel accents and animated particle trails."""
def tube(name,col,mat,paths,radius=.004,loop=False,parent=None):
    cu=bpy.data.curves.new(name,'CURVE')
    cu.dimensions='3D';cu.bevel_depth=radius;cu.bevel_resolution=2;cu.resolution_u=2
    for path in paths:
        c=cu.splines.new('POLY')
        c.points.add(len(path)-1)
        for pt,xyz in zip(c.points,path):pt.co=(*xyz,1)
        c.use_cyclic_u=loop
    o=put(name,cu,col,parent);o.data.materials.append(mat)
    return o
def ring(halfW,halfH,corner,z,segs=19):
    out=[]
    for quadrant,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for j in range(segs+1):
            a=(quadrant+j/segs)*pi/2
            out.append((sx*(halfW-corner)+cos(a)*corner,sy*(halfH-corner)+sin(a)*corner,z))
    return out
def bezel():
    # (outset from the artwork, height, arc radius, coating of the following strip)
    rings=[(.038,-.29,.13,2),(.066,-.282,.147,0),(.079,-.265,.168,2),(.079,-.248,.168,3),
       (.077,-.23,.168,3),(.077,-.20,.168,0),(.081,-.195,.169,2),(.081,-.188,.169,0),
       (.077,-.183,.168,3),(.077,-.076,.168,2),(.078,-.063,.168,0),(.082,-.058,.17,1),
       (.082,-.034,.17,0),(.075,-.010,.162,0),(.062,.001,.15,1),(.054,.002,.15,2),
       (.046,-.001,.143,3),(.006,-.001,.122,0),(.001,.008,.12,1),(-.008,.009,.114,0),
       (-.015,.003,.108,2),(-.017,-.002,.106,2)]
    v=[];f=[];ids=[]
    for i,(d,z,corner,material) in enumerate(rings):
        layer=ring(2.25+d,4+d,corner,z)
        n=len(layer)
        v.extend(layer)
        if i<len(rings)-1:
            for k in range(n):
                a=i*n+k;b=i*n+(k+1)%n
                f.append((a,b,b+n,a+n));ids.append(material)
    ob=mesh('01   镀金画框   ·   夹层与弧形倒角',framecol,v,f)
    for m in (gold,pale,bronze,blue):ob.data.materials.append(m)
    ob.data.polygons.foreach_set('material_index',np.array(ids,'i'))
    # Back plate is recessed beyond the deepest part of the scene.
    rim=ring(2.29,4.04,.13,-.29)
    mesh('02   烤漆背板',framecol,rim+[(0,0,-.29)],[(k,n,(k+1)%n) for k in range(n)],blue)
    return ob
rim=bezel()
def diamond(name,col,mat,centres):
    vv=[];ff=[]
    for x,y,z,w,h,fac in centres:
        i=len(vv)
        vv.extend([(x+w,y,z),(x,y+h,z),(x-w,y,z),(x,y-h,z),(x,y,z+fac)])
        for j in range(4):ff.append((i+j,i+(j+1)%4,i+4))
    return mesh(name,col,vv,ff,mat,smooth=False)
diamond('03   星尖   ·   金托',framecol,gold,[(x*2.157,y*3.908,.028,.059,.098,.02) for x in [-1,1] for y in [-1,1]]+[(0,y*4.015,.03,.159,.082,.022) for y in [-1,1]]+[(x*2.269,0,.025,.049,.143,.01) for x in [-1,1]])
diamond('04   石榴石',framecol,red,[(0,y*4.015,.055,.105,.054,.042) for y in [-1,1]]+[(x*2.269,0,.04,.029,.11,.024) for x in [-1,1]])
diamond('05   蓝宝石',framecol,cyan,[(x*2.157,y*3.908,.05,.038,.067,.03) for x in [-1,1] for y in [-1,1]])
stroke=[];line=[];stud=[]
for sx in (-1,1):
    for sy in (-1,1):
        def path(xy,z=.019):return [(sx*x,sy*y,z) for x,y in xy]
        stroke += [path([(1.48,4.024),(1.85,4.024),(1.96,3.956),(2.083,3.956),(2.157,3.908),(2.206,3.81),(2.206,3.69),(2.273,3.56),(2.273,3.15)]),
                   path([(2.155,4.041),(2.155,4.014),(2.155,3.908),(2.29,3.908)]),
                   path([(2.269,.16),(2.269,.39)]),path([(.14,4.026),(.53,4.026)])]
        line.append(path([(2.269,3.47),(2.15,3.70),(2.15,3.77),(2.055,3.891),(1.98,3.898),(1.714,4.026)]))
        line.append(path([(2.266,3.65),(2.115,3.856),(1.92,4.025)]))
        for xx,yy,a,b in [(1.44,4.024,.023,.013),(2.272,3.099,.012,.034),(.588,4.026,.047,.014),(2.269,.433,.014,.033),(2.034,3.868,.021,.037)]:
            stud.append((xx*sx,yy*sy,.021,a,b,.014))
        for i in range(12):
            stud.append((sx*(.689+i*.055),sy*4.025,.003,.006,.006,.007))
        for i in range(11):
            stud.append((sx*2.269,sy*(.50+i*.059),.003,.006,.006,.007))
tube('06   四角金丝',framecol,pale,stroke,.005)
tube('07   内嵌游丝',framecol,gold,line,.003)
diamond('08   金砂刻度',framecol,pale,stud)
# Painted-blue thread anchored at the plate. The free end follows the beak in world space.
ribbon=emitmat('蓝丝   /   群青',(.003,.061,.94),1.18)
anchor=Vector(pixel(1618,2105,get_height(1618,2105)+.012))
silk=tube('白鸽 I   ·   衔起的丝线',birdcol,ribbon,[[tuple(anchor)]*12],.0065)
for j,pt in enumerate(silk.data.splines[0].points):
    v=j/11;pt.radius=.95-.57*v
    for fr in range(1,F+2,4):
        p=phase(fr)
        ptarg=Vector(pixel(1777+20*sin(p+.1),2029+16*sin(2*p+.47)+5.6*cos(p),.40+.056*cos(p+.1)))
        rot=Euler((rad(7)*sin(2*p+.1),rad(8)*cos(p+.1),rad(4)*sin(p-.3)))
        ptarg+=rot.to_matrix()@Vector((-140/U,-71/U,-.003))
        co=anchor.lerp(ptarg,v)
        co.x-=sin(v*pi)*.025;co.y+=sin(v*pi)*.027*cos(p)
        pt.co=(*co,1.);key(pt,fr,'co')
# The ground uses a large vertex field on a distant plane. No external HDRI.
N=166
yy,xx=np.mgrid[9:-9:N*1j,-8:8:N*1j].astype('f')
zz=np.full_like(xx,-2.32)
colour=np.ones((N,N,4),'f');colour[:,:,:3]=(.0022,.0022,.011)
for x,y,a,b,col in [(-2.7,2.7,2.1,2.8,(.018,.026,.115)),(3.32,-2.57,2.47,3.21,(.071,.006,.025)),(-2.78,-4.89,1.98,2.58,(.042,.004,.017)),(3.,3.7,2.11,2.57,(.006,.028,.067)),(0.,-4.7,1.29,1.6,(.019,.014,.05))]:
    colour[:,:,:3]+=np.exp(-((xx-x)/a)**2-((yy-y)/b)**2)[:,:,None]*np.array(col)
night,t=material('舞台   /   流动的绀青夜空')
rgb=attr(t,'蓝紫与酒红','Aurora',-224,0)
gl=nd(t,'ShaderNodeEmission','漫射星云',0,0);wire(t,rgb,0,gl,0);linked(t,gl)
bg=mesh('远景   ·   丝绒夜幕',backcol,np.stack((xx,yy,zz),2),grid(N,N),night,attributes=[('Aurora','FLOAT_COLOR',colour)])
orbitmat=emitmat('舞台   /   金星轨',(.433,.237,.102),.81)
dimmer=emitmat('舞台   /   微光刻线',(.28,.208,.128),.43)
rotor=put('星盘   ·   椭圆轨道',None,backcol)
rotor.location.z=-1.09
for fr in range(1,F+2,8):
    p=phase(fr)
    rotor.rotation_euler=(.11*sin(p),.15*cos(p),rad(6.2)*sin(p+.21))
    key(rotor,fr,'rotation_euler')
def orbit(a,b,angle,start,end):
    pts=[]
    for ph in np.linspace(start,end,250):
        x=a*cos(ph);y=b*sin(ph)
        pts.append((x*cos(angle)-y*sin(angle),x*sin(angle)+y*cos(angle),0.))
    return pts
tube('星轨   ·   东西天',backcol,orbitmat,[orbit(3.17,4.72,.42,0,tau),orbit(2.51,5.05,-.54,0,tau)],.0022,False,rotor)
tube('星轨   ·   同心弧',backcol,dimmer,[orbit(3.12,4.65,.42,0,tau),orbit(2.49,5.01,-.54,0,tau),orbit(4.38,4.38,0,0,tau),orbit(4.13,4.13,0,0,tau)],.0025,False,rotor)
ticks=[]
for j in range(220):
    a=j*tau/220
    rq=4.31 if j%5==0 else 4.353
    ticks.append([(cos(a)*r,sin(a)*r,.006) for r in [rq,4.38]])
tube('星轨   ·   刻度',backcol,orbitmat,ticks,.0024,False,rotor)
def stars(name,col,mat,starslist,parent=None):
    vs=[];fs=[]
    for x,y,z,w,h,ang,thin in starslist:
        m=len(vs);vs.append((x,y,z))
        for j in range(8):
            a=j*pi/4
            u=cos(a)*w*(thin if j%2 else 1.);v=sin(a)*h*(thin if j%2 else 1.)
            vs.append((x+u*cos(ang)-v*sin(ang),y+u*sin(ang)+v*cos(ang),z))
            fs.append((m,m+1+j,m+1+(j+1)%8))
    o=mesh(name,col,vs,fs,mat,smooth=False)
    if parent:o.parent=parent
    return o
starinks=[emitmat('星   /   蜜金',(1,.593,.228),2.5),emitmat('星   /   白银蓝',(.437,.748,1),2.8),emitmat('星   /   暖白',(1.,.887,.677),3.8)]
for k in range(3):
    points=[]
    for j in range(160):
        x,y=rnd.uniform(-4.75,4.75),rnd.uniform(-5.7,5.7)
        a=rnd.uniform(.0016,.0051)
        if j%12==0:a*=3.62
        points.append((x,y,rnd.uniform(-.58,.46),a,a*1.4,rnd.uniform(-.44,.44),.24 if j%12==0 else .96))
    stars('群星   ·   %d'%(k+1),backcol,starinks[k],points,rotor)
# Small foil flakes drift on different z planes outside the face area.
for k,mt in enumerate((gold,pale,red,cyan)):
    for j in range(6):
        side=1 if j%2 else -1
        x=rnd.uniform(1.8,2.9)*side;y=rnd.uniform(-4.4,4.4);z=rnd.uniform(.39,1.04)
        if y>1.2 and x>1.65:x=max(x,2.35)
        a=rnd.uniform(.012,.034);h=rnd.uniform(.026,.071)
        o=mesh('舞台彩箔  %02d'%(k*6+j+1),sparkcol,[(-a,-h/2,0),(a,-h,.004),(a,h/2,.006),(-a,h,0)],[(0,1,2,3)],mt)
        u=rnd.random()*tau
        for fr in range(1,F+2,6):
            q=phase(fr)+u
            o.location=(x+.09*sin(q*2),y+.24*cos(q)+.064*sin(3*q),z+.123*sin(q))
            o.rotation_euler=(.68*sin(q*2),1.2*cos(q*2),.82*sin(q)+u)
            key(o,fr,'location','rotation_euler')
# Registered glints follow painted highlights, rather than the display or camera.
def twinkle(name,x,y,z,size,ink,offset,spd,rotation,base=.0):
    o=stars(name,sparkcol,starinks[ink],[(0,0,0,.74*size,size,0,.125),(0,0,.0004,.42*size,.37*size,.784,.093)])
    o.location=pixel(x,y,z)
    for fr in range(1,F+2,3):
        p=phase(fr)*spd
        scale=base+1.12*pulse(p,offset,.365)+.21*pulse(p,offset+73.,.32)+.015
        o.scale=(scale,scale,scale);o.rotation_euler.z=rotation+.25*sin(p-rad(offset))
        key(o,fr,'scale','rotation_euler')
    return o
points=[(2073,310,.2,.156,2,31,2,.2),(2191,239,.17,.067,0,75,2,.36),(1975,1253,.204,.073,2,326,1,-.34),
  (1181,303,.146,.092,1,155,1,.16),(962,506,.19,.072,2,121,2,.05),(1097,563,.18,.044,0,282,2,-.38),
  (784,1000,.178,.027,2,53,1,.21),(978,1082,.189,.027,2,58,1,.08),
  (373,306,.14,.094,1,186,1,.3),(610,1417,.177,.065,0,116,1,-.11),(1260,613,.084,.088,0,61,2,.14),
  (248,735,.19,.073,2,282,1,.44),(824,2580,.22,.064,0,175,1,.03),(1601,1241,.07,.061,2,233,2,-.1)]
for i,a in enumerate(points):twinkle('星芒   %02d'%(i+1),*a)
# Each burst has curved trajectories, a moving luminous head, and a fading tail.
def burst(ind,x,y,radius,z,t0,duration,count):
    vv=[];ff=[];colors=[]
    for n in range(count):
        a=tau*(n+rnd.uniform(-.26,.26))/count
        d=radius*rnd.uniform(.60,1.07)
        u,v=d*cos(a),d*sin(a)*.88
        w=rnd.uniform(.0014,.0032)
        for i in range(11):
            k=i/10; a0=k*.94+.06
            vy=v*a0-.20*d*a0*a0
            px=u*a0
            # Wedge-shaped firework trail, brightest at the outer tip
            val=(.035+1.6*k**2.7)
            for j in (-1.,1.):
                ww=w*(.37+.63*k)
                vv.append((px+ww*j*sin(a),vy-ww*j*cos(a),.015*k))
                colors.append((val,val*(.43+.42*k),val*(.46+.29*k),1.))
            m=len(vv)-2
            if i:ff.append((m-2,m-1,m+1,m))
        m=len(vv);tip=w*1.8
        vv.extend([(px-tip,vy,.017),(px,vy-tip,.017),(px+tip,vy,.017),(px,vy+tip,.017)])
        colors.extend([(2,1.45,.65,1)]*4);ff.append((m,m+1,m+2,m+3))
    mat,t=material('焰火   /   余辉 %02d'%ind)
    tint=attr(t,'光丝颜料','Tail',-321,0)
    out=nd(t,'ShaderNodeEmission','明灭',-56,0)
    wire(t,tint,0,out,0)
    clear=nd(t,'ShaderNodeBsdfTransparent','透明',-56,195)
    ad=nd(t,'ShaderNodeAddShader','叠光',203,106)
    wire(t,clear,0,ad,0);wire(t,out,0,ad,1);linked(t,ad)
    mat.surface_render_method='BLENDED'
    ob=mesh('烟花   %02d'%ind,sparkcol,vv,ff,mat,attributes=[('Tail','FLOAT_COLOR',colors)])
    for fr in range(1,F+2,2):
        q=((fr-1-t0)%F)/duration
        q=min(q,1.)
        size=(.035+1.-(1.-q)**2.6)*min(1.,(1.-q)*5)
        ob.location=pixel(x,y+radius*U*q*q*.34,z)
        ob.scale=(size,size,size)
        key(ob,fr,'scale','location')
        out.inputs[1].default_value=4.7*min(1.,q/.105)*(1.-q)**1.4
        key(out.inputs[1],fr,'default_value')

for i,entry in enumerate([(1366,522,.367,.011,10,51,24),(1830,549,.226,.059,27,46,18),(1518,664,.175,.033,43,33,14),(1861,1036,.294,.079,86,46,23),(1366,522,.312,.011,136,53,23),(1518,664,.21,.033,152,44,19),(1830,549,.257,.059,164,42,22),(1859,1036,.286,.076,214,41,24)]):
    burst(i+1,*entry)
log('stage done')
