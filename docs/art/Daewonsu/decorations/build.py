"""대한제국 대원수 대례견장, 식서, 금척대훈장, 기념장.

Run with Python 3 and the shared Daewonsu/coat modules. No downloaded
models or museum images are required. Game units are centimetres.
"""
from pathlib import Path
from math import sin, cos, pi
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "coat"))
from form import front, shoulder, torso, section, tailor
from rig import rig, OUTFITS

NAME = "male_outfit_korean_daewonsu_decorations"
OUT = OUTFITS / "daewonsu_decorations"
TAU = 2 * pi


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Brocade:
    """One UV atlas. Painted relief is generated in textile/metal space."""

    def __init__(self):
        self.tiles = {}
        self.rgb = np.zeros((1024, 1024, 4), np.uint8)
        self.rgb[:] = (171, 113, 46, 255)
        self.prop = np.zeros_like(self.rgb)
        self.prop[:] = (0, 103, 160, 93)
        self.norm = np.zeros_like(self.rgb)
        self.norm[:] = (128, 128, 255, 128)
        self.rand = np.random.default_rng(1902)

    def tile(self, name, box, color, spec, relief):
        x, y, w, h = box
        self.tiles[name] = np.array([x + 5, y + 5, w - 10, h - 10])
        area = np.s_[y:y + h, x:x + w]
        self.rgb[area][:, :, :3] = np.clip(color, 0, 255)
        self.prop[area] = spec
        dy, dx = np.gradient(relief)
        n = unit(np.stack((-dx, dy, np.ones_like(dx)), -1))
        self.norm[area][:, :, (0, 1, 3)] = 128 + 118 * n[:, :, (0, 0, 1)]

    def coord(self, tile, u, v):
        x, y, w, h = self.tiles[tile]
        return np.column_stack(((x + w * u) / 1024, (y + h * v) / 1024))

    @staticmethod
    def disc(tile, size):
        """Enamel Taegeuk, radiate button and struck obverses of both medals."""
        im = Image.new('RGB', (size, size), '#cdb279')
        height = Image.new('L', im.size, 96)
        ink, stamp = ImageDraw.Draw(im), ImageDraw.Draw(height)

        def ring(x, y, r, c, h):
            box = (x - r, y - r, x + r, y + r)
            ink.ellipse(box, fill=c)
            stamp.ellipse(box, fill=h)

        def poly(points, c, h):
            ink.polygon(points, fill=c)
            stamp.polygon(points, fill=h)

        def polar(a, r):
            return 128 + cos(a) * r, 128 + sin(a) * r
        if tile == 'taegeuk':
            for r, c, b in [(128, '#c3842b', 20), (122, '#ffd880', 220), (116, '#82410c', 100),
                            (112, '#e5a047', 160), (108, '#203980', 134)]:
                ring(128, 128, r, c, b)
            ink.pieslice((20, 20, 236, 236), start=180, end=360, fill='#bf1927')
            ring(74, 128, 54, '#bf1927', 134)
            ring(182, 128, 54, '#203980', 134)
        elif tile == 'plum':
            ring(128, 128, 127, '#98561a', 32)
            ring(128, 128, 123, '#f3c663', 154)
            ring(128, 128, 116, '#b78134', 90)
            for i in range(5):
                a = TAU * i / 5 - pi / 2
                x, y = polar(a, 55)
                ring(x, y, 55, '#78451a', 60)
                ring(x, y, 49, '#ffdf89', 203)
                for angle in np.linspace(-.3, .3, 5):
                    poly([polar(a, 15), polar(a + angle - .025, 92), polar(a + angle + .025, 92)],
                         '#c18224', 136)
            ring(128, 128, 25, '#ad6b13', 88)
            ring(128, 128, 17, '#ffe493', 230)
        else:
            colors = ('#633909', '#c68c41', '#ffe39f') if tile == 'fifty' else (
                      '#4f4a40', '#b3afa4', '#fff8e5')
            lo, mid, hi = colors
            for r, c, b in [(128, lo, 45), (124, hi, 190), (119, lo, 21), (116, mid, 85)]:
                ring(128, 128, r, c, b)
            for a in np.arange(56) * TAU / 56:
                ring(*polar(a, 109), 3.5, hi, 174)
            if tile == 'forty':
                # Yeongsugak, the pavilion of the Giroso.
                poly([(31, 111), (66, 94), (96, 65), (160, 65), (190, 94), (225, 111),
                      (193, 122), (63, 122)], lo, 137)
                for j in range(-10, 11):
                    x = 128 + j * 7.6
                    poly([(x, 113), (128 + j * 3, 67), (x + 3, 113)], hi, 194)
                for x in range(62, 201, 23):
                    poly([(x, 120), (x + 7, 120), (x + 7, 176), (x, 176)], lo, 190)
                for y in (119, 132, 175, 184):
                    poly([(49, y), (206, y), (201, y + 6), (54, y + 6)], hi, 190)
                poly([(110, 119), (146, 119), (146, 139), (110, 139)], lo, 154)
            else:
                # Wonyugwan in profile, raised border and transverse hairpin.
                poly([(56, 147), (86, 67), (137, 47), (166, 60), (197, 148)], lo, 151)
                for j in range(9):
                    x = 63 + j * 15
                    poly([(x, 146), (110 + j * 5, 66), (x + 5, 146)], hi, 213)
                for y in (149, 158, 168):
                    poly([(47, y), (209, y), (194, y + 7), (60, y + 7)], hi, 214)
                poly([(39, 129), (211, 120), (217, 125), (39, 134)], mid, 223)
                ring(43, 131, 9, hi, 218)
        return np.asarray(im, float), np.asarray(height, float) * .014

    def paint(self):
        metal = (0, 110, 227, 99)
        yarn = (0, 93, 169, 125)
        silk = (0, 70, 0, 167)
        for i, name in enumerate(('taegeuk', 'plum', 'fifty', 'forty')):
            rgb, h = self.disc(name, 256)
            y, x = np.mgrid[:256, :256]
            a = np.arctan2(y - 128, x - 128)
            r = np.hypot(y - 128, x - 128)
            # The outer lip catches light on the struck design, leaving a dark recess.
            emboss = np.exp(-((r - 118) / 3)**2)
            scallops = np.cos(48 * a) * np.exp(-((r - 112) / 5)**2)
            rgb *= (1 - .27 * emboss + .092 * scallops)[..., None]
            h += .35 * scallops - .43 * emboss
            self.tile(name, (256 * i, 0, 256, 256), rgb,
                      (0, 112, 168, 87) if i else (0, 125, 22, 55), h)
        for i, name in enumerate(('sash', 'cord', 'braid', 'bullion')):
            y, x = np.mgrid[:512, :256]
            u, v = (x - 5) / 246, (y - 5) / 502
            noise = self.rand.normal(0, .045, x.shape)
            if name == 'sash':
                d = np.minimum(u, 1 - u)
                c = np.where(d[..., None] < .187, [165, 39, 30], [215, 175, 87])
                # Watered silk: fine cross ribs and a slow irregular interference band.
                grain = np.sin(TAU * (u * 1.68 + .24 * np.sin(11 * v))) * .68
                grain += .32 * np.sin(TAU * (u * 3.13 - v * 1.21))
                watered = np.sin(TAU * (v * 18.1 + grain)) * .067
                rib = np.cos(TAU * (v * 137 + .14 * grain))
                linen = np.cos(TAU * (u * 76 + v * .8))
                shade = 1 + watered + .077 * rib + .035 * linen
                shade += .06 * np.sin(17 * u + 4 * v)
                relief = noise + .135 * rib + .065 * linen + watered * 2.8
                # Folded selvedges and a continuous line of small topstitches.
                for step in (.024, .166, .205):
                    line = np.exp(-((d - step) * 158)**2)
                    trough = np.exp(-((d - step - .008) * 165)**2)
                    stitch = .50 + .50 * np.cos(TAU * v * 69)**3
                    relief += (.84 * line - .38 * trough) * stitch
                    shade += .32 * line * stitch - .20 * trough
                rgb = c * (shade + .50 * noise)[..., None]
                selvedge = np.exp(-((d-.171)*125)**2)
                rgb += selvedge[..., None]*[29, 54, 16]
                silk = np.broadcast_to(silk, (512, 256, 4)).copy()
                silk[:, :, 3] = 163 + 17 * watered * 10 + 6 * rib
                silk[:, :, 2] = 4 + selvedge * 61
            else:
                # Alternating spiral warp, crossing braid and tight gold bullion.
                turns = (8 * u + 23 * v) if i == 1 else (12 * u - 25 * v)
                if i == 2:
                    turns = 18 * v + 6 * np.abs((u * 4) % 1 - .5)
                spiral = np.sin(TAU * turns)
                fold = np.cos(TAU * 3 * u) if i == 3 else np.cos(TAU * 2 * u - 21 * v)
                wire = np.sin(TAU * (turns * 3 + u))
                relief = noise * .56 + .58 * spiral + .17 * fold + .092 * wire
                shade = .96 + .206 * spiral + .14 * fold + noise * .46 + .05 * wire
                if i == 3:
                    # Bullion is tucked under the cap and wound tightly at each tip.
                    shade *= .78 + .22 * np.sin(np.clip(v * 8, 0, pi / 2))
                    band = np.exp(-((v - .878) / .046)**2)
                    shade += band * (.08 + .12 * np.cos(312 * v))
                    relief += band * np.sin(312 * v)
                rgb = np.array([189, 149, 74]) * shade[..., None]
            self.tile(name, (i * 256, 256, 256, 512), rgb, silk if not i else yarn, relief)
        silk = (0, 70, 0, 167)
        for i, (name, c) in enumerate([
                ('gold', [192, 152, 84]), ('antique', [130, 91, 41]), ('pale', [225, 185, 99]),
                ('silver', [217, 220, 213]), ('enamel', [250, 243, 219]), ('leaves', [30, 102, 68]),
                ('linen', [179, 138, 72]), ('black', [20, 20, 30]),
                ('red', [166, 37, 30]), ('yellow', [218, 178, 93]),
                ('light', [220, 168, 78]), ('glint', [240, 203, 124]),
                ('crimson', [116, 19, 18]), ('wreath', [192, 152, 84]),
                ('pearl', [231, 225, 207]), ('braided_rim', [173, 133, 61])]):
            y, x = np.mgrid[:128, :128]
            h = self.rand.normal(0, .03, x.shape)
            shade = h + .066 * np.sin(y * .081 + x * .063)
            if name == 'linen':
                h += .12 * np.sin(.7 * x) + .08 * np.cos(1.4 * y)
                shade += .10 * np.sin(x * .7) * np.cos(y * .7)
            if name in ('red', 'yellow'):
                h += .12 * np.cos(y * 1.83) + .04 * np.sin(x * 2.5)
                shade += .062 * np.cos(y * 1.83) - .19 * np.sin(x * .026)**12
            if name in ('wreath', 'braided_rim'):
                wave = np.cos(TAU * (x / 12 + (np.abs(y - 64) - 18) / 28))
                h += .64 * wave
                shade += .24 * wave
            if name == 'pearl':
                petals = np.cos(5 * np.arctan2(y - 64, x - 64))
                r = np.hypot(y - 64, x - 64)
                h += .6 * petals
                shade += .20 * petals - .25 * np.exp(-((r - 51) / 5)**2)
            self.tile(name, (i % 8 * 128, 768 + i // 8 * 128, 128, 128), (1 + shade)[..., None] * c,
                      silk if name in ('red', 'yellow', 'black', 'crimson') else
                      (0, 110, 21, 65) if name in ('enamel', 'leaves') else
                      (0, 117, 120, 83) if name == 'pearl' else metal, h)


class Model:
    def __init__(self, palette):
        self.pal, self.verts, self.uv, self.faces = palette, [], [], []
        self.sections = {}
        self.badges = []
        self.medal_groups = []
        self.n = 0

    def add(self, points, faces, tile, tex, outward=None):
        v = np.array(points, float).reshape(-1, 3)
        f = np.array(faces, int).reshape(-1, 3)
        tri = v[f]
        norm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        if outward is not None:
            if callable(outward):
                outward = outward(tri.mean(1))
            flip = (norm * outward).sum(1) < 0
            f[flip] = f[flip, ::-1]
        assert np.all(np.linalg.norm(norm, axis=1) > 1.e-8), tile
        self.verts.append(v)
        self.faces.append(f + self.n)
        self.uv.append(self.pal.coord(tile, *np.array(tex).reshape(-1, 2).T))
        self.n += len(v)

    def grid(self, p, tile, uv=None, outward=None):
        h, w = p.shape[:2]
        a = np.arange(w * (h - 1)).reshape(h - 1, w)[:, :-1].ravel()
        f = np.stack((a, a + 1, a + w, a + w, a + 1, a + w + 1), 1)
        if uv is None:
            uv = np.stack(np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)), -1)
        self.add(p, f, tile, uv, outward)

    def tube(self, path, radius, tile='cord', n=7):
        path = np.array(path, float)
        tangent = unit(np.gradient(path, axis=0))
        axis = np.eye(3)[np.abs(tangent[0]).argmin()]
        sides = []
        for d in tangent:
            axis = unit(axis - d * np.dot(axis, d))
            sides.append(axis)
        a = np.linspace(0, TAU, n + 1)
        side = np.array(sides)
        offset = (side[:, None, :] * np.cos(a)[None, :, None] +
                  np.cross(tangent, side)[:, None, :] * np.sin(a)[None, :, None])
        p = path[:, None, :] + np.asarray(radius).reshape(-1, 1, 1) * offset
        uv = np.stack(np.meshgrid(a / TAU, np.linspace(0, 1, len(path))), -1)
        self.grid(p, tile, uv)

    def rosette(self, center, widths, levels, tile, n=24, frame=None):
        """Profiled metal button, medallion or silk cockade."""
        x, y, z = frame if frame is not None else np.array([[1, 0, 0], [0, 1, 0], [0, 0, -1]])
        a = np.arange(n) * TAU / n
        uv = np.stack((np.cos(a), -np.sin(a)), 1)
        pts = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y
        v, t, f = [], [], []
        for j, (r, h) in enumerate(zip(widths, levels)):
            v.extend(center + r * pts + z * h)
            t.extend(.5 + .5 * r / max(widths) * uv)
            if j:
                for i in range(n):
                    b, c = (j - 1) * n + i, (j - 1) * n + (i + 1) % n
                    f.extend([(b, c, b + n), (b + n, c, c + n)])
        v.append(center + levels[-1] * z)
        t.append([.5, .5])
        base = len(v) - 1 - n
        for i in range(n):
            f.append((base + i, base + (i + 1) % n, base + n))
        if np.dot(np.cross(x, y), z) < 0:
            f = np.array(f)[:, ::-1]
        self.add(v, f, tile, t)

    def plane(self, points, tile, outward=(0, 0, -1)):
        self.add(points, [(0, 1, 2), (0, 2, 3)], tile, [(0, 0), (1, 0), (1, 1), (0, 1)], outward)


