"""Rebuild the shoe and folded gaiter on the outline of the old sole."""
import numpy as np
from sleeves import ramp


def upper(side, dx, dz):
    # Centre and width follow the old sole from its upturned toe to heel.
    # The cos term rounds the ends. The ankle opening and the sock use
    # one shared ring so the back stays closed even during a twist.
    s = [-1.,-.9,-.75,-.55,-.30,0.,.38,.68,.85,1.]
    cx = np.interp(dz,s,[15.48,15.38,15.03,14.85,14.4,13.64,12.94,12.1,11.88,11.52])
    rx = np.interp(dz,s,[9.48,8.17,7.44,6.74,6.04,5.42,5.22,5.73,6.87,7.53])
    x = cx + rx*dx
    z = -3.4+16.27*dz
    toe = np.maximum(-dz,0.)
    rear = np.maximum(dz,0.)
    rise = 1.32*toe**6+.23*rear**6
    # A rounded vamp rises over the toes. Bind the quarters down to
    # the instep and up the back, leaving a narrow line of piping.
    instep = 5.23 + 2.14*toe**2 + 1.96*rear**3
    ankle_z = 2.08+9.97*dz
    ankle_x = 12.66+4.68*dx-1.15*dz
    rows,tex = [],[]
    for t,bulge,lift,v in [
        (0.,0.,0.,.852),(0.,.06,.13,.857),(.22,.09,0.,.868),
        (.48,.12,0.,.887),(.70,.105,0.,.91),(.83,.09,0.,.93),
        (.93,.12,0.,.948),(.975,.18,.015,.958),(1.,.14,.095,.965),
        (1.,0.,.08,.971),(1.,-.08,0.,.98)]:
        taper = t**3
        px = x+(ankle_x-x)*taper + bulge*dx
        pz = z+(ankle_z-z)*taper + bulge*dz
        py = (1.-t)*(1.49+rise) + t*instep + lift + 1.6*toe*t*(1.-t)
        rows.append(np.column_stack((side*px,py,pz)))
        tex.append(np.column_stack((.3984+.0325*dx,np.full_like(dx,v))))
    return np.array(rows),np.array(tex)


def sole(side, rim, dx, dz):
    # Repeat the same curve at the welt. Span the underside in short
    # strips across the foot so it flexes with the original toe joint.
    rows, tex = [], []
    for dy,overhang in [(-1.58,-.08),(-1.48,.17),(-1.21,.31),
                        (-.55,.33),(-.32,.30),(-.17,.36),(-.04,.27),(0.,0.)]:
        edge = rim + np.column_stack((side*dx*overhang,np.full_like(dx,dy),dz*overhang))
        rows.append(edge)
        tex.append(np.column_stack((.658+.071*dx,.913+.034*dy+.004*dz)))
    width = len(rim)
    right = np.arange(-width//4,width//4+1)%width
    left = (width//2-right)%width
    a,b = right[:-1],right[1:]
    c,d = left[:-1],left[1:]
    underside = np.column_stack((a,b,c,c,b,d)).reshape(-1,3)
    underside = underside[(underside[:,0]!=underside[:,2]) & (underside[:,1]!=underside[:,2])]
    return np.array(rows),np.array(tex),underside


def leg(side, base, shape, tube):
    # Turn the sock over into a rolled trouser hem. The old overlapping
    # parts showed the sock through the outer cloth as the ankle rotated.
    a = np.arange(36)*2*np.pi/36
    dx, dz = np.cos(a), np.sin(a)
    shoe,shoe_uv = upper(side,dx,dz)
    bottom,sole_uv,cap = sole(side,shoe[0],dx,dz)
    row = [shoe[-1]]
    for height, cx, cz, rx, rz, lean in [
        (7.59,12.7,3.18,5.01,8.87,.114),
        (8.12,12.7,3.8,5.15,8.22,.101),
        (8.66,12.7,3.91,5.22,8.01,.097),
        (8.12,12.7,4.12,6.12,8.04,.084),
        (8.18,12.7,4.12,6.31,8.18,.084),
        (8.45,12.7,4.12,6.44,8.25,.083),
        (9.2,12.7,4.22,6.51,8.1,.078),
        (10.7,12.62,4.48,6.3,7.75,.068),
        (12.3,12.58,4.6,6.51,7.73,.058),
        (14.2,12.55,4.48,6.62,7.47,.042),
        (16.5,12.51,4.38,6.69,7.43,.037),
        (19.,12.46,4.28,7.02,7.51,.028),
        (22.,12.38,4.14,7.34,7.61,.022),
        (26.,12.26,3.87,7.58,7.79,.021),
        (31.,12.15,3.52,7.63,7.78,.012),
        (36.,12.08,3.03,7.63,7.68,.01),
        (41.,11.91,2.64,7.59,7.36,.01),
        (45.,11.82,2.24,7.27,7.02,.01)]:
        fold = np.exp(-((height-9.)/5.6)**2)*ramp(height,5.,8.)
        grain = fold*(.19*np.cos(4*a+.16*height)+.12*np.sin(7*a-.2*height))
        x = cx + (rx+grain)*dx - lean*rz*dz
        y = height + fold*(.2*np.sin(3*a)+.26*dx-.32*dz)*ramp(height,7.48,8.12)
        z = cz + (rz+grain)*dz
        row.append(np.stack((side*x, y, z),1))
    points = np.array(row)
    _,y,z = points.reshape(-1,3).T
    uv = np.column_stack((.749+.065*(z+6.)/20., .858+.123*(y-4.)/42.))
    source = slice(13151,13376) if side>0 else slice(13376,13601)
    dist = points.reshape(-1,1,3)-base[source]
    k = np.exp(-(dist*dist).sum(2)/20.)
    change = k@(shape[source]-base[source])/k.sum(1,keepdims=True)
    points += (change*ramp(y,8.,18.)[:,None]).reshape(points.shape)
    for panel,atlas in ((bottom,sole_uv),(shoe,shoe_uv),(points,uv)):
        # The shin takes over above the shoe. Both sides of every UV
        # boundary must use identical weights for the foot and the toe.
        _,h,depth = panel.reshape(-1,3).T
        shin = ramp(h,5.,15.5)
        toe = ramp(-depth,3.,12.)*(1.-shin)
        wt = np.column_stack((shin, 1.-shin-toe, toe, np.zeros_like(h)))
        ix = np.tile([52,53,54,-1] if side>0 else [57,58,59,-1],(len(h),1))
        ix[wt==0] = -1
        p,uv,ix,wt,tri = tube(panel,atlas,ix,wt)
        if panel is bottom:
            tri = np.vstack((tri,cap))
        yield p,uv,ix,wt,tri if side>0 else tri[:,::-1]
