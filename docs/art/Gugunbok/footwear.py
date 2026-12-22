"""Fix dark shading where the original shoe and trouser linings fold back."""
import numpy as np


def _unit(v):
    return v / np.maximum(1.e-12, np.linalg.norm(v, axis=-1, keepdims=True))


def finish_footwear(xyz, normal, tangent, tri):
    """Run on the original Gugunbok vertex order, before replacing the sleeves."""
    if xyz.shape != (16698, 3):
        raise ValueError('Expected the original Gugunbok vertex order')
    ids = np.arange(len(xyz))
    upper = (7452 <= ids) & (ids < 7992)
    trousers = (15249 <= ids) & (ids < 15699)
    faces = tri[(upper | trousers)[tri].all(axis=1)]

    # Reference directions distinguish the outside of each shoe from its
    # inward-facing lining. The toe is more rounded than the side walls.
    x, y, z = xyz.astype(float).T
    centre = np.where(upper, 13.65+.035*z, 13.3-.055*y)
    toe = .07*(z+3.4) + np.sign(z+3.4)*.94*np.maximum(0., abs(z+3.4)-10.)
    radial = _unit(np.column_stack((x-np.sign(x)*centre,
                                    np.where(upper, 1.4*np.maximum(0., y-3.6), 0.),
                                    np.where(upper, toe, .72*(z-3.8)))))

    # The inner folds show through the trouser cuffs. Tuck them in by up to
    # 4.2 mm, fading out well below the knees, and retain the outside contour.
    side = np.clip(2.*(radial*normal).sum(axis=1), -1., 1.)
    hem = trousers & (y < 23.)
    inset = .42 * np.minimum(0., side) * np.clip((23.-y)/8., 0., 1.)
    xyz[hem] += radial[hem] * inset[hem, None]

    # Weight by corner angle. On the shoe upper only exterior faces should
    # contribute to the visible normals at the shared rim of the lining.
    points = xyz[faces].astype(float)
    edges = np.roll(points, -1, axis=1)-points
    face_normal = _unit(np.cross(edges[:, 0], edges[:, 1]))
    direction = _unit(edges)
    angles = np.arccos(np.clip(-(direction*np.roll(direction, 1, axis=1)).sum(2), -1., 1.))
    exterior = (radial[faces].mean(1)*face_normal).sum(1) > .25
    include = exterior | trousers[faces[:, 0]]
    values = face_normal[:, None, :]*angles[:, :, None]
    smooth = np.zeros_like(radial)
    np.add.at(smooth, faces[include].ravel(), values[include].reshape(-1, 3))
    use = (upper | hem) & (np.linalg.norm(smooth, axis=1) > .001)
    bias = np.where(upper, .6, .5*side)
    n = _unit(_unit(smooth[use]) + bias[use, None]*radial[use])
    normal[use] = n
    t = tangent[use, :3]
    tangent[use, :3] = _unit(t - (t*n).sum(axis=1, keepdims=True)*n)