def dress_boards(model, *, insignia=None):
    """Oval shell, woven shoulder strap, raised roundel and independent fringe."""
    for s in (-1, 1):
        cx, cz = 22.65 * s, -1.25

        def cap(t, w, h):
            return np.stack((cx + w * 6.2 * np.cos(t),
                             147.1 + h - .12 * s * w * 6.2 * np.cos(t),
                             cz + w * 8.35 * np.sin(t)), -1)

        def radial(p):
            return (p - [cx, 145.35, cz]) * [1, 1, .6]
        a = np.linspace(0, TAU, 33)
        # Turned cap and its raised mouldings.
        profiles = [
            ('antique', [(.15, -.9), (1, -.68)]),
            ('cord', [(1, -.68), (1.035, -.45), (1.04, -.2), (1, 0)]),
            ('wreath', [(1, 0), (.945, .42), (.82, 1.15)]),
            ('gold', [(.82, 1.15), (.62, 1.63), (.34, 1.85), (.01, 1.9)]),
        ]
        for tile, profile in profiles:
            model.grid(np.stack([cap(a, w, h) for w, h in profile]), tile, outward=radial)
        for h, w, r in ((.12, .987, .26), (.59, .91, .22), (1.20, .79, .18)):
            model.tube(cap(a, w, h), r, 'pale' if h > .5 else 'braided_rim', 6)
        if insignia:
            insignia(model, s, cap)
        else:
            model.rosette(np.array([cx, 149., cz]), [2.3, 2.2, 1.7], [-.1, .12, .25], 'plum', 20,
                          np.array([[1, -.12 * s, 0], [0, 0, -1], [.12 * s, 1, 0]]))
        # Woven tongue curving across the shoulder, narrow black felt backing.
        lift = .46 if s < 0 and not insignia else 0.
        for tile, width, height in (('black', 3.05, 0), ('linen', 2.87, .18)):
            a, b = np.meshgrid(np.linspace(0, 1, 7), np.linspace(-1, 1, 5))
            x = s * (8.4 + (19.95 - 8.4) * a + .57 * np.abs(b)**4 * (1 - a))
            z = cz + width * b
            y = 148.51 - .37 * a - .30 * b * b + height + lift
            model.grid(np.stack((x, y, z), -1), tile, outward=[0, 1, 0])
            if tile == 'black':
                lip = np.stack((x[:, 0], y[:, 0], z[:, 0]), -1)
                model.grid(np.stack((lip, lip + [-s * .82, -.38, 0],
                                     lip + [-s * .82, -4.62, 0])), 'black', outward=[-s, .33, 0])
                for j in (0, -1):
                    side = np.stack((x[j], y[j], z[j]), -1)
                    bottom = side.copy()
                    bottom[:, 1] = np.minimum(side[:, 1] - .70, shoulder(side[:, 0], side[:, 2]) - .15)
                    # Deepen the felt where the sloping collar meets the shoulder board.
                    bottom[:, 1] = np.minimum(bottom[:, 1], 144.25 + np.maximum(0, abs(bottom[:, 0])-12.5)*1.7)
                    side = np.vstack((side[0] + [-s * .82, -.38, 0], side))
                    bottom = np.vstack((bottom[0] + [-s * .82, 0, 0], bottom))
                    model.grid(np.stack((side, bottom)), 'black',
                               outward=[0, 0, 1 if j else -1])
        for u in (-1, 1):
            model.tube([(s * 8.94, 148.45 + lift, cz + u * 2.73), (s * 10.1, 148.42 + lift, cz + u * 2.73),
                        (s * 19.6, 148.12 + lift, cz + u * 2.73)], .095, 'pale', 5)
        model.rosette(np.array([s * 10.55, 148.51 + lift, cz]), [1.05, .96, .66], [0, .45, .65], 'plum', 16,
                      np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]))
        # The fringe opens towards the neck. Dark backing behind the individual cords.
        arc = np.linspace(-2.14, 2.14, 37)
        ang = arc if s > 0 else pi - arc
        model.grid(np.stack([cap(ang, .96, -.5), cap(ang, 1.025, -6.72)]), 'antique',
                   outward=lambda p: (p - [cx, 0, cz]) * [1, 0, 1])
        for i, t in enumerate(ang):
            end = -7.25 - .29 * cos(i * 1.7) + .21 * sin(t * 5)
            fan = 1.098 + .024 * sin(i * 1.65)
            p = [cap(t, w, h) for w, h in ((.95, -.20), (1.045, -.85), (1.052, -1.6),
                                           (fan - .026, -4.35), (fan, end + .7),
                                           (fan + .003, end + .35), (fan - .006, end))]
            model.tube(p, [.25, .48, .44, .447, .38, .463, .12], 'bullion', 5)


