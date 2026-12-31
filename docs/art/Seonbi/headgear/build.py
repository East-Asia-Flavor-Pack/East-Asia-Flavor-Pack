"""Three late Joseon scholar hats. Units are cm relative to the head rig, +Y up."""
import sys
from pathlib import Path
from math import pi

import numpy as np
from numpy import sin, cos, exp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'Daewonsu/coat'))
from outfit_io import _field, basis, save_dds, unit
from rig import attribute

HATS = HERE.parents[3]/'gfx/models/portraits/attachments/male_headgear/korean_lia'
TAU = 2*pi
TILES = {'crown': (0, 640), 'silk': (640, 800), 'cord': (800, 896), 'lining': (896, 1024)}


def textures(code):
    """Horsehair gauze or patterned silk, bound edges, piping and an opaque cap."""
    rng = np.random.default_rng(1800 + code)
    diffuse, normal, props = [np.zeros((1024,1024,4),np.uint8) for _ in range(3)]
    for key,(start,end) in TILES.items():
        y,x = np.mgrid[start:end,:1024]
        u = (x - 6)/1012
        v = (y - start - 6)/(end - start - 12)
        grain = rng.normal(0., .042, x.shape)
        twill = sin((2*x-y)*1.52)*cos(.61*x+.44*y)
        shadow = 1-.31*exp(-110*(1-v)**2)-.18*exp(-570*v*v)
        height = .065*twill + .32*grain
        opacity = np.full_like(x,255)
        if key == 'crown' and code != 10:
            # Crossed warp/weft with small open cells. Vary the spacing a
            # little, preventing long, regular moire bands at portrait size.
            a = 2*pi*(u*98 + .18*sin(v*4*pi))
            b = 2*pi*(v*40 + .09*sin(u*14*pi))
            if code == 11:
                a,b = a*.83 + b*1.28, a*.83 - b*1.28
            warp,fill = cos(a)**6, cos(b)**4
            over = (.5+.5*cos(a/2)*cos(b/2))
            thread = np.maximum(warp,fill)+.15*over
            opacity = np.clip(255*(.16+1.58*thread),0,255)
            # Keep the warp and weft finer at the lower edge of the hat.
            opacity = np.maximum(opacity,249*np.clip(3*v-1.71,0,1))
            shade = shadow*(.72+.56*thread+.13*twill+grain)
            height += .31*thread+.08*over
            palette = [28,27,30] if code==9 else [32,31,28]
            spec,rough = 70,155
        elif key == 'crown':
            # Almost black figured silk with a subtle diamond damask repeat.
            d = np.abs(np.cos(u*15*TAU)) + np.abs(np.sin(v*5*TAU))
            damask = exp(-((d-1.08)*7)**2)
            shade = shadow*(.93+.082*damask+.08*twill+grain+.071*cos(u*13*TAU))
            height += .055*damask+.033*sin(2.8*x)
            palette = [23,25,37]
            spec,rough = 59,171
        elif key == 'silk':
            dist = np.minimum(v,1-v)
            stitch = exp(-((dist-.13)*49)**2) * (.5+.5*sin(u*154*TAU))
            height += .28*stitch-.19*exp(-((dist-.09)*53)**2)+.06*sin(y*2.8)
            shade = (1.+.13*twill+grain+.048*sin(y*2.8)+.35*stitch)
            shade *= 1-.32*exp(-((dist-.09)*51)**2)
            palette = [16,16,20] if code!=10 else [17,19,28]
            spec,rough = 83,135
        elif key == 'cord':
            coil = cos(88*TAU*u + 17*v)
            couch = exp(-((u*58%1-.5)*12)**2)
            shade = .92+.14*coil+.41*couch+grain
            height += .125*coil+.31*couch
            palette = [28,27,29]
            spec,rough = 78,127
        else:
            shade = .85+grain+.12*twill+.036*sin(x*2.2)
            palette = [17,16,18]
            spec,rough = 49,186
        dy,dx = np.gradient(height)
        strip = np.s_[start:end,:]
        diffuse[strip][:,:,:3] = (shade[...,None]*palette).clip(0,255)
        diffuse[strip][:,:,3] = opacity
        # Packed game normals, G and inverted A. Properties are GBA = specular, metallic, roughness.
        normal[strip] = np.stack([128-114*dx,128-114*dx,255+dx*0,128+114*dy],2).clip(0,255)
        props[strip][:,:,1] = spec
        props[strip][:,:,3] = (rough+78*grain+6*twill).clip(0,255)
    return diffuse,normal,props


