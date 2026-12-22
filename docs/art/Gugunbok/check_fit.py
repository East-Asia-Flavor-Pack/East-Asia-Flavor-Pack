"""Test the fitted Gugunbok against an installed Victoria 3 male body.

blender -b --factory-startup --python-exit-code 1 -P check_fit.py -- GAME --all

The body wears the four shrink morphs used in eafp_clothes.txt. Visibility
samples and intersecting triangle pairs answer different questions. Contact
with a lining can be hidden, and skin may show through an open seam without
intersecting any triangle. Inspect reported points with try_on.py.
"""
import argparse
from contextlib import ExitStack
import csv
from pathlib import Path
import sys

import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'Daewonsu'))
import fitting
from poses import _clip
from rig import OUTFITS

SHAPES = {'base': 1., 'fat': .45, 'thin': .45, 'thick': .45, 'old': 1., 'gaunt': 1.}
ANGLES = tuple(range(0, 360, 45))
RAYS = [(np.sin(a), .05, -np.cos(a)) for a in np.deg2rad(ANGLES)]


def frames(game, full, officer=False):
    if not full and not officer:
        return [('idle2_1', 0), ('idle2_2', 150), ('idle1_1', 0), ('idle4_1', 150),
                ('idle5_1', 0), ('idle6_1', 150), ('idle7_2', 150), ('idle8_2', 150)]
    folder = game/'gfx/models/portraits'
    samples = []
    pattern = 'male_body_idle2_*.anim' if officer else 'male_body_idle[1-8]_*.anim'
    for path in sorted((folder/'male_body').glob(pattern)):
        pose = path.stem.removeprefix('male_body_')
        head = folder/'male_head'/('male_head_'+pose+'.anim')
        end = min(len(_clip(p)[1]['t'][2]) for p in (path, head))-1
        indices = {0, end//2, end}
        if officer:
            indices.update(range(0, end, 15))
        samples.extend((pose, i) for i in sorted(indices))
    if not samples:
        raise FileNotFoundError('No male idle clips found in '+str(folder))
    return samples


def tree(obj):
    return BVHTree.FromPolygons(obj.p.tolist(), obj.tri.tolist(), all_triangles=True)


def wrist_axis(rest):
    # Distance along the forearm from the opening in the relaxed bind pose.
    x, y, z = rest.T
    return (abs(x)-49.62)*.591 - (y-98.95)*.687 - (z+5.8)*.273


def cuff_windows(coat):
    """Temporary caps across the two moving sleeve mouths to label sight lines."""
    # In this UV atlas the narrow band at the end of each sleeve has its
    # own island. Make a fan from its edges and local centre. These caps
    # are only used to classify rays, never to hide exposed samples.
    u, v = coat.uv.T
    x = coat.rest[:, 0]
    windows = {}
    for side in (-1, 1):
        band = (side*x > 35) & (u < .145) & (v > .946)
        faces = coat.tri[band[coat.tri].all(axis=1)]
        if not len(faces):
            raise ValueError('Missing Gugunbok cuff UV island')
        vertices, lookup = np.unique(faces.ravel(), return_inverse=True)
        points = coat.p[vertices]
        rim = lookup.reshape(-1, 3)
        triangles = np.column_stack((rim.ravel(), rim[:, [1, 2, 0]].ravel(),
                                     np.full(rim.size, len(points))))
        windows[side] = BVHTree.FromPolygons(np.vstack((points, points.mean(0))).tolist(),
                                             triangles.tolist(), all_triangles=True)
    return windows


def samples(body, covered, ids):
    # Sample all covered vertices, plus faces and edges where the two
    # surfaces meet. Keep a matching rest-space location for diagnosis.
    tri = body.tri[np.unique(ids)]
    tri = tri[covered[tri].all(axis=1)]
    edges = np.column_stack((tri.ravel(), tri[:, [1, 2, 0]].ravel()))
    edges = np.unique(np.sort(edges, axis=1), axis=0)
    points = np.column_stack((body.p, body.rest))
    return np.vstack((points[covered], points[tri].mean(1), points[edges].mean(1)))


def visible(point, ray, cloth, head, skin):
    if cloth.ray_cast(point, ray)[0] is not None or head.ray_cast(point, ray)[0] is not None:
        return False
    start = tuple(p + .01*d for p, d in zip(point, ray))
    if skin.ray_cast(start, ray)[0] is not None:
        return False
    # Confirm either neighbouring direction to reject grazing misses.
    x, y, z = ray
    return any(cloth.ray_cast(point, (x+e*z, y+.7*e, z-e*x))[0] is None
               for e in (-.001, .001))


def check(parts, covered, brief, details, key):
    coat, body = parts['coat'], parts['body']
    cloth, skin, head = tree(coat), tree(body), tree(parts['head'])
    windows = cuff_windows(coat)
    pairs = np.asarray(cloth.overlap(skin), dtype=int).reshape(-1, 2)
    source, target = coat.tri[pairs[:, 0]], body.tri[pairs[:, 1]]
    # Same-arm cuff contact is expected. Separately flag contact with the
    # torso, skirt or opposite sleeve, including fingers hidden behind cloth.
    hand = ~covered[target].any(axis=1)
    garment_x = coat.rest[source, 0].mean(1)
    body_x = body.rest[target, 0].mean(1)
    own_cuff = np.sign(body_x)*garment_x > 35
    crossing = np.count_nonzero(hand & ~own_cuff)
    cuff = np.count_nonzero(hand & own_cuff)
    exposed = dict(body=0, boots=0, open_cuff=0)
    for row in samples(body, covered, pairs[:, 1]).tolist():
        p, rest = row[:3], row[3:]
        x, y, z = rest
        seen = None
        for angle, ray in zip(ANGLES, RAYS):
            if not visible(p, ray, cloth, head, skin):
                continue
            # In idle6 the camera can look up an entire raised sleeve to
            # the elbow. Classify only rays crossing that arm's own cuff.
            if abs(x) > 20 and windows[1 if x > 0 else -1].ray_cast(p, ray)[0] is not None:
                seen = 'open_cuff', angle
                continue
            seen = ('boots' if y < 12 else 'body'), angle
            break
        if seen is None:
            continue
        zone, angle = seen
        exposed[zone] += 1
        if details:
            _, _, face, gap = cloth.find_nearest(p)
            vertices = coat.tri[face]
            coords = np.r_[p, rest, coat.rest[vertices].mean(0), gap]
            details.writerow([*key, zone, angle, *np.round(coords, 4), *vertices])
    if brief:
        brief.writerow([*key, *exposed.values(), crossing, cuff])
    return np.array([*exposed.values(), crossing, cuff])


def writer(stack, path, columns):
    if path is not None:
        out = csv.writer(stack.enter_context(path.open('w', encoding='utf-8', newline='')))
        out.writerow(['shape', 'weight', 'pose', 'frame', *columns.split()])
        return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('--folder', type=Path, default=OUTFITS/'gugunbok')
    batch = parser.add_mutually_exclusive_group()
    batch.add_argument('--all', action='store_true', help='first, middle and last frame of every idle')
    batch.add_argument('--officer', action='store_true',
                       help='sample the baton poses every 15 frames plus midpoint and end')
    parser.add_argument('--shapes', choices=SHAPES, nargs='+', default=list(SHAPES))
    parser.add_argument('--csv', type=Path, help='one count summary per frame')
    parser.add_argument('--details', type=Path, help='all visible samples with nearest garment triangles')
    parser.add_argument('--strict', action='store_true', help='fail on exposed skin outside the cuffs')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    fitting.PARTS = {'coat': args.folder/'male_outfit_korean_gugunbok'}
    poses = frames(args.game, args.all, args.officer)
    rest = fitting.fitted(args.game, beard=False, hair=None)['body'].rest
    x = abs(rest[:, 0])
    covered = (x < 40) | ((x < 48) & (wrist_axis(rest) < -2.5))
    failures = 0
    cols = 'body boots open_cuff hand_other_pairs hand_own_cuff_pairs'
    print('Frames with hits / maximum per frame:', cols)
    with ExitStack() as stack:
        brief = writer(stack, args.csv, cols)
        details = writer(stack, args.details, 'zone azimuth x y z rest_x rest_y rest_z '
                         'garment_x garment_y garment_z gap_cm v1 v2 v3')
        for shape in args.shapes:
            weight = SHAPES[shape]
            counts = []
            for pose, frame in poses:
                parts = fitting.fitted(args.game, pose, frame, None if shape == 'base' else shape,
                                       weight, beard=False, hair=None)
                counts.append(check(parts, covered, brief, details, (shape, weight, pose, frame)))
            counts = np.asarray(counts)
            failures += np.count_nonzero(counts[:, :2].any(axis=1))
            print(shape, weight, len(poses), np.count_nonzero(counts, axis=0), '/',
                  counts.max(axis=0), flush=True)
    print('Frames with visible samples outside the cuff openings:', failures,
          'of', len(args.shapes)*len(poses))
    if args.strict and failures:
        raise RuntimeError('Inspect the exposed sample locations reported by --details')


if __name__ == '__main__':
    main()
