"""Sample an installed Victoria 3 portrait clip without redistributing game data.

Set VICTORIA3_GAME to the game's "game" directory or pass game=Path(...).
Coordinates remain in the asset's game space (cm, +Y up, -Z front).
Skin matrices act on homogeneous column vectors. Frame indices start at zero.
"""
from functools import lru_cache
import os
from pathlib import Path
from struct import unpack_from

import numpy as np


def _attributes(data, pos):
    """Read consecutive scalar/vector properties of a PDX binary node."""
    props = {}
    while data.startswith(b'!', pos):
        size = data[pos + 1]
        pos += 2
        key = data[pos:pos + size].decode('ascii')
        pos += size
        kind, count = unpack_from('<cI', data, pos)
        pos += 5
        if kind == b's' and count == 1:
            size, = unpack_from('<I', data, pos)
            pos += 4
            props[key] = data[pos:pos + size].rstrip(b'\0').decode('ascii')
            pos += size
        elif kind in (b'f', b'i'):
            props[key] = np.frombuffer(data, '<f4' if kind == b'f' else '<i4', count, pos)
            pos += count * 4
        else:
            raise ValueError(f'Unexpected attribute {key} at byte {pos}')
    return props, pos


def _bones(data, pos, prefix):
    while data.startswith(prefix, pos):
        end = data.index(b'\0', pos)
        name = data[pos + len(prefix):end].decode('ascii').rsplit(':', 1)[-1]
        props, pos = _attributes(data, end + 1)
        yield name, props


@lru_cache(maxsize=12)
def _skeleton(path):
    data = path.read_bytes()
    tag = b'[[[skeleton\0'
    bones = sorted(_bones(data, data.index(tag) + len(tag), b'[[[['),
                   key=lambda bone: bone[1]['ix'][0])
    names = tuple(name for name, _ in bones)
    if not names or len(set(names)) != len(names):
        raise ValueError(f'Expected a populated skeleton with unique names in {path}')
    parents = [int(b.get('pa', [-1])[0]) for _, b in bones]
    inverse = np.tile(np.eye(4), (len(bones), 1, 1))
    for i, (_, b) in enumerate(bones):
        if b['ix'][0] != i or not -1 <= parents[i] < i:
            raise ValueError(f'Unsupported bone order in {path}')
        inverse[i, :3] = b['tx'].reshape(4, 3).T
    return names, parents, inverse


def bone_names(mesh):
    """Names in skin index order, without Maya namespaces."""
    return _skeleton(Path(mesh))[0]


def bind_matrices(mesh):
    """World-space rest transforms, indexed by the mesh's bone IDs."""
    return np.linalg.inv(_skeleton(Path(mesh))[2])


@lru_cache(maxsize=8)
def _clip(path):
    data = path.read_bytes()
    info, pos = _attributes(data, data.index(b'[info\0') + 6)
    bones = list(_bones(data, pos, b'[['))
    samples, _ = _attributes(data, data.index(b'[samples\0', pos) + 9)
    frames = int(info['sa'][0])
    if len(bones) != info['j'][0]:
        raise ValueError(f'Bone count mismatch in {path}')
    names = [name for name, _ in bones]
    channels = {}
    for key in 'tqs':
        # Animation tracks are packed by frame, then by animated bone in file order.
        initial = np.array([b[key] for _, b in bones], dtype=float)
        ids = [i for i, (_, b) in enumerate(bones) if key in b['sa']]
        values = samples.get(key, np.empty(0)).reshape(frames, len(ids), initial.shape[1])
        channels[key] = initial, ids, values
    return names, channels


def _local_matrices(path, frame):
    names, channels = _clip(path)
    transform = {}
    for key, (initial, ids, values) in channels.items():
        if not 0 <= frame < len(values):
            raise IndexError(f'{path.name} requires frame 0..{len(values) - 1}')
        transform[key] = initial.copy()
        transform[key][ids] = values[frame]
    q = transform['q']
    x, y, z, w = (q / np.linalg.norm(q, axis=1, keepdims=True)).T
    rotation = np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
        [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)],
    ]).transpose(2, 0, 1)
    local = np.tile(np.eye(4), (len(names), 1, 1))
    local[:, :3, :3] = rotation * transform['s'][:, None, :]
    local[:, :3, 3] = transform['t']
    return dict(zip(names, local))


def skin_matrices(pose='idle1_1', frame=0, game=None, mesh=None, part='male_body'):
    """Return (bones, 4, 4) skin matrices for a raw clip and a compatible mesh.

    Pass the filename stem without the rig prefix, e.g. 'idle5_1' for hands
    behind the back. If omitted, mesh defaults to the game's own part mesh.
    For part='male_head', use head-local vertices. The animation already contains
    a root transform. This function applies no additional torso attachment offsets.
    """
    game = game or os.getenv('VICTORIA3_GAME')
    if not game:
        raise ValueError("Pass game=Path(...) or set VICTORIA3_GAME to Victoria 3's game directory.")
    folder = Path(game) / 'gfx/models/portraits' / part
    names, parents, inverse = _skeleton(Path(mesh) if mesh else folder / (part + '.mesh'))
    tracks = _local_matrices(folder / f'{part}_{pose}.anim', frame)
    world = np.linalg.inv(inverse)
    for i, (name, parent) in enumerate(zip(names, parents)):
        if name in tracks:
            local = tracks[name]
        elif parent >= 0:
            local = inverse[parent] @ world[i]
        else:
            raise ValueError(f'{name} absent from {part}_{pose}.anim')
        world[i] = local if parent < 0 else world[parent] @ local
    return world @ inverse


def skin_points(points, indices, weights, matrices):
    """Apply linear blend skinning to positions using the PDX skin's index slots."""
    p = np.asarray(points, dtype=float)
    out = np.zeros_like(p)
    for ix, weight in zip(np.asarray(indices).T, np.asarray(weights).T):
        mask = (ix >= 0) & (weight > 0)
        transforms = matrices[ix[mask], :3]
        out[mask] += weight[mask, None] * (
            np.einsum('ijk,ik->ij', transforms[:, :, :3], p[mask]) + transforms[:, :, 3])
    return out
