"""Sample every installed male idle variation with the matching head clip.

blender --background --factory-startup -P check_fitting.py -- GAME [shape [weight]]
Reports intersecting triangle pairs, including contact hidden under the fabric.
"""
from pathlib import Path
import sys

import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fitting import fitted
from assemble import WAIST
from poses import _clip


def tree(surface, mask=None):
    tri = surface.tri
    if mask is not None:
        tri = tri[mask[tri].all(axis=1)]
    return BVHTree.FromPolygons(surface.p, tri, all_triangles=True)


def contacts(parts):
    body, coat, head = [parts[k] for k in ('body','coat','head')]
    # Select submeshes by the source garment's UV layout, independent of pose.
    u,v = (coat.uv*2048).T
    cuff = ((u>700)&(u<1624)&(v>1104)&(v<1474)) | ((u>1624)&(v>1916))
    # Omit the bottom 8% of the standing collar, which folds under the
    # tunic into the neck/torso join. Include the complete gilded top rim.
    lip = ((u>700)&(v>860)&(v<1078)) | ((u>1624)&(v>1756)&(v<1916))
    hands = tree(body, np.abs(body.rest[:,0]) > 45)
    helmet = tree(parts['helmet'])
    face = tree(head)
    return [
        len(helmet.overlap(face)),
        len(face.overlap(tree(coat,lip))),
        len(hands.overlap(tree(coat,cuff))),
        sum(len(hands.overlap(tree(parts[tag]))) for tag in WAIST),
        len(tree(parts['beard']).overlap(tree(coat,lip))),
    ]


def check(game,shape=None,weight=1.):
    root = game/'gfx/models/portraits'
    counts = []
    print("clip frame / head-helmet, head-collar, wrist-cuffs, hand-waist accessories, beard-collar")
    for clip in sorted((root/'male_body').glob('male_body_idle[1-8]_*.anim')):
        pose=clip.stem.removeprefix('male_body_')
        head = root/'male_head'/('male_head_'+pose+'.anim')
        end = min(len(_clip(p)[1]['t'][2]) for p in (head,clip))-1
        for frame in (0,end//2,end):
            result=contacts(fitted(game,pose,frame,shape,weight))
            if any(result):
                print(pose,frame,result)
            counts.append(result)
    assert counts
    print("Sampled",len(counts),"frames, frames with contact:",np.count_nonzero(counts,axis=0))
    print("Maximum triangle pairs per frame:",np.max(counts,axis=0))


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    check(Path(args[0]),args[1] if len(args)>1 else None,float(args[2]) if len(args)>2 else 1.)
