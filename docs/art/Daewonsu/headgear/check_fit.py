"""Run in background Blender with -- <path to Victoria 3/game>."""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import struct
import sys
import numpy as np

def surface(path):
    """Read the first mesh geometry of a portrait part."""
    buf = path.read_bytes()
    assert buf.startswith(b"@@b@")
    start = buf.index(b"[[[mesh\0")
    def field(key, code):
        tag = b"!" + bytes([len(key)]) + key.encode() + code.encode()
        i = buf.index(tag, start) + len(tag)
        size = struct.unpack_from("<I", buf, i)[0]
        arr = np.frombuffer(buf, dtype="<"+code+"4", offset=i+4, count=size)
        return arr.reshape(-1,3)
    return field("p","f"), field("tri","i")

game = Path(sys.argv[sys.argv.index("--")+1])
repo = Path(__file__).resolve().parents[4]
head, faces = surface(game/"gfx/models/portraits/male_head/male_head.mesh")
hat, triangles = surface(repo/"gfx/models/portraits/attachments/male_headgear/korean_lia/08/male_headgear_korean_eafp_08.mesh")
hood = BVHTree.FromPolygons(hat, triangles, all_triangles=True)

def check(label, points, indices):
    mannequin = BVHTree.FromPolygons(points, indices, all_triangles=True)
    crossings = len(hood.overlap(mannequin))
    dist = min(mannequin.find_nearest(pt)[-1] for pt in hat)
    print(f"{label} | intersecting triangle pairs {crossings} | nearest vertex {dist:.3f} cm")
    assert crossings == 0

for ratio in (1., 1.03, 1.06):
    check(f"XZ {ratio:.2f}", head*[ratio,1,ratio], faces)
hair = game/"gfx/models/portraits/attachments/male_hair/european/male_hair_european_04"
check("cap1 hair", *surface(hair/"male_hair_european_04_cap1.mesh"))
