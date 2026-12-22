"""Fit the EAFP Jeonrip against the installed game head, cap1 hair and coat.

blender -b --factory-startup --python-exit-code 1 -P check_fit.py -- GAME [ORIGINAL_MESH]
"""
from pathlib import Path
import sys

import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'Daewonsu'))
import fitting
from poses import _clip
from rig import attribute


def surface(path):
    buf = path.read_bytes()
    return attribute(buf, b'p', 3), attribute(buf, b'tri', 3)


def tree(p, t):
    return BVHTree.FromPolygons(p, t, all_triangles=True)


def stationary(root, hat, original):
    head = root / 'male_head'
    base, faces = surface(head / 'male_head.mesh')

    def delta(key):
        return surface(head / f'blendshapes/male_head_bs_{key}.mesh')[0] - base

    east = base + .95 * delta('asian_east')
    models = {f'width {scale}': tree(base * [scale, 1, scale], faces)
              for scale in (1., 1.03, 1.06)}
    models['asian_east'] = tree(east, faces)
    for key, weight in [('fat', .45), ('gaunt', 1.)]:
        models[key] = tree(east + weight * (delta(key + '_head') + delta(key + '_body')), faces)
    hair = root / 'attachments/male_hair/european/male_hair_european_04/male_hair_european_04_cap1.mesh'
    models['cap1'] = tree(*surface(hair))
    for path in ([original, hat] if original else [hat]):
        p, t = surface(path)
        band = p[160:267]
        gap = [models['asian_east'].find_nearest(v)[3] for v in band if v[2] < -8.]
        print(path)
        print('Band width/depth, forehead gap, brim width (cm):',
              np.ptp(band[:, 0]), np.ptp(band[:, 2]), np.mean(gap), np.ptp(p[12227:13424, 0]))
        mesh = tree(p, t)
        hits = {k: len(mesh.overlap(v)) for k, v in models.items()}
        print('Triangle pairs', hits)
        if path == hat:
            assert not any(hits.values())


def moving(game, attachments, hat):
    fitting.PARTS = {
        'helmet': hat.with_suffix(''),
        'coat': attachments / 'male_outfits/korean/gugunbok/male_outfit_korean_gugunbok',
    }
    frames = []
    for clip in sorted((game / 'gfx/models/portraits/male_body').glob('male_body_idle[1-8]_*.anim')):
        name = clip.stem.removeprefix('male_body_')
        last = len(_clip(clip)[1]['t'][2]) - 1
        frames.extend((name, f) for f in (0, last // 2, last))
    assert frames
    failures = {}
    for shape, weight in [(None, 1.), ('gaunt', 1.), ('fat', .45)]:
        for pose, frame in frames:
            parts = fitting.fitted(game, pose, frame, shape, weight, beard=False, hair='european_04_cap1')
            cap = parts['helmet']
            mesh = tree(cap.p, cap.tri)
            for key in ('head', 'hair', 'coat'):
                part = parts[key]
                pairs = mesh.overlap(tree(part.p, part.tri))
                if pairs:
                    v = cap.rest[np.unique(cap.tri[[a for a, b in pairs]])]
                    print(key, pose, frame, shape, len(pairs), v.min(0).round(2), v.max(0).round(2))
                    failures[key] = failures.get(key, 0) + 1
        print(shape, len(frames), 'frames checked', flush=True)
    print('Failed frames by target', failures)
    assert not failures


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]
    game = Path(args[0])
    attachments = HERE.parents[3] / 'gfx/models/portraits/attachments'
    hat = attachments / 'male_headgear/korean_lia/04/male_headgear_korean_eafp_04.mesh'
    stationary(game / 'gfx/models/portraits', hat, Path(args[1]) if len(args) > 1 else None)
    moving(game, attachments, hat)
