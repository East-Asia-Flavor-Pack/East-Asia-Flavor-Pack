"""Woven facings, metal, gold thread and rank embroidery."""

import numpy as np
import cv2
from numpy import sin, cos, pi, exp
from PIL import Image

from decorations.build import Brocade
from uniform import cut, ROWS, ANGLES, ARM, CUFF, overlap

BLUE = [32, 66, 131]
TAU = 2 * pi


class BoardAtlas:
    """Repack just the bullion, gilt, cloth and emblem tiles into 512 square."""

    def __init__(self, source):
        self.layers = [np.zeros((512, 512, 4), np.uint8) for _ in range(3)]
        self.boxes = {}
        boxes = {
            'bullion': (0, 0, 192, 384),
            'cord': (192, 0, 128, 384),
            'taegeuk': (320, 0, 192, 192),
            'plum': (320, 192, 192, 192),
        }
        for i, name in enumerate(
            ('black', 'linen', 'antique', 'gold', 'pale', 'glint', 'wreath', 'braided_rim')
        ):
            boxes[name] = (i * 64, 384, 64, 128)
        for name, (x, y, w, h) in boxes.items():
            a, b, c, d = source.tiles[name]
            self.boxes[name] = (x + 3, y + 3, w - 6, h - 6)
            for dst, src in zip(self.layers, (source.rgb, source.norm, source.prop)):
                # Treat roughness and the packed normal Y as data, not opacity.
                pixels = src[b - 5 : b + d + 5, a - 5 : a + c + 5]
                dst[y : y + h, x : x + w] = np.stack(
                    [
                        np.asarray(Image.fromarray(p).resize((w, h), Image.Resampling.BOX))
                        for p in pixels.transpose(2, 0, 1)
                    ],
                    -1,
                )

    def coord(self, tile, u, v):
        x, y, w, h = self.boxes[tile]
        return np.column_stack((x + w * u, y + h * v)) / 512


def hat_maps(source):
    # Use space otherwise occupied by medals, sash, braid and tassels.
    for name, box, color, spec in (
        ('blue', (0, 256, 256, 512), BLUE, (0, 48, 0, 192)),
        ('wool', (512, 256, 512, 512), [23, 24, 35], (0, 28, 0, 219)),
        ('leather', (512, 0, 512, 256), [22, 21, 27], (0, 118, 6, 71)),
        ('edge', (0, 0, 256, 256), [52, 47, 45], (0, 105, 11, 95)),
    ):
        x, y, w, h = box
        v, u = np.mgrid[:h, :w]
        grain = source.rand.normal(0, 0.094, (h, w))
        twill = 0.076 * cos(u * 1.8 + v * 1.4) + 0.051 * cos(v * 2.7 - u * 0.9)
        if name in ('leather', 'edge'):
            grain *= 0.42
            twill = 0.064 * sin(0.08 * v + cos(0.24 * u))
        fill = grain + twill
        source.tile(name, box, np.array(color) * (1 + fill[:, :, None]), spec, fill * 0.9)
    return source.rgb, source.norm, source.prop


def bell(x, width):
    return exp(-((x / width) ** 2))