def catmull(points, steps):
    p = np.vstack([points[0], points, points[-1]])
    t = np.linspace(0, 1, steps, endpoint=False)[:, None]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        out.extend(b + .5 * t * ((c - a) + t * (2 * a - 5 * b + 4 * c - d + t * (3 * b - a - 3 * c + d))))
    return np.array(out + [p[-1]])


def aiguillette(model):
    """Right shoulder to breast toggle, with two suspended gilt aglets."""
    for i, (depth, rad) in enumerate(((129.3, .245), (126.4, .32), (123.3, .53))):
        # Keep the cords clear of the diagonal sash and the five fastenings.
        pts = [[-18.5, 147., -5], [-19.15 - i * .82, 143.7, -9.75],
               [-19.8 - i * .95, 138, -12.3], [-18. - i * 1.35, depth + 4, -15.7],
               [-14, depth, -18.5], [-8.5, depth - .65, -19.45],
               [-4.45 + .32 * i, depth + 2.3, -19.9], [-1.94, 133.3 - i * .22, -19.46],
               [-.89, 133.78, -18.81]]
        path = catmull(pts, 5)
        path[:, 2] = np.minimum(path[:, 2], front(path[:, 0], path[:, 1]) - 2.04)
        model.tube(path, rad, 'braid' if i == 2 else 'cord', 9)
    # The aglets hang clear of the three swags, on a common gilt clasp.
    model.rosette(np.array([-1.04, 133.56, -19.91]), [1.14, 1.08, .87], [0, .26, .41], 'plum', 20)
    for j in range(2):
        x = -1.58 + j * 1.38
        pts = catmull([[-1.05, 133.45, -19.83], [x, 131.7, -20.3], [x + .27, 125, -20.55],
                       [x + .24, 118.6 - j * 1.15, -20.25]], 4)
        model.tube(pts, .19, 'cord', 6)
        tip = pts[-1]
        for tile, profile in [('gold', [(.3, 0), (.56, .34), (.58, .63), (.43, .87), (.33, 1.25)]),
                              ('antique', [(.41, 1.1), (.41, 1.4)]),
                              ('light', [(.34, 1.32), (.2, 4.12), (.27, 4.4), (.06, 4.74)])]:
            model.tube([tip + [0, -h, 0] for r, h in profile], [r for r, h in profile], tile, 8)


