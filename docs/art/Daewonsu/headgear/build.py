"""Korean Grand Marshal's dress helmet. Run with Python 3.10+, numpy, Pillow and nvcompress."""
from pathlib import Path
from math import cos, sin, pi, sqrt, asin, exp
from io import BytesIO
import json
import os
import shutil
import struct
import subprocess
import tempfile
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
HATS = HERE.parents[3] / "gfx/models/portraits/attachments/male_headgear/korean_lia"
OUT = HATS / "08"
KEY = "male_headgear_korean_eafp_08"
NAME = "Daewonsu_Yemo"
TAU = pi * 2

# Every piece is modelled in centimetres. Y points up and the visor points along +Z.
# The game's -Z facing direction is applied at export.
# Atlas sizes are multiples of the BC block size, with a gutter at material boundaries.
S = 1024
tiles = {
    "shell": (0,0,512,512, (13,14,24), 29, 0, 177),
    "visor": (512,0,256,256, (183,142,80), 64, 180, 116),
    "liner": (768,0,256,256, (10,11,19), 38, 0, 195),
    "gold": (512,256,256,256, (192,152,84), 65, 188, 110),
    "patina": (768,256,256,256, (133,94,49), 60, 172, 127),
    "scales": (0,512,1024,128, (197,156,84), 60, 191, 103),
    "leaf": (0,640,256,256, (197,154,84), 66, 185, 112),
    "petal": (256,640,256,256, (235,204,137), 66, 169, 101),
    "glint": (512,640,256,256, (225,185,99), 70, 166, 94),
    "silver": (768,640,256,256, (219,220,209), 73, 182, 101),
    "rib": (0,896,512,128, (191,151,89), 68, 180, 106),
    "wing": (512,896,256,128, (188,190,181), 67, 159, 113),
    "orb": (768,896,256,128, (206,167,87), 62, 177, 106)
}
def visibility(geo):
    p,n,_,_,tri = geo
    blender = os.getenv("BLENDER") or shutil.which("blender") or "E:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
    with tempfile.TemporaryDirectory(dir=HERE) as folder:
        path = Path(folder)
        np.savez(path/"helmet.npz",points=p,normals=n,faces=tri,bake=np.repeat(
            [m in ("shell","visor","leaf","petal","scales","wing","orb") for m,_,_ in grids],
            [w*h for _,w,h in grids]))
        subprocess.run([blender,"-b","--factory-startup","--python-exit-code","1","-P",
                        str(HERE/"occlusion.py"),"--",str(path)],check=True)
        values=np.load(path/"ao.npy")
    result={}
    start=0
    for m,w,h in grids:
        ao=values[start:start+w*h].reshape(h,w)
        start+=w*h
        if ao.max()>0 and (m!='petal' or w==9):
            result.setdefault(m,[]).append(ao)
    return {m:np.mean(values,axis=0) for m,values in result.items()}

