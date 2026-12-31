"""Black wool kepi with a blue band. Coordinates relative to the head rig."""

import numpy as np
from numpy import pi, cos, sin
from decorations.build import Model

TAU = 2 * pi


def band(a, h, dr=0.0):
    # The bottom edge slopes up at the brow and clears the cap1 hair at the nape.
    x = np.interp(h, [0, 0.4, 5.6, 9, 12.3], [9.55, 9.64, 9.6, 9.31, 9.12]) + dr
    z = np.interp(h, [0, 0.4, 5.6, 9, 12.3], [11.7, 11.76, 11.65, 11.2, 10.78]) + dr
    tilt = (0.83 - 0.105 * h) * cos(a)
    return np.stack((x * sin(a), 48.66 + h + tilt, -0.39 - z * cos(a)), -1)


def peak(model):
    """A bent leather peak with a rolled rim, glossy top and dark underside."""
    a = np.linspace(-1.21, 1.21, 37)
    base = band(a, 0.19, -0.08)
    f = np.clip(cos(a * 1.276), 0.0, 1.0) ** 0.43

    def surface(t, dy=0):
        return base + np.stack(
            (1.39 * t * sin(a) * f, dy - t * (2.03 - 0.63 * f) * f**0.77, -4.68 * t * f), -1
        )

    top = [surface(t) for t in (0, 0.14, 0.4, 0.74, 0.96, 1)]
    under = [surface(t, -0.265) for t in (1, 0.96, 0.74, 0.4, 0.14, 0)]
    model.grid(np.stack(top), 'leather', outward=[0, 1, 0])
    model.grid(np.stack(under), 'black', outward=[0, -1, 0])
    model.grid(np.stack((top[-1], under[0])), 'leather', outward=[0, 0, -1])
    model.tube(surface(0.99, -0.09), 0.156, 'leather', 7)
    model.tube(surface(0.91, 0.018), 0.041, 'edge', 5)
    for i in (0, -1):
        model.grid(
            np.stack((np.stack(top)[:, i], np.stack(under)[::-1, i])),
            'black',
            outward=[-1 if i == 0 else 1, 0, 0],
        )


def front_badge(model):
    center = band(0.0, 7.2, 0.26)
    # Convex oval, double edging and four arms of foliage. The front is -Z.
    axes = np.array([[1.0, 0, 0], [0, 1.17, 0.074], [0, 0.065, -1.0]])
    model.rosette(
        center, [2.55, 2.84, 2.9, 2.7, 2.25, 0.9], [-0.65, 0.0, 0.13, 0.24, 0.33, 0.44], 'black', 36, axes
    )

    def point(x, y, z):
        return center + np.stack(np.broadcast_arrays(x, y + 0.065 * z, -np.asarray(z) + 0.063 * y), -1)

    a = np.linspace(0, TAU, 41)
    for r, dr, tile in [(2.82, 0.122, 'braided_rim'), (2.60, 0.067, 'pale')]:
        model.tube(point(r * cos(a), r * 1.17 * sin(a), 0.23), dr, tile, 6)
    for s in (-1, 1):

        def twig(t):
            return point(s * (-0.67 + 2.65 * sin(2.45 * t)), -2.7 + 4.94 * t, 0.43)

        model.tube(twig(np.linspace(0, 1, 17)), 0.089, 'gold', 5)
        for i, t in enumerate(np.linspace(0.15, 0.91, 10)):
            mid = twig(t)
            along = twig(t + 0.091) - mid
            across = np.cross(along, axes[2])
            size = along * 1.27 + (-1) ** i * across * 0.97
            tip = mid + 0.41 * size + axes[2] * 0.19
            minor = 0.226 * np.cross(size, axes[2])
            leaf = [
                mid + t * size + w * minor
                for t, w in [(0, 0), (0.34, -1), (0.68, -0.63), (1, 0), (0.68, 0.63), (0.34, 1)]
            ]
            model.add(
                [*leaf, tip],
                [(j, (j + 1) % 6, 6) for j in range(6)],
                'silver' if i % 3 == 0 else 'pale',
                [[0, 0.5], [0.34, 0], [0.68, 0.13], [1, 0.5], [0.68, 0.87], [0.34, 1], [0.45, 0.5]],
                [0, 0, -1],
            )
    # Five individually lobed silver petals and a gilt seed head.
    for a in np.arange(5) * TAU / 5 + pi / 2:
        u = np.array([cos(a), sin(a), 0.064 * sin(a)])
        v = np.array([-sin(a), cos(a), 0.064 * cos(a)])
        model.rosette(
            point(0.79 * cos(a), 0.47 + 0.79 * sin(a), 0.54),
            [0.57, 0.64, 0.51, 0.23],
            [-0.19, 0.01, 0.09, 0.14],
            'pearl',
            13,
            [u * 1.19, v, axes[2]],
        )
    model.rosette(point(0, 0.47, 0.58), [0.49, 0.43, 0.23], [0.02, 0.19, 0.23], 'gold', 18, axes)
    for a in np.arange(10) * TAU / 10:
        v = np.array([cos(a), sin(a)])
        model.tube([point(x, 0.47 + y, 0.78) for x, y in ([0.0, 0.0], 0.69 * v)], 0.046, 'pale', 4)


