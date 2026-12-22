"""Screen covered skin for portrait-visible breakthroughs in adult idle poses.

blender -b --factory-startup --python-exit-code 1 -P check_fit.py -- GAME [--all]
This does not require closed meshes. Intersections with hidden lining and
the cuffs are expected, so only visible body samples count as failures.
"""
from pathlib import Path
import argparse
import sys

import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'Daewonsu'))
sys.path.insert(0, str(HERE.parent))
from studio import PARTS, ROBES, fitting
from poses import _clip


def frames(game, full):
    if not full:
        return [('rest',0),('idle1_1',0),('idle4_1',150),('idle5_1',0),('idle8_2',150)]
    samples = []
    for clip in sorted((game/'gfx/models/portraits/male_body').glob('male_body_idle[1-8]_*.anim')):
        pose = clip.stem.removeprefix('male_body_')
        end = len(_clip(clip)[1]['t'][2])-1
        samples.extend((pose,frame) for frame in (0,end//2,end))
    if not samples:
        raise FileNotFoundError('No portrait idles in '+str(game))
    return samples


def volume(obj):
    return BVHTree.FromPolygons(obj.p.tolist(),obj.tri.tolist(),all_triangles=True)


def leaks(parts, covered):
    cloth, head, skin = [volume(parts[k]) for k in ('coat','head','body')]
    body = parts['body']
    # Sample the body vertices plus centres and edge midpoints of triangles
    # where the clothing intersects the underlying body.
    ids = np.unique([j for _,j in cloth.overlap(skin)]).astype(int)
    tri = body.tri[ids]
    p = body.p[tri[covered[tri].all(axis=1)]]
    samples = np.vstack((body.p[covered],p.mean(axis=1),
                         ((p+np.roll(p,1,axis=1))*.5).reshape(-1,3)))
    rays = [(np.sin(a),.05,-np.cos(a)) for a in np.arange(8)*np.pi/4]
    for point in samples.tolist():
        for ray in rays:
            if cloth.ray_cast(point,ray)[0] is not None or head.ray_cast(point,ray)[0] is not None:
                continue
            if skin.ray_cast(tuple(np.asarray(point)+.01*np.asarray(ray)),ray)[0] is not None:
                continue
            # Reject grazing misses along a shared triangle edge.
            x,y,z = ray
            if any(cloth.ray_cast(point,(x+e*z,y+.7*e,z-e*x))[0] is None for e in (-.001,.001)):
                yield point
                break


def compare(game):
    """Horizontal cuts in centimetres. The waist cut excludes the hanging arms."""
    folder = game/'gfx/models/portraits/attachments/male_outfits/korean'
    paths = {k:folder/k/('male_outfit_korean_'+k) for k in ('01_low','common_01')}
    paths.update({key:PARTS[key] for key in ROBES})
    body,_ = fitting.transform(game,'idle1_1',0)
    print('Model / shoulder Y141 / waist Y111 / skirt Y52 / idle1_1 rear Z at Y110')
    for key,path in paths.items():
        layer = fitting.Surface(path.with_suffix('.mesh'),body)
        def cut(points,level):
            a,b = points[layer.tri.ravel()],points[layer.tri[:,[1,2,0]].ravel()]
            keep = (a[:,1]<=level)&(b[:,1]>level)
            a,b = a[keep],b[keep]
            return a+(b-a)*((level-a[:,1])/(b[:,1]-a[:,1]))[:,None]
        waist = cut(layer.rest,111)[:,0]
        sizes = (np.ptp(cut(layer.rest,141)[:,0]),np.ptp(waist[abs(waist)<23]),
                 np.ptp(cut(layer.rest,52)[:,0]),cut(layer.p,110)[:,2].max())
        print(key,*(f'{value:.2f}' for value in sizes),flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('game',type=Path)
    parser.add_argument('--all',action='store_true')
    parser.add_argument('--compare',action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if args.compare:
        compare(args.game)
    poses = frames(args.game,args.all)
    failing = 0
    fitting.PARTS = {}
    x,y,z = fitting.fitted(args.game)['body'].rest.T
    forearm = (abs(x)-49.62)*.591-(y-98.95)*.687-(z+5.8)*.273
    covered = (abs(x)<40)|((abs(x)<48)&(forearm < -2.5))
    for key in ROBES:
        fitting.PARTS = {'coat':PARTS[key]}
        for shape,w in [(None,1.),('gaunt',1.),('fat',.45)]:
            failures = 0
            for pose,frame in poses:
                pieces = fitting.fitted(args.game,pose,frame,shape,w,beard=False,hair=None)
                points = list(leaks(pieces,covered))
                if points:
                    print(pose,frame,len(points),'visible at',np.round(points[0],2))
                    failures += 1
            print(key,shape,'failed',failures,'of',len(poses),'frames',flush=True)
            failing += failures
    if failing:
        raise RuntimeError(f'Visible body samples in {failing} frames')


if __name__ == '__main__':
    main()