def atlas(occlusion):
    rng = np.random.default_rng(217)
    base = np.full((S,S,4), 255, np.uint8)
    norm = np.empty_like(base)
    props = np.zeros_like(base)
    for name, (x,y,w,h,rgb,spec,metal,rough) in tiles.items():
        j,i = np.mgrid[0:h,0:w]
        u = ((i-8)/(w-17)).clip(0,1)
        v = ((j-8)/(h-17)).clip(0,1)
        grit = rng.normal(0,1,u.shape)
        mult = 1 + .012*grit
        bump = .028*grit
        if name in ("shell","liner"):
            grain = np.asarray(Image.fromarray(rng.normal(size=(h//3,w//3)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
            pores = np.maximum(0,-grain-.65)
            mult += .026*grit + .017*grain - .06*pores - .14*(1-v)**4
            bump += .009*grit - .123*pores
            rough += grain*7.5 - pores*6
        elif name == "visor":
            # Chip-engraved double wave, alternating inset beads, two burnished rails.
            wave = np.cos(TAU*(u-.5)*11)
            cut = np.exp(-((abs(2*v-1)-.49*wave)/.055)**2)
            cut += np.exp(-((abs(2*v-1)+.49*wave)/.055)**2)
            rail = np.exp(-((abs(2*v-1)-.71)/.033)**2)
            bead = np.exp(-((v-.5)/.089)**2-(np.sin(11*TAU*u)/.44)**2)
            mult += .27*bead - .53*cut - .48*rail - .16*(1-v)**3
            bump += 2.8*bead - 1.4*cut - 1.6*rail
            rough += 29*cut
        elif name == "scales":
            a = (u*22 + 0.45*(2*v-1)**2) % 1
            hairline = np.exp(-((a-.055)/.044)**2)
            edge = np.exp(-((a-.193)/.044)**2)
            stud = np.exp(-((a-.59)/.094)**2-((abs(v-.5)-.31)/.046)**2)
            mult += .048*np.cos(4*pi*v) - .59*hairline - .31*a**3 - .28*edge + .14*stud
            bump += .78*(1-a)**2-.74*hairline + .37*np.sin(v*pi) - .48*edge + 1.25*stud
        elif name == "leaf":
            d = abs(u-.5)
            veins = ((v-d*.38)*7)%1
            mult += -.26*np.exp(-((veins-.5)/.11)**2) + .16*np.exp(-(d/.04)**2) - .21*d
            bump += 1.4*np.exp(-(d/.04)**2) + np.sin(veins*TAU)*.29
        elif name == "petal":
            groove=np.exp(-((abs(u-.5)-.426)/.014)**2)
            ribs=np.cos((u-.5)*TAU*13)
            mult += -.31*(1-v)**2 - .32*(2*u-1)**4 + .062*ribs - .32*groove
            bump += .38*ribs*(1-v) - 1.15*groove
        elif name == "silver":
            vane = ((v*8 + .29*np.cos(10*TAU*u))%1)
            cut = np.exp(-((vane-.49)/.099)**2)
            mult -= .19*cut + .15*(1-v)
            bump -= .55*cut
        elif name in ("orb","wing"):
            n = 6 if name == "wing" else 12
            t = (u*n+.25*v)%1
            if name=="orb":
                t = np.minimum(t, (u*n-.25*v)%1)
            mult += -.35*np.exp(-((t-.08)/.077)**2) - .18*(1-v)
            bump += .9*np.cos((t-.5)*TAU)
        elif name=="rib":
            mult += -.29*np.sin(4*pi*v)**12
            bump += 1.8*np.cos(8*pi*v)
        else:
            mult -= .085*(2*u-1)**2 + .076*(2*v-1)**2
            bump += .025*np.sin(i*.6+j*2)
        if name in occlusion:
            ao=np.asarray(Image.fromarray(occlusion[name].astype('f')).resize((w,h),Image.Resampling.BICUBIC)).clip(0,1)
            mult *= 1-.61*ao
            rough += 22*ao
        sl = np.s_[y:y+h,x:x+w]
        base[sl][:,:,:3] = (mult[:,:,None]*np.asarray(rgb)).clip(0,255)
        dy,dx = np.gradient(bump)
        norm[sl] = np.stack([128-dx*128,128-dy*128,255+0*grit,255+0*grit],2).clip(0,255)
        props[sl] = np.stack([grit*0,grit+spec,metal+0*grit,rough+grit*6],2).clip(0,255)
    return base, norm, props

parts=[]
grids=[]
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)
def grid(name, mat, nu, nv, fn, *, flip=False, closed=False):
    if mat=="rim":mat="liner"
    grids.append((mat,nu+1,nv+1))
    x,y,w,h,*_ = tiles[mat]
    uv=np.mgrid[0:nv+1,0:nu+1].transpose(1,2,0)[:,:,::-1].astype(float)/(nu,nv)
    pts=np.array([[fn(u,v) for u,v in row] for row in uv],dtype=float)
    uv=(uv*(w-17,h-17)+(x+8.5,y+8.5))/S
    du=np.gradient(pts,axis=1)
    dv=np.gradient(pts,axis=0)
    if closed:
        du[:,0]=du[:,-1]=(pts[:,1]-pts[:,-2])*.5
    n=unit(np.cross(unit(du),unit(dv)))*(-1 if flip else 1)
    # Preserve handedness when flipping the winding of the generated surface.
    t=np.concatenate([unit(du),np.full((nv+1,nu+1,1),-1 if flip else 1)],axis=2)
    f=np.array([[(c,c+1,c+nu+2),(c,c+nu+2,c+nu+1)]
                for j in range(nv) for i in range(nu) for c in (j*(nu+1)+i,)],int).reshape(-1,3)
    if flip:f=f[:,::-1]
    parts.append((name,pts.reshape(-1,3),n.reshape(-1,3),uv.reshape(-1,2),t.reshape(-1,4),f))

def lathe(name,mat,profile,steps=24,center=(0,0,0),basis=None,ridges=None):
    # profile rows are height, radius. Local axis is Y.
    def fn(u,v):
        dy,r=profile[round(v*(len(profile)-1))]
        a=TAU*u
        if ridges:r*=ridges(a,v)
        p=np.array([r*sin(a),dy,r*cos(a)])
        if basis is not None:p=p @ basis
        return p+center
    grid(name,mat,steps,len(profile)-1,fn,closed=True)

def tube(name,mat,knots,r=0.08,sides=5):
    # A sweep with a continuously transported normal along the input curve.
    p=np.array(knots,float)
    tang=unit(np.gradient(p,axis=0))
    start=np.eye(3)[np.argmin(abs(tang[0]))]
    dirs=[]
    for t in tang:
        start=unit(start-t*np.dot(t,start))
        dirs.append([start,np.cross(t,start)])
    def fn(u,v):
        k=round((len(knots)-1)*v)
        a=TAU*u; x,y=dirs[k]
        return p[k]+(r(v) if callable(r) else r)*(x*cos(a)+y*sin(a))
    grid(name,mat,sides,len(knots)-1,fn,closed=True)

def gem(name,mat,center,rx,ry,rz,n=10,m=5):
    def fn(u,v):
        a=TAU*u;b=(v-.5)*(pi-.025)
        return np.array(center)+(rx*cos(b)*sin(a),ry*sin(b),rz*cos(a)*cos(b))
    grid(name,mat,n,m,fn,closed=True)

def shell():
    # The front is raised slightly above the brows. The rear projects into a neck guard.
    def bowl(a,t,inner=0):
        c=cos(a)
        scale=cos(t)
        y=49.45+11.2*sin(t)+.66*c*scale**2
        return ((9.16-inner)*sin(a)*scale,y-inner*sin(t),((11.24-inner)*c+.76)*scale-.6*(1-scale))
    for side in [0,.12]:
        grid("Lining" if side else "Leather shell","liner" if side else "shell",48,12,
             lambda u,v:bowl(TAU*u-pi,v*1.55,side),flip=bool(side),closed=True)
    grid("Bound edge","rim",48,3,lambda u,v:np.array(bowl(TAU*u,0,.12*(1-v)))-
         [0,.155*sin(v*pi),0],closed=True)
    def flap(a,v,inner=0):
        h=max(0,(cos(a)-cos(1.35))/(1-cos(1.35)))
        return ((9.22-inner+.22*v)*sin(a),49.8-.62*cos(a)-v*(1.1+6.55*h),
                .75-(11.3-inner+2.28*v*h)*cos(a))
    for off in [0,.23]:
        grid("Nape","liner",32,6,lambda u,v:flap((2*u-1)*1.35,v,off),flip=bool(off))
    for h,r in [(0,.12),(1,.11)]:
        tube("Nape piping","rim",[flap(a,h) for a in np.linspace(-1.35,1.35,33)],r,6)
    # Gilt reinforcing spine.
    def top(a,v):
        x,y,z=bowl(pi,a)
        return ((v-.5)*2.05,y+.12*sin(a)-.045*(2*v-1)**2,z-.15*cos(a)+.042*(2*v-1)**2)
    def spine(u,v):
        if u<.36:
            x,y,z=flap(0,1-u/.36)
            return ((v-.5)*(2.05+.38*(1-u/.36)),y,z-.13+.045*(2*v-1)**2)
        return top((u-.36)/.64*1.55,v)
    grid("Gilt spine","rib",24,8,spine)
    # Low, nearly horizontal peaked visor and separate dark underside.
    def peak(u,v):
        a=1.24*(2*u-1)
        c=max(.005,cos(a*pi/2.51))
        return np.array([9.22*sin(a)*(1+.108*v),50.22-.68*v+.19*cos(a),
                         .68+11.22*cos(a)+v*(.41+3.28*c**.8)])
    for height,material in [(0,"rim"),(.22,"visor")]:
        grid("Visor",material,40,4,lambda u,v:peak(u,v)+[0,height,0],flip=bool(height))
    def lip(u,v):
        point=peak(u,1)
        arc=sin(v*pi)*.108
        return point+[arc*sin((u-.5)*2.25),v*.22,arc*cos((u-.5)*2.25)]
    grid("Brim","rib",40,5,lip)
    for t in [.07,.93]:
        tube("Visor binding","glint",[peak(i,t)+[0,.235,0] for i in np.linspace(0,1,41)],.061)
    # Brass studs punctuate the recessed wave engraving.
    for j in range(3,20):
        gem("Brim stud","glint",peak(j/22,.5)+[0,.222,0],.113,.092,.113,6,3)
    # Overlapping brass-scale chin strap with rounded edge bindings.
    def strap(a,v):
        return (9.41*sin(a),50.55+2.22*v-.86*(1-cos(a)),.75+12.04*cos(a))
    for s in (-1,1):
        grid("Scale strap","scales",26,4,lambda u,v:strap(s*(1-u)*1.71,v),flip=s>0)
        for h in (0,1):
            tube("Strap binding","glint",[strap(s*a,h) for a in np.linspace(0,1.71,25)],.066)
            def edging(u,v):
                a=s*1.71*u
                return np.array(strap(a,h))-(1-v)*np.array([.36*sin(a),0,.84*cos(a)])
            grid("Underlay","patina",26,1,edging,flip=(s>0)==bool(h))
    gem("Clasp","patina",(0,51.65,12.82),.8,.65,.15,12)
    gem("Stud","glint",(0,51.65,12.98),.39,.38,.19)

def badge():
    # Local fluted lozenge and plum blossom, draped over the rounded shell.
    def plate(x,y,h):
        # Intersect a sloping plane with the dome so the plaque follows its curvature.
        x*=1.08
        y0=52.12+.82*y
        z0=12.62-.67*y
        lo,hi=-6.,2.
        for i in range(17):
            span=(lo+hi)*.5
            yy=y0+.633*span
            zz=z0+.774*span
            proj=(zz-.76)/11.24
            scale=sqrt(max(0,1-((yy-49.45-.66*proj)/11.2)**2))
            depth=(zz+.6-1.36*scale)/11.24
            if (x/9.16)**2+depth**2>scale**2:
                hi=span
            else:
                lo=span
        thickness=.08+h*.8
        return np.array((x,y0+.633*(span+thickness),z0+.774*(span+thickness)))
    def flower(x,y,h,r,mapper,main=False):
        for a in np.arange(5)*TAU/5:
            def fn(u,v):
                ca=cos(a);sa=sin(a)
                wide=sin(v*3.02+.06)**.53
                lo=r*(.045+v*.985-.037*v**5*exp(-((u-.5)/.18)**2))
                w=r*.459*(2*u-1)*wide
                depth=r*wide*(.19*(1-(2*u-1)**2)**.43-.041*exp(-((u-.5)/.22)**2))
                return mapper(x+lo*sa+w*ca,y+lo*ca-w*sa,h+depth)
            grid("Plum petals","petal",8 if main else 4,8 if main else 4,fn)
    def ray(u,v):
        a=u*TAU; r=.02+.98*v
        s=1+.052*cos(20*a)
        return plate(r*3.68*s*sin(a),4.45+r*4.32*s*cos(a),.06+.155*cos(a*20)*r)
    grid("Radiant plaque","gold",80,6,ray,closed=True)
    def disk(u,v):
        a=u*TAU; r=.015+.985*v
        return plate(2.94*r*sin(a),4.47+3.03*r*cos(a),.28+.08*(1-r*r))
    grid("Seal","patina",36,5,disk,closed=True)
    tube("Seal edging","glint",[plate(2.97*sin(a),4.47+3.07*cos(a),.31) for a in np.linspace(0,TAU,41)],.097,5)
    flower(0,4.47,.41,2.68,plate,True)
    for i in range(20):
        a=i*TAU/20
        radius=.87+.13*(i%2)
        p=plate(radius*sin(a),4.47+radius*cos(a),.96)
        tube("Stamens","patina",[plate(j*sin(a),4.47+j*cos(a),.94) for j in [.17,radius]],.046,4)
        gem("Anthers","gold",p,.107,.097,.121,5,3)
    gem("Flower centre","patina",plate(0,4.47,.89),.416,.394,.25)
    gem("Flower boss","glint",plate(0,4.47,1.116),.272,.28,.202)
    # Leaves follow two curved stems, with the centre vein expressed in the silhouette.
    for s in [-1,1]:
        def branch(t):
            return np.array([s*(4.63*sin(pi*t*.84)-.56*(1-t)),.16+8.25*t])
        tube("Stem","gold",[plate(*branch(i),.33) for i in np.linspace(0,.945,18)],.133)
        for i in range(9):
            for side in (0,1):
                t=.055+.102*i
                p=branch(t)
                delta=branch(t+.12)-p
                a=-(side-.49)*1.35*s
                x,y=delta
                direction=unit(np.array([x*cos(a)-y*sin(a), x*sin(a)+y*cos(a)]))
                if i==8 and side:continue
                def leaf(u,v):
                    q=sin(.025+v*3.09)
                    w=(u-.5)*(.78+.16*side)*q**.57
                    d=direction*(1.76-.32*t)*v+w*np.array([direction[1],-direction[0]])
                    return plate(*(p+d),.44+.13*q+side*.07+.15*(1-abs(2*u-1))*q+.04*v)
                grid("Laurel leaf","leaf",4,5,leaf)
    # Pair of pleated rosettes and stamped flowers hiding the pivot of the band.
    for s in (-1,1):
        def pivot(x,y,z):
            return (s*(9.22+.81*z),50.96+y,-1.44-s*x)
        axis=np.array([(0,0,-s),(s,0,0),(0,-1,0)])
        lathe("Strap mount","rim",[(-.27,2.51),(-.19,2.71),(.052,2.65),(.11,2.32)],
              28,pivot(0,0,0),axis)
        def boss(u,v):
            a=u*TAU;r=.02+.98*v; f=cos(a*24)
            return pivot(2.59*r*sin(a),2.64*r*cos(a),.19+.14*r*f)
        grid("Cockade","gold",96,3,boss,closed=True)
        tube("Cockade ring","patina",[pivot(1.67*sin(a),1.7*cos(a),.36)
                                      for a in np.linspace(0,TAU,29)],.118)
        flower(0,0,.38,1.53,pivot)
        gem("Pivot","glint",pivot(0,0,.58),.15,.29,.29)

def finial():
    # Longitudinal axis of the insignia leans away from the viewer.
    c=cos(.163);s=sin(.163)
    axis=np.array([(1,0,0),(0,c,-s),(0,s,c)])
    origin=np.array((0.,60.2,-.84))
    def loc(x,y,z):return origin+np.array([x,y,z])@axis
    def turn(name,mat,p,n=24,f=None):lathe(name,mat,p,n,origin,axis,f)
    turn("Base plate","gold",[(-.14,3.56),(.04,3.46),(.23,3.35),(.52,2.14),(.6,1.75),(.86,1.2)],32)
    for a in np.arange(6)*pi/3:
        gem("Rivet","glint",loc(2.44*sin(a),.48,2.44*cos(a)),.35,.29,.35,7,4)
    turn("Neck","patina",[(.81,1.24),(.99,1.38),(1.19,2.05),(1.31,2.52)])
    turn("Beaded flange","rib",[(1.28,2.55),(1.43,2.57),(1.56,2.43),(1.62,.69)],48,
         lambda a,v:1+.02*cos(a*24))
    turn("Carved sphere","orb",[(3.04+1.52*sin(a),1.56*cos(a)) for a in np.linspace(-1.39,1.39,11)],24)
    for a in np.arange(6)*pi/3:
        for side in [-1,1]:
            tube("Orb tracery","glint",[loc(1.57*cos(i)*sin(a+side*.31*cos(i)),3.04+1.54*sin(i),
                 1.57*cos(i)*cos(a+side*.31*cos(i))) for i in np.linspace(-1.24,1.24,9)],.058,4)
    for h,r in [(5.22,.86),(7.83,.7)]:
        turn("Lotus bead","gold",[(h+r*sin(a),r*cos(a)) for a in np.linspace(-1.37,1.37,6)],24,
             lambda a,v:1+.074*cos(a*8))
    turn("Cup","gold",[(5.92,.48),(6.08,.8),(6.43,1.12),(6.88,1.27),(7.,1.46),(7.13,1.49),(7.21,.48)])
    turn("Pedestal","rib",[(8.32,.71),(8.44,.89),(8.93,.89),(9.,.68)])
    # Silver bird. Each wing has distinct curved primary feathers and an upper covert.
    gem("Bird body","silver",loc(0,10.25,.03),.695,1.38,.702,16,8)
    gem("Hood","silver",loc(0,12.06,.29),.49,.568,.614,12,6)
    gem("Neck","silver",loc(0,11.42,.07),.421,.75,.513,10,5)
    for sgn in [-1,1]:
        gem("Eye","liner",loc(sgn*.367,12.21,.68),.094,.101,.087,6,3)
        tube("Brow","silver",[loc(sgn*x,12.31,z) for x,z in [(.2,.86),(.395,.65),(.444,.412)]],.075,5)
        for f in range(6):
            def wing(u,v):
                y=8.89+(2.79-.158*f)*v
                x=.16+.088*f+v*(.97-.089*f)+.19*sin(v*pi)
                z=-.49+.171*f-.27*v**2
                a=u*TAU; r=.188*(.09+sin(.14+v*2.97)**.58)
                return loc(sgn*x+r*sin(a),y,z+.83*r*cos(a))
            grid("Folded wing","wing",6,6,wing,closed=True)
        tube("Wing shoulder","silver",[loc(sgn*x,y,z) for x,y,z in [
            (.38,9.05,.45),(.78,9.63,.41),(1.01,10.29,.244),(1.06,10.61,.023)]],
            lambda v:.153*(1-.4*v),7)
    tube("Beak","gold",[loc(0,12.14,.69),loc(0,12.11,.97),loc(0,11.985,1.144),loc(0,11.78,1.128)],
         lambda v:.236*(1-.92*v),8)

def geometry():
    shell(); badge(); finial()
    faces=[]; start=0
    for name,p,n,uv,t,tri in parts:
        faces.append(tri+start);start+=len(p)
    p,n,uv,t=[np.concatenate(arr) for arr in list(zip(*parts))[1:5]]
    # Fit the sides over the cap hairstyle and keep the wider arc at the occiput.
    # Taper the brim separately, and lower the crown more than the brow.
    x,y,z=p.T
    scale=np.column_stack([1.008+.028*np.clip(-z/4.,0,1),np.ones(len(p)),np.where(z<0,1.049,.977)])
    p*=scale
    n=unit(n/scale)
    t[:,:3]=unit(t[:,:3]*scale)
    # Apply the shear term of the width taper to normals and tangents.
    side = (z<0) & (z>-4*1.049)
    slope = -.028/4.*x[side]/scale[side,0]
    n[side,2] -= slope*n[side,0]/1.049
    t[side,0] += slope*t[side,2]/1.049
    p[:,1] -= .34
    high = (p[:,1]>50) & (p[:,1]<60.)
    p[:,1] -= .033*np.clip(p[:,1]-50.,0,10)
    n[high,1] /= .967
    t[high,1] *= .967
    n=unit(n)
    t[:,:3]=unit(t[:,:3])
    tri=np.concatenate(faces)
    a,b,c=p[tri].transpose(1,0,2)
    cp=np.cross(b-a,c-a)
    assert np.linalg.norm(cp,axis=1).min()>1e-9
    assert np.min(np.linalg.norm(n,axis=1))>.999
    assert np.max(np.abs((n*t[:,:3]).sum(axis=1)))<1e-5
    assert (uv>=0).all() and (uv<=1).all()
    assert len(p)<65535 and tri.max()<len(p)
    print("Vertices",len(p),"triangles",len(tri),"bounds",p.min(0),p.max(0))
    return p,n,uv,t,tri

def png(a):
    stream=BytesIO()
    Image.fromarray(a).save(stream,format="PNG")
    return stream.getvalue()

def glb(geo,tex):
    p,n,uv,t,tri=geo
    base,normal,props=tex
    # OpenGL tangent-space convention for glTF, separate engine convention in DDS.
    norm=normal[:,:,:3].copy()
    norm[:,:,1]=255-norm[:,:,1]
    xy=(norm[:,:,:2].astype(float)-127.5)/127.5
    norm[:,:,2]=(127.5+127.5*np.sqrt((1-(xy**2).sum(2)).clip(0,1))).astype(np.uint8)
    orm=props[:,:,[0,3,2]].copy()
    orm[:,:,0]=255
    payload=bytearray()
    views=[]; acc=[]
    def append(data):
        views.append(dict(buffer=0,byteOffset=len(payload),byteLength=len(data)))
        payload.extend(data)
        while len(payload)%4:payload.append(0)
    for data,kind in [(p*.01,"VEC3"),(n,"VEC3"),(uv,"VEC2"),(t,"VEC4"),(tri.ravel(),"SCALAR")]:
        ind=kind=="SCALAR"
        acc.append(dict(bufferView=len(views),componentType=5123 if ind else 5126,count=len(data),type=kind))
        append(data.astype("<u2" if ind else "<f4").tobytes())
    acc[0].update(min=(p*.01).min(0).tolist(),max=(p*.01).max(0).tolist())
    ims=[]
    for im in [base[:,:,:3],norm,orm]:
        ims.append(dict(bufferView=len(views),mimeType="image/png"))
        append(png(im))
    data=dict(asset=dict(version="2.0",generator="EAFP | Grand Marshal helmet"),
            buffers=[dict(byteLength=len(payload))],bufferViews=views,accessors=acc,
            images=ims,textures=[dict(source=i) for i in range(3)],
            materials=[dict(name="Lacquer, gilt and silver",normalTexture=dict(index=1),
                pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2)))],
            meshes=[dict(name=NAME,primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2,TANGENT=3),
                   indices=4,material=0)])],nodes=[dict(name=NAME,mesh=0)],
            scenes=[dict(nodes=[0])],scene=0)
    pref=json.dumps(data,separators=(',',':')).encode()
    pref+=b' '*(-len(pref)%4)
    (HERE/(NAME+".glb")).write_bytes(struct.pack("<4s4I",b"glTF",2,28+len(payload)+len(pref),
        len(pref),0x4e4f534a)+pref+struct.pack("<I4s",len(payload),b"BIN\x00")+payload)