def top_flower(model):
    # Match both the pitch of the elliptical crown and its raised centre.
    def height(x, z):
        return 61.34 - 0.27 * np.hypot(x / 8.8, z / 10.46) + 0.47 * z / 10.46

    a = np.linspace(0, TAU, 91)
    r = 4.27 + 0.96 * sin(5 * a) + 0.32 * cos(10 * a)

    def flower(t):
        x, z = t * r * cos(a), t * r * sin(a)
        return np.stack((x, height(x, z), z - 0.39), -1)

    model.grid(np.stack([flower(t) for t in (0.08, 0.5, 1)]), 'blue', outward=[0, 1, 0])
    model.tube(flower(1), 0.128, 'gold', 6)
    model.tube(flower(0.87), 0.079, 'pale', 5)
    for ang in np.arange(15) * TAU / 15 + 0.31:
        radii = np.array([0.3, 1.88 + 0.36 * cos(5 * ang - 1.57)])
        x, z = radii * cos(ang), radii * sin(ang)
        model.tube(np.stack((x, height(x, z) + 0.038, z - 0.39), -1), 0.068, 'gold', 5)
    model.rosette(
        np.array([0, 61.30, -0.39]),
        [0.89, 0.82, 0.59],
        [0, 0.16, 0.26],
        'plum',
        20,
        np.array([[1, 0, 0], [0, -0.045, -1], [0, 1, -0.045]]),
    )


def kepi(palette):
    model = Model(palette)
    a = np.linspace(-pi, pi, 65)

    def outward(p):
        return (p - [0, 0, -0.39]) * [1, 0, 1]

    for tile, profile in [
        ('leather', [(0, 0), (0.22, 0.055), (0.42, 0.02)]),
        ('blue', [(0.42, 0.02), (0.66, 0), (2, 0), (5.71, 0), (5.9, -0.015)]),
        ('wool', [(5.9, -0.015), (8.35, 0), (11.95, 0), (12.23, -0.11), (12.38, -0.32)]),
    ]:
        model.grid(np.stack([band(a, h, d) for h, d in profile]), tile, outward=outward)
    # Downward-facing lining turns up inside the crown. No faces cross the head.
    thickness = 0.39 - 0.23 * np.exp(-(((abs(a) - 0.53) / 0.34) ** 2))
    inside = np.stack([band(a, h, -thickness) for h in (0, 2.1, 6.1, 9, 12)])
    model.grid(inside, 'black', outward=lambda p: -outward(p))
    model.grid(np.stack([inside[0], band(a, 0, 0)]), 'black', outward=[0, -1, 0])
    ring = band(a, 12.38, -0.32)
    centre = np.array([0, 61.31, -0.39])
    model.add(
        np.vstack([ring[:-1], centre]),
        [(i, (i + 1) % 64, 64) for i in range(64)],
        'wool',
        np.vstack([np.stack((0.5 + 0.5 * sin(a[:-1]), 0.5 - 0.5 * cos(a[:-1])), 1), [0.5, 0.5]]),
        [0, 1, 0],
    )
    model.tube(band(a, 12.19, -0.055), 0.125, 'edge', 6)
    # Six transverse cords survive on the museum cap. The rule prescribes seven.
    for h in np.linspace(1.68, 5.67, 6):
        model.tube(band(a, h, 0.076), 0.203, 'braided_rim', 7)
    for quarter in range(4):
        for offset in (-0.064, 0, 0.064):
            h = np.linspace(5.88, 12.24, 11)
            model.tube(band(quarter * pi / 2 + offset, h, 0.064), 0.18, 'cord', 6)
    peak(model)
    a = np.linspace(-1.39, 1.39, 45)
    h = 1.04 + 0.68 * (a / 1.39) ** 2
    model.grid(np.stack([band(a, h + d, 0.43) for d in (-0.54, 0, 0.54)]), 'leather', outward=outward)
    for d in (-0.48, 0.48):
        model.tube(band(a, h + d, 0.45), 0.079, 'gold', 5)
    for s in (-1, 1):
        angle = s * 1.39
        frame = [[cos(angle), 0, sin(angle)], [0, 1, 0], [sin(angle), 0, -cos(angle)]]
        model.rosette(
            band(angle, 1.72, 0.35),
            [0.76, 0.87, 0.79, 0.54],
            [-0.38, 0.16, 0.32, 0.41],
            'plum',
            18,
            np.array(frame),
        )
    front_badge(model)
    top_flower(model)
    return np.vstack(model.verts), np.vstack(model.faces), np.vstack(model.uv)