class Field:
    """Draw embroidery relief along with the colour and material layers."""

    def __init__(self, name, rng):
        x, y, w, h = cut.MATERIALS[name]
        g = cut.GUTTER
        self.area = np.s_[y : y + h, x : x + w]
        yy, xx = np.indices((h, w), np.float32)
        self.u = np.clip((xx + 0.5 - g) / (w - 2 * g), 0, 1)
        self.v = np.clip((yy + 0.5 - g) / (h - 2 * g), 0, 1)
        noise = rng.normal(0, 0.085, xx.shape).astype(np.float32)
        self.thread = 0.62 * sin(1.8 * xx + 1.14 * yy) + 0.38 * cos(2.3 * yy - 0.6 * xx)
        twill = 0.073 * sin(1.27 * (xx - yy) + 0.25 * sin(0.19 * yy)) + 0.08 * self.thread
        self.light = 1 + noise + twill
        self.h = 1.36 * twill + noise
        self.rgb = np.empty((h, w, 3), np.float32)
        self.rgb[:] = [24, 25, 36]
        self.prop = np.empty((h, w, 4), np.float32)
        self.prop[:] = (0, 28, 0, 219)
        self.prop[:, :, 3] += noise * 95

    def blue(self, where):
        self.rgb[where] = BLUE
        self.prop[where] = (0, 48, 0, 196)
        self.h[where] += 0.2

    def seam(self, d, width):
        a = bell(d, width)
        b = bell(d - 1.8 * width, width)
        self.h += 0.32 * b - 0.76 * a
        self.light *= 1 - 0.6 * a + 0.22 * b

    def gilt(self, d, width, double=False):
        k = abs(d) / width
        core = k < 1
        self.rgb[core] = [210, 166, 85]
        self.prop[core] = [0, 109, 155, 123]
        rib = self.thread[core]
        relief = 0.28 * rib
        shine = 0.14 * rib - 0.37 * k[core] ** 5
        if double:
            trough = bell(k[core], 0.164)
            relief -= 0.63 * trough
            shine += 0.26 * bell(k[core] - 0.58, 0.19) - 0.47 * trough
        self.h[core] += 0.45 + 0.69 * (1 - k[core] ** 2) + relief
        self.light[core] *= 1 + shine
        self.light[~core] *= 1 - 0.32 * bell(k[~core] - 1, 0.45)

    def fold(self, h):
        self.h += h * 2.6
        self.light *= 1 + 0.52 * h + np.gradient(h, axis=0) * 0.4

    def store(self, maps):
        base, norm, prop = [m[self.area] for m in maps]
        base[:, :, :3] = np.clip(self.light[:, :, None] * self.rgb, 0, 255)
        base[:, :, 3] = 255
        prop[:] = np.clip(self.prop, 0, 255)
        dy, dx = np.gradient(self.h)
        gain = 123 / np.sqrt(dx * dx + dy * dy + 1.2)
        norm[:] = np.stack((128 - dx * gain, 128 - dx * gain, np.full_like(dx, 255), 128 + dy * gain), -1)


def breast(f):
    a, y = (f.u - 0.5) * TAU, 148.8 - 87.3 * f.v
    f.fold(cut.chest_drape(a, y))
    f.light *= 1 - 0.35 * bell(y - 147, 3) - 0.35 * bell(y - 132, 9) * bell(abs(a) - 1.54, 0.42)
    f.seam(abs(a) - 1.6, 0.012)
    f.seam(y - 102, 0.145)
    f.seam(abs(a) - 2.9 + 0.77 * np.clip((y - 102) / 37, 0, 1) ** 2, 0.012)
    length = np.clip((102 - y) / 40, 0, 1)
    f.fold(
        length
        * (
            0.52 * cut.pressed(abs(a) - 2.53 + 0.16 * length, 0.13)
            + 0.49 * cut.pressed(abs(a) - 1.9, 0.096)
            + 0.21 * cut.pressed(abs(a) - 0.84, 0.17)
        )
    )
    f.seam(a + overlap(y) + 0.012, 0.015)
    f.blue(abs(a + overlap(y)) < 0.009)
    f.seam(a + overlap(y) - 0.024, 0.006)
    for level, angle in zip(ROWS, ANGLES):
        x = (abs(a) - angle) * np.interp(level, [103, 140], [16, 22])
        r = np.hypot(x, y - level + 0.26)
        f.light *= 1 - 0.52 * bell(r, 1.02)
        f.seam(np.hypot(np.maximum(0, abs(x + 0.58) - 1.3), y - level), 0.121)
    # Twin pleats, with the left flap crossing the right at centre back.
    back = pi - abs(a)
    edge = 0.165 * length**1.6
    f.blue((y < 102) & (back < 0.226) & (back > np.where(a > 0, edge, 0.042 * (1 - length))))
    f.seam(np.hypot(back - 0.226, np.maximum(0, y - 102) * 0.15), 0.014)
    f.seam(back, 0.012)
    f.light *= 1 - 0.42 * bell(back - 0.052, 0.056) * length