def mesh(geo):
    p,n,uv,t,tri=geo
    p=p*[-1,1,-1];n=n*[-1,1,-1];t=t*[-1,1,-1,1]
    # Use only the mod's existing portrait head skeleton. Vertex arrays are new.
    template=(HATS/"07/male_headgear_korean_eafp_07.mesh").read_bytes()
    skel=template[template.index(b"[[[skeleton\0"):]
    bone=skel.index(b"[[[[bn_h_skull\x00")
    assert skel.count(b"[[[[bn_h_skull\x00")==1
    idx=struct.unpack_from("<i",skel,skel.index(b"!\x02ixi\x01\0\0\0",bone)+9)[0]
    assert idx==29
    stream=bytearray(b"@@b@")
    def node(level,key):
        stream.extend(b"["*level+key.encode()+b"\0")
    def field(k,val,d="f"):
        stream.extend(b"!"+bytes([len(k)])+k.encode())
        if isinstance(val,str):
            stream.extend(struct.pack("<cII",b"s",1,len(val)+1)+val.encode()+b"\0")
        else:
            arr=np.asarray(val,dtype="<"+d+"4")
            stream.extend(struct.pack("<cI",d.encode(),arr.size)+arr.tobytes())
    field("pdxasset",[1,0],"i");node(1,"object");node(2,KEY+"Shape");node(3,"mesh")
    for k,val in [("p",p),("n",n),("ta",t),("u0",uv)]:field(k,val)
    field("tri",tri,"i")
    center=(p.min(0)+p.max(0))/2
    field("boundingsphere",[*center,np.linalg.norm(p-center,axis=1).max()+.01])
    node(4,"aabb");field("min",p.min(0));field("max",p.max(0))
    node(4,"material")
    field("shader","portrait_attachment")
    for k,label in [("diff","diffuse"),("n","normal"),("spec","properties")]:field(k,KEY+"_"+label+".dds")
    node(4,"skin");field("bones",[4],"i")
    field("ix",np.tile([idx,-1,-1,-1],(len(p),1)),"i")
    field("w",np.tile([1,0,0,0],(len(p),1)))
    stream.extend(skel)
    (OUT/(KEY+".mesh")).write_bytes(stream)

