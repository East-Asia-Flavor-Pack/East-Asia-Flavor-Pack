"""Chamjang dress, 1900 pattern. The buttons are sewn onto the triangulated
panels, not the analytic body underneath. All distances in cm.
"""

from math import pi
import numpy as np
from numpy import sin, cos

from coat import build as cut
from decorations.build import Model, dress_boards, fit_badges
from form import tailor
from outfit_io import unit
from rig import rig

TAU = 2 * pi
# The same angular coordinates control the relief and the metal fasteners.
ROWS = np.array([143.5, 138.2, 131.6, 124.7, 117.7, 110.6, 103.7])
ANGLES = np.array([0.405, 0.406, 0.401, 0.391, 0.378, 0.37, 0.346])
ARM = 0.59
CUFF = ARM + 0.26


def overlap(level):
    # Fitted double breast, swinging outward across the skirt.
    return np.interp(
        level, [61.5, 79, 94, 102, 122, 138, 145, 148], [0.71, 0.57, 0.46, 0.432, 0.478, 0.484, 0.477, 0.34]
    )


class Panel:
    """Sample the game's actual grid diagonal, including the sleeve creases."""

    def __init__(self, base, name, cols, which=0):
        offset = 0
        for label, p, _, uv in cut.PARTS:
            if label.startswith(name):
                if not which:
                    break
                which -= 1
            offset += len(p)
        else:
            raise ValueError(name)
        self.p = base[offset : offset + len(p)].reshape(-1, cols, 3)
        left, top, width, height = cut.MATERIALS['body' if name == '01' else 'sleeve']
        self.v = (uv[::cols, 1] * cut.SIZE - top - cut.GUTTER) / (height - 2 * cut.GUTTER)

    def at(self, u, v):
        p = self.p
        a = np.clip(u, 0, 1) * (p.shape[1] - 1)
        b = np.interp(v, self.v, np.arange(len(p)))
        x = np.minimum(a.astype(int), p.shape[1] - 2)
        y = np.minimum(b.astype(int), len(p) - 2)
        s, t = (a - x)[..., None], (b - y)[..., None]
        return (
            p[y, x] * np.maximum(0, 1 - s - t)
            + p[y + 1, x + 1] * np.maximum(0, s + t - 1)
            + p[y, x + 1] * np.minimum(s, 1 - t)
            + p[y + 1, x] * np.minimum(t, 1 - s)
        )

    def frame(self, u, v, sign=1):
        across = unit(self.at(u + 0.004, v) - self.at(u - 0.004, v))
        up = self.at(u, v - 0.005) - self.at(u, v + 0.005)
        normal = sign * unit(np.cross(up, across))
        return np.array([across, unit(np.cross(across, normal)) * sign, normal])


class CoatAtlas:
    @staticmethod
    def coord(tile, u, v):
        return cut.uvcoords(tile, u, v)


class Fasteners(Model):
    def __init__(self):
        super().__init__(CoatAtlas())
        self.buttons = []

    def button(self, panel, u, v, radius, sign=1):
        start = self.n
        self.rosette(
            panel.at(u, v),
            radius * np.array([0.46, 0.80, 0.99, 1.0, 0.92, 0.69, 0.38]),
            radius * np.array([-0.32, 0.10, 0.22, 0.39, 0.46, 0.575, 0.635]),
            'knot',
            16,
            panel.frame(u, v, sign),
        )
        self.buttons.append(slice(start, self.n))

    def binding(self, panel, u, v, radius):
        # Continue a short way into the cloth, especially at the hip.
        path = panel.at(u, v) + panel.frame(u, v)[2] * (radius * 0.36)
        self.tube(path, radius, 'cord', 6)


