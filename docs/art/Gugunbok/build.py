"""Late Joseon Gugunbok. Run with Blender 5.3 in a NEW scene: blender -b -t 8 -P build.py -- final"""
import bpy, os, math, random, sys
from math import sin, cos, pi, exp, sqrt, atan2
from mathutils import Vector as V
import numpy as np
from pathlib import Path
base=Path(__file__).resolve().parent
mode=sys.argv[-1]
random.seed(17)
rnd=random.uniform
if not bpy.app.background: raise RuntimeError('Run in a separate background Blender process only')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES'
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.cycles.samples=8
sc.cycles.use_denoising=True
sc.cycles.max_bounces=6
sc.cycles.diffuse_bounces=3
try:
    cp=bpy.context.preferences.addons['cycles'].preferences
    cp.compute_device_type='OPTIX'
    gl=cp.get_devices_for_type('OPTIX')
    for dev in gl: dev.use=dev.type=='OPTIX'
    if any(d.use for d in gl): sc.cycles.device='GPU'
except Exception as e: print(e)
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
bpy.context.preferences.filepaths.save_version=0
def color(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
def lin(a,b,t):return a+(b-a)*t
def sat(t):return max(0.,min(1.,t))
def smooth(t):
    t=sat(t)
    return t*t*(3-2*t)
def sm(a,b,t):return smooth((t-a)/(b-a))
def gauss(t):return exp(-t*t)
def spline(values,u):
    x=sat(u)*(len(values)-1)
    i=min(int(x),len(values)-2)
    t=x-i
    a,b,c,d=values[max(0,i-1)],values[i],values[i+1],values[min(i+2,len(values)-1)]
    return b+(c-a)*(.5*t)+(a*2-b*5+c*4-d)*(.5*t*t)+(-a+b*3-c*3+d)*(.5*t*t*t)
def profile(z,keys):
    for i in range(len(keys)-1):
        if z<=keys[i+1][0]: break
    a,b,c,d=keys[max(0,i-1)],keys[i],keys[i+1],keys[min(i+2,len(keys)-1)]
    t=sat((z-b[0])/(c[0]-b[0]))
    return tuple(lin(b[j],c[j],smooth(t))+(c[0]-b[0])*t*(1-t)*((1-t)*(c[j]-a[j])/(c[0]-a[0])-t*(d[j]-b[j])/(d[0]-b[0])) for j in range(1,len(b)))
def coll(name):
    c=bpy.data.collections.new(name)
    sc.collection.children.link(c)
    return c
coat=coll('01  전복   |   Jeonbok')
inner=coll('02  동다리와 동정   |   Dongdari')
sash=coll('03  요대와 전대   |   Jeondae')
cap=coll('04  전립과 밀화영   |   Jeollip')
plume=coll('05  공작미와 상모   |   Plumage')
foot=coll('06  행전과 신   |   Haengjeon')
studio=coll('07  사진실   |   Studio')
# A seamless damask tile in cloth space. Curled clouds alternate with paired lozenges and coins.
def damask():
    from mathutils.geometry import interpolate_bezier
    size=1024
    img=np.zeros((size,size),np.float32)
    def stroke(pts,width=1.5,factor=1):
        for a,b in zip(pts,pts[1:]):
            x,y=a[0]*4,a[1]*4
            n=max(1,int((b-a).length*5))
            xx=np.linspace(x,b[0]*4,n+1); yy=np.linspace(y,b[1]*4,n+1)
            r=int(width+1.5)
            for dx in range(-r,r+1):
                for dy in range(-r,r+1):
                    ix=np.rint(xx).astype(int)+dx; iy=np.rint(yy).astype(int)+dy
                    np.maximum.at(img,(iy%size,ix%size),np.maximum(0,1-((ix-xx)**2+(iy-yy)**2)/(width+1)**2)*factor)
    for X,Y,flip in [(58,61,1),(186,189,-1),(58,189,-1),(186,61,1)]:
        def path(seq,w=1.45,pow=1):
            pts=[V((X+a*flip,Y+b,0)) for a,b in seq]
            res=[]
            for j in range(0,len(pts)-1,3):
                res+=interpolate_bezier(*pts[j:j+4],15)
            stroke(res,w,pow)
        path([(-14,-16),(-36,-28),(-51,-4),(-35,4),(-29,7),(-26,5),(-25,5),(-26,17),(-12,20),(-6,16),(1,39),(34,29),(30,9),(47,10),(48,-9),(34,-11),(20,-13),(12,-4),(-1,-10),(-20,-17),(-19,-30),(-50,-30),(-29,-27),(-24,-19),(-14,-16)],2.2)
        path([(-32,-14),(-46,-4),(-28,8),(-25,-2),(-24,-10),(-34,-10),(-32,-5)],1.45)
        path([(-19,1),(-22,15),(-3,15),(0,6),(5,-6),(-17,-9),(-12,3),(-10,7),(-6,5),(-7,2)])
        path([(0,13),(10,36),(35,15),(19,5),(9,-2),(4,13),(14,13),(19,13),(16,7),(14,9)],2)
        path([(-24,-12),(-1,6),(8,-5),(28,-5),(46,-5),(37,9),(28,3)],1.5)
        path([(-42,-36),(-10,-36),(-12,-15),(8,-15),(28,-14),(49,-34),(70,-4)],1.25)
        path([(-18,-37),(8,-28),(0,-18),(30,-24),(50,-29),(62,-18),(70,-4)],1.8,.8)
        path([(-46,9),(-22,32),(-36,40),(3,37),(31,34),(42,48),(54,52)],1.25,.8)
        def ring(x,y,r,n,phase=0):
            stroke([V((X+x+r*cos(i*2*pi/n+phase),Y+y+r*sin(i*2*pi/n+phase),0)) for i in range(n+1)],1.85,.9)
        if flip==1:
            for a in (-6,6):
                ring(a,60,13,4);ring(a,60,9.5,4)
        else:
            ring(0,60,12,48);ring(0,60,9,48);ring(0,60,4.7,4,pi/4)
        for a in (-1,1):
            path([(a*20,60),(a*37,46),(a*44,77),(a*59,59)],1.3)
            path([(a*21,60),(a*35,57),(a*41,82),(a*58,61)],1.15)
    return img
tile=damask()
def mat(name,h,rough=.55,metal=0,sheen=0,pat=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=color(h)
    tree=m.node_tree
    def node(typ,x,y):
        n=tree.nodes.new(typ);n.location=x,y;return n
    bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=color(h)
    bs.inputs['Roughness'].default_value=min(.88,rough+.157) if sheen else rough
    if sheen: bs.inputs['Specular IOR Level'].default_value=.235
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Sheen Weight'].default_value=sheen
    bs.inputs['Sheen Tint'].default_value=tuple(min(v*.68+.16,1.) for v in color(h)[:3])+(1.,)
    bs.inputs['Sheen Roughness'].default_value=.46
    if pat:
        tex=node('ShaderNodeTexImage',-570,370)
        im=bpy.data.images.new(name+' | 운보문',1024,1024,alpha=False)
        # pigment and reflected weft
        rgba=np.ones((1024,1024,4),np.float32)
        for i in range(3): rgba[:,:,i]=int(h[2*i:2*i+2],16)/255+pat*tile
        im.pixels.foreach_set(rgba.ravel());im.update();im.pack()
        tex.image=im
        tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    if sheen:
        noise=node('ShaderNodeTexNoise',-620,-90)
        noise.inputs['Scale'].default_value=1230
        noise.inputs['Detail'].default_value=1.5
        coord=node('ShaderNodeTexCoord',-880,-80)
        tree.links.new(coord.outputs['Object'],noise.inputs[0])
        bump=node('ShaderNodeBump',-265,-75)
        bump.inputs['Strength'].default_value=.32
        bump.inputs['Distance'].default_value=.00024
        tree.links.new(noise.outputs[0],bump.inputs['Height'])
        tree.links.new(bump.outputs[0],bs.inputs['Normal'])
    return m
navy=mat('밤빛 운보문단 | Midnight silk','171E30',.42,0,.32,.07)
indigo=mat('먹남색 선단 | Indigo binding','10152A',.46,0,.32)
seam=mat('남색 명주실 | Silk piping','38405B',.37,0,.31)
jade=mat('청록 운보문단 | Kingfisher','214949',.45,0,.32,.05)
red=mat('홍색 동다리 | Persimmon','984336',.47,0,.32,.036)
redhem=mat('연지 선단 | Madder','87372E',.45,0,.31)
lining=mat('다홍 안감 | Vermilion lining','782922',.56,0,.18)
lightred=mat('홍사 | Silk thread','D88970',.46,0,.26)
white=mat('흰 동정 | White ramie','F7F3DE',.56,0,.22)
ivory=mat('상아색 명주 | Warm ivory','EAD7AE',.42,0,.33)
wheat=mat('황갈색 전대 | Wheat silk','C09461',.44,0,.32)
cream=mat('소색 무명 | Muslin','D7CDB5',.67,0,.22)
felt=mat('흑전 | Midnight felt','15192A',.78,0,.33)
hair=mat('흑사 | Black horsehair','100F14',.69,0,.14)
gold=mat('도금 | Burnished gilt','DCA14C',.31,.82)
aged=mat('유기 | Antique brass','955421',.37,.69)
amber=mat('밀화 | Honey amber','C58337',.245,.18)
bone=mat('유백색 옥 | Pale jade','CAE4CD',.23,.12)
leather=mat('암갈색 가죽 | Belt leather','301F1C',.46)
hide=mat('황갈피 | Hide','986340',.55)
sole=mat('창 | Leather outsole','563926',.62)
# Surfaces use centimetres, converted to metres on creation. Stable named UVs in fabric space.
def mesh(name,col,vs,fs,m,uvs=None,thick=0,sub=0,liningmat=None):
    me=bpy.data.meshes.new(name)
    me.from_pydata([(x*.01,y*.01,z*.01) for x,y,z in vs],[],fs)
    me.update()
    ob=bpy.data.objects.new(name,me);col.objects.link(ob)
    me.materials.append(m)
    if uvs:
        uv=me.uv_layers.new(name='Silk')
        arr=np.asarray(uvs,dtype=np.float32)
        idx=np.empty(len(me.loops),dtype=np.int32)
        me.loops.foreach_get('vertex_index',idx)
        uv.data.foreach_set('uv',arr[idx].ravel())
    me.polygons.foreach_set('use_smooth',np.ones(len(fs),dtype=np.bool_))
    if sub:
        md=ob.modifiers.new('Smooth folds','SUBSURF');md.levels=sub;md.render_levels=sub
    if thick:
        if liningmat: me.materials.append(liningmat)
        md=ob.modifiers.new('Folded edge','SOLIDIFY')
        md.thickness=thick/100; md.offset=-1
        if liningmat:md.material_offset=1;md.material_offset_rim=1
    return ob
def grid(name,col,m,n,h,func,uv=None,rev=False,**kw):
    vs=[];fs=[];uvs=[]
    for j in range(h+1):
        v=j/h
        for i in range(n+1):
            u=i/n
            vs.append(func(u,v));uvs.append(uv(u,v) if uv else (u,v))
            if i*j:
                k=len(vs)-1
                f=(k-n-2,k-n-1,k,k-1)
                fs.append(f[::-1] if rev else f)
    return mesh(name,col,vs,fs,m,uvs,**kw)
def tube(name,col,m,path,r=.1,N=48,S=7):
    pts=[V(path(i/N)) for i in range(N+1)] if callable(path) else list(map(V,path))
    N=len(pts)-1;vs=[];fs=[]
    for i,p in enumerate(pts):
        t=(pts[min(i+1,N)]-pts[max(0,i-1)]).normalized()
        a=t.orthogonal().normalized() if i==0 else (a-t*t.dot(a)).normalized()
        b=t.cross(a)
        rad=r(i/N) if callable(r) else r
        for j in range(S):
            ang=j*2*pi/S
            vs.append(p+rad*(a*cos(ang)+b*sin(ang)))
            k=len(vs)-1
            if i:
                l=k+1 if j<S-1 else k+1-S
                fs.append((k-S,l-S,l,k))
    fs.extend([tuple(reversed(range(S))),tuple(range(N*S,N*S+S))])
    return mesh(name,col,vs,fs,m)
def orb(name,col,m,center,rad,n=18,h=12):
    center=V(center)
    if isinstance(rad,(int,float)): rad=(rad,)*3
    def sphere(u,v):
        a=u*2*pi;b=(v-.5)*pi*.9999
        return center+V((rad[0]*sin(a)*cos(b),-rad[1]*cos(a)*cos(b),rad[2]*sin(b)))
    return grid(name,col,m,n,h,sphere)
def around(a,x,y,z):
    return V((sin(a)*x,-cos(a)*y,z))
def stitch(name,col,m,path,count,r):
    vs=[];fs=[]
    for j in range(count):
        start=V(path((j+.11)/count)); end=V(path((j+.63)/count))
        axis=(end-start).normalized()
        a=axis.orthogonal().normalized()*r
        b=axis.cross(a)
        k=len(vs)
        for p in [start,end]:
            vs.extend((p+a,p+b,p-a,p-b))
        for q in range(4):
            i=k+q;l=k+(q+1)%4
            fs.append((i,l,l+4,i+4))
    mesh(name,col,vs,fs,m)
tau=2*pi

# Draped panels. Split center front, long side vents, shorter rear vent, cut-out armholes.
body=[(16,34,25),(34,31.8,23.5),(61,27,20.2),(85,22.6,17.5),(101,19.9,15.6),(112,18.3,14.3),(117,18.1,14.15),(122,19.4,15.3),(130,21.2,15.8),(138,22,13.6),(144,22,11.5),(149,22,10)]
def panel(u,v,side,back=False,under=False):
    z=lin(19,149,v)
    x,y=profile(z,body)
    hip=sm(116,45,z)
    head=sm(138,149,z)
    chest=sm(114,136,z)
    front=0 if back else 1
    low=sm(101,23,z)
    opening=(.082+.039*low*low if not back else .035*sm(64,20,z)**1.9)
    opening=opening*(1 if back else (.075+.925*sm(105,29,z))) if not under else 0
    sidegap=sm(92,19,z)**1.8*.088 if not under else 0
    if not back:
        opening+=.406*max(0,(z-118)/31)**1.22 if not under else .33*max(0,(z-130)/19)**1.22

    cut=sm(113,131,z)*.686*(1-.55*sm(129,149,z)) if not under else 0
    a=lin(opening,pi/2-sidegap-cut,u)
    b=(pi-a if back else a)*side
    if under:
        x-=2.0+1.0*hip;y-=1.62+hip
        if back:y+=1.45*sm(138,146,z)
    # Long folded gores and diagonal tension radiating from the high sash
    w=b+.047*sin(b*3.0+z*.037)+.035*sin(7*b-z*.019)+.05*hip*cos(b*4+1.3)
    r=sin(12*w+.7)+.52*sin(18*w-.2)+.32*sin(26*w+1.3)+.14*sin(35*w)
    r*=.83+hip*.89
    r+=.25*sin(24*w+z*.32)*gauss((z-93)/18)
    r+=.165*sin(7*w+z*.9+sin(4*b))*gauss((z-111)/6)
    r*=.11+.89*sm(0,14,abs(z-116))
    r*=1-.44*sm(117,135,z)
    r*=1-.68*head
    r+=.38*sin(z*.42+3*b+2.5*sin(b*2))*gauss((z-107)/7)
    r+=.27*sin(21*b-z*.43)*gauss((z-126)/7)
    r+=.11*sin(28*b+z*.23)*gauss((z-128)/13)
    if under:r*=.43
    r*=.3+.7*sm(0,.28,abs(sin(b)))
    p=around(b,x+r,y+r,z)
    p.y+=(.6+1.45*low)*sin(b)**2*low
    if head:
        neck=7.0 if under else 8.6
        p.x=lin(p.x,side*lin(neck if not back else 0,18.7,u),head)
        p.y*=sqrt(max(0,1-head))
        if back:
            # Round nape cut, with the same shoulder slope and armhole endpoint as the front.
            rear=sm(138,149,z)
            p.y+=rear*(7.82 if not under else 7.38)*sqrt(max(0,1-(p.x/neck)**2))
            p.y-=2.6*sin(rear*pi)*max(0,1-(p.x/neck)**2)
            p.z-=head*(1.26*max(0,1-abs(p.x)/neck)**2+5.36*max(0,(abs(p.x)-neck)/(18.7-neck)))
        else:p.z-=head*(u*4.95+u*u*.41)
    if not under and z>116:
        # Round the sleeve-head seam over the shoulder.
        zf=p.z
        ww=sm(114,125,zf)*sm(144,136,zf)
        yp=profile(zf,[(114,12.9),(123,12.4),(131,11.8),(136,10.3),(140,8.4),(144,4)])[0]
        p.y+=(1 if back else -1)*ww*sm(.41,.985,u)*max(0,yp+.235-abs(p.y))
        p.z+=sm(116,139,zf)*sm(142,133,zf)*u*.38*sin(3*pi*u)
        p.z-=.48*sm(138,144,zf)*sm(.68,1,u)
    
    p.z+=low*low*(.55*sin(7*b)+.54*sin(12*w)-.62*cos(4*b))-(1.58*low+1.92*head if under else 0)
    return p
for side,label in [(-1,'R'),(1,'L')]:
    for back in [False,True]:
        key=('뒤판 ' if back else '앞길 ')+label
        rev=(side<0)^back
        for under in [True,False]:
            def P(u,v):return panel(u,v,side,back,under)
            grid(('동다리 ' if under else '전복 ')+key,inner if under else coat,jade if under else navy,
                 32 if under else 52,65 if under else 92,P,lambda u,v:(side*u*1.6,5.3*v),rev=rev,
                 sub=1,thick=.15 if under else .21,liningmat=lining if not under else None)
            if under:continue
            def trim(u,v):
                p=P(u,v);p.x*=1.006;p.y*=1.006
                return p
            if not back:
                grid('앞선 '+label,coat,indigo,4,86,lambda u,v:trim(u*.046,v),rev=rev,thick=.08,sub=1)
                tube('앞선 심 '+label,coat,seam,lambda v:trim(.012,v),.075,122)
                tube('앞선 가장자리 '+label,coat,indigo,lambda v:trim(.047,v),.098,122)
            else:
                tube('등솔 '+label,coat,indigo,lambda v:trim(0,v),.09,112)
            tube('옆트임 '+key,coat,indigo,lambda v:trim(1,v),.154,120)
            tube('도련 '+key,coat,indigo,lambda u:trim(u,0),.19,84)
            tube('도련 박음선 '+key,coat,seam,lambda u:trim(u,.011),.059,84)
            stitch('도련 바느질 '+key,coat,seam,lambda u:trim(u,.017),58,.045)
            tube('진동 '+key,coat,indigo,lambda v:trim(.963,.75+v*.25),.14,52)
            if not back:tube('어깨솔 '+key,coat,indigo,lambda u:trim(u,1),.118,38)
            else:tube('뒷고대 선단 '+key,coat,indigo,lambda u:trim(.46*u,1),.132,39)
# Standing neckband runs into two overlapping curved lapels
def neck(u,v):
    a=lin(.90,tau-.90,u)
    return around(a,7.7+.68*(1-v),7.58+.28*(1-v),146.46+5.17*v-.85*cos(a))
grid('동정 뒷고대',inner,white,56,7,neck,thick=.27,sub=1)
# Brocade yoke connects the back edges to the nape.
def facing(u,v):
    a=lin(.89,tau-.89,u)
    r=7.37+1.66*(1-v)**2
    return around(a,r,r+.23,138.2+8.9*v-.85*cos(a))
grid('안깃',inner,indigo,80,14,facing,rev=True,thick=.13,sub=1)
for side in [-1,1]:
    path1=[(6.0,-4.72,148.49),(6.5,-7.9,146.5),(5.2,-10.67,143.8),(3.1,-13.49,140),(0,-15.0,135.15),(-2.8,-15.14,130.85),(-5.8,-15.28,126.6)]
    ax=[(.68,-.45,-5.18),(3.45,-1.35,-4.8),(4.5,-.6,-3.72),(4.4,-.59,-3.23),(4.12,-.39,-3.2),(3.7,-.3,-2.9),(3.48,.23,-2.5)]
    def lap(u,v):
        p=spline(list(map(V,path1)),v)
        d=(u-.5)
        p+=d*spline(list(map(V,ax)),v)
        p.x*=side
        p.y+=.36*d*d-(.46 if side==1 else .0)*sm(.34,.6,v)+3.22*sm(.66 if side==1 else .60,1,v)
        return p
    grid('교임 동정',inner,white,8,46,lap,rev=side==1,thick=.158,sub=1)
    tube('깃 여밈',inner,cream,lambda v:lap(.97,v),.09,57)
    pts=list(map(V,[(6.05,-4.6,145.1),(6.6,-7.4,142.5),(5.0,-10.6,140),(3.1,-13.4,136),(1.58,-14.46,131.9),(0,-14.68,126),(0,-14.7,118)]))
    def fill(u,v):
        p=spline(pts,v)
        p.x=side*max(0,p.x-.45)
        q=panel(.108,1-(31*v)/130,side)
        q.y+=.55
        return p.lerp(q,u)
    grid('동다리 깃 바탕',inner,jade,14,46,fill,rev=side>0,sub=1,thick=.12)
    # Reinforced upper facing at the edge of each forepart.
    def border(u,v):
        p=panel(.075*u,1-31*v/130,side)
        p.y-=.25+.14*sin(pi*u)
        return p
    grid('깃 선단',coat,indigo,7,52,border,rev=side>0,thick=.139,sub=1)
    tube('깃 선단 심',coat,seam,lambda v:border(.81,v),.074,64)
# Generous sleeves; high set crown, relaxed elbow, angled rectangular mouth
arm=[(0,29.7,-15,83.6,12.4,18.8),(.1,29.9,-13.0,89,12.28,18.3),(.34,29.7,-6.7,102,11.6,16.8),(.5,28.1,-2,112,11.7,15.8),(.74,24.6,-.4,128,10.45,12.7),(.865,22,-.1,135,9.25,9.9),(.945,19,0,139.5,7.25,8.9),(1,13,0,141.5,4,5.3)]
for side,label in [(-1,'R'),(1,'L')]:
    def sleeve(u,v):
        x,y,z,rx,ry=profile(v,arm)
        a=tau*u+.54
        b=a+.16*sin(2*a+v*5)+.085*sin(v*11-3*a)
        elbow=gauss((v-.40)/.15)
        ripple=(.62*cos(6*b+v*3)+.35*sin(10*b+v*6)+.22*sin(15*b-v*4))
        ripple*=.81-.69*sm(.64,1,v)
        ripple+=elbow*.76*(.84*sin(v*49+sin(a)*3.35+cos(a)*3)+.36*sin(v*77-3*a)+.34*cos(v*38+9*a))
        ripple+=.45*gauss((v-.675)/.1)*sin(v*39+5*a)
        ripple+=.33*gauss((v-.14)/.104)*sin(v*20+5*b)
        ripple+=.35*gauss((v-.47)/.24)*sin(v*56+sin(v*6)+6*cos(a-.7)+2*sin(a*4))
        ripple+=.23*sin(9*a+v*24)*sm(.75,.41,v)+.15*gauss((v-.42)/.21)*sin(v*106+6*sin(3*a))
        dx=(rx+ripple-.72*gauss((v-.43)/.27))*sin(a);dy=-(ry+ripple*.83)*cos(a)
        roll=sm(.65,1,v)
        x+=dx*(1-.22*sm(.48,.91,v))-sm(.45,.96,v)*3.65-4.85*sm(.55,.01,v)
        y+=dy*(.80+.2*sm(.15,.6,v))*(1-.128*sm(.5,.75,v))
        z+=dx*lin(-.55,.33,sm(0,.88,v))-dy*(.64*sm(.66,0,v)+.04)
        z+=.38*sin(4*a+v*9)+.21*sin(7*a+v*4)-1.07*sm(.78,.948,v)
        return V((side*x,y,z))
    def boundary(u):return .703+.031*sin(tau*u+1.6)+.013*cos(tau*u*2)
    for low in [True,False]:
        def fn(u,v):return sleeve(u,boundary(u)*v if low else lin(boundary(u),1,v))
        grid(('홍색 소매 ' if low else '청록 길 ')+label,inner,red if low else jade,68,58 if low else 22,fn,lambda u,v:(3.6*u,2*v if low else v),rev=side<0,sub=1,thick=.21,liningmat=lining)
    for name,t,m,r in [('동달이 이음',boundary,redhem,.115),('수구',lambda u:0,redhem,.235),('수구실',lambda u:.024,lightred,.06),('겹솔',lambda u:.035,redhem,.063)]:
        tube(name+' '+label,inner,m,lambda u:sleeve(u,t(u)),r,115)
    stitch('수구 상침 '+label,inner,lightred,lambda u:sleeve(u,.017),108,.051)
    tube('배래솔 '+label,inner,redhem,lambda v:sleeve(.41,v*boundary(.41)),.072,85)
    grid('소매 안단 '+label,inner,redhem,68,6,lambda u,v:sleeve(u,v*.14)+V((-.32*side*sin(tau*u+.54),.32*cos(tau*u+.54),0)),rev=side>0,sub=1)
# Waist support, a twisted sash wrapped twice and knotted slightly off center
def belt(u,v):
    a=tau*u
    return around(a,19.29+.34*sin(pi*v),15.36+.37*sin(pi*v),112.4+6.35*v+.59*cos(a+.9))
grid('요대',sash,leather,108,8,belt,thick=.34)
for v in [.04,.96]:tube('요대 선',sash,hide,lambda u:belt(u,v),.102,120)
for s in [-1,1]:
    def wrap(u,v):
        a=tau*u
        twist=sin(4*a+v*3+s)
        r=.32*cos(9*v+sin(3*a)+s)+.18*sin(6*a+v*8)+.42*sin(pi*v)
        q=s*.37*cos(a-.5)
        p=around(a,19.9+r+q,16.25+r+q,116.65+1.36*s*sin(a-.32)+.34*cos(3*a+s)+(v-.5)*(3.25+.66*sin(3*a+s)))
        return p
    grid('전대 감은 자락',sash,ivory if s==1 else wheat,122,12,wrap,thick=.13,sub=1)
    tube('전대 가장자리',sash,ivory,lambda u:wrap(u,1),.066,144)
def fall(name,ctrl,widths,m,lean,angle,phase=0):
    pts=list(map(V,ctrl))
    def ribbon(u,v):
        p=spline(pts,v); w=spline(widths,v)
        t=u-.5
        a=spline(lean,v)
        r=sin(u*pi*4+v*4+phase)*.52+sin(u*7+v*2+phase)*.56+sin(pi*u)*.46+.14*sin(23*u+v*6)*sm(.42,0,v)
        p.x+=t*w*cos(a)-r*sin(a)
        p.y+=t*w*sin(a)+r*cos(a)
        p.z+=(angle*t+.36*sin(u*pi*2))*sm(.75,1,v)
        return p
    grid(name,sash,m,16,50,ribbon,rev=True,thick=.163,sub=1)
    for u in [.025,.975]:
        tube(name+' · 접단',sash,m,lambda v:ribbon(u,v),.079,68)
    tube(name+' · 끝동',sash,m,lambda u:ribbon(u,1),.11,28)
    if widths[-1]>6:
        for f in [.961,.975]:
            tube(name+' · 누비선',sash,m,lambda u:ribbon(u,f)-V((0,.065,0)),.058,42)
        for i in (.066,.934):
            stitch(name+' · 상침',sash,ivory if m==wheat else cream,lambda v:ribbon(i,v)-V((0,.074,0)),103,.04)
fall('전대 · 긴 자락',[(4,-17,116),(3,-19,108),(2,-19.4,94),(2.7,-20,79),(4,-22.3,62),(3,-24.3,47),(4.5,-26.5,37)],[3,6.7,7,7.8,7.8,8.6,9.4],wheat,[.2,.42,-.25,.16,-.18,.29,-.18],2.1)
fall('전대 · 넓은 자락',[(4,-18.5,116),(.65,-21.8,109),(-1.8,-21.98,99),(-1.65,-22.2,85),(-3.9,-24.35,72),(-2.2,-25.3,59.8)],[3,7,9.5,9.7,10.4,11.8],ivory,[-.2,-.48,.31,-.26,.27,-.04],-3.4,2)
fall('전대 · 접힌 고',[(4,-17,116),(9,-18.3,112),(12,-19.2,104),(13.4,-19.3,96),(10.2,-16.7,97.1),(7.3,-16.15,106),(4.7,-16.7,115)],[3,5.5,6,6,5.4,4.4,2],ivory,[0,.2,.4,1.21,2.54,2.7,2.99],0,1.5)
fall('전대 · 매듭',[(3.9,-16,113),(3.56,-20.9,114.9),(4.34,-21.4,117.5),(5.1,-18,119.5),(4.8,-15.6,117)],[4,5.2,4.95,4.3,3.5],ivory,[.2,-.08,.08,-.03,0],0,1)

# Jeollip. A rolled felt brim with indigo silk on its underside, a low round crown and a silk forehead band.
def brim(u,v):
    a=tau*u
    r=10.17+11.35*v
    return around(a,r,r+.83,166.45-.52*sin(v*pi)+.55*v*v+.47*sin(a*2+.5)*v*v-.48*cos(a))
grid('전립 · 양태',cap,felt,132,18,brim,rev=True,thick=.54,sub=1,liningmat=navy)
for v,r,d,m in [(1,.326,.22,indigo),(.986,.083,-.02,seam),(.947,.05,0,indigo),(.918,.06,.55,seam)]:
    tube('양태 싸개',cap,m,lambda u:brim(u,v)-V((0,0,d)),r,152,10)
for id,(name,matl,r,z) in enumerate([('망건',hair,9.42,162),('이마띠',indigo,9.61,164.5)]):
    grid(name,cap,matl,90,12,lambda u,v:around(tau*u,r+.24*sin(v*pi),r+1.07+.24*sin(pi*v),z+v*3.15+.35*sin(tau*u+.5)-.46*cos(tau*u)),thick=.2)
crown=[(165.5,10.22),(167,10.72),(169,10.64),(171,10.31),(173,9.52),(175,8.25),(176.9,6.08),(177.95,3.16),(178.4,.08)]
def hat(u,v):
    a=tau*u
    z=165.5+12.9*v
    r=profile(z,crown)[0]
    return around(a,r,r*1.066,z-.48*cos(a)*(1-v))
grid('전립 · 대우',cap,felt,104,36,hat,thick=.24,sub=1,liningmat=indigo)
grid('대우 하단 띠',cap,indigo,108,6,lambda u,v:hat(u,.084+.14*v)+around(tau*u,.14,.14,0),thick=.11)
for v in [.099,.112,.208]:
    tube('전립 띠 둘레',cap,seam if v!=.112 else indigo,lambda u:hat(u,v)+around(tau*u,.24,.24,0),.085,138)
for i in range(8):
    tube('전립 솔기',cap,indigo,lambda v:hat((i+.5)/8,.22+.772*v),.054,44)
for i,(z,r,h,m) in enumerate([(178.31,2.65,.45,aged),(178.75,2.18,.58,gold),(179.3,1.34,.74,aged),(179.81,1.22,.5,gold),(180.86,1.16,1.36,bone),(182,.53,.37,gold)]):
    orb('옥 정자',cap,m,(0,0,z),(r,r,h),28)
for j in range(12):
    a=tau*j/12
    orb('연화 받침',cap,gold,around(a,1.47,1.47,178.9),(.54,.54,.36),12,7)
# Amber hat strings with gilt caps and pale jade spacers, following both cheeks
def string(t):
    a=(t-.5)*pi
    return V((9.52*sin(a)*(.84+.16*abs(sin(a))),-3.0-10.34*cos(a)**.83,166.07-13.48*cos(a)**.76))
tube('패영 끈',cap,aged,string,.205,148)
spts=[string(j/700) for j in range(701)]
dists=[0]
for a,b in zip(spts,spts[1:]):dists.append(dists[-1]+(b-a).length)
def par(f):return np.interp(f*dists[-1],dists,np.arange(701)/700)
for j in range(31):
    q=(j+.5)/31
    p=string(par(q))
    dist=abs(j-15)
    m=bone if dist in (0,4,9,14) else amber if dist%3 else wheat
    orb('밀화영 %02d'%(j+1),cap,m,p,.66 if dist else .78,16,10)
    if j:orb('금간주',cap,gold,string(par(j/31)),.329,12,8)
for side in [-1,1]:
    orb('영자 받침',cap,aged,(side*9.5,-3,165.78),(.7,.83,.87))
    tube('영자 고리',cap,gold,lambda t:(side*9.62,-3+sin(t*tau)*.85,165.78+cos(t*tau)*.85),.115,26)
# Cockade: layered vanes and individually tapered barbs, following a set of bowed shafts.
russet=mat('상모 | Russet','783524',.64,0,.28)
copper=mat('상모 | Copper','A85931',.62,0,.28)
umber=mat('깃 | Umber','462718',.64,0,.26)
bronze=mat('깃 | Golden brown','A47940',.52,.12,.23)
olive=mat('깃 | Olive','5F572B',.56,.2,.21)
green=mat('깃 | Peacock green','1C625C',.43,.33,.15)
blue=mat('깃 | Cobalt','1D3A62',.41,.27,.15)
bb={m:([],[]) for m in [russet,copper,umber,bronze,olive,green,blue,hair,wheat]}
def strand(m,path,w,N=9):
    vs,fs=bb[m]
    old=None
    for k in range(N+1):
        t=k/N
        p=path(t)
        if k==0:prev=p
        tangent=(path(min(1,t+.01))-prev).normalized()
        d=tangent.cross(V((.12,-.78,.68))).normalized()*w*((1-t)**.55+.014)
        i=len(vs)
        vs.extend((p+d,p-d))
        if k:fs.append((i-2,i-1,i+1,i))
        prev=p
def feather(ctrl,w,m,shade,eye=False):
    pts=list(map(V,ctrl))
    def P(t):return spline(pts,t)
    def B(t):
        vec=(P(t+.001)-P(t-.001)).normalized()
        return vec.cross(V((-.1,-.77,.78))).normalized()
    def width(t):return w*(.003+max(0,sin(pi*t))**.72)*(.72+.39*t)
    def vane(u,t):
        d=(u-.5)*2
        return P(t)+B(t)*d*width(t)+V((0,.1,-.18))*d*d
    grid('공작미 깃판',plume,m,6,34,vane)
    tube('깃대',plume,bronze,P,lambda t:.12*(1-t)+.012,37,5)
    for s in [-1,1]:
        for j in range(180):
            t=rnd(.013,.99);l=rnd(.225,.48)
            b=B(t)*s*width(t)*rnd(.87,1.54)
            c=V((rnd(-.51,.51),rnd(-.46,.46),rnd(-.44,.44)))
            def barb(v):return P(t+(1-t*.84)*l*v)+b*(1-(1-v)**1.5)+c*v*v+V((0,-.18,.17))*sin(v*pi)
            strand(random.choice([m,shade,shade,umber,bronze]),barb,rnd(.018,.059))
    if eye:
        for j,(f,m) in enumerate([(1,olive),(.85,bronze),(.68,green),(.47,blue),(.29,hair)]):
            def spot(u,v):
                a=u*tau
                t=.787+.125*f*v*sin(a)+.007*sin(9*a)*v*.37+.029*(f-1)
                return P(t)+B(t)*(v*cos(a)*w*.656*f*(1+.13*sin(a)+.017*cos(6*a)))+V((0,-.109,.098))*(1+j*.135)
            grid('공작 눈',plume,m,32,5,spot)
for j in range(475):
    dx=rnd(-1,1);dy=rnd(-1,1)
    bend=rnd(0,pi*2);length=rnd(.67,1.16)
    def tuft(t):
        return V((.5+dx*(.7+3*t)+5.68*t,-1.58+dy*(.45+2.1*t)-10*t,179.6+3.5*sin(pi*t)-5.75*t*t))+V((.36*cos(t*8+bend),.5*sin(t*11+bend),sin(t*9+bend)*.48))
    strand(random.choice([russet,russet,copper,umber]),lambda v:tuft(v*length),rnd(.039,.129),14)
feather([(0,-.6,179.5),(-.7,-7,178.5),(-4,-12.4,174.1),(-10,-14.6,171.4),(-16.4,-10.9,170)],3.36,umber,russet)
feather([(1.3,-.8,179.45),(3,-6.95,179.23),(5,-12.7,175.1),(8.2,-13.1,172.6),(12.5,-12.5,171.16)],2.4,umber,copper)
feather([(.3,-1,179.9),(-4,-5.5,179.3),(-8.1,-10,175.7),(-12.1,-11.2,173),(-17,-12,170.8)],2.01,umber,bronze)
feather([(1,-1,179.9),(1.5,-7,179.6),(-3.4,-13.4,176),(-9,-15.7,171.8),(-15.1,-15.46,168.8)],3.32,olive,bronze,True)
feather([(.5,-.8,179.92),(3,-7,180.1),(2.3,-12,177.4),(-2,-15,174),(-7.4,-17.5,171.65)],2.67,umber,copper)
for m,(vs,fs) in bb.items():
    if vs:mesh('깃털 · '+m.name,plume,vs,fs,m)

# White cloth gaiters and low shoes, from the supplied standing figures.
for s,label in [(-1,'R'),(1,'L')]:
    def leg(u,v):
        a=tau*u
        z=5+44*v
        r=profile(z,[(5,5.24),(9,5.3),(14,5.65),(21,6.29),(26,6.2),(29,8.34),(36,9.15),(49,9.45)])[0]
        q=.34*sin(1.78*z+sin(a*2)+.7*cos(a*3))+.13*sin(3*z+3*a)+.26*sin(4*a+z*.56)
        p=around(a,r+q,r+.53+q,z)
        p.x+=s*(11.45-.04*z)
        p.y+=1.2-.04*z+.9*s
        return p
    grid('행전 '+label,foot,cream,46,64,leg,thick=.15,sub=1)
    for j in range(3):
        def wind(u,v):
            p=leg(u,.065+.085*j+.077*u+.046*v)
            return p+around(tau*u,.29,.29,0)
        grid('행전 끈 '+label,foot,white,80,5,wind,thick=.135)
    def turn(x,y,z):
        a=s*.31
        return V((11.25*s+cos(a)*x-y*sin(a),.9*s+sin(a)*x+cos(a)*y,z))
    # section from toe to heel, with high curled tip
    shoe=[(0,.12,3.54,4.55),(.046,2.55,2.33,5.27),(.15,4.53,1.89,5.81),(.33,5.24,1.86,6.09),(.5,4.95,1.93,7.27),(.65,4.75,2.17,9.56),(.81,4.85,1.89,9.21),(.951,3.5,1.85,8.82),(1,.11,1.85,8.26)]
    def solepoint(u,v):
        w,z,h=profile(u,shoe)
        return turn(v*w,-19.25+u*27,z)
    def upper(u,v):
        w,z,h=profile(v,shoe)
        a=(u-.5)*pi
        return turn(w*sin(a),-19.25+v*27,z+.18+(h-z)*max(0,cos(a))**.69)
    grid('신 울 '+label,foot,white,34,56,upper,thick=.18,sub=1)
    grid('가죽 창 '+label,foot,sole,9,57,lambda u,v:solepoint(v,2*u-1),thick=1.83)
    for j in [-1,1]:
        grid('가죽 테 '+label,foot,hide,54,5,lambda u,v:solepoint(u,j*(1+.058*sin(pi*v)))+V((0,0,v*2.36-1.78)),rev=j<0,thick=.114)
        tube('창 둘레 '+label,foot,wheat,lambda t:solepoint(t,j)+V((0,0,.27)),.16,64)
    tube('코솔 '+label,foot,cream,lambda t:upper(.5,.597*t),.104,44)

# Studio. All studio objects are excluded from interchange exports.
sc.world=bpy.data.worlds.new('Gallery ambient')
sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.62,.69,.86,1)
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.32
bg=mat('Gallery | Sand','B2A593',.89)
grid('Gallery floor',studio,bg,1,1,lambda u,v:((u-.5)*7000,(v-.5)*7000,0))
def aim(ob,tgt):
    ob.rotation_euler=(V(tgt)-ob.location).to_track_quat('-Z','Y').to_euler()
def area(name,pos,power,r,tint):
    l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=r;l.color=tint
    obj=bpy.data.objects.new(name,l);studio.objects.link(obj);obj.location=pos;aim(obj,(0,0,1.03))
area('North light',(-2.45,-3.1,3.65),264,2.45,(1,.9,.79))
area('Fill',(2.8,-2.45,1.93),117,2.47,(.78,.86,1))
area('Silk light',(1.6,1.8,3.2),328,1.86,(1,.92,.78))
area('Soft edge',(-2,2,1.4),114,1.72,(.73,.83,1))
def camera(name,angle,elev,z,scale):
    cam=bpy.data.cameras.new(name)
    ob=bpy.data.objects.new(name,cam);studio.objects.link(ob)
    cam.type='ORTHO';cam.ortho_scale=scale
    ob.location=(5*sin(angle),-5*cos(angle),z+5*elev)
    aim(ob,(0,0,z))
    return ob
main=camera('Front • 전면',.236,.102,.92,2.075)
backcam=camera('Back • 후면',pi+.48,.125,.92,2.075)
hatcam=camera('Details • 전립',-.39,.245,1.503,.853)
sidecam=camera('Side • 옆면',-1.31,.13,.92,2.075)
def render(cam,w,h,name,samples):
    sc.camera=cam
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.cycles.samples=samples
    sc.render.filepath=str(base/(name+'.png'))
    bpy.ops.render.render(write_still=True)
if mode=='test':
    render(main,640,1040,'test',5)
    render(backcam,560,900,'test_b',4)
    render(hatcam,700,790,'test_h',5)
    render(sidecam,560,900,'test_s',4)

if mode=='final':
    anchors={}
    for col,z in [(coat,116),(inner,116),(sash,116),(cap,166),(plume,179),(foot,0)]:
        ctrl=bpy.data.objects.new(col.name.split('|')[0].strip(),None)
        ctrl.empty_display_type='PLAIN_AXES'
        ctrl.empty_display_size=.065
        ctrl.location.z=z*.01
        col.objects.link(ctrl)
        anchors[col]=ctrl
        bpy.context.view_layer.update()
        for ob in list(col.objects):
            if ob==ctrl:continue
            ob.parent=ctrl
            ob.matrix_parent_inverse=ctrl.matrix_world.inverted()
    root=bpy.data.objects.new('구군복   |   Gugunbok',None)
    sc.collection.objects.link(root);root.empty_display_size=.125
    for col,ctrl in anchors.items():
        ctrl.parent=anchors[cap] if col==plume else root
        ctrl.matrix_parent_inverse=ctrl.parent.matrix_world.inverted()
    bpy.context.view_layer.update()
    # Keep studio available for F12 while working with an unobstructed viewport.
    for ob in studio.objects:ob.hide_set(True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            sp=area.spaces.active
            sp.overlay.show_overlays=False
            sp.shading.type='SOLID'
            sp.shading.color_type='MATERIAL'
            sp.shading.light='STUDIO'
            sp.shading.show_cavity=True
            sp.shading.cavity_type='BOTH'
            sp.shading.curvature_ridge_factor=.55
            sp.shading.curvature_valley_factor=.7
            sp.shading.show_specular_highlight=False
            sp.shading.background_type='VIEWPORT'
            sp.shading.background_color=(.14,.14,.15)
            sp.region_3d.view_distance=1.99
            sp.region_3d.view_location=(0,0,.91)
            sp.region_3d.view_perspective='ORTHO'
            sp.region_3d.view_rotation=main.rotation_euler.to_quaternion()
    sc.camera=main
    sc.render.resolution_percentage=100
    sc.render.resolution_x=1360;sc.render.resolution_y=2048
    sc.render.filepath='//Gugunbok_Front.png'
    sc.cycles.samples=40
    sc.name='구군복 · 조선 후기 당상 무관'
    guide=bpy.data.texts.new('읽어보기 · Gugunbok.txt')
    guide.write("""구군복  |  조선 후기 당상관 무관 복식
사진의 왼쪽 세 번째 입상에서 따온 배색과 착장. 전립과 전복의 형태 및 운보문은 문헌을 참고한 재구성.
치수와 색은 사진에 맞추어 추정했으며 특정 유물의 실측 복제본이 아닙니다.

Blender 5.3  ·  단위 m  ·  Z 위 / -Y 정면  ·  인체 없는 정적 의상
01 전복  /  02 동다리와 동정  /  03 요대와 전대  /  04 전립과 밀화영  /  05 깃 장식  /  06 행전과 신
최상위 구군복 Empty로 전체를 이동합니다. 04를 옮기면 05도 따라갑니다.
뷰포트 상단의 오버레이 버튼으로 선택 표시를 켤 수 있습니다.
F12 전면 촬영. 07 사진실의 카메라를 교체하면 뒷면, 옆면, 상체를 볼 수 있습니다.
반복 직물 UV와 내장 문양 이미지를 사용했고 리깅과 게임용 웨이트 페인팅은 포함되지 않습니다.
GLB 교환본에는 사진실과 고해상도 세분화, Cycles 전용 섬유 요철 효과를 제외했습니다.

참고한 자료  /  별도 3D 에셋 및 원본 이미지를 삽입하지 않았습니다.
사용자 제공 사진
한국학중앙연구원 한양도성 3D모델링-복식    https://dh.aks.ac.kr/hanyang2/wiki/index.php/3D모델링-복식
흑색전복    https://dh.aks.ac.kr/hanyang2/wiki/index.php/흑색전복
한국민족문화대백과사전 구군복    https://encykorea.aks.ac.kr/Article/E0005662
국립민속박물관 전립    https://folkency.nfm.go.kr/topic/detail/6534
정조대 <서장대야조도>의 관직자 복식 고증    https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART002728488
""")
    bpy.ops.wm.save_as_mainfile(filepath=str(base/'Gugunbok.blend'),compress=True)
    render(main,1360,2048,'Gugunbok_Front',36)
    render(backcam,1152,1728,'Gugunbok_Back',28)
    render(hatcam,1440,1640,'Gugunbok_Detail',36)
if mode in ('final','export'):
    bpy.ops.wm.open_mainfile(filepath=str(base/'Gugunbok.blend'))
    sc=bpy.context.scene
    studio=bpy.data.collections.get('07  사진실   |   Studio')
    print('REOPEN',len(sc.objects),[(im.name,im.packed_file.size) for im in bpy.data.images if im.packed_file])
    assert len([im for im in bpy.data.images if im.packed_file])==3
    assert studio and len(studio.objects)==9
    # Interchange copy: use the control mesh with fabric thickness. Do not alter the saved blend.
    for ob in sc.objects:
        ob.select_set(studio not in ob.users_collection)
        for md in ob.modifiers:
            if md.type=='SUBSURF':md.show_viewport=False;md.show_render=False
    for m in bpy.data.materials:
        if m.node_tree:
            for n in list(m.node_tree.nodes):
                if n.type=='BUMP':m.node_tree.nodes.remove(n)
    bpy.ops.export_scene.gltf(filepath=str(base/'Gugunbok.glb'),export_format='GLB',export_apply=True,use_selection=True,export_animations=False)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(base/'Gugunbok.glb'))
    bpy.context.view_layer.update()
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    bounds=[o.matrix_world@V(v) for o in obs for v in o.bound_box]
    low,high=min(v.z for v in bounds),max(v.z for v in bounds)
    print('ROUNDTRIP',len(obs),sum(len(o.data.polygons) for o in obs),'triangles',low,high)
    assert 1.80<high<1.87 and -.02<low<.02 and len(obs)>100
