"""Run in Blender, -- GAME [--out STAGING] [--all]. No game data is written."""

import argparse
import sys
from pathlib import Path

import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from Seonbi.robes.check_fit import frames, volume, leaks, fitting
from assemble import chamjang_parts
from rig import attribute


def check(game, source, full):
    pieces = chamjang_parts(source)
    fitting.PARTS = {}
    rest = fitting.fitted(game, beard=False)
    x, y, z = rest['body'].rest.T
    forearm = (abs(x) - 49.62) * 0.591 - (y - 98.95) * 0.687 - (z + 5.8) * 0.273
    covered = (abs(x) < 40) | ((abs(x) < 48) & (forearm < -2.5))
    head = rest['head']
    plain = attribute(head.path.read_bytes(), b'p', 3)
    cap = pieces['helmet'].with_suffix('.mesh').read_bytes()
    points, faces = attribute(cap, b'p', 3), attribute(cap, b'tri', 3)
    hat = BVHTree.FromPolygons(points, faces, all_triangles=True)
    samples = {str(size): plain * [size, 1, size] for size in (1.0, 1.03, 1.06)}
    for shape, weight in [(None, 1.0), ('gaunt', 1.0), ('fat', 0.45)]:
        samples[shape or 'asian_east'] = fitting.fitted(game, shape=shape, weight=weight, beard=False)[
            'head'
        ].rest
    errors = 0
    for label, pts in samples.items():
        hits = hat.overlap(BVHTree.FromPolygons(pts, head.tri, all_triangles=True))
        print('rest', label, 'hat vs head', len(hits), flush=True)
        if hits:
            print('contact region', points[np.unique(faces[[i for i, _ in hits]])].round(2))
        errors += bool(hits)
    poses = frames(game, full)
    fitting.PARTS = pieces
    for shape, weight in [(None, 1.0), ('gaunt', 1.0), ('fat', 0.45)]:
        failures = 0
        for pose, frame in poses:
            parts = fitting.fitted(game, pose, frame, shape, weight, beard=False)
            skin = list(leaks(parts, covered))
            hat = volume(parts['helmet'])
            contacts = [len(hat.overlap(volume(parts[k]))) for k in ('head', 'hair')]
            if skin or any(contacts):
                print(
                    shape,
                    pose,
                    frame,
                    'skin',
                    len(skin),
                    np.round(skin[:1], 2),
                    'hat vs head/hair',
                    contacts,
                    flush=True,
                )
                failures += 1
        errors += failures
        print(shape or 'base', weight, 'failed', failures, 'of', len(poses), flush=True)
    if errors:
        raise RuntimeError(f'Check {errors} failed samples')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('game', type=Path)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--all', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1 :])
    check(args.game, args.out, args.all)
