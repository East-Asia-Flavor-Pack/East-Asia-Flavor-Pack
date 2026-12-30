"""Blender background test: check_fit.py -- GAME [SAMO.mesh]"""
from pathlib import Path
import sys

from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'Seonbi'))
from robes.check_fit import frames, volume
from studio import fitting, OUTFITS, attribute


def check(game, hat):
    fitting.PARTS = {
        'helmet': hat.with_suffix(''),
        'coat': OUTFITS / 'dallyeong/male_outfit_korean_dallyeong',
    }
    poses = [('rest', 0), *frames(game, full=True)]
    for shape, weight in [(None, 1.), ('gaunt', 1.), ('fat', .45)]:
        for pose, frame in poses:
            parts = fitting.fitted(game, pose, frame, shape, weight, beard=False, hair='european_04_cap1')
            cap = volume(parts['helmet'])
            for key in ('head', 'hair', 'coat'):
                hits = cap.overlap(volume(parts[key]))
                if hits:
                    raise RuntimeError(f'{shape or "base"} {pose}:{frame} {key}: {len(hits)} intersecting triangle pairs')
        print(shape or 'base', len(poses), 'frames clear of head, cap1 hair and dallyeong')

    # Stress the unposed band with wider heads in the same local coordinates.
    raw = (game / 'gfx/models/portraits/male_head/male_head.mesh').read_bytes()
    p, tri = attribute(raw, b'p', 3), attribute(raw, b'tri', 3)
    raw = hat.read_bytes()
    mesh = BVHTree.FromPolygons(attribute(raw, b'p', 3), attribute(raw, b'tri', 3), all_triangles=True)
    for scale in (1., 1.03, 1.06):
        head = BVHTree.FromPolygons(p * [scale, 1., scale], tri, all_triangles=True)
        if mesh.overlap(head):
            raise RuntimeError(f'Head collision at width/depth scale {scale}')


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]
    default = OUTFITS.parents[1] / 'male_headgear/korean_lia/06/male_headgear_korean_eafp_06.mesh'
    check(Path(args[0]), Path(args[1]) if len(args) > 1 else default)