def circle(n):
    return np.linspace(-pi, pi, n+1)


def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),-1)


class Hat:
    def __init__(self):
        self.p, self.tri, self.uv = [], [], []
        self.count = 0
        self.lining = 0

    def grid(self, points, tile, flip=False, reverse=False):
        rows,cols,_ = points.shape
        first,last = TILES[tile]
        u,v = np.meshgrid(np.linspace(6,1018,cols), np.linspace(last-6,first+6,rows))
        ids = np.arange(rows*cols).reshape(rows,cols)[:-1,:-1].ravel()[:,None]
        tri = (ids+[0,cols,1,1,cols,cols+1]).reshape(-1,3)
        planes = [flip,not flip] if reverse else [flip]
        for back in planes:
            self.p.append(points.reshape(-1,3))
            self.tri.append(self.count+(tri[:,::-1] if back else tri))
            self.uv.append(np.column_stack([u.ravel(),v.ravel()])/1024)
            self.count += rows*cols

    def pipe(self, path, radius=.12, tile='cord', sides=6):
        path = np.array(path)
        tangent = unit(np.gradient(path,axis=0))
        if np.linalg.norm(path[0]-path[-1]) < 1e-5:
            tangent[0]=tangent[-1]=unit(path[1]-path[-2])
        guide = np.eye(3)[np.argmin(np.max(abs(tangent),axis=0))]
        right = unit(np.cross(tangent,guide))
        other = np.cross(tangent,right)
        angle = circle(sides)[:,None,None]
        offset = cos(angle)*right+sin(angle)*other
        self.grid(path[None]+radius*offset, tile)

    def arrays(self):
        p,t,uv = [np.vstack(q) for q in (self.p,self.tri,self.uv)]
        a,b,c = p[t].transpose(1,0,2)
        assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-8
        assert len(p)<65536 and np.isfinite(p).all()
        return p,t,uv


def band(a,h,offset=0):
    # Oval entrance follows the cap1 hair cards, rising just over the brow.
    return xyz((9.28+offset)*sin(a),49.22+.80*cos(a)+h,
               -.38-(11.20+offset)*cos(a))


def binding(hat, height=1.2):
    a=circle(64)
    cuff = np.stack([band(a,v,off) for v,off in
                     ((.24,-.07),(-.035,.07),(.025,.17),(height-.09,.19),(height,.16),(height-.07,.05))])
    hat.grid(cuff,'silk')
    for border in [cuff[2],cuff[3]]:
        hat.pipe(border,.064)


def undercap(hat):
    # The cap over the hair and the tied topknot are visible through the horsehair.
    a = circle(48)
    profile = [(0,9.26,11.18,-.39), (3,9.15,10.79,-.35),(5,8.48,10.05,-.3),
               (7,7.18,8.9,-.23),(8.9,5.8,7.46,-.10),(10.4,3.18,4.77,0),
               (10.8,2.15,2.7,.32),(11.5,2.06,2.58,.46),(12.1,2.45,2.63,.64),
               (13.4,2.21,2.48,.72),(14.1,1.27,1.59,.81),(14.3,.03,.05,.93)]
    rows = [xyz(rx*sin(a),49.24+h+.81*cos(a)*max(0,1-h/8),z-rz*cos(a)) for h,rx,rz,z in profile]
    hat.grid(np.stack(rows),'lining')
    hat.pipe(rows[7],.17,'silk')
    hat.lining=hat.count


