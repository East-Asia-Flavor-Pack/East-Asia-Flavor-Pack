"""Mount the Joseon officer's rigid baton on the game's left-hand prop joint.

Coordinates are Victoria 3 portrait centimetres. Only the local installation
supplies the body rig and its clips. See zz_eafp_deungchae.txt for pose usage.

python -B baton.py fit SOURCE.mesh OUTPUT.mesh
blender -b --factory-startup --python-exit-code 1 -P baton.py -- check GAME
"""
from functools import lru_cache
from pathlib import Path
import sys
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / 'Daewonsu'
sys.dont_write_bytecode = True
search = sys.path.copy()
try:
    sys.path[:0] = [str(TOOLS), str(TOOLS / 'coat')]
    from poses import bind_matrices, bone_names, skin_matrices
    from rig import attribute
finally:
    sys.path[:] = search

PROP = HERE.parents[2] / 'gfx/models/portraits/attachments/props/lia_korean/eafp_prop_deungchae.mesh'


@lru_cache(maxsize=2)
def _local(path):
    buf = path.read_bytes()
    return tuple(attribute(buf, k, n) for k, n in ((b'p', 3), (b'n', 3), (b'tri', 3), (b'u0', 2)))


def mount(game, pose, frame, skin=None):
    """Transform local prop vertices into the posed body coordinate system."""
    mesh = Path(game) / 'gfx/models/portraits/male_body/male_body.mesh'
    joint = bone_names(mesh).index('bn_l_prop')
    if skin is None:
        skin = np.eye(4) if pose == 'rest' else skin_matrices(pose, frame, game=game)[joint]
    else:
        skin = skin[joint]
    # The prop is a rigid child, so undo the skinning matrix's inverse bind.
    return skin @ bind_matrices(mesh)[joint]


def deungchae(game, pose='idle2_1', frame=0, skin=None, folder=None):
    """Return the same render attributes as fitting.Surface for the baton."""
    p, n, tri, uv = _local(Path(folder) / PROP.name if folder else PROP)
    world = mount(game, pose, frame, skin)
    linear = world[:3, :3]
    normals = n @ np.linalg.inv(linear)
    normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-8)
    return SimpleNamespace(path=PROP, p=p @ linear.T + world[:3, 3], n=normals,
                           tri=tri, uv=uv, rest=p)


def grip_axis(p):
    """The two 14-sided rings straddling the fist, excluding the UV seam."""
    if p.shape != (6432, 3):
        raise ValueError('Expected the EAFP deungchae mesh')
    a, b = (p[i:i+14].astype(float).mean(axis=0) for i in (1137, 1167))
    direction = (b-a) / (b[2]-a[2])
    return a - a[2]*direction, direction


def fit(source, output):
    """Align a straight shaft to the finger tunnel of both vanilla idle2 clips."""
    data = bytearray(source.read_bytes())
    p = attribute(data, b'p', 3)
    origin, axis = grip_axis(p)
    target = np.array([.32, .53, 0.])
    line = np.array([.11, .04, 1.])
    # Shortest rotation of the entire rigid prop, including ribbons and fittings.
    u, v = (d / np.linalg.norm(d) for d in (axis, line))
    x, y, z = np.cross(u, v)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    rotation = np.eye(3) + k + k @ k / (1 + u @ v)
    p[:] = (p - origin) @ rotation.T + target
    for key, size in ((b'n', 3), (b'ta', 4)):
        vectors = attribute(data, key, size)
        vectors[:, :3] = vectors[:, :3] @ rotation.T
    lo, hi = p.min(axis=0), p.max(axis=0)
    center = .5 * (lo + hi)
    radius = np.linalg.norm(p-center, axis=1).max() + .001
    attribute(data, b'min', 3)[:] = lo
    attribute(data, b'max', 3)[:] = hi
    attribute(data, b'boundingsphere', 4)[:] = np.r_[center, radius]
    output.write_bytes(data)
    _local.cache_clear()


def check(game, stride=1, shape=None, weight=1., folder=None):
    """Verify that only the gripping hand touches the baton in both clips."""
    from mathutils.bvhtree import BVHTree

    paths = sys.path.copy()
    try:
        sys.path.insert(0, str(TOOLS))
        import fitting
        from poses import _clip
    finally:
        sys.path[:] = paths
    if stride < 1:
        raise ValueError('stride must be positive')
    mesh = game / 'gfx/models/portraits/male_body/male_body.mesh'
    data = mesh.read_bytes()
    indices, weights = (attribute(data, k, 4) for k in (b'ix', b'w'))
    primary = indices[np.arange(len(indices)), weights.argmax(axis=1)]
    fingers = [i for i, name in enumerate(bone_names(mesh))
               if name == 'bn_l_wrist' or name.startswith('bn_l_fi_')]
    hand = np.isin(primary, fingers)
    base = PROP.parents[2]
    previous = fitting.PARTS
    fitting.PARTS = {
        'coat': base / 'male_outfits/korean/gugunbok/male_outfit_korean_gugunbok',
        'helmet': base / 'male_headgear/korean_lia/04/male_headgear_korean_eafp_04',
    }
    if folder:
        fitting.PARTS['coat'] = folder / fitting.PARTS['coat'].name

    def surface(part):
        return BVHTree.FromPolygons(part.p.tolist(), part.tri.tolist(), all_triangles=True)

    try:
        for pose in ('idle2_1', 'idle2_2'):
            clip = mesh.with_name('male_body_' + pose + '.anim')
            last = len(_clip(clip)[1]['t'][2]) - 1
            frames = sorted(set(range(0, last+1, stride)) | {last})
            problems = []
            for frame in frames:
                pieces = fitting.fitted(game, pose, frame, shape, weight, beard=False, hair=None)
                stick = surface(deungchae(game, pose, frame))
                for name in ('coat', 'helmet', 'head', 'body'):
                    part = pieces[name]
                    hits = stick.overlap(surface(part))
                    if name == 'body':
                        if not hits:
                            problems.append((frame, 'no grip'))
                        elif not hand[part.tri[[j for _, j in hits]]].all():
                            problems.append((frame, 'body outside hand'))
                    elif hits:
                        problems.append((frame, name))
            print(pose, len(frames), 'frames,', len(problems), 'issues', flush=True)
            if problems:
                raise ValueError(problems[:10])
    finally:
        fitting.PARTS = previous


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    write = commands.add_parser('fit')
    write.add_argument('source', type=Path)
    write.add_argument('output', type=Path)
    read = commands.add_parser('check')
    read.add_argument('game', type=Path)
    read.add_argument('--stride', type=int, default=1)
    read.add_argument('--shape')
    read.add_argument('--weight', type=float, default=1.)
    read.add_argument('--folder', type=Path, help='Directory containing a staged coat and morphs')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else None)
    if args.command == 'fit':
        fit(args.source, args.output)
    else:
        check(args.game, args.stride, args.shape, args.weight, args.folder)