def sash(model):
    """Dressed width of 10.8 cm. Wrap over right shoulder, finish at left hip."""
    u = np.linspace(-1, 1, 17)
    x0 = -12.98 + 4.55 * u
    z0 = -1.67 + .4 * u
    crown = shoulder(x0, z0) + .54
    for back in (False, True):
        surface = []
        for t in np.linspace(0, 1, 51):
            f = t * t * (2 - t)
            gather = np.clip((f - .80) / .2, 0, 1)**1.7
            x = (1 - f) * x0 + f * (13.55 + (4.79 - 2.75 * gather) * u)
            y = (1 - f) * crown + f * (103.8 + (3.5 - 1.79 * gather) * u)
            sign = 1 if back else -1
            # Shoulder curve spans the crown through the front/back branch.
            free = front(x, y - .55, back)
            ease = min(1, t * 21)
            # The braided hibiscus knots stand 7 mm proud, central fasteners 11 mm.
            edge = (.27 if back else .91) + (.80 if back else .49) * np.clip((110 - y) / 5, 0, 1)
            edge += .06 * np.cos(6 * u + t * 4) + .61 * np.exp(-.5 * (x / 2.4)**2)
            # The fabric gathers at either end, relaxing across the mid chest.
            flute = u + .105 * sin(5.4 * t) + .055 * u * cos(4 * t)
            fullness = .70 * np.exp(-((t - .17) / .17)**2) + np.exp(-((t - .92) / .16)**2)
            edge += (.10 + .22 * fullness) * (.5 + .5 * np.cos((2.7 + fullness) * pi * flute))
            edge += .06 * np.exp(-((np.abs(u) - .87) / .085)**2)
            if not back:
                # Additional clearance over the lower left frog in the full-body morph.
                edge += .21 * np.exp(-((x - 12.5) / 3.6)**2 - ((y - 110.4) / 2.6)**2)
            z = z0 * (1 - ease) + ease * (free + sign * edge)
            if back and f > .48:
                # Move along a section of the torso, not a chord through the waist.
                rx, fz, bz, _ = section(y)
                theta = pi - np.arctan2(x / rx, (free - (fz + bz) / 2) / ((bz - fz) / 2))
                wrap = ((f - .48) / .52)**1.70
                theta = theta * (1 - wrap) + wrap * (pi / 4 + .13 * u)
                theta -= .035 * u * sin(pi * wrap)
                x, _, z = torso(y, theta)
                # Keep the return close at the exposed waist, with ease over the belt.
                ease_at_side = np.exp(-((theta - pi / 2) / .48)**2)
                edge = edge * (1 - .68 * ease_at_side) + .10 * np.sin(pi * wrap)
                x += edge * np.sin(theta)
                z -= edge * np.cos(theta)
            surface.append(np.stack([x, y, z], 1))
        surface = np.array(surface)
        # The winding flips across the shoulder. Both branches face away from the body.

        def outside(p):
            return (p - [0, 141, -1.6]) * [.57, .44, 1] + np.stack(
                (p[:, 0] * 0, np.maximum(0, 141 - p[:, 1]) * .44, p[:, 2] * 0), axis=-1)
        panel_start = model.n
        model.grid(surface, 'sash', outward=outside)
        for i in (0, -1):
            model.tube(surface[:, i, :], .083, 'crimson', 5)
        if back:
            # The silk turns inward under the exposed return at the left waist.
            # End the facing under the belt so it also covers shallow side views.
            panel = surface[-15:]
            inset = panel.copy()
            rx, fz, bz, _ = section(panel[:, :, 1])
            a = np.arctan2(panel[:, :, 0] / rx, (fz+bz-2*panel[:, :, 2])/(bz-fz))
            depth = .19 + .36*np.exp(-((a-pi/2)/.56)**2)
            inset[:, :, 0] -= depth*np.sin(a)
            inset[:, :, 2] += depth*np.cos(a)
            model.grid(inset[:, ::-1], 'crimson', outward=lambda p: -outside(p))
            for i, sign in ((0, -1), (-1, 1)):
                model.grid(np.stack((panel[:, i], inset[:, i]), 1),
                           'crimson', outward=[0, sign, 0])
            model.sash_return = slice(panel_start, model.n)
    # The two tails are short enough to clear the sword hanger.
    start = len(model.verts)
    for s in (-1, 1):
        grid = []
        for t in np.linspace(0, 1, 4):
            x = 13.25 + s * 3.4 * t + u * (1 + 1.37 * t)
            y = 104. - t * (6.25 + s * u * 1.35)
            z = -15.7 - (.26 - .095 * t) * np.sin(6 * u + t) + s * .24 - .19 * sin(pi * t)
            grid.append(np.stack((x, y, z), 1))
        model.grid(np.array(grid), 'sash', outward=[0, 0, -1])
    a = np.linspace(0, TAU, 65)

    def pleat(r):
        return np.stack((13.25 + r * np.cos(a), 104.1 + r * .88 * np.sin(a),
                         -16.6 - .38 * np.cos(16 * a + .22 * r) - .11 * (4.65 - r)), -1)
    for inner, outer, tile in ((.55, 1.69, 'yellow'), (1.69, 2.65, 'red'), (2.65, 4.7, 'yellow')):
        model.grid(np.stack((pleat(inner), pleat(outer))), tile, outward=[0, 0, -1])
    model.rosette(np.array([13.25, 104.1, -17.42]), [.8, .75, .4], [0, .15, .28], 'plum', 16)
    for p in model.verts[start:]:
        p[:, 2] += 1.12 + .44 * (p[:, 0] - 13.25)