def jeongjagwan():
    hat=Hat()
    undercap(hat)
    binding(hat,1.05)
    # The outer layer opens further to the sides. Both crowns remain open on top.
    for outer in (False,True):
        a=circle(96)
        s,c=sin(a),cos(a)
        t=np.linspace(0,1,13)[:,None]
        top=(5.55+4.35*(1-abs(s))**1.65+7.84*(1-abs(c))**1.23 if outer else
             10.23+8.42*(1-abs(s))**1.72+5.25*(1-abs(c))**1.20)
        base=.13 if outer else -.02
        rx=9.34+base+(.68 if outer else -.45)*t
        rz=11.2+base+.13+(.42 if outer else -1.18)*t
        wing=(5.35 if outer else 2.25)*t**1.62*abs(s)**4
        fold=(.19 if outer else .35)*(1-cos(4*a))*t
        x=(rx+wing+fold)*s
        y=49.26+.78*c*(1-t)+(.5+t*top)
        z=-.38-(rz+fold-1.35*t*t*abs(s)**3)*c
        shell=xyz(x,y,z)
        hat.grid(shell,'crown',reverse=True)
        hat.pipe(shell[-1],.145)
        for j in (0,24,48,72):
            # Bind the side ribs on the outside of the horsehair, clear
            # of the lining where the two walls meet the lower band.
            offset = .075*s[j] if j in (24,72) and not outer else 0.
            hat.pipe(shell[:,j]+[offset,0,0],.073)
    return hat


def banggeon():
    hat=Hat()
    undercap(hat)
    binding(hat,1.12)
    a=circle(64)
    s,c=sin(a),cos(a)
    t=np.linspace(0,1,9)[:,None]
    # A rounded opening at the temples eases into a box with four bound corners.
    ease=1-(1-t)**3
    k=(abs(s)**12+abs(c)**12)**(-1/12)
    size=1+ease*(k-1)
    x=(9.35+.64*t)*size*s
    y=49.72+.8*c*(1-t)+14.25*t+.18*cos(4*a)*t
    z=-.35-(11.32+.21*t)*size*c
    shell=xyz(x,y,z)
    hat.grid(shell,'crown',reverse=True)
    for j in (0,8,24,40,56):
        hat.pipe(shell[:,j],.158)
    hat.grid(shell[-1:]+xyz(.06*s,-np.array([.56,.08])[:,None],-.06*c),'silk',reverse=True)
    hat.pipe(shell[-1],.157)
    return hat


def bokgeon():
    hat=Hat()
    # Fold a black silk kerchief into a peaked front and rounded back.
    a=circle(64)
    s,c=sin(a),cos(a)
    def hood(t):
        peak=np.maximum(0,c)**2
        pleat=exp(-((abs(a)-.165)/.085)**2)-.56*exp(-(a/.056)**2)
        waves=(.14*sin(10*a+.3)+.085*cos(16*a+.6)+.085*sin(4*a+17*t))*(1-peak)*min(1,t*5)
        k=1-.995*t**5.7
        x=(9.37+.52*sin(t*pi)+waves)*s*k
        y=49.44+.78*c*(1-t)+t*(13.92+1.72*peak*(1-t**9))
        z=-.36-(11.38+.68*sin(t*pi)+waves+.68*pleat*(1-t)*min(1,t*6))*c*k
        return xyz(x,y,z)
    crown=np.stack([hood(t) for t in np.linspace(0,1,20)])
    hat.grid(crown,'crown')
    band=crown[:4]+xyz(.135*s,0,-.135*c)
    hat.grid(band,'silk')
    hat.pipe(band[0],.109)
    hat.pipe(band[-1],.067)
    for i in (0,32):
        hat.pipe(crown[3:,i],.086,'silk')
    # A raised knife pleat folds toward each side of the forehead.
    for sign in (-1,1):
        p=crown[3:17,32:35].copy()
        p[:,:,0]*=sign
        p[:,:,2]-=np.array([.11,.08,.14])
        p[:,1,2]-=.48
        hat.grid(p,'silk',flip=sign<0,reverse=True)
        hat.pipe(p[:,2],.077,'silk')
    # Rear leaf of the folded cloth. Fan the lower edge over the collar.
    u=np.linspace(-1,1,19)
    v=np.linspace(0,1,20)[:,None]
    x=u*(8.31+1.12*sin(pi*v)+.86*v)+.56*v
    y=54.58-28.7*v+.44*sin(6*u+2*v)*v**3
    z=(11.58+6.84*v-3.76*u**2*(1-v)**3-.67*u**2+
       (.32+.42*v)*sin(3.8*pi*u+v)+.26*cos(2*pi*u-3*v))
    tail=xyz(x,y,z)
    for i in range(4):
        tail[i]=crown[8-i,np.arange(9,-10,-1)%64] + xyz(0,0,.03+.24*i)
    tail[4]=.45*tail[3]+.55*tail[5]
    hat.grid(tail,'crown',reverse=True)
    hat.pipe(tail[0],.097,'silk')
    for i in (0,-1):
        hat.pipe(tail[:,i],.105,'silk')
    hat.pipe(tail[-1],.118,'silk')
    # The two ties wind around the temples, meet at the nape, and trail
    # over the back leaf. A shallow twist creates a broken specular line.
    for sign in (-1,1):
        q=np.linspace(0,1,33)
        a1=1.24+(pi-1.24)*q
        # Keep the ties outside the folds at the two corners of the leaf.
        bend=sin(pi*np.clip((q-.35)/.65,0,1))
        x1=sign*((9.77+.48*sin(pi*q))*sin(a1)+2.07*bend**2)
        z1=-.34-(11.73+2.44*q**2)*cos(a1)+1.62*bend**2
        centre=xyz(x1,50.9-.75*q+.24*sin(2*pi*q),z1)
        edge=xyz(.19*sign*sin(a1),.82+.16*cos(TAU*q),-.2*cos(a1))
        hat.grid(np.stack((centre-edge,centre+edge)),'silk',flip=sign<0,reverse=True)
        hat.pipe(centre-edge,.084)
        hat.pipe(centre+edge,.084)
        t=np.linspace(0,1,14)
        path=xyz(sign*(.14+2.5*sin(2.6*t)+.85*t),50.7-(12.6+sign*2.4)*t,
                 14.18+2.35*t+.32*sin(pi*t))
        off=xyz(.86*sin(1.4+1.5*t),.21*sin(8*t),.44*cos(t*3+sign))
        hat.grid(np.stack([path-off,path+off],axis=1),'silk',reverse=True)
        hat.pipe(path+off,.072)
        hat.pipe(path-off,.072)
    phi=np.linspace(-1.52,1.52,7)[:,None]
    theta=circle(12)
    knot=xyz(1.38*cos(phi)*sin(theta),50.3+1.13*sin(phi),14.1-.94*cos(theta)*cos(phi))
    hat.grid(knot,'silk')
    return hat


