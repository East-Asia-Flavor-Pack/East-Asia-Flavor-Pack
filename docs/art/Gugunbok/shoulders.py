"""Join the two differently tessellated armholes of the EAFP Gugunbok."""
import numpy as np


# Ordered UV boundaries in the original 16,698-vertex mesh. Each interval
# in 'anchors' pairs one bodice edge with one or more sleeve edges.
SEAMS = (
    ([149, 183, 193, 231, 333, 418, 424, 417, 350, 304, 224],
     [3460, 3454, 3456, 3461, 3465, 3480, 3499, 3510, 3516, 3517,
      3513, 3511, 3494, 3485, 3475],
     [0, 1, 3, 4, 5, 7, 8, 9, 10, 11, 12, 15]),
    ([1253, 1263, 1321, 1375, 1417, 1437, 1369, 1314],
     [3524, 3541, 3545, 3568, 3571, 3560, 3548, 3544, 3535, 3527,
      3522, 3519, 3518],
     [0, 1, 2, 3, 4, 5, 7, 10, 13]),
)


def join_sleeves(p, original_base, tri):
    """Close shoulder gaps in place. Use the same original base for all morphs."""
    if p.shape != (16698, 3) or original_base.shape != p.shape:
        raise ValueError('Expected the original Gugunbok vertex order')
    before = p.astype(float)
    delta = np.zeros_like(before)
    pinned = np.zeros(len(p), dtype=bool)
    for bodice, sleeve, anchors in SEAMS:
        # Use unmodified arc lengths, so that every extra point on a sleeve
        # stays at the same fraction of its bodice edge in every blend shape.
        # The two rings are both fully weighted to the corresponding deltoid.
        n = len(bodice)
        m = np.zeros((len(sleeve), n))
        rim = original_base[sleeve + sleeve[:1]]
        for i, (start, end) in enumerate(zip(anchors, anchors[1:])):
            edges = np.diff(rim[start:end+1], axis=0)
            s = np.r_[0., np.linalg.norm(edges, axis=1).cumsum()]
            t = s[:-1] / s[-1]
            m[start:end, i] = 1.-t
            m[start:end, (i+1) % n] = t
        # Least squares shares the displacement across both sides. The
        # two offsets below identify the matching inner lining vertices.
        seam = np.linalg.solve(np.eye(n) + m.T @ m, before[bodice] + m.T @ before[sleeve])
        for ids, offset, target in ((bodice, 1552, seam), (sleeve, 793, m @ seam)):
            for side in (np.asarray(ids), np.asarray(ids)+offset):
                delta[side] = target - before[side]
                pinned[side] = True

    # Relax neighbouring cloth without moving the seam. Weighting short
    # edges more heavily protects the narrow triangles on the shoulder.
    i, j = tri.ravel(), tri[:, [1, 2, 0]].ravel()
    lengths = np.linalg.norm(original_base[i] - original_base[j], axis=1)
    weights = 1. / np.maximum(lengths, .2)**2
    norm = np.maximum(np.bincount(i, weights, minlength=len(p)), 1.e-12)
    for _ in range(6):
        update = np.column_stack([np.bincount(i, weights*v[j], minlength=len(p))/norm
                                  for v in delta.T])
        delta[~pinned] = update[~pinned]
    p[:] = before + delta

    # Contract each armhole and the adjacent fabric together. The same
    # affine map on both sides of every seam keeps split edges aligned,
    # including the narrow underarm triangles in the larger morphs.
    def smooth(t):
        v = np.clip(t, 0., 1.)
        return v*v*(3.-2.*v)

    for bodice, sleeve, _ in SEAMS:
        rim = p[bodice].astype(float)
        following = np.roll(rim, -1, axis=0)
        edge = np.linalg.norm(following - rim, axis=1)
        center = np.average((rim + following) * .5, axis=0, weights=edge)
        # Move the adjacent faces with the seam, fading over the next
        # four centimetres before reaching the collar or the vest.
        ids = np.arange(3104)
        dist = np.linalg.norm(p[ids, None, :] - rim, axis=2).min(axis=1)
        weight = 1. - smooth((dist - 3.5) / 4.)
        p[ids] -= .16 * weight[:, None] * (p[ids] - center)
        p[sleeve] -= .16 * (p[sleeve] - center)
