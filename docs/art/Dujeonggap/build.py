"""Tailor the Moscow 9586 I style of Joseon studded armour in portrait space (cm).
Run build.py --out <new directory> for a trial build without replacing game files.
"""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from numpy import sin, cos, pi

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/'Daewonsu/coat'), str(HERE.parent/'Daewonsu')]
from rig import attribute, OUTFITS, REFERENCE, SHAPES, rig
from outfit_io import save_mesh, save_dds, unit
from poses import bone_names
from assemble import pack
from textile import map_uv

NAME = 'male_outfit_korean_dujeonggap'
SOURCE = OUTFITS/'gugunbok/male_outfit_korean_gugunbok.mesh'
PATTERN_REV = 'a3444b5bfd97cce565c3c3b4d46dfa6061baf7bc'
NB = len(bone_names(REFERENCE))


def original_pattern(folder):
    """Read the exact dongdari panels without touching the working Gugunbok."""
    repo = HERE.parents[2]
    pattern = folder/SOURCE.name
    for suffix in ['', *('_bs_'+k for k in SHAPES)]:
        name = SOURCE.stem+suffix+'.mesh'
        path = (SOURCE.parent/name).relative_to(repo).as_posix()
        data = subprocess.check_output(['git', 'cat-file', 'blob', PATTERN_REV+':'+path], cwd=repo)
        (folder/name).write_bytes(data)
    return pattern


def xyz(*values):
    return np.stack(np.broadcast_arrays(*values), axis=-1)


def ramp(x):
    u = np.clip(x, 0., 1.)
    return u*u*(3-2*u)


def fields(indices, weights, delta):
    a = np.zeros((len(indices), NB))
    rows, cols = np.nonzero(weights)
    a[rows, indices[rows, cols]] = weights[rows, cols]
    return np.column_stack([a, *[delta[k] for k in SHAPES]])


def garment_skin(p):
    """Sample the robe and its six shape keys. Keep the coat's leg seam continuous."""
    x, y, z = p.T
    ix, w, d = rig(p)
    skirt = y < 93
    left = ramp(.5 + x[skirt]/38)
    thigh = ramp((y[skirt]-34)/24)
    waist = ramp((y[skirt]-71)/22)
    ix[skirt] = xyz(51, 56, np.where(waist > 0, 0, 52), np.where(waist > 0, 0, 57))
    w[skirt] = xyz(left*thigh*(1-waist), (1-left)*thigh*(1-waist),
                   np.where(waist > 0, waist, left*(1-thigh)), (1-left)*(1-thigh))
    for v in d.values():
        v[skirt] *= ramp((y[skirt]-53)/40)[:, None]
    return fields(ix, w, d)