def tailored(p, code, lining):
    """Seat the hat over the forehead and temples with space for cap1 hair."""
    x,y,z=p.T
    q=p.copy()
    # The wider part of the head is above the outer brows. Remaining close
    # to the head requires a little more clearance here than at the centre.
    cos_a=-(z+.38)/11.2
    a=np.arctan2(abs(x)/9.28,cos_a)
    brow=exp(-((a-.52)/.39)**2)
    nape=exp(-((a-2.12)/.52)**2)
    sx=.982+.008*nape
    sz=.947+.075*brow+.072*nape+.021*exp(-((a-pi)/.51)**2)
    if code==10:
        sx-=.021
        sz-=.016
    h=y-49.24-.8*np.clip(cos_a,-1,1)
    if code==9:
        # Keep the outer pair of raised wings and the folded inner crown.
        fx,fz,fy=.862,.918,.914
    elif code==11:
        fx,fz,fy=.917,.931,.94
    else:
        # Draw the full kerchief inward over the hair; do not pull the
        # hanging silk into the neck or the back of the robe.
        fx,fz,fy=.877,.856,.876
    mix=np.clip((h-2.65)/7.65,0,1) if code!=10 else np.clip((h-1.1)/6.5,0,1)
    mix=mix*mix*(3-2*mix)
    if code==11:
        # Keep the four upright walls of the banggeon nearly straight.
        mix=np.clip((h-.9)/13.2,0,1)
    # Slacken the top seam of the soft kerchief very slightly above the skull.
    margin=.31*np.clip((y-58)/2,0,1) if code==10 else 0.
    q[:,0]=x*(sx+(fx-sx)*mix)
    q[:,2]=-.5+(z+.38)*(sz+(fz-sz)*mix)
    q[:,1]=y-.5+h*(fy-1)*mix+margin
    if code!=10:
        # Transform the lining very little above the temples.
        i=slice(0,lining)
        f=np.clip((h[i]-.1)/2.8,0,1)
        s=np.interp(h[i],[0,3,5,7,9,11,14],[1,.983,.975,.97,.952,.935,.933])
        s+=.025*nape[i]-.02*exp(-((a[i]-pi)/.49)**2)
        q[i,0]+=f*(p[i,0]*s-q[i,0])
        q[i,1]+=f*(p[i,1]-q[i,1]-.9*np.clip((h[i]-9)/5,0,1))
        q[i,2]+=f*(p[i,2]*s-q[i,2])
    if code==10:
        rest=np.clip((49-y)/5,0,1)
        q[:,2]+=(z-q[:,2])*rest
        q[:,1]+=(y-q[:,1])*rest
    return q


