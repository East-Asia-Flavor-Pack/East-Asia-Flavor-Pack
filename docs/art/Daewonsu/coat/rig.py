"""Common rest-space skin and morph field for the tunic and its attachments.

All coordinates use centimetres in Victoria 3 portrait axes. The reference is
the existing EAFP 1900 dress uniform. No external game file is needed.
"""
from functools import lru_cache
from pathlib import Path
from struct import unpack_from

import numpy as np

OUTFITS = Path(__file__).resolve().parents[4] / "gfx/models/portraits/attachments/male_outfits/korean"
REFERENCE = OUTFITS / "daeryebok_1900/male_outfit_korean_daeryebok_1900.mesh"
SHAPES = ("fat", "gaunt", "old", "thick", "thin", "infant")


def attribute(data, key, size):
    offset = data.index(b"!" + bytes([len(key)]) + key) + 2 + len(key)
    count = unpack_from("<I", data, offset + 1)[0]
    return np.frombuffer(data, "<" + chr(data[offset]), count, offset + 5).reshape(-1, size)


@lru_cache(maxsize=1)
def _samples():
    base = REFERENCE.read_bytes()
    p = attribute(base, b"p", 3)
    bones = attribute(base, b"ix", 4)
    weights = attribute(base, b"w", 4)
    morphs = [attribute(REFERENCE.with_name(REFERENCE.stem + "_bs_" + key + ".mesh").read_bytes(), b"p", 3) - p
              for key in SHAPES]
    ids = np.unique(bones[weights > 0])
    fields = np.column_stack([((bones == key) * weights).sum(axis=1) for key in ids] + morphs)
    # Average each small cell first, so that high-detail embroidery on the
    # reference does not dominate the surrounding cloth in the sampling step.
    _, lookup, counts = np.unique(np.rint(p / 1.35).astype(np.int32), axis=0,
                                  return_inverse=True, return_counts=True)
    avg = np.zeros((len(counts), fields.shape[1] + 3), dtype=np.float64)
    np.add.at(avg, lookup.ravel(), np.column_stack([p, fields]))
    avg /= counts[:, None]
    return avg[:, :3].copy(), avg[:, 3:].copy(), ids


def rig(points):
    """Return four bone indices, normalized weights, and six XYZ morph deltas."""
    ref, fields, ids = _samples()
    points = np.asarray(points, dtype=np.float64).reshape(-1, 3)
    # Nearby points share a search radius. A Gaussian instead of hard
    # nearest-point transfer avoids kinks in cords lying across a seam.
    samples = np.empty((len(points), fields.shape[1]))
    cells = np.floor(points / 8)
    unique, group = np.unique(cells, axis=0, return_inverse=True)
    group = group.ravel()
    order = group.argsort()
    breaks = np.r_[0, np.bincount(group).cumsum()]
    for j, center in enumerate((unique + .5) * 8):
        selected = order[breaks[j]:breaks[j+1]]
        mask = (np.abs(ref - center) < 15).all(1)
        if not mask.any():
            mask[:] = True
        block, data = ref[mask], fields[mask]
        for start in range(0, len(selected), 192):
            ix = selected[start:start+192]
            d = points[ix, None, :] - block[None, :, :]
            d2 = np.einsum("ijk,ijk->ij", d, d)
            w = np.exp((d2.min(axis=1, keepdims=True) - d2) / 11.5)
            w /= w.sum(axis=1, keepdims=True)
            samples[ix] = np.einsum("ij,jk->ik", w, data)
    skin = samples[:, :len(ids)]
    order = np.argsort(-skin, axis=1)[:, :4]
    ix = ids[order].copy()
    wt = np.take_along_axis(skin, order, axis=1)
    wt[wt < 1e-5] = 0
    ix[wt == 0] = -1
    wt /= wt.sum(axis=1, keepdims=True)
    delta = samples[:, len(ids):].reshape(-1, len(SHAPES), 3)
    # With the body hidden under the fitted coat the reference's loose
    # waist drops into the clasped hands in idle4. Fit the tunic, sash
    # and belt together, fading out towards the hips, side seams and chest.
    x, y, z = points.T
    front = np.clip((-z - 3.) / 7., 0, 1) * np.clip((23. - abs(x)) / 12., 0, 1)
    waist = np.clip((24. - abs(y - 101.)) / 17., 0, 1)
    mix = front * waist
    delta[:, SHAPES.index('fat')] *= (1. - .46 * mix**2 * (3. - 2. * mix))[:, None]
    return ix, wt, {key: delta[:, j].copy() for j, key in enumerate(SHAPES)}