def star(model, center, radius, breast):
    """Open-work eightfold rays, four groups of plaques and enamel Taegeuk."""
    def p(a, r, z):
        return center + radius * np.array([r * cos(a), r * sin(a), -z])
    model.rosette(center, [radius * .71, radius * .705, radius * .61], [0, .038, .068], 'antique', 32)
    # A narrow gilded hoop carries the groups of three flowers between the rays.
    for w, z, size, tile in ((.741, .067, .029, 'gold'), (.323, .168, .024, 'pale')):
        model.tube(np.stack([p(t, w, z) for t in np.linspace(0, TAU, 41)]), radius * size, tile, 5)
    for i in range(4):
        a = i * TAU / 4
        for j in range(-4, 5):
            u = a + j * .157
            length = (1, .91, .75, .65, .57)[abs(j)]
            size = .125 if not j else .103
            poly = [p(u, .22, .088), p(u - size, .74 * length, .09), p(u, length, .079),
                    p(u + size, .74 * length, .09), p(u, .77 * length, .153)]
            for k in range(4):
                col = ('pale', 'glint', 'gold', 'linen')[k]
                if abs(j) > 1 and k == 1:
                    col = 'silver'
                model.add([poly[k], poly[(k + 1) % 4], poly[4]], [(0, 1, 2)], col,
                          [(.5, .05), (.06, .9), (.95, .9)], [0, 0, -1])
        for j in (-1, 0, 1):
            a1 = a + pi / 4 + j * .263
            pos = p(a1, .775 if not j else .80, .086)
            r = radius * .139
            model.rosette(pos, [r, r * .89, r * .58], [0, .106, .163],
                          'pearl' if breast else 'plum', 10)
        for j in (-1, 0, 1):
            u = a + j * .176
            model.plane([p(u - .057, .38, .161), p(u + .057, .38, .161),
                         p(u + .035, .77, .167), p(u - .035, .77, .167)], 'enamel')
    model.rosette(center, [radius * .321, radius * .319, radius * .29],
                  [radius * .075, radius * .16, radius * .195], 'taegeuk', 36)


