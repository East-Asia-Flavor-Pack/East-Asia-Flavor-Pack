"""Build the Joseon official's dallyeong from the EAFP robe pattern and original trim."""
import argparse
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from numpy import cos, pi, sin

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / 'Seonbi'), str(HERE.parent / 'Seonbi/robes')]
from robes.build import Robe, ramp, soft, tuck, xyz
from outfit_io import save_mesh, save_dds, unit
from rig import OUTFITS, attribute
import brocade

STEM = 'male_outfit_korean_dallyeong'
DEST = OUTFITS / 'dallyeong'
SOURCE = '3bc702d320cd4b8ebc15c9fbbd2a02979dfa6ed4'


def original(folder, suffix, digest):
    name = STEM + suffix
    if folder:
        data = (folder / name).read_bytes()
    else:
        path = (DEST / name).relative_to(ROOT).as_posix()
        data = subprocess.check_output(['git', 'show', SOURCE + ':' + path], cwd=ROOT)
    if sha256(data).hexdigest() != digest:
        raise ValueError(f'Expected {name} from {SOURCE}')
    return data


class Dallyeong(Robe):
    ARM_COLS = 21

    def __init__(self, source):
        super().__init__('dopo')
        self.style = 'dallyeong'
        self.hem = 13.
        self.original = source

    def grid(self, coords, tile, flip=False, tex=None, skin='robe', sample=None):
        # Retain matching edge loops on adjacent pieces. Extra rows at the
        # shoulders, elbows and cuffs carry more of the deformation.
        p = np.asarray(coords)
        h, w = p.shape[:2]
        rows, cols = np.arange(h), np.arange(w)
        if skin == 'arm':
            cols = cols[::2]
            assert len(cols) == self.ARM_COLS
            if tile == 'sleeve':
                rows = np.r_[rows[:8], rows[9:17:2], rows[17:26], rows[27:-4:2], rows[-4:]]
        elif w == 97:  # body and turnbacks of the shared robe pattern
            cols = cols[::2]
            if tile == 'robe':
                rows = np.r_[rows[:8], rows[9:37:2], rows[38:-4:3], rows[-4:]]
        elif h == 55:  # overlap and piping
            rows = rows[::3]
        idx = np.ix_(rows, cols)
        if tex is not None:
            tex = [plane[idx] for plane in np.broadcast_arrays(*tex)]
        if sample is not None:
            sample = np.asarray(sample)[idx]
        super().grid(p[idx], tile, flip, tex, skin, sample)

    def fit_panels(self, cloth):
        p = super().fit_panels(cloth)
        x, y, z = p.T
        # Retain the scholar's shoulder slope. Ease the waist out to the
        # official's belt and let the long panels hang clear of both boots.
        h = [12, 52, 78, 94, 101, 110, 116, 125, 136, 145]
        x *= np.interp(y, h, [1.19, 1.17, 1.10, 1.1, 1.13, 1.14, 1.13, 1.05, 1., 1.])
        front = np.interp(y, h, [1.56, 1.63, 1.5, 1.26, 1.19, 1.19, 1.19, 1.23, 1.06, 1.])
        back = np.interp(y, h, [1.10, 1.10, 1., .99, 1.04, 1.04, 1.06, 1.06, 1., 1.])
        z *= front + (back-front)*ramp((z+8.)/12.)
        return p

    def drape(self, a, y):
        # The badges and the stiffened belt suppress the small gathers.
        flat = ramp((y-104.)/6.) * ramp((139.-y)/6.) * ramp((abs(cos(a))-.55)/.2)
        ease = 1. - .18*ramp((94.-y)/45.)
        return super().drape(a, y) * (1.-.84*flat) * (1.-.78*soft(y-105.,4.)) * ease

    def torso(self):
        super().torso()
        # Paired side gores fold back towards the rear seam below the belt.
        t = np.linspace(0, 1, 20)[:, None]
        u = np.linspace(0, 1, 9)
        for side in (-1, 1):
            a = side * (1.42 + .09*t + u*(.95-.07*t))
            h = 105.4 - t*(105.4-self.hem-1.1-.43*cos(u*7.))
            flap = self.section(a, h, .52+.23*t+.20*cos(u*4*pi))
            self.grid(flap, 'robe', side < 0, tex=(a/(2*pi)+.5, (148-h)/135))
            for j in (0, -1):
                lip = flap[:, j]
                self.grid([lip, lip*[.91, 1., .91]], 'facing', (side < 0) ^ (j == -1))
            self.grid([flap[-1], flap[-1]*[.92, 1., .92]], 'lining', side < 0)

    def seat_collar(self, ring, v):
        # The shoulder slopes in two directions. Project the outer seam
        # onto the actual torso triangles from an interior point, then let
        # the correction taper away at the inner standing edge.
        origin = np.array([0., 133., -2.])
        tri = self.pts[0][self.faces[0]]-origin
        tri = tri[(tri[:, :, 1].max(1) > 0.) & (abs(np.linalg.det(tri)) > 1e-7)]
        rays = ring[-1]-origin
        coeff = rays @ np.linalg.inv(tri)
        # Homogeneous barycentric coordinates give positive intersections.
        inv_dist = np.where(coeff.min(2) >= -1e-8, coeff.sum(2), 0.).max(0)
        if not np.all(inv_dist > 0.):
            raise ValueError('Open shoulder below collar')
        offset = 1./inv_dist - 1. + .32 / np.linalg.norm(rays, axis=1)
        ring += (v**1.7 * offset)[:, :, None]*rays
        return origin + (1./inv_dist - .059)[:, None]*rays

    def collar(self):
        # Two overlapping white strips inside the round green facing.
        a = np.linspace(0, pi/2, 10)
        v = np.linspace(0., 1., 5)
        for side in (-1, 1):
            inner = xyz(7.1*sin(a), 151.15-.46*sin(a), -2.35+6.96*cos(a))
            outer = xyz(10.5*sin(a), 146.5+.36*sin(a), -2.35+8.37*cos(a))
            # Front edges of the inner shirt cross beneath the round facing.
            inner = np.vstack((inner, [[6.9,150.,-5.6],[6.21,148.4,-8.21],[4.3,146.8,-9.58],
                                       [1.9,145.1,-10.53],[-1.1,143.,-11.8],[-4.,140.,-13.75]]))
            outer = np.vstack((outer, [[10.46,145.6,-6.5],[9.78,143.5,-8.62],[8.51,141.,-11.44],
                                       [6.41,140.3,-12.51],[3.3,139.7,-13.18],[.37,139.2,-14.]]))
            strip = inner[:, None] + v[None, :, None]*(outer-inner)[:, None]
            strip[:, :, 0] *= side
            x, y, z = strip[-5:].transpose(2, 0, 1)
            contact = self.front(x, np.minimum(y, 146.), .32+.12*side+.08*sin(pi*v))
            z += ramp((148.4-y)/3.2)*(contact[:, :, 2]-z)
            z += .62*v**2*ramp((abs(x)-1.8)/2.7)
            self.grid(strip, 'snow', side < 0)
            self.grid([strip[:, 0], strip[:, 0]*[.92, 1., .93]-[0, 1.5, 0]], 'snow', side < 0)
        a = np.linspace(-pi, pi, 49)
        v = np.linspace(0, 1, 6)[:, None]
        front = ramp(cos(a))
        x = (9.12 + 4.27*v)*sin(a)
        y = 149.49-3.77*v - (8.55-.28*v)*front**1.81 + .16*sin(pi*v)
        y += v*1.77*soft(cos(a)-.18, .53)
        z = -2.48 - (8.1+v*(1.1+1.6*front))*cos(a)
        contact = self.front(x, np.minimum(y, 146.), .83-.34*v+.1*sin(pi*v))
        z += ramp((front-.08)/.54)**1.35 * (contact[:, :, 2]-z)
        ring = xyz(x, y, z)
        turned = self.seat_collar(ring, v)
        self.grid(ring, 'collar')
        self.grid([ring[0]*[.94, 1., .94]-[0, .8, 0], ring[0]], 'lining')
        self.grid([ring[-1], turned], 'collar')
        # Fasten the right lapel beside the breast badge.
        t = np.linspace(0, 1, 13)
        path = self.front(-8.35-6.45*t, 142.-11.*t, .24-.4*soft(t,.16))
        self.tube(path, .16, 'collar', 5)
        for sign in (-1, 1):
            line = xyz(-14.35+sign*(.68+.31*sin(5*t)), 131.-t*(14.5+1.7*sign), 0.)
            face = self.ribbon(line[:, :2], 1.72+.16*t, 'tie', .62+.61*soft(t, .25))
            # The free ends show from behind in idle5. Continue the shared
            # pattern's turned bottom edge around the sides and underside.
            reverse = face + [0., .06, .175]
            self.grid(reverse, 'tie', True)
            for j in (0, -1):
                self.grid([face[:, j], reverse[:, j]], 'facing', j == -1)
            self.grid([face[0], reverse[0]], 'facing', True)
        angle = np.linspace(0., 2*pi, 17)
        self.tube(self.front(-13.2+2.7*cos(angle), 131.2+.83*sin(angle), 1.26), .59, 'tie', 6)
        self.bead(self.front(-14.35, 131.2, 1.77), [1.12, 1.42, .8], 'collar')

    def badge(self, back):
        u, v = np.meshgrid(np.linspace(-1, 1, 13), np.linspace(0, 1, 12))
        y = 133.5 + 1.25*back - v*23.7 + .32*u*u
        width, _, _, n = self.dimensions(y)
        s = u*12.68/width
        a = np.arctan2(s, (1.-abs(s)**n)**(1./n))
        patch = self.section(a + pi*back, y, .39 + .12*sin(pi*v))
        self.grid(patch, 'tie')
        self.uv[-1] = brocade.badge_uv(u, v, back).reshape(-1, 2)
        for j in (0, -1):
            edge = patch[j]
            self.grid([edge, edge*[.96, 1., .94]], 'facing', j == 0)
            edge = patch[:, j]
            self.grid([edge, edge*[.96, 1., .94]], 'facing', j == -1)

    def trim(self, start, stop, tag):
        faces = attribute(self.original, b'tri', 3)
        inside = (faces >= start) & (faces < stop)
        assert np.array_equal(inside.any(1), inside.all(1))
        p = attribute(self.original, b'p', 3)[start:stop].astype(float)
        uv = attribute(self.original, b'u0', 2)[start:stop]
        self.faces.append(self.count + faces[inside.all(1)] - start)
        self.pts.append(p)
        self.uv.append(brocade.trim_uv(uv))
        self.skin.append((tag, p))
        self.count += len(p)
        return p

    def band(self):
        self.badge(False)
        self.badge(True)
        p = self.trim(6529, 10270, 'robe')
        x, y, z = p.T
        # Transfer the old oval belt and its gilt plaques together, keeping
        # the relief measured from the outer surface of the leather.
        angle = np.arctan2(x/22.7, -(z+3.65)/17.3)
        relief = (np.hypot(x/22.7, (z+3.65)/17.3)-1.)*18.
        belt = self.section(angle, np.full(len(p), 105.4), 1.48 + relief)
        belt[:, 1] = 105.4 + (y-100.1)*.95
        p[:] = belt

    def shoes(self, side):
        start = 5569 if side < 0 else 6049
        self.trim(start, start+480, 'leg')

    def sleeve(self, side):
        # Flare the outer panels around the fitted white cuff. Sample skin
        # weights on the original inner sleeve to keep the fold on the arm.
        start = len(self.pts)
        super().sleeve(side)
        axis = unit(np.array([side*.591, -.687, -.273]))
        wrist = np.array([side*49.07, 99.28, -6.14])
        for i in range(start, start+3):
            panel = self.pts[i]
            sample = self.skin[i][1].reshape(-1, self.ARM_COLS, 3)
            center = sample[:, :-1].mean(axis=1, keepdims=True)
            s = (center-wrist) @ axis
            a = np.linspace(-pi, pi, sample.shape[1])
            radial = panel.reshape(sample.shape)-center
            radial -= (radial @ axis)[:, :, None]*axis
            gather = tuck(s+28.-4.2*sin(a), 2.) + .83*tuck(s+20.+4.*cos(2*a), 1.81)
            gather += .73*tuck(s+10.4+4.6*sin(a-.48), 1.94)*(.52-.48*sin(a))
            gain = .19*soft(s+25., 14.) + .47*ramp((s+24.)/23.)**1.44 + .155*gather
            length = (5.6+.65*cos(2*a+.45))*ramp((s+20.)/20.)**1.28
            if i == start+2:
                gain[-1] = length[-1] = 0.
            surface = panel.reshape(sample.shape)
            surface += gain[:, :, None]*radial + length[:, :, None]*axis
            # Blend the sleeve head into the shoulder slope.
            panel[:, 0] -= side*.17*soft(panel[:, 1]-141., 3.5)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, help='Original attachment directory from ' + SOURCE)
    parser.add_argument('--output', type=Path, default=DEST)
    parser.add_argument('--mesh-only', action='store_true')
    args = parser.parse_args()
    src = original(args.source, '.mesh', '9a49c29de82747c1276e0fc53eeff9f95d06357423e77225c92499e3b2e8e9fe')
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        parts = Dallyeong(src).build()
        print(len(parts[0]), 'vertices,', len(parts[1]), 'triangles')
        save_mesh(work, STEM, *parts)
        if not args.mesh_only:
            silk = original(args.source, '_diffuse.dds', 'f0fab05121df7e910acf5234740282d82f86ab56bcce97e329a2b2b8896e22b1')
            for suffix, pixels in zip(('diffuse', 'normal', 'properties'), brocade.atlas(silk)):
                save_dds(work / (STEM + '_' + suffix + '.dds'), pixels)
        args.output.mkdir(parents=True, exist_ok=True)
        for path in work.iterdir():
            if path.suffix != '.asset':
                shutil.copyfile(path, args.output / path.name)
        if args.output.resolve() != DEST.resolve():
            shutil.copyfile(DEST / (STEM+'.asset'), args.output / (STEM+'.asset'))