class Tailor:
    def __init__(self):
        self.geom = []
        self.faces = []
        self.uv = []
        self.skin = []
        self.count = 0

    def add(self, p, faces, uv, skin):
        points = p.reshape(-1, 3)
        self.geom.append(points)
        self.faces.append(faces + self.count)
        self.uv.append(uv.reshape(-1, 2))
        self.skin.append(np.broadcast_to(skin, (*p.shape[:-1], NB+18)).reshape(len(points), -1))
        self.count += len(points)

    def grid(self, p, cloth, skin, flip=False, tex=None):
        h, w = p.shape[:2]
        i = np.arange(w*(h-1)).reshape(-1,w)[:, :-1].reshape(-1,1)
        faces = (i+[0,1,w,1,w+1,w]).reshape(-1,3)
        if tex is None:
            tex = np.meshgrid(np.linspace(0,1,w), np.linspace(0,1,h))
        self.add(p, faces[:, ::-1] if flip else faces, map_uv(cloth,*tex), skin)

    def undercoat(self, source):
        # Retain the EAFP dongdari, turned cuffs, collar, leggings and shoes.
        # Strip the sleeveless vest, its knot, hanging purse and sash as units.
        raw = source.read_bytes()
        p, t, uv, ix, w = [attribute(raw, k, size) for k, size in
                            [(b'p',3),(b'tri',3),(b'u0',2),(b'ix',4),(b'w',4)]]
        if len(p) != 19846 or bone_names(source) != bone_names(REFERENCE):
            raise ValueError('Gugunbok pattern or bone order changed. Recheck panel boundaries.')
        keep = np.zeros(len(p), bool)
        tex = np.empty_like(uv)
        for start, end, cloth in [
                (0,1552,'indigo'),(1552,3104,'lining'),(3104,3631,'indigo'),
                (3631,4123,'ivory'),(4123,4357,'boot'),(5354,5894,'boot'),
                (5894,6161,'sole'),(6161,6275,'leather'),(13151,13601,'boot'),
                (13601,13832,'leather'),(14600,15888,'russet'),(15888,16118,'cuff'),
                (16118,17406,'linen'),(17406,18526,'russet'),(18526,18726,'cuff'),
                (18726,19846,'linen')]:
            island = uv[start:end]
            flat = (island-island.min(0))/np.maximum(np.ptp(island, axis=0), .001)
            tex[start:end] = map_uv(cloth, *flat.T)
            keep[start:end] = True
        assert np.array_equal(keep[t].any(1), keep[t].all(1))
        faces = (keep.cumsum()-1)[t[keep[t].all(1)]]
        delta = {}
        for key in SHAPES:
            shape = source.with_name(source.stem+'_bs_'+key+'.mesh').read_bytes()
            delta[key] = attribute(shape, b'p', 3)[keep]-p[keep]
        # Tuck the inner robe beneath the armour's back armhole. The longer
        # white neck facing ends under the edge of the outer collar.
        p = p.copy()
        x,y,z = p[:3104].T
        z -= 1.35*ramp((z-2)/4)*np.exp(-((abs(x)-18)/4.8)**2-((y-135)/6.2)**2)
        x *= 1+.128*ramp((50-y)/15)
        z *= 1+.024*ramp((50-y)/15)
        # Give both layers room over the calf and the high boot shaft.
        # Keep the central vent flat and taper back under the outer skirt.
        calf = ramp((55-y)/13)*ramp((abs(x)-3)/9)
        z += 2.55*calf*ramp(z/7)
        # Ease the inward return of the side pleats, leaving the outer
        # folds at their original width near the front.
        tuck = ramp((z+9)/6)*ramp((10-z)/6)*ramp((abs(x)-11)/3)
        x += np.sign(x)*calf*tuck*np.maximum(0., .82*(22.7-abs(x)))
        neck = p[3631:4123]
        turn = ramp((uv[3631:4123,1]-.963)/.025)
        neck -= turn[:,None]*np.array([2.7,2.76,.1])
        # The overlapping blue fold lifts through the white facing when
        # both shoulders swing forward in idle4, idle6 and idle8.
        x,y,z = p[3104:3631].T
        z += .37*np.exp(-((x+2.4)/3.6)**2-((y-136.4)/3.1)**2)*ramp((-z-9)/3)
        self.add(p[keep], faces, tex[keep], fields(ix[keep], w[keep], delta))

    def export(self, folder):
        p, t, uv = np.vstack(self.geom), np.vstack(self.faces), np.vstack(self.uv)
        values = np.vstack(self.skin)
        weights = values[:, :NB]
        ix = np.argsort(-weights, axis=1)[:, :4]
        wt = np.take_along_axis(weights, ix, axis=1)
        wt[wt < 1.e-5] = 0
        ix[wt == 0] = -1
        wt /= wt.sum(axis=1, keepdims=True)
        delta = dict(zip(SHAPES, np.split(values[:, NB:], len(SHAPES), axis=1)))
        print(NAME, len(p), 'vertices,', len(t), 'triangles')
        save_mesh(folder, NAME, p, t, uv, ix, wt, delta)


class Panel:
    """Surface grid. Rows run towards the hem, columns follow the girth."""
    def __init__(self, tailor, p, flip, tile, skin=None, tex=None):
        self.p, self.flip = p, flip
        self.n = unit(np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0)))
        if flip:
            self.n *= -1
        if skin is None:
            skin = garment_skin(p.reshape(-1, 3)).reshape(*p.shape[:2], -1)
        self.skin = skin
        tailor.grid(p, tile, skin, flip, tex)

    def edge(self, tailor, rows, material, width, rise):
        # A rounded, turned binding with the outer edge wrapped onto the facing.
        line, inner = rows
        p, n = self.p[line], self.n[line]
        across = unit(self.p[inner] - p)
        a = np.array([-.03, -.07, .02, .29, .68, .94, 1.02])
        b = np.array([-.52, .36, .8, 1., .97, .7, -.13])
        strip = p[:,None] + width*a[None,:,None]*across[:,None] + rise*b[None,:,None]*n[:,None]
        sk = self.skin[line][:,None]
        amount = np.minimum(width/np.linalg.norm(self.p[inner]-p,axis=1), 1.)
        blend = (amount[:,None]*a.clip(0,1))[...,None]
        key = sk + blend*(self.skin[inner][:,None]-sk)
        cross = np.cross(strip[0,4]-strip[0,2], strip[1,3]-strip[0,3])
        flip = cross@n[0] < 0
        tailor.grid(strip, material, key, flip)
        # Opaque lip facing the inside of the sleeve or slit.
        lip = np.stack((strip[:,0], p-.46*n + .5*width*across), 1)
        tailor.grid(lip, 'lining', sk, not flip)