def main_badge(model):
    # The suspension of the main badge features a white plum blossom and leaves.
    x = 13.25
    start = len(model.verts)
    base = model.n
    star(model, np.array([x, 94.2, -16.66]), 3.88, False)
    model.badges.append(slice(base, model.n))
    for a in np.linspace(-1.16, 1.16, 5):
        base = np.array([x, 98.65, -17.10])
        axis = np.array([sin(a), cos(a), 0])
        s = np.array([cos(a), -sin(a), 0]) * .44
        model.plane([base, base + axis * 1.26 + s, base + axis * 2.62, base + axis * 1.26 - s], 'leaves')
        model.tube([base, base + axis * 2.19 + [0, 0, -.07]], .05, 'gold', 4)
    for a in np.arange(5) * TAU / 5:
        c = np.array([x + .58 * cos(a), 98.55 + .58 * sin(a), -17.18])
        model.rosette(c, [.54, .5], [0, .17], 'enamel', 9)
    model.rosette(np.array([x, 98.55, -17.45]), [.35, .21], [0, .07], 'gold', 10)
    for p in model.verts[start:]:
        p[:, 2] += 1.12 + .44 * (p[:, 0] - 13.25)


def breast_star(model):
    # The breast star follows the local tangent plane to prevent a floating edge.
    first = len(model.verts)
    base = model.n
    star(model, np.array([12.35, 123.20, 0]), 4.17, True)
    model.badges.append(slice(base, model.n))
    for p in model.verts[first:]:
        p[:, 2] += front(p[:, 0], p[:, 1]) - 1.03


