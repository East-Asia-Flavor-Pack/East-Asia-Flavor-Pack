"""Refit the original EAFP Jeonrip, retaining its UVs, skin and decorations.

Run python build.py [original.mesh]. A clean checkout can read the original
from git. Never accumulate the fit by applying it to a previously fitted mesh.
"""
from pathlib import Path
from hashlib import sha256
import subprocess
import sys

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parents[1] / 'Daewonsu/coat'))
from rig import attribute

PATH = 'gfx/models/portraits/attachments/male_headgear/korean_lia/04/male_headgear_korean_eafp_04.mesh'
SOURCE = '888d95d851da44e6900c81e59a5a28ad69851adb'
DIGEST = '39a6a8208d53aab5d1f074dc109a4758adc2934d7b485d4bb225f1889ffc31b3'


def smooth(t):
    v = np.clip(t, 0., 1.)
    return v * v * (3. - 2. * v)


def fit(p):
    x, y, z = p.T
    i = np.arange(len(p))
    band = i < 346
    cord = (((8165 <= i) & (i < 8416)) | ((17925 <= i) & (i < 19302))) & (y < 58.)

    # Move all brim fittings, the plume and its socket with the crown.
    q = p * [.944, .97, .961] + [0., -.30, 0.]

    # Reduce the forehead gap and the tilt of the lining. Allow room behind
    # the temples for the cap1 hair and the widest part of the skull.
    a, b, c = p[band].T
    lower = smooth((55.7 - b) / 3.3)
    q[band, 0] = a * (1. - .009 * lower + .046 * np.exp(-((c - 5.7) / 3.6)**2))
    q[band, 2] = c * (.985 - .043 * lower + .032 * smooth((c - 1.) / 5.)
                      + .046 * np.exp(-((c - 6.) / 3.45)**2))
    inset = -.53 + 2. * smooth((-c - 3.) / 8.) - .12 * smooth((c - 3.) / 8.)
    q[band, 1] = b - (inset * lower + .12)

    # Drop the rear edge over the trimmed cap1 hairline. Ease the sides
    # slightly around the widest part of the skull, clear of the buckles.
    u, v, w = q[:267].T
    rear = smooth((w - 1.85) / 5.8) * smooth((53.45 - v) / 2.75)
    u += .038 * rear * u
    w += .038 * rear * w
    v -= 2.14 * rear

    # Route both rows of beads below the jaw. Limit the drop at the ends
    # of the knot so the short tassels stay clear of the standing collar.
    a, b, c = p[cord].T
    jaw, anchor = smooth((44. - b) / 8.5), smooth((b - 45.) / 10.)
    q[cord, 0] = a * (1.004 + .074 * smooth((b - 45.) / 5.) + .045 * jaw)
    q[cord, 1] = b - (.37 + 1.58 * anchor + 1.96 * jaw * smooth((b - 28.) / 6.))
    q[cord, 2] = c - .89 * jaw + .11 * anchor

    # Tuck the blue lining under the crown and brim, preserving the
    # shared outer rim and the forehead band's clearance above the hair.
    u, v, w = q[13012:13424].T
    crown = smooth((v - 54.25) / 3.75)
    radius = np.hypot(u, w + 1.)
    tuck = .64 * crown / np.maximum(radius, 3.)
    u -= tuck * u
    w -= tuck * (w + 1.)
    v -= .15 * crown + .28 * smooth((radius - 10.) / 4.) * smooth((21. - radius) / 1.5)
    return q


def unit(v):
    return v / np.maximum(1.e-9, np.linalg.norm(v, axis=1, keepdims=True))


def refit(raw):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Expected the original 04 Jeonrip from ' + SOURCE)
    data = bytearray(raw)
    points = attribute(data, b'p', 3)
    rest = points.astype(float)
    points[:] = fit(rest)
    attribute(data, b'min', 3)[:] = points.min(0)
    attribute(data, b'max', 3)[:] = points.max(0)

    # Use the shorter diagonal at the right rear of the lining. The long
    # edge passed through the skull in wider heads despite its ends clearing.
    faces = attribute(data, b'tri', 3)
    faces[(faces == [156, 135, 153]).all(1)] = [156, 135, 149]
    faces[(faces == [153, 135, 149]).all(1)] = [156, 149, 153]

    # Transport the original smooth tangent frames through the local warp.
    n = attribute(data, b'n', 3)
    ta = attribute(data, b'ta', 4)
    jac = np.stack([(fit(rest + v) - fit(rest - v)) / .002 for v in np.eye(3) * .001], axis=2)
    assert np.all(np.linalg.det(jac) > 0.)
    n[:] = unit(np.einsum('nji,nj->ni', np.linalg.inv(jac), n))
    tangent = np.einsum('nij,nj->ni', jac, ta[:, :3])
    ta[:, :3] = unit(tangent - n * (tangent * n).sum(1, keepdims=True))
    assert np.isfinite(points).all() and np.isfinite(n).all() and np.isfinite(ta).all()
    return data


if __name__ == '__main__':
    source = (Path(sys.argv[1]).read_bytes() if len(sys.argv) > 1 else
              subprocess.check_output(['git', 'show', SOURCE + ':' + PATH], cwd=ROOT))
    (ROOT / PATH).write_bytes(refit(source))