def coat():
    p, tri, uv = cut.build(lined=True, frogged=False)
    skin, weights, shapes = cut.fit(p)
    body = Panel(p, '01', 65)
    trim = Fasteners()
    level = 148.8 - 87.3 * body.v[3:]
    trim.binding(body, 0.5 - overlap(level) / TAU, body.v[3:], 0.142)
    for side in (-1, 1):
        for y, a in zip(ROWS, ANGLES):
            trim.button(body, 0.5 + side * a / TAU, (148.8 - y) / 87.3, 1.055)
        sleeve = Panel(p, '11', 37, int(side > 0))
        for s in (46.1, 48.95, 51.6):
            trim.button(sleeve, CUFF, (s + 7) / 59.7, 0.81, side)
        # The vent opens over a blue inset on each side of the back.
        u = 0.5 + side * (0.5 - 0.031)
        trim.button(body, u, (148.8 - 101.6) / 87.3, 1.0)
        trim.button(body, u, (148.8 - 86) / 87.3, 0.94)
        trim.button(body, u, (148.8 - 65) / 87.3, 0.94)
    trim.button(body, 0.9999, (148.8 - 102.45) / 87.3, 0.98)
    v = body.v[body.v > 0.535]
    trim.binding(body, 1.0 - 0.001 - 0.023 * ((v - v[0]) / (1 - v[0])) ** 1.6, v, 0.116)
    q = np.vstack(trim.verts)
    ix, wt, delta = rig(q)
    fit_badges(q, delta, trim.buttons)
    # One bone mix per disc so that the three cuff buttons turn with the wrist.
    for group in trim.buttons:
        ix[group], wt[group] = ix[group.stop - 1], wt[group.stop - 1]
    return (
        np.vstack((p, q)),
        np.vstack((tri, np.vstack(trim.faces) + len(p))),
        np.vstack((uv, *trim.uv)),
        np.vstack((skin, ix)),
        np.vstack((weights, wt)),
        {k: np.vstack((d, delta[k])) for k, d in shapes.items()},
    )


def board_device(model, side, cap):
    """Gold stars fore and aft of the taegeuk on each domed shoulder board."""

    def point(x, z, h=0.0):
        # Use the cap's elliptical radial profile at the embroidery site.
        a = np.arctan2(z / 8.35, x / 6.2)
        r = np.hypot(z / 8.35, x / 6.2)
        return cap(a, r, h + np.interp(r, [0.01, 0.34, 0.62, 0.82], [1.90, 1.85, 1.63, 1.15]))

    # Read the emblem from the outer fringe toward the collar on each shoulder.
    axes = np.array([[0, 0, -side], [-side, 0.12, 0], [0.12 * side, 1, 0]])
    model.rosette(point(0, 0), [1.84, 1.74, 1.49], [-0.13, 0.09, 0.22], 'taegeuk', 24, axes)
    for s in (-1, 1):
        # Paired leaf sprays cross below the enamel disc.
        t = np.linspace(0, 1, 16)

        def branch(t):
            return point(side * (3.84 - 7.3 * t), -side * s * (-1.31 + 4.09 * np.sin(t * 2.43)), 0.14)

        model.tube(branch(t), 0.118, 'pale', 5)
        for j in range(2, 14):
            mid = branch(t[j])
            d = branch(t[j] + 0.045) - mid
            length = d * 1.58 + (-1) ** j * s * 0.54 * axes[0]
            width = unit(np.cross(length, axes[2])) * 0.255
            top = mid + 0.45 * length + 0.22 * axes[2]
            model.add(
                [mid, mid + 0.42 * length + width, mid + length, mid + 0.42 * length - width, top],
                [(i, (i + 1) % 4, 4) for i in range(4)],
                'pale' if j % 2 else 'gold',
                [[0.5, 1], [0, 0.5], [0.5, 0], [1, 0.5], [0.5, 0.5]],
                [0, 1, 0],
            )
        a = np.arange(10) * pi / 5 - pi / 2
        r = np.tile([1.25, 0.54], 5)
        # The lower lip of the stamped star seats in the curved board.
        x, dz = r * cos(a), r * sin(a)
        z = 4.58 * s
        uv = np.stack((x, dz), 1) / 3
        faces = []
        for i in range(10):
            j = (i + 1) % 10
            faces.extend([(j, i, 20), (i, j, i + 10), (i + 10, j, j + 10)])
        model.add(
            np.vstack((point(x, z + dz, 0.21), point(x, z + dz, -0.11), point(0, z, 0.61))),
            faces,
            'glint',
            0.5 + np.vstack((uv, 1.12 * uv, [0, 0])),
        )
    # Close the shell underneath so the fringe hides a lined underside.
    a = np.arange(32) * TAU / 32
    model.add(
        np.vstack((cap(a, 1, -0.68), cap(0, 0, -0.9))),
        [(i, (i + 1) % 32, 32) for i in range(32)],
        'antique',
        np.vstack((np.stack((0.5 + 0.5 * cos(a), 0.5 + 0.5 * sin(a)), 1), [0.5, 0.5])),
        [0, -1, 0],
    )


def boards(palette):
    model = Model(palette)
    dress_boards(model, insignia=board_device)
    p = tailor(np.vstack(model.verts))
    # Turn the strap up at the collar. The outer end follows the deltoid.
    x = abs(p[:, 0])
    p[:, 1] += np.interp(x, [7, 9, 11, 13, 17, 22, 28], [0.8, 1.03, 0.48, -0.12, -0.38, -0.84, -1.84])
    return p, np.vstack(model.faces), np.vstack(model.uv), *rig(p)