def jubilee(model, j, tile):
    """Each commemorative medal carries its own folded ribbon and suspension ring."""
    first = len(model.verts)
    x = 10.23 + 4.35 * j
    y = 131.65 - .4 * j
    top = y + 6.55
    for a, b, c in ((-1, -.47, 'yellow'), (-.47, .47, 'red'), (.47, 1, 'yellow')):
        for t0, t1, r0, r1 in ((0, .62, 1, 1), (.62, 1, 1, .19)):
            model.plane([[x + 1.95 * r0 * a, top - 4.05 * t0, -.05 * t0],
                         [x + 1.95 * r0 * b, top - 4.05 * t0, -.05 * t0],
                         [x + 1.95 * r1 * b, top - 4.05 * t1, -.05 * t1],
                         [x + 1.95 * r1 * a, top - 4.05 * t1, -.05 * t1]], c)
    ring_start = model.n
    t = np.linspace(0, TAU, 15)
    model.tube(np.stack([x + .54 * np.cos(t), y + 2.02 + .65 * np.sin(t), -.11 + 0 * t], 1),
               .105, 'silver', 6)
    base = model.n
    model.rosette(np.array([x, y, -.10]), [1.79, 1.81, 1.70, 1.56],
                  [-.04, .18, .22, .235], tile, 32)
    model.badges.append(slice(base, model.n))
    model.medal_groups.append((slice(ring_start, model.n), slice(base, model.n)))
    for p in model.verts[first:]:
        p[:, 2] += front(p[:, 0], p[:, 1]) - .94