def dds(tex):
    compressor=(os.getenv("NVCOMPRESS") or shutil.which("nvcompress") or
                "E:/Program Files/NVIDIA Corporation/NVIDIA Texture Tools/nvcompress.exe")
    with tempfile.TemporaryDirectory(dir=HERE) as work:
        for kind,rgba in zip(["diffuse","normal","properties"],tex):
            # UnpackRRxGNormal in clausewitz/gfx/FX/cw/utility.fxh reads G and inverted A.
            if kind=="normal":
                rgba=rgba[:,:,[0,0,2,1]]
            path=Path(work)/(kind+".png")
            path.write_bytes(png(rgba))
            dst=OUT/(KEY+"_"+kind+".dds")
            args=[compressor,"-silent","-nocuda","-bc3","-clamp","-noalpha"]
            if kind!="diffuse":args.append("-no-mip-gamma-correct")
            subprocess.run(args+[str(path),str(dst)],check=True)
            raw=dst.read_bytes()
            assert raw[:4]==b"DDS " and raw[84:88]==b"DXT5"
            assert struct.unpack_from("<I",raw,28)[0]==11
            assert np.abs(np.asarray(Image.open(dst)).astype(float)-rgba).mean()<6

if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    geo=geometry()
    tex=atlas(visibility(geo))
    glb(geo,tex)
    mesh(geo)
    dds(tex)