def export(code,hat,maps=True):
    shader='portrait_attachment' if code==10 else 'portrait_attachment_alpha_to_coverage'
    p,tri,uv=hat.arrays()
    p=tailored(p,code,hat.lining)
    save_hat(HATS/f'{code:02}', code, p, tri, uv, shader, textures(code) if maps else None)


def save_hat(out, code, p, tri, uv, shader='portrait_attachment', maps=None):
    """Write a fitted head-space mesh and its optional texture maps."""
    name=f'male_headgear_korean_eafp_{code:02}'
    out.mkdir(parents=True,exist_ok=True)
    n,ta=basis(p,tri,uv)
    # Reuse the mod's existing 61-bone head rig without copying the old hat.
    template=(HATS/'07/male_headgear_korean_eafp_07.mesh').read_bytes()
    rig=template[template.index(b'[[[skeleton\0'):]
    bone=rig.index(b'[[[[bn_h_skull\0')
    idx=attribute(rig[bone:], b'ix',1)[0,0]
    assert idx==29
    data=bytearray(b'@@b@'+_field('pdxasset',[1,0],'i')+b'[object\0[['+name.encode()+b'Shape\0[[[mesh\0')
    for key,values in [('p',p),('n',n),('ta',ta),('u0',uv)]:
        data+=_field(key,values)
    lo,hi=p.min(0),p.max(0)
    mid=(lo+hi)/2
    data+=_field('tri',tri,'i')+_field('boundingsphere',np.r_[mid,np.linalg.norm(p-mid,axis=1).max()+.01])
    data+=b'[[[[aabb\0'+_field('min',lo)+_field('max',hi)
    data+=b'[[[[material\0'+_field('shader',shader,'s')
    layers=('diffuse','normal','properties')
    for key,suffix in zip(('diff','n','spec'),layers):
        data+=_field(key,f'{name}_{suffix}.dds','s')
    data+=b'[[[[skin\0'+_field('bones',[4],'i')
    joints=np.tile([idx,-1,-1,-1],(len(p),1))
    weights=np.tile([1.,0.,0.,0.],(len(p),1))
    if code==10:
        # The tip of the kerchief hangs over the spine. Ease its rotation
        # toward head_root (the thoracic attachment), retaining some swing.
        root=rig.index(b'[[[[head_root\0')
        t=np.clip((48-p[:,1])/18,0,1)
        blend=.88*t*t*(3-2*t)
        joints[blend>0,1]=attribute(rig[root:], b'ix',1)[0,0]
        weights[:,0]=1-blend
        weights[:,1]=blend
    data+=_field('ix',joints,'i')+_field('w',weights)+rig
    (out/(name+'.mesh')).write_bytes(data)
    asset=f'''pdxmesh = {{
    name = "{name}_mesh"
    file = "{name}.mesh"
    meshsettings = {{
        name = "{name}Shape"
        index = 0
        texture_diffuse = "{name}_diffuse.dds"
        texture_normal = "{name}_normal.dds"
        texture_specular = "{name}_properties.dds"
        shader = "{shader}"
        shader_file = "gfx/FX/jomini/portrait.shader"
    }}
}}

entity = {{
    name = "{name}_entity"
    pdxmesh = "{name}_mesh"
}}
'''
    (out/(name+'.asset')).write_bytes(asset.replace('    ','\t').replace('\n','\r\n').encode('utf-8-sig'))
    if maps is not None:
        for suffix,pixels in zip(layers,maps):
            save_dds(out/f'{name}_{suffix}.dds',pixels)
    print(name,len(p),'vertices,',len(tri),'triangles, extent (cm)',(hi-lo).round(2))


if __name__=='__main__':
    for key,builder in enumerate((jeongjagwan,bokgeon,banggeon),9):
        export(key,builder())