def sleeve(f):
    a, s = TAU * (f.u - 0.5), f.v * 59.7 - 7
    f.fold(cut.sleeve_drape(a - 0.72, s))
    f.seam(a - 1.58 - 0.22 * bell(s - 22, 8), 0.018)
    f.seam(s - 5.5 - 1.92 * cos(a - 0.72), 0.103)
    f.light *= 1 - 0.43 * bell(s - 1, 7) - 0.15 * bell(s - 24, 3.5)
    # Distances are in cloth cm. Rasterise the seven nested curves on a
    # square grid before sampling at the non-square UV texel pitch.
    x = abs((f.u - ARM + 0.5) % 1 - 0.5) * 34
    end = 44.9 - 4.32 * exp(-x / 2.15)
    f.blue(s >= end)
    f.gilt(s - end + 0.63, 0.69)
    # Laid thread, with small ridges at the upper edge of the turnback.
    turn = abs(s - end + 0.63) < 0.67
    rib = cos(49 * a + 1.46 * (s - end))
    f.light[turn] += 0.16 * rib[turn]
    f.h[turn] += 0.31 * rib[turn]
    f.seam(np.hypot((f.u - CUFF - 0.035) * 34, np.maximum(0, 45 - s)), 0.104)
    f.seam(s - 52.31, 0.096)
    density = 44
    cloth = np.ones((61 * density, 19 * density), np.uint8)
    t = np.linspace(0, 1, 320)
    for i in range(7):
        # Close folds at the elbow; wide, almost vertical outer tips.
        peak, tail = 37.7 - i * 5.25, 42.68 - i * 1.44
        # Leave a strip of dark wool between the last chevron and the cuff.
        bend = 2.55 + i * 0.74
        px = bend * (1 - (1 - t) ** 4) + (18 - bend) * t**3
        py = peak + (tail - peak) * (1 - (1 - t) ** 3)
        line = np.stack([px, py + 7], -1)
        cv2.polylines(cloth, [np.rint(line * density).astype(np.int32)], False, 0, 1)
    d = cv2.distanceTransform(cloth, cv2.DIST_L2, 5) / density
    cord = cv2.remap(d, x * density, (s + 7) * density, cv2.INTER_LINEAR)
    f.gilt(cord, 0.31, True)


def collar(f):
    x, y = abs((f.u - 0.5) * TAU * 7.85), f.v * 5.95
    f.blue(...)
    f.seam(x, 0.094)
    f.gilt(x - 0.48, 0.247)
    f.gilt(y - 5.53, 0.18)
    f.gilt(y - 0.31, 0.16)
    # Continuous fret above the three stars on each side.
    q = (x - 0.78) % 3.26
    d = np.full_like(y, 100.0)
    for x1, x2, y1, y2 in [
        (0, 2.47, 0.76, 0.76),
        (2.47, 2.47, 0.76, 1.84),
        (0.84, 2.47, 1.84, 1.84),
        (0.84, 0.84, 1.32, 1.84),
        (0.84, 1.68, 1.32, 1.32),
        (0, 0, 0.76, 2.39),
        (0, 3.26, 2.39, 2.39),
        (3.26, 3.26, 0.76, 2.39),
    ]:
        d = np.minimum(d, np.hypot(q - np.clip(q, x1, x2), y - np.clip(y, y1, y2)))
    f.gilt(d, 0.152)
    for cx in (2.66, 5.93, 9.20):
        u, v = x - cx, (y - 3.99) * 0.92
        theta = np.arctan2(v, u) + pi / 2
        radius = np.hypot(u, v)
        angle = abs((theta + pi / 5) % (TAU / 5) - pi / 5)
        bound = 0.446 / np.cos(angle - 1.229)
        core = radius < bound
        f.gilt(np.where(core, radius / bound * 0.8, 3), 1.0)
        f.h[core] += (radius * cos(theta * 5) * 0.39)[core]
        f.light[core] += (0.18 * sin(5 * theta))[core]


def coat_maps():
    rng = np.random.default_rng(1900)
    maps = cut.atlas(
        facings={'velvet': (BLUE, 48, 0, 196)}, skip=('body', 'sleeve', 'neck', 'cord', 'knot')
    )
    for name, paint in [('body', breast), ('sleeve', sleeve), ('neck', collar)]:
        field = Field(name, rng)
        paint(field)
        field.store(maps)
    cord = Field('cord', rng)
    cord.blue(...)
    cord.rgb *= 1.27
    cord.store(maps)
    button = Field('knot', rng)
    rgb, h = Brocade.disc('plum', 256)
    x, y = (button.u * 255).astype(int), (button.v * 255).astype(int)
    button.rgb[:] = 0.93 * rgb[y, x]
    button.prop[:] = [0, 121, 215, 96]
    button.h = h[y, x] * 0.83
    button.light = 1 + 0.12 * button.thread
    button.store(maps)
    return maps
