"""Continuous folded gaiters and long sash for the fitted Gugunbok."""
import numpy as np

from outfit_io import basis
from footwear import leg


def tube(rows, uv, ix, wt):
    """Connect clockwise rings in XZ order, from the low end to the high end."""
    count, width, _ = rows.shape
    a = np.arange((count-1)*width)
    b = a + 1 - width*((a+1) % width == 0)
    tri = np.column_stack((a, a+width, b, b, a+width, b+width)).reshape(-1,3)
    return rows.reshape(-1,3), uv.reshape(-1,2), ix, wt, tri


def sash(base, shape, bones):
    # The original front, back, fringe and binding met at different
    # points. Fold one strip around the tip and make its edges continuous.
    across = np.linspace(-1.,1.,13)
    u = np.r_[across, across[::-1]][None,:]
    face = np.repeat([-1.,1.],len(across))[None,:]
    t = np.linspace(0.,1.,27)[:,None]
    y = 33.0+82.*t+5.45*(np.sqrt(u*u+.02)-.14)*(1.-t)**5
    bend = np.interp(y,[33.,40.,55.,74.,91.,99.,115.],[1.96,1.85,.52,-1.18,-1.85,-1.56,-.61])
    x = bend + (4.14+.25*np.sin(t*np.pi))*u
    depth = np.interp(y,[33.,40.,55.,70.,85.,91.,99.,115.],
                         [22.54,21.09,19.34,17.67,15.39,14.77,14.5,14.68])
    z = -depth + .45*u + .28*np.sin(4.2*u+.062*y)+.15*face
    points = np.stack((x,y,z),axis=-1)
    uv = np.stack((.914+.053*u+np.zeros_like(y),.674+.00364*(118.-y)),axis=-1)
    # Sample the old tail in its neutral position for all body shapes.
    # Duplicate the same motion on the reverse so the two faces stay apart.
    source = slice(6275,6605)
    dist = points.reshape(-1,1,3)-base[source]
    k = np.exp(-(dist[:,:,0]**2+dist[:,:,1]**2)/16.)
    k /= k.sum(1,keepdims=True)
    points += (k@(shape[source]-base[source])).reshape(points.shape)
    weights = (k@bones).reshape(len(t),u.size,-1)
    # Give the point one set of joints across its width. Otherwise each
    # tip vertex drops a different fifth joint as the legs turn apart.
    weights[:4] = weights[:4].mean(1,keepdims=True)
    weights = weights.reshape(len(k),-1)
    ix = np.argsort(-weights,axis=1)[:,:4]
    wt = np.take_along_axis(weights,ix,axis=1)
    wt /= wt.sum(1,keepdims=True)
    ix[wt==0] = -1
    p,uv,ix,wt,tri = tube(points,uv,ix,wt)
    # Across the tip, bridge the folded edges with one strip of faces.
    a = np.arange(len(across)-1)
    b = 2*len(across)-1-a
    tip = np.column_stack((a,a+1,b,b,a+1,b-1)).reshape(-1,3)
    return p,uv,ix,wt,np.vstack((tri,tip))


def finish(fields, tri, neutral):
    base = neutral[b'p']
    shape = fields[b'p']
    bones = np.zeros((330, int(neutral[b'ix'].max())+1))
    np.add.at(bones, (np.arange(330)[:,None], neutral[b'ix'][6275:6605]), neutral[b'w'][6275:6605])
    keep = np.ones(len(shape),bool)
    keep[4123:4357] = False
    keep[5354:6917] = False
    keep[13151:13832] = False
    selected = keep[tri]
    assert np.all(selected.all(1) == selected.any(1))
    faces = [(keep.cumsum()-1)[tri[selected.all(1)]]]
    panels = {k:[v[keep]] for k,v in fields.items() if k!=b'ta'}
    cursor = keep.sum()
    for p,uv,ix,wt,f in (*leg(1,base,shape,tube),*leg(-1,base,shape,tube),sash(base,shape,bones)):
        n,_ = basis(p,f,uv)
        for key,value in ((b'p',p),(b'n',n),(b'u0',uv),(b'ix',ix),(b'w',wt)):
            if key in panels:
                panels[key].append(value)
        faces.append(f+cursor)
        cursor += len(p)
    return {k:np.vstack(v) for k,v in panels.items()}, np.vstack(faces)