# Horizontal cuts, including the easing at the armhole and some skirt flare.
# y, half span, front, back
CUT = np.array([
    (36,27.3,-18.2,16.9),(53,24.9,-16.7,15.1),(70,22.1,-15.7,14.2),
    (87,19.4,-14.7,12.2),(103,17.2,-14.5,10.1),(112,17.6,-14.8,9.7),
    (121,19.8,-15.4,10.3),(129,22.5,-16.5,11.7),(135,23.1,-15.6,11.7),
    (141,23.4,-13.7,10.5)
])


def section(a, y, ease=0.):
    rx, f, b = [np.interp(y, CUT[:,0], v) for v in CUT.T[1:]]
    s, c = sin(a), cos(a)
    power = 2.38+.22*ramp((y-117)/17)
    r = (abs(s)**power + abs(c)**power)**(-1/power)
    # Restrained vertical creases in the stiff padded shell, gathered at the sash.
    fold = (.13+.45*ramp((104-y)/53))*sin(11*a+.045*y+.31*cos(a*5))
    fold += .22*sin(16*a-.09*y)*ramp((88-y)/47)
    fold += .27*np.exp(-((y-112)/6)**2)*sin(15*a+.16*y)
    fold += .25*np.exp(-((y-124)/8)**2)*cos(7*a-.67*y)*abs(s)**2
    return xyz((rx*r+ease+fold)*s, y, (f+b)*.5-((b-f)*.5*r+ease+fold)*c)


def body(tailor, side, front):
    # Two matched fronts, two panels separated by a centre-back riding vent.
    u = np.linspace(0,1,21)
    y = np.r_[141.,139.,137.,135.,133.,131.,130.,129.,128.,126.,124.,
              np.arange(122.,94.,-2.),np.arange(94.,40.,-3.),40.,38.,36.][:,None]
    y = y+ramp((87.-y)/51.)*(1.92*u**2+.49*sin(9*u)+.56*cos(5*u))
    flare = ramp((94-y)/58)
    start = (.012+flare*.038 if front else flare*.054)
    if front:
        start = start + .363*np.sqrt(np.clip((y-128)/13,0,1))
    a = (1-u)*start + u*(pi/2+.06*ramp((y-91)/14)-.082*flare)
    theta = side*(a if front else pi-a)
    lower = section(theta, y)
    # Roll over the shoulder. The neckline ends meet exactly along the top seam.
    f = np.linspace(1,0,9)[:-1,None]
    phi = f*pi/2
    ridge = xyz(side*(9.15+13.65*u), 149.8-6.8*u**1.18, -2.52)
    cap = lower[0] + (ridge-lower[0])*sin(phi)[...,None]
    cap[:,:,2] = -2.52+(lower[0,:,2]+2.52)*cos(phi)
    if not front:
        cap[:,:,0] = side*(abs(lower[0,:,0])*(1-f**2)+abs(ridge[:,0])*f**2)
    cloth = np.vstack((cap,lower))
    # Tuck the neck facing under the chin strap at the extremes of head yaw.
    x,h,z = cloth.transpose(2,0,1)
    h -= 1.84*np.exp(-((abs(x)-9.4)/4.3)**2-((z+10.3)/4.2)**2)*ramp((h-138)/7)
    tex = (np.broadcast_to(u,cloth.shape[:2]),np.clip((150-cloth[:,:,1])/115,0,1))
    panel = Panel(tailor, cloth, (side < 0) == front, 'wool', tex=tex)
    # Blue facings around the neck and below the waist are visible through the vents.
    for sel in (np.s_[:19,:6], np.s_[28:,:]):
        tailor.grid(cloth[sel]-.18*panel.n[sel], 'lining', panel.skin[sel], not panel.flip)
    seam = 16 if front else 32
    panel.edge(tailor,(np.s_[seam:,0],np.s_[seam:,3]),'pile',4.05,.78)
    panel.edge(tailor,(np.s_[20:,-1],np.s_[20:,-4]),'pile',3.65,.69)
    panel.edge(tailor,(np.s_[-1,:],np.s_[-4,:]),'pile',4.45,.76)
    collar = 17 if front else 9
    panel.edge(tailor,(np.s_[:collar,0],np.s_[:collar,4]),'silk',2.45,.49)
    if front:
        # Wrap the under-robe across its own side slit. Its opening must not
        # coincide with that of the armour when the hips turn in idle3.
        a = side*(pi/2+np.linspace(-.57,.57,11))
        facing = section(a,np.linspace(100,36,27)[:,None],-1.55)
        key = garment_skin(facing.reshape(-1,3)).reshape(*facing.shape[:2],-1)
        tailor.grid(facing,'indigo',key,side<0)
    return panel


