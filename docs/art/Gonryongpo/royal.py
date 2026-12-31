"""Bake the supplied red roundel onto the existing EAFP king's robe.

Read the rig in the neutral idle only to calculate the embroidery placement.
No geometry, poses or textures from the game installation are exported.
"""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE.parent / p) for p in ('Daewonsu', 'Seonbi/robes')]
import fitting
from outfit_io import save_dds
from rig import OUTFITS
from silk import embroidery, stitch

STEM = 'male_outfit_korean_imperial_01'
DEST = OUTFITS / 'imperial_01'
SOURCE = '72463968f91b361ac503a85a5e6340a143c6a5e0'
SIZE = 2048


def cloth(source=None):
    # Always start from the mod's pre-embroidery red robe, never from a
    # previously baked output. As in Dallyeong, support an offline source.
    path = (DEST / (STEM + '_diffuse.dds')).relative_to(ROOT).as_posix()
    raw = source.read_bytes() if source else subprocess.check_output(
        ['git', 'show', SOURCE + ':' + path], cwd=ROOT)
    if sha256(raw).hexdigest() != 'a9551b51e2cfc54e9918fa73f0ad2334ccef170a76c08e1ff1b610e8e6dd92d6':
        raise ValueError(f'Expected the original EAFP red robe from {SOURCE}')
    color = np.array(Image.open(BytesIO(raw)).convert('RGBA'))
    y, x = np.indices(color.shape[:2])
    # The old dragon occupies the upper and lower front and both shoulders.
    # The collar, belt and jade occupy separate islands below the front skirt.
    field = ((x < 90) & (y < 212)) | ((x > 272) & (y > 50) & (y < 459))
    gold = field & (color[..., 1] > 13)
    mask = cv2.morphologyEx(gold.astype('uint8'), cv2.MORPH_CLOSE,
                            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27)))
    mask = cv2.dilate(mask, np.ones((9, 9), 'uint8'))
    # Extend the adjoining red silk through the patches of old gold thread.
    clean = cv2.inpaint(color[..., 0], mask, 5, cv2.INPAINT_NS)
    color[..., 0] = clean
    color[mask > 0, 1:3] = 0
    diffuse = cv2.resize(color, (SIZE, SIZE), interpolation=cv2.INTER_CUBIC)

    # Derive fresh cloth relief and gloss from the clean fold pattern. This
    # prevents the previous dragon from appearing in specular highlights.
    shade = diffuse[..., 0].astype(np.float32)
    dy, dx = np.gradient(cv2.GaussianBlur(shade, (0, 0), 3.))
    normal = np.empty_like(diffuse)
    normal[..., 0] = normal[..., 1] = np.clip(127.5 - 3.1*dx, 0, 255)
    normal[..., 2] = 255
    normal[..., 3] = np.clip(127.5 + 3.1*dy, 0, 255)
    prop = np.empty_like(diffuse)
    prop[:] = [0, 38, 0, 153]
    prop[..., 3] = np.clip(141.-.18*shade, 95, 146)
    prop[diffuse[..., 1] > 95] = [0, 50, 0, 118]
    return diffuse, normal, prop


def surface(game):
    """Rasterize positions at the texel centres of the king's UVs."""
    body, _ = fitting.transform(game, 'idle1_1', 0)
    # The project's second imperial robe has the same cut and UVs as the first.
    robe = fitting.Surface(OUTFITS / 'imperial_02/male_outfit_korean_imperial_02.mesh', body)
    uv = robe.uv.astype(float)*SIZE - .5
    data = robe.p
    result = np.zeros((SIZE, SIZE, 3), np.float32)
    for tri in robe.tri:
        corners = uv[tri]
        if data[tri, 1].max() < 105:
            continue
        # Exclude the separate collar, cuffs, belt, jade and buckle islands.
        if corners[:, 0].max() < 243*SIZE/512 and corners[:, 1].min() > 370*SIZE/512:
            continue
        origin, b, c = corners
        basis = np.column_stack((b-origin, c-origin))
        if abs(np.linalg.det(basis)) < 1.e-6:
            continue
        x0, y0 = np.maximum(0, np.ceil(corners.min(0)).astype(int))
        x1, y1 = np.minimum(SIZE, np.floor(corners.max(0)).astype(int)+1)
        j, i = np.mgrid[y0:y1, x0:x1]
        u, v = np.linalg.inv(basis) @ np.stack((i-origin[0], j-origin[1])).reshape(2, -1)
        bary = np.column_stack((1.-u-v, u, v))
        inside = bary.min(1) >= -1.e-6
        result[j.ravel()[inside], i.ravel()[inside]] = bary[inside] @ data[tri]
    return result


def roundels(maps, pixels):
    """Project the same red badge onto the body and the two sloping sleeves."""
    badge = embroidery('ojoryongbo.png')
    x, y, z = np.moveaxis(pixels, -1, 0)
    # Extrude only over unoccupied UV padding. Both halves of a medallion
    # abutting the waist seam then retain the right colour in smaller mips.
    empty = (y == 0).astype('uint8')
    dist, labels = cv2.distanceTransformWithLabels(
        empty, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    pad = (empty > 0) & (dist < 9)
    pixels[pad] = pixels[empty == 0][labels[pad]-1]

    def place(region, horizontal, vertical):
        valid = region & (np.abs(horizontal) < 1.13) & (np.abs(vertical) < 1.13)
        ys, xs = np.where(valid)
        if not xs.size:
            raise ValueError('No cloth found for roundel')
        sl = np.s_[max(0, ys.min()-1):ys.max()+2, max(0, xs.min()-1):xs.max()+2]
        stamp = [m[sl] for m in maps]
        cx, cy = horizontal[sl].copy(), vertical[sl].copy()
        cx[~valid[sl]] = cy[~valid[sl]] = 3.
        stitch(stamp, badge, cx, cy)

    # The high jade belt physically covers the gap between the two panels.
    # Keep the face above the belt and the pearl just below.
    upper = np.arange(SIZE)[None, :] > 243*SIZE/512
    place((z < -6.) & (abs(x) < 16.), x/13.,
          np.where(upper, (126.37-y)/11.33, (121.95-y)/11.4))
    place((z > 2.8) & (abs(x) < 16.), -x/13.8, (128.15-y)/13.8)
    for sign in (-1, 1):
        distance = sign*x-25.8
        h = z + (1.9 if sign == 1 else 1.3)
        along = .46*distance - .89*(y-132.)
        # Measure arc length on the upper arm. Orthographic projection
        # would also stamp the folds turning inward at the armpit.
        radial = 8.4 + .89*distance + .46*(y-132.)
        across = sign*8.4*np.arctan2(h, radial)
        place((sign*x > 16.5) & (radial > .5) & upper,
              across/9.55, along/9.25)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game', type=Path, required=True)
    parser.add_argument('--source', type=Path, help='original EAFP red diffuse DDS, if not using git')
    parser.add_argument('--output', type=Path, default=DEST)
    args = parser.parse_args()
    maps = cloth(args.source)
    roundels(maps, surface(args.game))
    for name, pixels in zip(('diffuse', 'normal', 'properties'), maps):
        save_dds(args.output / f'{STEM}_{name}.dds', pixels)


if __name__ == '__main__':
    main()
