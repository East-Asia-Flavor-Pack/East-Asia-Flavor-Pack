"""Round the Gugunbok sleeves around the elbow and wrist in portrait space."""
import numpy as np
from shoulders import SEAMS
from outfit_io import basis


UPPER_ARM_RADIUS_CM = 6.65
CUFF_RADIUS_CM = 8.0


def ramp(t, lo, hi):
    f = np.clip((t-lo)/(hi-lo), 0., 1.)
    return f*f*(3.-2.*f)


def sleeves(original, joined, delta, source_tri):
    # Retain the two armholes of the original jacket, replacing the long,
    # pinched fold of the old sleeves with open, turned, elliptical cuffs.
    keep = np.ones(len(original), bool)
    keep[3104:4690] = False
    keep[5709:6221] = False
    faces = keep[source_tri]
    assert (faces.all(axis=1) == faces.any(axis=1)).all()
    triangles = [(np.cumsum(keep)-1)[source_tri[faces.all(axis=1)]]]
    fields = {key: [] for key in (b'p', b'n', b'ta', b'u0', b'ix', b'w')}
    cursor = keep.sum()
    elbow = np.array([33.8,117.3,1.])
    axis = np.array([15.6,-18.1,-6.7])
    axis /= np.linalg.norm(axis)
    up = np.array([-axis[1],axis[0],0.])
    up /= np.linalg.norm(up)
    rear = np.cross(axis,up)

    for side, (_, seam, _) in zip((-1,1),SEAMS):
        mirror = np.array([side,1.,1.])
        # Split each armhole edge in three. All interpolated points retain
        # full deltoid weight and lie exactly on the old bodice boundary.
        def expand(points):
            p = points[seam]*mirror
            strips = p[:,None,:]+np.arange(3)[None,:,None]/3.*(np.roll(p,-1,axis=0)-p)[:,None,:]
            return np.vstack((strips.reshape(-1,3),p[0]))
        opening = expand(joined)
        local = expand(original)-elbow
        alpha = np.unwrap(np.arctan2(local@rear+4., local@up-1.))
        arc = np.linspace(0.,1.,len(opening))
        theta = alpha[0]+arc*2.*np.pi
        theta += np.mean(alpha-theta)
        start, stop = (3104,3518) if side<0 else (3518,3897)
        fit = original[start:stop]*mirror

        def ring(s, inset=0.):
            v = ramp(s,-14.,5.)
            a = (1.-v)*alpha + v*theta
            # Bend the centre line at the elbow without pinching the forearm.
            bend = 1.-ramp(s,-15.,0.)
            root = elbow+s*axis+(.22+.7*bend)*up+(.4-4.85*bend)*rear
            # Spread the flare over the whole sleeve. The rolled edge and
            # the lining follow the same profile as the outer fabric.
            length = np.clip((s+15.) / (23.35+15.), 0., 1.)
            ease = UPPER_ARM_RADIUS_CM + (CUFF_RADIUS_CM-UPPER_ARM_RADIUS_CM)*length
            # Heavier lower arc and loose, oblique folds compressed at
            # the elbow. Keep the turned hem and its lining concentric.
            grain = .26*np.sin(a*5.+.058*s)+.13*np.sin(a*8.-.09*s)
            bias = s+2.3*np.sin(a+.22*side)+1.15*np.sin(2.*a+.13*s)
            folds = (.40*np.sin(1.09*bias)+.17*np.cos(.65*bias+3.*a))*np.exp(-.012*s*s)
            radius = ease+grain+folds-inset
            drop = ramp(s,-6.,19.)
            v1 = (radius*(1.+.102*drop)*np.cos(a)-.86*drop)[:,None]*up
            # Tilt the opening by rotating its plane so it stays round.
            tilt = .55*ramp(s,13.,24.)/CUFF_RADIUS_CM
            v2 = (radius*(1.-.051*drop)*np.sin(a))[:,None]*(np.sqrt(1.-tilt*tilt)*rear + tilt*axis)
            p = root + v1 + v2
            # Sample each original shape in the same neutral coordinates.
            # Spatial averaging avoids reproducing the crushed cuff lip.
            distance = ((p[:,None,:]-fit[None,:,:])**2).sum(axis=2)
            kernel = np.exp(-distance/15.)
            p = p*mirror + .80*(kernel@delta[start:stop])/kernel.sum(1,keepdims=True)
            t = ramp(s,-15.,-5.)
            return p*t + opening*mirror*(1.-t)

        def panel(rows, tex, inside=False):
            nonlocal cursor
            p = np.stack([ring(s,inset) for s,inset in rows])
            h,w,_ = p.shape
            p = p.reshape(-1,3)
            a = np.arange(w*(h-1)).reshape(-1,w)[:,:-1,None].reshape(-1,1)
            tri = (a + [0,1,w, 1,w+1,w]).reshape(-1,3)
            if (side<0) ^ inside:
                tri = tri[:,::-1]
            triangles.append(tri + cursor)
            cursor += len(p)
            t = np.repeat(np.array([s for s,_ in rows]),w)
            if tex=='red':
                u = (.596+.214*(t+15.)/39.) if side>0 else (.235-.221*(t+15.)/39.)
                uv = np.stack((u, .669+.16*np.tile(arc,h)),1)
            elif tex=='rim':
                uv = np.stack((.018+.107*np.tile(arc,h),
                               np.repeat(np.linspace(.954,.981,h),w)),1)
            else:
                uv = np.stack((.251+.322*np.tile(arc,h),.68+.074*(t+15.)/39.),1)
            n,ta = basis(p,tri,uv)
            for vec in (n,ta[:,:3]):
                v = vec.reshape(h,w,3)
                mid = v[:,0]+v[:,-1]
                v[:,0] = v[:,-1] = mid/np.maximum(1.e-8,np.linalg.norm(mid,axis=1)[:,None])
            tangent = ta[:,:3]
            tangent -= n*(n*tangent).sum(1,keepdims=True)
            tangent /= np.linalg.norm(tangent,axis=1,keepdims=True)
            # Deltoid -> elbow -> twisting forearm -> wrist. Keep the cuff
            # almost entirely on the forearm so the opening does not pinch.
            elbow_w = ramp(t,-9.,8.)
            roll = ramp(t,3.,17.)
            hand = .13*ramp(t,16.,24.)
            wt = np.stack((1.-elbow_w,elbow_w*(1.-roll),elbow_w*roll*(1.-hand),elbow_w*roll*hand),1)
            ix = np.tile([25,5,6,7] if side>0 else [48,28,29,30],(len(t),1))
            ix[wt==0] = -1
            for key, vals in zip(fields,(p,n,ta,uv,ix,wt)):
                fields[key].append(vals)

        stations = np.r_[-15.,-12.,-10.,-8.,np.arange(-6.,11.,1.),12.,14.,16.,18.,20.,22.,23.35]
        panel([(t,0.) for t in stations], 'red')
        panel([(23.35,0.),(23.53,.04),(23.62,.16),(23.53,.29),(23.35,.36)], 'rim')
        panel([(t,.36*ramp(t,-15.,-5.)) for t in stations], 'inside', True)
    return keep, np.vstack(triangles), {k: np.vstack(v) for k,v in fields.items()}