def build():
    pal = Brocade()
    pal.paint()
    model = Model(pal)
    for name, detail, *args in (
            ('epaulettes', dress_boards), ('aiguillette', aiguillette), ('sash', sash),
            ('badge', main_badge), ('star', breast_star),
            ('jubilee_50', jubilee, 0, 'fifty'), ('jubilee_40', jubilee, 1, 'forty')):
        first = model.n
        detail(model, *args)
        model.sections[name] = slice(first, model.n)
        print(name, model.n - first)
    rest = np.vstack(model.verts)
    cut = tailor(rest) - rest
    # Fit metal discs by rotation and translation, not fabric compression.
    fit_badges(rest, {'cut': cut}, model.badges)
    return pal, rest + cut, np.vstack(model.faces), np.vstack(model.uv), model


def fit_skin(points, model):
    """Anchor the return and the suspended medals to the cloth in arm poses."""
    ix, weights, deltas = rig(points)
    sample = points.copy()
    # At the left armpit a sample taken on the outer edge of the sash picks
    # up deltoid movement, drawing the silk through the coat in idle5_1.
    panel = sample[model.sash_return]
    x, y, z = panel.T
    panel[:, 0] -= .31 * np.clip((x - 12) / 2, 0, 1) * np.exp(
        -((y - 117.2) / 4.1)**2 - ((z - .35) / 5.6)**2)
    # Share most of the disc's motion across its face. Gradually return to
    # the local cloth weights at the point where its ring meets the ribbon.
    for group, disc in model.medal_groups:
        center = points[disc].mean(axis=0)
        strength = np.clip((center[1] + 3.1 - points[group, 1]) / 2, 0, .8)
        sample[group] += strength[:, None] * (center - points[group])
    adjusted = np.max(np.abs(sample - points), axis=1) > .0001
    ix[adjusted], weights[adjusted], _ = rig(sample[adjusted])
    return ix, weights, deltas


def fit_badges(points, deltas, badges):
    """Metal does not stretch. Fit each medal to each deformed garment as a rigid part."""
    for delta in deltas.values():
        for subset in badges:
            rest = points[subset]
            warped = rest + delta[subset]
            centered = rest - rest.mean(axis=0)
            u, _, vh = np.linalg.svd(centered.T @ (warped - warped.mean(axis=0)))
            if np.linalg.det(u @ vh) < 0:
                u[:, -1] *= -1
            fitted = centered @ (u @ vh) + warped.mean(axis=0)
            # Keep the forward-facing lip outside the cloth.
            fitted[:, 2] -= max(0, np.quantile(fitted[:, 2] - warped[:, 2], .95))
            delta[subset] = fitted - rest


if __name__ == '__main__':
    from outfit_io import save_parts, save_dds
    OUT.mkdir(parents=True, exist_ok=True)
    palette, points, triangles, uv, model = build()
    indices, weights, deltas = fit_skin(points, model)
    fit_badges(points, deltas, model.badges)
    assert np.allclose(weights.sum(1), 1)
    assert (uv >= 0).all() and (uv <= 1).all()
    print(len(points), 'vertices,', len(triangles), 'triangles')
    save_parts(OUT, NAME, model.sections, points, triangles, uv, indices, weights, deltas)
    for suffix, pixels in [('diffuse', palette.rgb), ('normal', palette.norm), ('properties', palette.prop)]:
        save_dds(OUT / (NAME + '_' + suffix + '.dds'), pixels)
