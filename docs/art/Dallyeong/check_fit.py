"""Compare horizontal cuts and check for visible skin on the posed official."""
import argparse
from pathlib import Path
import sys

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'Seonbi'))
from robes.check_fit import fitting, frames, leaks
from studio import OUTFITS

COAT = OUTFITS / 'dallyeong/male_outfit_korean_dallyeong'


def widths(game, coat):
    root = game / 'gfx/models/portraits/attachments/male_outfits/korean'
    paths = [root / key / ('male_outfit_korean_' + key) for key in ('common_01', 'imperial_01')]
    body, _ = fitting.transform(game, 'rest', 0)
    print('Rest width in cm at Y = 141 / 111 / 52')
    for path in [*paths, coat]:
        surface = fitting.Surface(path.with_suffix('.mesh'), body)
        tri = surface.tri
        start = surface.rest[tri.ravel()]
        end = surface.rest[tri[:, [1, 2, 0]].ravel()]
        values = []
        for y in (141, 111, 52):
            sel = (start[:, 1] <= y) & (end[:, 1] > y)
            a, b = start[sel], end[sel]
            x = a[:, 0] + (b[:, 0]-a[:, 0]) * (y-a[:, 1]) / (b[:, 1]-a[:, 1])
            if y == 111:
                x = x[abs(x) < 23.]  # exclude both sleeves in the new cut
            values.append(f'{np.ptp(x):.2f}')
        print(path.name, *values, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('--coat', type=Path, default=COAT, help='Mesh path or stem')
    parser.add_argument('--all', action='store_true', help='First, middle and last frame of each idle')
    parser.add_argument('--compare', action='store_true', help='Measure the new pattern alongside vanilla')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    coat = args.coat.with_suffix('')
    if args.compare:
        widths(args.game, coat)
    poses = frames(args.game, args.all)
    fitting.PARTS = {'coat': coat}
    x, y, z = fitting.fitted(args.game, beard=False, hair=None)['body'].rest.T
    # Use the same hand and wrist exclusion as the other Joseon robes.
    forearm = (abs(x)-49.62)*.591 - (y-98.95)*.687 - (z+5.8)*.273
    covered = (abs(x) < 40) | ((abs(x) < 48) & (forearm < -2.5))
    total = 0
    for shape, weight in [(None, 1.), ('gaunt', 1.), ('fat', .45)]:
        failures = 0
        for pose, frame in poses:
            parts = fitting.fitted(args.game, pose, frame, shape, weight, beard=False, hair=None)
            points = np.array(list(leaks(parts, covered)))
            if len(points):
                print(shape, pose, frame, len(points), points.min(0).round(2), points.max(0).round(2))
                failures += 1
        print(shape or 'base', 'failed', failures, 'of', len(poses), flush=True)
        total += failures
    if total:
        raise RuntimeError(f'{total} frames with visible covered skin')


if __name__ == '__main__':
    main()
