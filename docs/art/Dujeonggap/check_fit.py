"""Run in Blender against the local game only. Does not save any character data."""
import argparse
from pathlib import Path
import sys

import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ART/'Daewonsu'),str(ART/'Seonbi'),str(ART)]
import fitting
from rig import OUTFITS
from Gugunbok.check_fit import frames, wrist_axis, check, tree
from Gugunbok.jeonrip.check_fit import stationary


def boot_contacts(coat):
    """The skin test cannot see one garment penetrating another.

    Tailor.undercoat keeps the outer dongdari first, then (after removal
    of the vest) the tall boot shafts at 5278:5728. Test the entire shaft.
    """
    def panel(start, end):
        t = coat.tri
        faces = t[((t >= start) & (t < end)).all(axis=1)] - start
        assert len(faces)
        return BVHTree.FromPolygons(coat.p[start:end].tolist(), faces.tolist(), all_triangles=True)

    return len(panel(0, 1552).overlap(panel(5278, 5728)))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('game', type=Path)
    cli.add_argument('--out', type=Path, default=OUTFITS/'dujeonggap')
    cli.add_argument('--all', action='store_true')
    args = cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    hat = OUTFITS.parents[1]/'male_headgear/korean_lia/04/male_headgear_korean_eafp_04'
    stationary(args.game/'gfx/models/portraits',hat.with_suffix('.mesh'),None)
    fitting.PARTS = {'coat':args.out/'male_outfit_korean_dujeonggap','helmet':hat}
    rest = fitting.fitted(args.game,beard=False,hair=None)['body'].rest
    x = abs(rest[:,0])
    covered = (x < 40) | ((x < 48) & (wrist_axis(rest) < -2.5))
    samples = [('rest',0)] + frames(args.game,args.all)
    total = 0
    for shape, weight in [(None,1.),('gaunt',1.),('fat',.45)]:
        failed = 0
        contacts = []
        results = []
        for pose, frame in samples:
            parts = fitting.fitted(args.game,pose,frame,shape,weight,beard=False)
            counts = check(parts,covered,None,None,(shape,weight,pose,frame))
            results.append(counts)
            contacts.append(boot_contacts(parts['coat']))
            cap = tree(parts['helmet'])
            hits = [len(cap.overlap(tree(parts[tag]))) for tag in ('head','hair','coat')]
            if any(counts[:2]) or any(hits) or contacts[-1]:
                print(pose,frame,'skin, boots, cuff, hands',counts,'hat hits',hits,
                      'boot / hem pairs',contacts[-1],flush=True)
                failed += 1
        print('Rest / moving max (body, feet, cuff, hand-other, hand-own, boot-hem):',
              [*results[0],contacts[0]], [*np.max(results[1:],axis=0),max(contacts[1:])])
        print(shape, weight, failed, 'failed of',len(samples),flush=True)
        total += failed
    if total:
        raise RuntimeError(f'Check visible intersections in {total} samples')


if __name__ == '__main__':
    main()
