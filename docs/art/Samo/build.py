"""Refit the EAFP Samo for cap1 hair. Read the original mesh from Git or --source."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / 'Daewonsu/coat'))
from outfit_io import unit
from rig import attribute

MESH = 'gfx/models/portraits/attachments/male_headgear/korean_lia/06/male_headgear_korean_eafp_06.mesh'
SOURCE = '3bc702d320cd4b8ebc15c9fbbd2a02979dfa6ed4'
DIGEST = '088d7b8fb5e4424290eaf441075ba484b53fa41e51c4ee37327f0c6ea5ffeba4'


def smooth(x):
    t = np.clip(x, 0., 1.)
    return t * t * (3. - 2. * t)


def fit(p):
    x, y, z = p.T  # Head space in cm, +Y up, +Z towards the nape.
    # Carry the wing roots and fastenings with the shell. Fade out before
    # the wing tips, brow and crown so their original profile stays intact.
    band = smooth((58. - y) / 7.) * smooth((13. - abs(x)) / 4.)
    rear = smooth((z - 1.) / 7.)
    q = p.copy()
    q[:, 0] += x * band * (.095 - .015 * rear) * smooth((z + 10.) / 5.)
    q[:, 2] += z * band * .09 * rear

    # Only the shell, lining and joined rim follow the cropped rear hairline.
    shell = slice(3207, 3880)
    q[shell, 1] -= 2.85 * smooth(z[shell] / 11.5) * smooth((53. - y[shell]) / 3.3)
    return q


def refit(raw):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Expected the original 06 Samo from ' + SOURCE)
    data = bytearray(raw)
    points = attribute(data, b'p', 3)
    rest = points.astype(float)
    points[:] = fit(rest)

    # Transport the original smooth normals and UV tangents through the warp.
    moved = np.any(points != rest, axis=1)
    jac = np.stack([(fit(rest + d) - fit(rest - d)) / .002
                    for d in np.eye(3) * .001], axis=2)[moved]
    if not np.all(np.linalg.det(jac) > 0.):
        raise ValueError('Non-invertible band deformation')
    n = attribute(data, b'n', 3)
    t = attribute(data, b'ta', 4)[:, :3]
    n[moved] = unit(np.einsum('nji,nj->ni', np.linalg.inv(jac), n[moved]))
    tangent = np.einsum('nij,nj->ni', jac, t[moved])
    t[moved] = unit(tangent - n[moved] * (tangent * n[moved]).sum(1, keepdims=True))

    lo, hi = points.min(0), points.max(0)
    center = (lo + hi) / 2
    attribute(data, b'min', 3)[:] = lo
    attribute(data, b'max', 3)[:] = hi
    radius = np.linalg.norm(points - center, axis=1).max()
    attribute(data, b'boundingsphere', 4)[:] = np.r_[center, radius + .01]
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / MESH)
    args = parser.parse_args()
    source = (args.source.read_bytes() if args.source else
              subprocess.check_output(['git', 'show', SOURCE + ':' + MESH], cwd=ROOT))
    args.output.write_bytes(refit(source))
