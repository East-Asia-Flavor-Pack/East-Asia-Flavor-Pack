"""Build the crown prince's gonryongpo and uncarved jade belt for Victoria 3."""
import argparse
from pathlib import Path
import sys

import numpy as np
from numpy import cos, pi, sin

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE.parent), str(HERE.parent / 'Dallyeong')]
from Dallyeong.build import Dallyeong
from robes.build import Robe, ramp
from outfit_io import save_dds, save_mesh
from rig import OUTFITS
import fabric

STEM = 'male_outfit_korean_gonryongpo_seja'
DEST = OUTFITS / 'gonryongpo_seja'


class Gonryongpo(Dallyeong):
    def __init__(self):
        # No crane badges, belt or other trim from the original GLB.
        super().__init__(source=None)

    def fit_panels(self, cloth):
        p = super().fit_panels(cloth)
        # A little more ease under the arm and around the waist than the official.
        p[:, 0] *= 1. + .034*ramp((136.-p[:, 1])/24.)
        return p

    def band(self):
        # Black satin over leather, a narrow gilt line inside each turned edge.
        # The body of the belt follows one cross-section so the top and bottom
        # of each rigid plaque share the same curvature.
        def belt(a, y, relief):
            a, y, relief = np.broadcast_arrays(a, y, relief)
            p = self.section(a, np.full_like(a, 105.4), relief)
            p[..., 1] = 105.4 + y - .32*cos(a)
            return p

        a = np.linspace(-pi, pi, 81)
        edges = [(3.2, -.2), (3.2, 1.28), (3.02, 1.52), (-3.02, 1.52),
                 (-3.2, 1.28), (-3.2, -.2)]
        self.grid([belt(a, y, r) for y, r in edges], 'ink')
        for h in (-2.79, 2.79):
            self.grid([belt(a, h+dy, r) for dy, r in
                       [(.12, 1.5), (.08, 1.61), (-.08, 1.61), (-.12, 1.5)]], 'brass')

        # Vary the width of the centre, side and rear stones. A chamfered gold
        # seat frames a shallow convex stone, without the king's carved motif.
        t = np.linspace(-pi, pi, 21)
        u, v = [np.sign(x)*abs(x)**.44 for x in np.round([sin(t), cos(t)], 10)]
        spans = np.array([8, 3, 5, 5, 4] + [6]*11 + [4, 5, 5, 3])
        spans = spans * (2*pi / spans.sum())
        for mid, span in zip(spans.cumsum() - (spans + spans[0])/2, spans):
            def outline(size, depth):
                return belt(mid + u*size*(span/2-.028), v*size*2.24, depth)

            self.grid([outline(1., 1.34), outline(1., 1.83), outline(.95, 1.96),
                       outline(.81, 1.96)], 'brass')
            size = np.array([.88, .85, .77, .58, .30, .025])[:, None]
            depth = np.array([1.89, 2.05, 2.17, 2.20, 2.22, 2.23])[:, None]
            coords = outline(size, depth)
            self.grid(coords, 'jade', tex=(.5+.52*size*u, .5-.52*size*v))
            # Close the small central oval with a fan using the existing rim.
            start = self.count - len(t)
            self.faces.append(start + np.array([[0, j, j+1] for j in range(1, len(t)-2)]))

    def shoes(self, side):
        start = len(self.uv)
        Robe.shoes(self, side)
        # Continue the black upper up the ankle beneath the hem.
        origin = fabric.uv('snow', 0., 0.)
        uv = (self.uv[start]-origin) / (fabric.uv('snow', 1., 1.)-origin)
        self.uv[start] = fabric.uv('shoe', *uv.T)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=DEST)
    parser.add_argument('--mesh-only', action='store_true')
    args = parser.parse_args()
    parts = Gonryongpo().build()
    print(len(parts[0]), 'vertices,', len(parts[1]), 'triangles')
    save_mesh(args.output, STEM, *parts)
    if not args.mesh_only:
        from silk import atlas
        for key, pixels in zip(('diffuse', 'normal', 'properties'), atlas()):
            save_dds(args.output / f'{STEM}_{key}.dds', pixels)


if __name__ == '__main__':
    main()
