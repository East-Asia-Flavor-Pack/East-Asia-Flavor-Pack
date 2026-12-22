"""Model the dress sash, its paired gold knots, the ceremonial sword and sword knot.

Coordinates are in centimetres, Y up, negative Z front. The left hip is +X.
The hilt and the scabbard share one rigid transform. Only the textile parts
follow the coat's local deformations. No third-party geometry or maps needed.
"""
import sys
from math import pi, sin, cos
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "coat"))
from form import torso, tailor
from outfit_io import save_dds, save_parts
from rig import rig, OUTFITS

NAME = "male_outfit_korean_daewonsu_belt"
OUT = OUTFITS / "daewonsu_belt"
TAU = 2*pi
GOLD, TWIST, WEAVE, FRINGE, SILVER, GRIP, STRIPES, SCABBARD = range(8)


def atlas():
    """Two columns, four rows of die-cut metal and woven fabric details."""
    diff = np.full((512, 512, 4), 255, np.uint8)
    norm = np.zeros_like(diff)
    prop = np.zeros_like(diff)
    rng = np.random.default_rng(1903)
    y, x = np.mgrid[0:128, 0:256]
    u, v = (x-4)/247, (y-4)/119
    for tile, (base, mat) in enumerate([
        ((200, 157, 84), (0, 111, 232, 94)),
        ((195, 153, 80), (0, 98, 164, 118)),
        ((182, 143, 71), (0, 93, 151, 129)),
        ((203, 163, 86), (0, 91, 124, 141)),
        ((197, 201, 205), (0, 112, 220, 56)),
        ((72, 61, 50), (0, 75, 8, 148)),
        ((157, 31, 28), (0, 66, 0, 170)),
        ((147, 152, 160), (0, 109, 223, 71))
    ]):
        sx, sy = (tile % 2)*256, (tile//2)*128
        area = np.s_[sy:sy+128, sx:sx+256]
        rgb = np.broadcast_to(base, (128,256,3)).astype(float).copy()
        prop[area] = mat
        noise = rng.normal(0, .014, u.shape)
        rough = np.full_like(u, mat[3])
        h = noise
        if tile == STRIPES:
            # Gilt thread in three raised bands, recessed pick lines and two sewn hems.
            lane = np.clip(np.rint((v*8-1.5)/2),0,2)*2+1.5
            d = np.abs(v*8-lane)
            gold = d < .5
            rib = np.cos(TAU*(57*u+.035*np.sin(10*TAU*v)))
            twill = np.cos(TAU*(36*u-23*v))
            edge = np.exp(-((d-.52)/.051)**2)
            hem = np.exp(-((np.minimum(v,1-v)-.045)/.01)**2)
            stitch = hem * np.maximum(0,.3+.7*np.sin(TAU*32*u))
            selvedge = np.clip((.50-d)*11,0,1)
            rgb[gold] = (208, 173, 87)
            prop[area][gold] = (0, 94, 124, 134)
            rough = prop[area][:,:,3] + rib*12 + twill*6 + edge*23
            h = (.62*selvedge + .084*rib + .060*twill - .15*edge
                 - .18*hem + .32*stitch + .036*np.sin(TAU*v*39))
            rgb *= (1+.069*rib+.04*twill+noise-.32*edge-.25*hem+.30*stitch
                    -.095*(v>.78)+.032*np.cos(TAU*8*v))[...,None]
        elif tile in (TWIST, WEAVE, FRINGE, GRIP):
            if tile == FRINGE:
                cord = 38*u+.135*np.sin(TAU*(3*u+v*.82))
                h = (.32*np.cos(TAU*cord) + .10*np.cos(TAU*(2*cord-21*v))
                     + .056*np.sin(TAU*(15*u+43*v)))
                rgb *= (1-.18*np.exp(-v*10)-.31*np.exp(-((v-.54)/.04)**2))[...,None]
            elif tile == WEAVE:
                p = np.cos(TAU*(12*u+6*v))
                q = np.cos(TAU*(12*u-6*v))
                h = np.maximum(.34*p, .34*q) + .08*np.sin(TAU*40*v)
            elif tile == TWIST:
                h = .28*np.cos(TAU*(16*u+8*v)) + .061*np.sin(TAU*(48*u+24*v))
            else:
                # Staggered, pebbled grip under the helical wire.
                cell_y = 25*v
                cell_x = 44*u+.5*(np.floor(cell_y)%2)
                pebble = np.maximum(0,1-4*((cell_x%1-.5)**2+(cell_y%1-.5)**2))
                h = .34*pebble + .11*np.cos(TAU*7*v) + noise*2
            rough += -h*42 + noise*240
            rgb *= (.89 + h*.69 + noise)[..., None]
        else:
            brush = rng.normal(0,1,(1,u.shape[1]))
            wear = np.sin(TAU*(3*u+v)) * np.cos(TAU*(v*2-u))
            groove = np.exp(-((np.minimum(v,1-v)-.078)/.024)**2)
            if tile == SCABBARD:
                groove *= 0
                brush *= .33
            h = .014*brush - .165*groove + noise*.62
            rough += brush*7 + wear*11 + groove*26
            rgb *= (1+noise+.023*brush+.041*wear-.21*groove)[..., None]
        prop[area][:,:,3] = np.clip(rough,0,255)
        diff[area][:,:,:3] = np.clip(rgb, 0, 255)
        dy, dx = np.gradient(h)
        norm[area] = np.stack((128-dx*130,128-dx*130,0*u+255,128+dy*130), -1).clip(0,255)
    for channel, data in [('diffuse', diff), ('normal', norm), ('properties', prop)]:
        save_dds(OUT / f"{NAME}_{channel}.dds", data)


def unit(d):
    return d/np.linalg.norm(d)


class Regalia:
    def __init__(self):
        self.p, self.t, self.uv = [], [], []

    def grid(self, n, m, fn, tile, flip=False, transpose=False):
        base = len(self.p)
        for j in range(m+1):
            for i in range(n+1):
                x, y = i/n, j/m
                self.p.append(fn(x,y))
                u, v = (y, x) if transpose else (x, y)
                self.uv.append(((tile%2*256+4+247*u)/512,(tile//2*128+4+119*v)/512))
                if i and j:
                    k = base+j*(n+1)+i
                    a, b, c, d = k-n-2, k-n-1, k, k-1
                    if flip:
                        b,d = d,b
                    self.t.extend(((a,b,c),(a,c,d)))

    def tube(self, path, radii, tile, sides=10, axis=(1,0,0), ridge=0, flat=1):
        path = np.asarray(path, float)
        r = np.broadcast_to(radii, (len(path),))
        frames = []
        ref = np.array(axis, float)
        for t in np.gradient(path,axis=0):
            t = unit(t)
            if abs(ref@t) > .999:
                ref = np.eye(3)[np.argmin(abs(t))]
            ref = unit(ref - (ref@t)*t)
            frames.append((ref, np.cross(t,ref)))
        def ring(u,v):
            i = round(v*(len(path)-1))
            a,b = frames[i]
            w = TAU*u
            wave = 1+ridge*cos(12*w+2*v)
            return path[i] + r[i]*wave*(a*cos(w)*flat+b*sin(w))
        self.grid(sides,len(path)-1,ring,tile)

    def orb(self, center, radius, tile=GOLD, sides=12):
        angles = np.linspace(-1.53,1.53,5 if sides < 10 else 8)
        path = [np.asarray(center)+[0,radius*sin(a),0] for a in angles]
        self.tube(path, radius*np.cos(angles), tile, sides)

    def band(self):
        def surf(u,v,relief=.65):
            a = u*TAU-pi
            y = 105.8-5.6*v-.13*cos(2*a)+.105*sin(a)+.056*sin(3*a+v)
            crown = .068*sin(v*pi)+.039*sin(8*pi*v+pi)
            return torso(y,a)+np.array((sin(a),0,-cos(a)))*(relief+crown)
        # The outer braid repeats every eighth turn to keep its weave crisp.
        for panel in range(8):
            self.grid(8,16,lambda u,v:surf((panel+u)/8,v),STRIPES)
        self.grid(64,2,lambda u,v:surf(u,v,-.055),STRIPES,flip=True)
        for rim in (0,1):
            self.grid(64,1,lambda u,v:surf(u,rim,-.055+.705*v),STRIPES,flip=bool(rim))
            self.tube([surf(u,rim) for u in np.linspace(0,1,65)],.064,TWIST,5,(0,1,0))

    def tassel(self, center):
        def spindle(rows, tile, sides=14, ridge=0):
            self.tube([center+[0,-d,.03*d] for d,r in rows],
                      [r for d,r in rows],tile,sides,ridge=ridge)
        spindle([(0,.6),(.4,1.02),(1.14,1.18),(1.6,.86),(2.1,.6),
                 (2.4,.67),(3.2,1.51),(4.4,1.9),(5.8,1.95),(6.7,1.7)],WEAVE,24)
        for a,r in ((2.1,.8),(5.9,1.96),(6.29,2),(6.68,2.08),(7.07,2.1)):
            spindle([(a-.24,r-.1),(a,r+.08),(a+.24,r-.1)],TWIST)
        spindle([(7,1.98),(8,2.21),(12,2.5),(16.6,2.97),(17.2,3.14),
                 (17.4,2.76),(17.3,1.72),(19.4,2.16),(19.7,1.83),(19.5,.02)],FRINGE,48,.04)
        for i in range(12):
            a = TAU*i/12
            line = [center+[r*cos(a+.053*d),-d,r*sin(a+.053*d)+.03*d]
                    for d,r in [(7,1.94),(8.4,2.25),(12,2.49),(16.4,2.96),
                                (17.21+.15*cos(i*3),3.09)]]
            self.tube(line,[.118,.125,.14,.147,.095],TWIST,5)

    def knots(self, side):
        # Opposing falls of the folded sash, with a keeper at the join.
        # Keep the keeper behind the lowered elbow. The two falls fan
        # forward again below the cuff, away from the sword suspension.
        a = side*1.985
        def keeper(y,q):
            return torso(y,q)+np.array([sin(q),0,-cos(q)])*.87
        for u0 in (-1.,1.):
            q = a+u0*.09
            self.tube([keeper(y,q) for y in (100.1,105.94)],.16,GOLD)
        for y in (100.1,105.94):
            self.tube([keeper(y,q) for q in np.linspace(a-.09,a+.09,6)],.16,GOLD)
        for sign in (-1,1):
            drop = 25.9-sign*.9
            def ribbon(u,v):
                ang = a+side*(sign*(.065+.12*v)-.168*v*v)
                h = 103-drop*v
                n = np.array([sin(ang),0,-cos(ang)])
                ortho = np.array([cos(ang),0,sin(ang)])
                lift = .78+1.58*v**2+.50*sin(pi*v)
                return (torso(h,ang)+n*(lift+.17*cos(u*2*pi))+
                        ortho*side*((u-.5)*(2.25+.85*sin(pi*v)-.95*v**3)))
            self.grid(5,8,ribbon,STRIPES,flip=side<0,transpose=True)
            self.grid(5,8,ribbon,STRIPES,flip=side>0,transpose=True)
            for u in (0,1):
                self.tube([ribbon(u,v) for v in np.linspace(0,1,9)],.061,TWIST,5)
            first = len(self.p)
            center = ribbon(.5,1)+[side*.23,.55,0]
            self.tassel(center)
            # Flatten the soft silk against the skirt and drape it over the flare.
            for p in self.p[first:]:
                spread = np.clip((79-p[1])/7.8,0,1)
                p[0] = center[0]+.66*(p[0]-center[0])+side*1.43*spread
                p[2] = center[2]+.90*(p[2]-center[2])

    def sword(self):
        # Distance down the blade, fore/aft offset in blade plane, and lateral offset.
        # In idle1 the palm crosses the old scabbard position. Suspend the
        # sword behind the arm on two slings rather than through the palm.
        origin = np.array([24.65, 80.5, 13.8])
        blade = unit(np.array([.085,-1.,.465]))
        edge = unit(np.cross([1,0,0],blade))
        side = np.cross(blade,edge)

        def at(t,h=0,x=0):
            return origin+t*blade+h*edge+x*side

        def sheath(t):
            return at(t, .00145*t*(81-t))

        stations = np.linspace(0,81,26)
        self.tube([sheath(t) for t in stations],1.62-.004*stations,SCABBARD,12,side,flat=.49)
        for t,r in [(1,1.73),(8.1,1.71),(24,1.62),(77.3,1.48)]:
            self.tube([sheath(t+d) for d in (-.62,-.48,.48,.62)],
                      [r-.12,r,r,r-.12], SILVER,14,side,flat=.55)
        self.tube([sheath(t) for t in (78,79,81,82.2,82.5)],
                  [1.36,1.58,1.67,1.2,.05], SILVER,14,side,flat=.53)
        # Suspension rings and leather slings are on the dull edge.
        for t,anchor in ((8.1,2.05),(24,2.073)):
            center = sheath(t)-edge*2.76
            self.tube([center+1.32*(cos(a)*edge+sin(a)*blade)
                       for a in np.linspace(0,TAU,19)],.16,SILVER,7,side)
            end = tailor([torso(100.3,anchor)])[0]+[.71,0,.72]
            self.tube([center-blade, (center+end)*.5+[2.35,0,-.2],end],.66,GRIP,8,side,flat=.28)
        # Wrapped grip, gilded backstrap, stepped pommel and swept guard.
        self.tube([at(t) for t in (-13.2,-12,-10,-8,-6,-4,-2,-1,0)],
                  [1,1.31,1.29,1.39,1.42,1.36,1.28,1.3,1.56],GRIP,16,side,flat=.78)
        ts = np.linspace(-12.4,-.7,105)
        r = np.interp(ts,[-12,-10,-8,-6,-4,-2,-1],[1.31,1.29,1.39,1.42,1.36,1.28,1.30])
        self.tube([at(t,(rad+.04)*sin(t*3.9),(.78*rad+.035)*cos(t*3.9))
                   for t,rad in zip(ts,r)],.061,GOLD,6,blade)
        # A lobed backstrap wraps both sides of the grip. The little round
        # boss carries the reverse curves visible on the museum sword.
        stations = [-13.2,-12.7,-12,-11,-10,-9,-8,-7,-6,-5,-4,-3,-2,-.8,-.4]
        arch = [1.44,1.62,1.52,1.18,.93,.94,1.05,1.29,1.39,1.18,.96,.97,1.26,1.4,1.5]
        self.tube([at(t,-.6) for t in stations], arch, GOLD,18,side,flat=.905)
        self.tube([at(t) for t in (-14.3,-14.1,-13.77,-13.6,-13.3,-12.6,-12.4)],
                  [.1,.75,.9,1.57,1.69,1.57,1.4],GOLD,16,side,flat=.85)
        self.tube([at(t) for t in (-1.04,-.76,-.55,-.21,.17,.32)],
                  [1.52,1.67,1.61,1.94,1.84,1.65],GOLD,18,side,flat=.74)
        guard=[(-13.35, .3),(-12.9,2.18),(-11.56,3.22),(-8.6,3.91),(-3.3,3.94),
               (-1.35,3.75),(-.22,3.13),(-.17,1),(-.15,-2),(-.1,-3.42),
               (.34,-4.08),(1.03,-4.39),(1.65,-4.1),(1.92,-3.6)]
        self.tube([at(t,r) for t,r in guard],
                  [.46,.43,.33,.26,.25,.29,.3,.39,.38,.3,.32,.39,.47,.5],GOLD,10,side,flat=1.45)
        self.tube([at(1.37,-3.69,x) for x in (-.55,-.42,.42,.55)],
                  [.48,.76,.76,.48],GOLD,16,blade)
        for sign in (-1,1):
            def coin(t,h,r,depth):
                self.tube([at(t,h,sign*(depth+d)) for d in (-.3,-.1,.0,.04)],
                          [r,r*1.03,r*.9,.01],GOLD,16,blade)
            coin(1.37,-3.69,.55,.63)
            spiral = [at(1.37+s*.51*cos(8*s),-3.69+s*.51*sin(8*s),sign*.66)
                      for s in np.linspace(.06,1,18)]
            self.tube(spiral,.052,GOLD,5,side)
            coin(-6.3,-.15,.74,1.38)
            curve = [at(-6.3+.57*s,-.15+.235*sin(s*pi),sign*1.43)
                     for s in np.linspace(-1,1,13)]
            self.tube(curve,.056,GOLD,6,side)
            for t0 in (-11.9,-2.15):
                for a in np.arange(5)*TAU/5:
                    self.orb(at(t0+.32*sin(a),-.75+.32*cos(a),sign*1.19),.22,GOLD,6)
                self.orb(at(t0,-.75,sign*1.29),.18,TWIST,6)
        # Woven portepee loop and acorn. Bias the hanging end away from the coat.
        for sign in (1,-1):
            ts = np.linspace(-12.9, .3, 33)
            path=[at(t,3.88-.026*(t+6)**2+sign*.34*cos(t*1.65),sign*.37*sin(t*1.65)) for t in ts]
            path += [at(t, h+sign*.12,x) for t,h,x in ((2,4.33,0),(4.5,4.92,.3),
                      (7.5,5.71,.31),(12,6.6,.42),(15,7.61,.68),(17,8.12,.79))]
            self.tube(path,.197,TWIST,6,side)
        tip = at(17,8.12,.79)
        for rows,tile in [
            ([(0,.52),(.65,.71),(1.7,.61),(2.4,.86),(3.05,1.25)],WEAVE),
            ([(2.95,1.2),(4.1,1.53),(5.14,1.3),(5.9,.68),(6,.01)],FRINGE)]:
            self.tube([tip+[0,-y,0] for y,r in rows],[r for y,r in rows],tile,16)

    def export(self):
        self.band()
        cloth = len(self.p)
        self.knots(1)
        metal = len(self.p)
        self.sword()
        points = np.array(self.p)
        points[:metal] = tailor(points[:metal])
        # Use the attachment point of each rigid object, never a knee or moving finger.
        ix, wt, delta = rig(points[:cloth])
        for lo,hi,angle in [(cloth,metal,1.985),(metal,len(points),2.05)]:
            _,_,attach = rig(tailor([torso(101,angle)]))
            ix=np.vstack((ix,np.tile([0,-1,-1,-1],(hi-lo,1))))
            wt=np.vstack((wt,np.tile([1.,0,0,0],(hi-lo,1))))
            for shape in delta:
                delta[shape]=np.vstack((delta[shape],np.tile(attach[shape],(hi-lo,1))))
        sections = {"belt": slice(0, cloth), "tassels": slice(cloth, metal),
                    "sword": slice(metal, len(points))}
        save_parts(OUT, NAME, sections, points, self.t, self.uv, ix, wt, delta)


if __name__ == "__main__":
    Regalia().export()
    atlas()
