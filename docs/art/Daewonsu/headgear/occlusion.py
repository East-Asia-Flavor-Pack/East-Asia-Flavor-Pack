"""Bake a short range visibility factor for the parametric helmet surfaces in Blender."""
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
import sys
import numpy as np

path = Path(sys.argv[-1])
mesh = np.load(path / "helmet.npz")
p, n, f = mesh["points"], mesh["normals"], mesh["faces"]
bvh = BVHTree.FromPolygons(p, f, all_triangles=True)
# Rotate a cosine-weighted hemisphere to the surface at each sampled location.
k = np.arange(48) + .5
r = np.sqrt(k / len(k))
a = k * 2.39996323
rays = [Vector(x) for x in zip(r*np.cos(a), r*np.sin(a), np.sqrt(1-r*r))]
occlusion = np.zeros(len(n))
for i in np.flatnonzero(mesh["bake"]):
    up = Vector(n[i])
    start = Vector(p[i]) + up*.018
    q = up.to_track_quat('Z','Y')
    blocked = 0.
    for ray in rays:
        dist = bvh.ray_cast(start, q @ ray, 1.7)[3]
        if dist is not None:
            blocked += (1-dist/1.7)**1.5
    occlusion[i] = blocked / len(rays)
np.save(path / "ao.npy", occlusion)