def sleeve(tailor, side):
    # A second, shorter sleeve over the existing wrist-length dongdari.
    # Station, height, depth, radius in the arm plane, radius in depth, tilt.
    stations = np.array([
        (12.6,133.2,-2.,11.6,9.6,0), (16.,132.8,-2.5,11.6,10.6,.14),
        (20.1,131.2,-2.5,11.6,11.8,.30), (23.6,128.3,-2.,10.9,11.7,.49),
        (27.8,124.9,-1.15,10.5,10.9,.69), (31.2,121.1,.16,11.1,10.7,.86),
        (33.75,117.6,.62,11.55,11.35,.88)
    ])
    v = np.linspace(0,6,17)[:,None]
    x,y,z,r,s,angle = [np.interp(v,np.arange(7),a) for a in stations.T]
    a = np.linspace(-pi*.5,1.5*pi,37)
    fold = .28*sin(5*a+.36*v) + .15*cos(9*a-.29*v)
    bend = .39*sin(a*3+.65)*ramp(v/3)
    p = xyz(side*(x+sin(angle)*cos(a)*(r+fold)+bend), y+cos(angle)*cos(a)*(r+fold),
            z+(s+fold)*sin(a))
    p[:,:,2] += .75*ramp((p[:,:,2]-2)/4)*np.exp(-((x-20)/4.8)**2)
    p[:,-1] = p[:,0]
    skin = garment_skin(p.reshape(-1,3)).reshape(*p.shape[:2],-1)
    # Keep a round mouth despite forearm twist.
    fix = ramp((v-.35)/3.6)[...,None]
    skin[:,:,:NB] *= 1-fix
    elbow = .29*ramp((v-4)/2)
    skin[:,:,25 if side>0 else 48] += (1-elbow)*fix[:,:,0]
    skin[:,:,5 if side>0 else 28] += elbow*fix[:,:,0]
    panel = Panel(tailor,p,side < 0,'arm',skin)
    panel.edge(tailor,(np.s_[-1,:],np.s_[-4,:]),'pile',3.5,.73)
    inside = p-.35*panel.n
    tailor.grid(inside,'lining',skin,not panel.flip)
    return panel


def girdle(tailor):
    a = np.linspace(-pi,pi,65)
    t = np.linspace(0,1,13)[:,None]
    y = 113.2-9.9*t + .77*sin(2*a+.48)+1.3*sin(a)-.72*cos(a+t)
    tuck = .19*sin(5*pi*t+.9*cos(2*a))+.15*sin(11*t+3*a)
    p = section(a,y,1.22+tuck+.32*sin(pi*t))
    band = Panel(tailor,p,False,'satin')
    # The loose top edge exposes the reverse of the sash from above.
    # Match every fold and weight so culling cannot reveal the background.
    tailor.grid(p-.12*band.n, 'satin', band.skin, True)
    for j, k in [(0,1),(-1,-2)]:
        band.edge(tailor,(np.s_[j,:],np.s_[k,:]),'braid',.49,.32)
    return band


def make(folder, source, plain):
    suit = Tailor()
    if source:
        suit.undercoat(source)
    panels = {(side,front):body(suit,side,front) for side in [-1,1] for front in [False,True]}
    sleeves = {side:sleeve(suit,side) for side in [-1,1]}
    belt = girdle(suit)
    if not plain:
        from fittings import decorate
        decorate(suit,panels,sleeves,belt)
    suit.export(folder)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out', type=Path, default=OUTFITS/'dujeonggap')
    cli.add_argument('--source', type=Path, help='Folder of Gugunbok meshes (defaults to Git revision a3444b5b)')
    cli.add_argument('--shell', action='store_true', help='Only the armour for outline comparison')
    cli.add_argument('--plain', action='store_true', help='Undecorated silhouette for fitting')
    cli.add_argument('--mesh-only', action='store_true')
    cli.add_argument('--glb', type=Path)
    args = cli.parse_args()
    if args.shell or args.source:
        make(args.out, None if args.shell else args.source/SOURCE.name, args.plain)
    else:
        with TemporaryDirectory(prefix='Dujeonggap-') as staging:
            try:
                pattern = original_pattern(Path(staging))
            except (FileNotFoundError, subprocess.CalledProcessError):
                cli.error('Cannot read Gugunbok from Git. Supply the a3444b5b mesh folder with --source.')
            make(args.out, pattern, args.plain)
    if not args.mesh_only:
        from textile import atlas
        for key, image in atlas():
            save_dds(args.out/(NAME+'_'+key+'.dds'),image)
    if args.glb:
        pack(args.glb, parts={'coat':args.out/NAME})
