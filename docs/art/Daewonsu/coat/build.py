"""Reconstruct the emperor's or crown prince's frogged dress, circa 1900.

Run with Python 3, NumPy, Pillow and nvcompress. All patterns, fasteners,
cords and shoes are generated here. No museum images are embedded.
"""
import argparse
from math import pi
from pathlib import Path

import numpy as np
from numpy import cos, sin, exp

from form import front, torso, tailor
from outfit_io import save_dds, save_mesh, unit
from rig import OUTFITS, rig

TAU = 2*pi
SIZE = 2048
MATERIALS = {
    "body": (0,0,1300,860),
    "sleeve": (1300,0,748,860),
    "leg": (0,860,700,1188),
    "neck": (700,860,1348,244),
    "cuff": (700,1104,924,370),
    "boot": (700,1474,924,574),
    "cord": (1624,1104,424,216),
    "knot": (1624,1320,424,200),
    "sole": (1624,1520,424,120),
    "black": (1624,1640,424,116),
    "gold": (1624,1756,424,160),
    "white": (1624,1916,424,132),
}
GUTTER = 9
HEIGHTS = [142.1, 134.6, 126.8, 118.7, 110.0]
EXTENTS = [12.25, 14.55, 14.8, 13.3, 11.95]
PARTS = []


def taper(d, scale):
    return exp(-(d/scale)**2)


def pressed(d, scale):
    """A valley with a shallow rolled ridge along its upper edge."""
    return .67*taper(d-.96*scale,scale) - taper(d,.77*scale)


def chest_drape(a,y):
    # Tension fans from the sleeve seam, then breaks where the belt pulls
    # the fabric in. The front bearing the sash and orders stays flat.
    x = abs(a)
    sway = sin(a)*.65
    armpit = taper(x-1.31,.49)
    waist = taper(x-1.15,.52)
    f = armpit*(.58*pressed(y-124-5.1*(x-1.35)+sway,1.43)
                +.41*pressed(y-128+4.5*(x-1.35)+sway,1.18)
                +.40*pressed(y-120+7.2*(x-1.35),1.62))
    f += waist*(.4*pressed(y-111-3*sin(x*2.7)-sway,1.48)
                +.29*pressed(y-108+1.6*cos(x*4.3),.94))
    f += taper(x-2.35,.48)*(.37*pressed(y-125+10*(x-2.4),2.1)
                           +.38*pressed(y-111-4*(x-2.2),1.49))
    f += .27*taper(y-115,12)*pressed(x-2.43+.05*sin(y*.22),.13)
    return f*np.clip((y-105)*.38,0,1)*np.clip((x-.53)*3,0,1)


def sleeve_drape(phi,s):
    # The inner bend compresses on the front of the arm. At the crown the
    # bias of the sleeve seam creates a broader sweep in the opposite direction.
    elbow = taper(phi+1.08,.90)
    upper = taper(phi+.62,1.18)
    d = elbow*(.67*pressed(s-23.2-2.5*sin(phi+1.5),1.07)
               +.54*pressed(s-19.3+1.15*cos(2*phi),1.33)
               +.45*pressed(s-26+1.37*sin(2*phi+2),1.18))
    d += upper*(.46*pressed(s-10.6+4.6*sin(phi+1),1.59)
                +.32*pressed(s-7.35+3.1*sin(phi+.72),1.1))
    d += .28*pressed(s-22-2*sin(phi*2),1.51)*taper(phi-2.05,.77)
    return d*np.clip((s-3)*.45,0,1)*np.clip((29-s)*.6,0,1)


def leg_drape(a,h):
    shin = taper(cos(a)-1,.72)
    return (shin*(.57*pressed(h-13.5-1.44*sin(a),1.35)
                  +.48*pressed(h-10.75+1.6*sin(a),1.03)
                  +.39*pressed(h-44.7+2.5*sin(a),1.82)) +
            taper(cos(a)+1,1.06)*(.52*pressed(h-46.2+sin(a)*1.7,1.28)
                                  +.43*pressed(h-50.3-2*sin(a),1.46)))


def uvcoords(material, u, v):
    left, top, w, h = MATERIALS[material]
    return np.stack([left + GUTTER + u*(w-2*GUTTER), top + GUTTER + v*(h-2*GUTTER)], -1) / SIZE


def grid(name, material, coords, flip=False, u=None, v=None):
    pts = np.asarray(coords)
    rows, cols, _ = pts.shape
    if u is None:
        u, v = np.meshgrid(np.linspace(0,1,cols),np.linspace(0,1,rows))
    tex = uvcoords(material,u,v)
    start = np.arange(rows*cols).reshape(rows,cols)[:-1,:-1].ravel()[:,None]
    faces = (start + [0,1,cols,1,cols+1,cols]).reshape(-1,3)
    if flip:
        faces = faces[:, ::-1]
    PARTS.append((name,pts.reshape(-1,3),faces,tex.reshape(-1,2)))


def tube(name, material, path, radius, sides=6, guide=None):
    p = np.asarray(path)
    direction = unit(np.gradient(p, axis=0))
    if guide is None:
        guide = np.array([0.,0.,-1.])
    side = unit(np.cross(direction,guide))
    frontside = unit(np.cross(side,direction))
    phi = np.linspace(-pi,pi,sides+1)[None,:,None]
    grid(name, material, p[:,None,:] + radius*(cos(phi)*frontside[:,None,:]+sin(phi)*side[:,None,:]))


def ball(name, center, radii):
    a,h = np.meshgrid(np.linspace(-pi,pi,13),np.linspace(.035,pi-.035,8))
    offset = np.stack([sin(a)*sin(h),cos(h),-cos(a)*sin(h)],-1)
    grid(name,"knot",center+radii*offset)


def tunic(lined, frogged=True):
    # A cutaway hem, full across the seat and tailored at the natural waist.
    a = np.linspace(-pi,pi,65)
    levels = [148,147,146,145,144,142,140,138,136,134,132,130,128,
              126,124,122,120,118,116,114,112,110,108,106,104,102,100,
              98,95,92,89,86,83,80,77,74,71,68,65,63,62,61.5]
    rows, uvs = [], []
    for level in levels:
        fall = np.clip((100-level)/39,0,1)
        hem = (9.0+1.7*cos(a)+1.2*exp(-((a/.31)**2)))*fall**2
        y = level+hem
        x, _, z = torso(y,a)
        # Side pleats and alternating seams become more pronounced below the belt.
        flare = .55*fall**1.1*(sin(9*a+.015*y)+.47*sin(16*a-.075*y))
        flare += .12*sin(7*a+.11*y)*exp(-((y-111)/8)**2)
        flare += chest_drape(a,y)
        x += sin(a)*flare
        z -= cos(a)*flare
        # Turn the neckline in at the base of the standing collar. The
        # shoulders keep the same contact surface under the dress boards.
        r = np.hypot(x/8.75,(z+1.95)/8.7)
        base_y = 145.2+1.5*(z+1.95)/8.7
        turn = np.clip((1.45-r)/.405,0,1)
        y -= turn*np.maximum(0,y-(base_y-.05+1.7*(r-1.)))
        y += .59*taper(abs(x)-9.5,2.2)*taper(z,4.1)*np.clip((level-144)/3,0,1)
        rows.append(np.stack([x,y,z],axis=-1))
        uvs.append(np.column_stack([a/TAU+.5,np.full_like(a,(148.8-level)/87.3)]))
    grid("01 | Frock, wool and silk bindings","body", rows, False, *np.moveaxis(uvs,2,0))
    hem = rows[-1]
    below = hem.copy()
    below[:,[0,2]] *= .96
    below[:,1] -= .05
    if lined:
        # Follow the skirt up to the hip so the inside stays covered even
        # when the wearer folds his hands in front of the belt.
        facing = [row * [.96, 1., .96] for row in reversed(rows[levels.index(83):-1])]
    else:
        facing = [below+[0.,2.6,0.]]
    grid("02 | Hem facing","black",[hem, below, *facing])
    # The shoulder curves to the back of the nape. The lining fills the
    # opening down to the visible part of the neck even on a bowed head.
    a = np.linspace(-pi,pi,57)
    collar, profile = [], []
    # The front of the collar dips and rolls out beneath the chin. The
    # sides and nape stay tall where they meet the shoulder boards.
    throat = np.maximum(cos(a),0)**1.5
    for h, radius in [(-.09, .82),(0,.985),(.025,1),(.08,1),(.45,1),(.76,1),(.91,1),(1,1)]:
        x = (8.89-1.36*h+.67*sin(a)**6*exp(-((h-.16)/.32)**2))*radius*sin(a)
        z = -1.95+.52*h-(8.7-1.5*h)*radius*cos(a)
        y = 145.2+5.95*h-1.5*cos(a)+.2*h*cos(a)
        y -= 2.76*h*throat
        z -= 2.47*h*throat
        # Draw the upper rim towards the nape, retaining the rolled base.
        rim = max(0., h)**1.7
        x *= 1. - .128*rim*np.clip(.91 - 1.95*cos(a), 0., 1.)
        z -= 2.53*max(0., h)*np.maximum(-cos(a),0)
        collar.append(np.column_stack([x,y,z]))
        profile.append(.01*(h+.09)/.09 if h<=0 else h)
    uc,vc = np.meshgrid(a/TAU+.5,1-np.array(profile))
    grid("03 | Scarlet standing collar","neck",collar,True,uc,vc)
    inside = collar[-1].copy()
    inside[:,[0,2]] *= .949
    grid("04 | Inner edge","gold",[collar[-1],inside],True)
    grid("05 | Collar lining","black",[inside,inside*[.69,1,.69]-[0,1.65,0],
                                       inside*[.42,1,.46]-[0,3.8,0]],True)
    if not frogged:
        return
    for x in [-.33,.33]:
        y = np.linspace(144,106.05,22)
        tube("06 | Front seam","cord",np.column_stack([x+y*0,y,front(x,y)-.08]),.115,5)
    # Each of the five black froggings terminates in two hibiscus knots.
    for j, (y, extent) in enumerate(zip(HEIGHTS,EXTENTS)):
        ball("07 | Toggle %d"%(j+1),np.array([0,y,front(0,y)-.49]),[.89,.75,.58])
        for sign in (-1,1):
            for direction in (-1,1):
                t = np.linspace(0,1,10)
                xx = sign*(.42+(extent-1.45)*t)
                yy = y+direction*(.27+.19*exp(-((t-.17)/.17)**2))+.62*t**2
                zz = front(xx,yy)-.20
                tube("08 | Braided loop","cord",np.stack([xx,yy,zz],axis=1),.232,6)
            a = np.linspace(0,TAU,41)
            r = 1.51-.39*cos(5*a)
            xk = sign*(extent+r*cos(a))
            yk = y+.55+r*sin(a)
            zk = front(xk,yk)-.24-.09*cos(5*a)
            tube("09 | Hibiscus knot","knot",np.column_stack([xk,yk,zk]),.209,5)
            ball("10 | Frog center", np.array([sign*extent,y+.52,front(extent,y+.52)-.27]),[.64,.6,.43])


def sleeves(sign):
    # Centrelines follow the upper arm, elbow, forearm and wrist pivots
    # of the A-pose skeleton. The cuff returns inside the sleeve.
    s = np.array([-7,-4,-2,0,2,5,7,8,9,10,11,12,14,16,18,19,20,21,22,23,24,25,26,27,29,31,33,35,37,
                  39,41,43,45,47,49,50.5,51.8,52.7])
    knots = [-7,-3,0,5,12,19,24,29,36,45,52.7]
    cx = np.interp(s,knots,[14,15,16.8,20.1,24.4,29.55,32.93,36.08,40.14,45.7,49.62])
    cy = np.interp(s,knots,[138,137.5,135.9,132.5,126.75,121.1,117.3,113.8,108.95,102.1,98.95])
    cz = np.interp(s,knots,[-1.2,-1.0,-.8,-.52,0,.5,.8,-.4,-1.94,-4.35,-5.8])
    radius = np.interp(s,knots,[3.9,7.0,8.76,8.42,7.06,6.33,6.02,5.78,5.43,5.15,5.21])
    # Smoothly blend the V-shaped forearm stripes into a scarlet turnback.
    u, distance = np.meshgrid(np.linspace(0,1,37),s)
    phi = (u-.5)*TAU-.72
    rib = sleeve_drape(phi,distance) + .08*cos(distance*.59-phi*3)*exp(-((distance-12)/6)**2)
    # Retain a small gusset only over the thumb side of the bent wrist.
    rib += .48*taper(phi+2.04,.73)*np.clip((distance-46)/5,0,1)
    a = np.stack([cx,cy,cz],1)
    a += np.clip((s-40)/12,0,1)[:,None]*[-.49,.25,-.23]
    axis = np.array([.646,-.757,.09]) + np.clip((s-17)/15,0,1)[:,None]*[-.055,.07,-.363]
    right = unit(np.cross([0,0,1],axis))
    aft = unit(np.cross(axis,right))
    radial = cos(phi)[:,:,None]*right[:,None,:] + sin(phi)[:,:,None]*aft[:,None,:]
    coords = a[:,None,:] + (radius[:,None]+rib)[:,:,None]*radial
    coords[:,:,0] *= sign
    # The two UV edges must meet even where the elbow folds are asymmetric.
    coords[:, -1] = coords[:, 0]
    grid("11 | Tunic sleeve","sleeve",coords,sign<0,u,(distance+7)/59.7)
    wrist = a[-1]*[sign,1,1]
    dr = coords[-1]-wrist
    inward = axis[-1]*[sign,1,1]
    grid("12 | Scarlet cuff welt","cuff",[coords[-1], wrist+.935*dr, wrist+.935*dr-inward*1.4],sign<0)
    grid("13 | Shirt cuff","white",[wrist+.935*dr-inward*1.4, wrist+.928*dr-inward*1.16,
                                    wrist+.932*dr+inward*.55,wrist+.878*dr+inward*.55],sign<0)
    grid("14 | Wrist facing","black",[wrist+.878*dr+inward*.55,wrist+.68*dr-inward*.75,
                                      wrist+.24*dr-inward*1.78],sign<0)


def trousers(sign):
    y = np.array([94,90,86,82,78,74,70,66,62,58,54,52,51,50,49,48,47,46,45,44,43,42,41,38,
                  34,30,26,22,18,16,15,14,13,12,11,10,9,7.5,6.7])
    k = [6.7,13,22,33,46,54,64,77,86,94]
    cx = np.interp(y,k,[12.65,12.65,12.52,12.2,11.43,11.25,10.94,10.4,9.7,9])
    cz = np.interp(y,k,[4.15,4.4,4.79,4.06,2.1,1.9,1.15,.5,.25,0])
    rx = np.interp(y,k,[6.51,6.36,6.08,6.02,6.46,6.55,7.39,8.86,9.91,10.55])
    rz = np.interp(y,k,[8.47,7.84,6.89,6.74,8.03,8.46,9.53,11.32,11.7,11.6])
    # Concealed cloth is taken in beneath the skirt of the coat so the
    # trouser crease remains inside the hem on the six blend targets.
    rx -= np.interp(y,[65,74,84,94],[0,1.15,2.65,4.9])
    rz -= np.interp(y,[65,74,84,94],[0,2.1,4.0,5.0])
    u,h = np.meshgrid(np.linspace(0,1,29),y)
    a = (u-.5)*TAU+pi/2
    folds = leg_drape(a,h)
    folds += .12*sin(h*.18+5*a)
    pleat = .48*exp(-20*sin(a)**2)
    x = cx[:,None]+(rx[:,None]+folds)*sin(a)
    z = cz[:,None]-(rz[:,None]+folds+pleat)*cos(a)
    y_top = h - np.clip((14-h)/7,0,1)*(.3+1.2*cos(a))
    leg = np.stack([sign*x,y_top,z],axis=-1)
    grid("15 | Trousers, three stripes","leg",leg,sign<0,u,(94-h)/87.3)
    # Turn the hem back on itself over the leather boot shaft.
    foot = leg[-1]
    inside = foot+([sign*cx[-1],0,cz[-1]]-foot)*[.1,0,.1]
    grid("15 | Trouser facing","black",[foot,inside,inside+[0,2.7,0]],sign<0)


def boots(sign):
    # Rounded leather toe, welt, stacked heel and separate instep.
    # Each cross-section is measured along the length of the foot.
    sections = [
        (-20.1, .72, 2.05),(-19.4,2.8,3.0),(-18.1,4.16,3.92),(-16,4.9,4.58),
        (-13,5.21,4.9),(-10,5.52,5.12),(-7,5.49,5.64),(-4,5.33,6.49),(-1,5.12,8.57),
        (2,5.,11.73),(4.5,5.,13.17),(7,5.,12.3),(9.7,4.76,10.52),(11.5,3.41,7.67),
        (12.22,.86,5.22)]
    z,rx,h = np.array(sections).T
    # Volume over the ball of the foot and instep, where the leg shrink
    # has already faded out. Lower the shoe sides into the sole.
    h += np.interp(z,[-13,-10,-7,-4,-1,2],[0,.4,1.3,2.15,1.8,0])
    rx += np.interp(z,[-13,-10,-7,-4,-1,2],[0,.36,.54,.65,.36,0])
    x = 12.48-.108*(z-5)
    a = np.linspace(0,pi,17)
    xx = x[:,None]+rx[:,None]*cos(a)[None]*.963
    yy = 1.1+(h-1.1)[:,None]*sin(a)[None]**.69
    zz = z[:,None]+np.zeros_like(xx)
    u,v = np.meshgrid(a/pi,(z+20.1)/32.32)
    upper = np.stack([sign*xx,yy,zz],-1)
    grid("16 | Polished leather","boot",upper,sign<0,u,v)
    # Close toe box and heel counter with a fan aligned with the welt.
    for j, direction in [(0,-1),(-1,1)]:
        pts = np.vstack((upper[j],[sign*x[j],1.26,direction*.28+z[j]]))
        i = np.arange(len(a)-1)
        triangles = np.column_stack([i,i+1,np.full_like(i,len(a))])
        if direction*sign<0:
            triangles = triangles[:,::-1]
        tex = uvcoords("boot",.5+.42*(pts[:,0]*sign-x[j])/rx[j],
                       .5+direction*(.49-.052*(pts[:,1]-1.1)))
        PARTS.append(("16 | Toe and heel counters",pts,triangles,tex))
    ring = np.r_[np.column_stack([x+rx,z]),np.column_stack([x-rx,z])[::-1],[[x[0]+rx[0],z[0]]]]
    axis = 12.48-.108*(ring[:,1]-5)
    rows = []
    for width,height in [(.86,1.45),(.982,1.35),(1.,1.07),(.99,.85),(.97,-.13),(.915,-.61),(.18,-.57)]:
        xc = axis+width*(ring[:,0]-axis)
        yc = height+np.maximum(0,.85-height)*.51*exp(-((ring[:,1]-1)/3.1)**2)
        zc = ring[:,1]
        if width == .18:
            zc = (zc+4)*.969-4
        rows.append(np.column_stack([sign*xc,yc,zc]))
    grid("17 | Shoe welt and sole","sole",rows,sign<0)
    underside = -.57+.715*exp(-((z-1)/3.1)**2)
    outsole = np.stack([sign*np.array([x+rx*.18,x-rx*.18]), np.stack([underside,underside]),
                        np.stack([zc[:len(x)],zc[:len(x)]])],axis=-1)
    grid("18 | Leather underside","sole",outsole,sign<0)


def build(*, lined=False, frogged=True):
    PARTS.clear()
    tunic(lined, frogged)
    for sign in (-1,1):
        sleeves(sign)
        trousers(sign)
        boots(sign)
    points, faces, uv = [], [], []
    start = 0
    for name, p, t, tex in PARTS:
        number = int(name[:2])
        points.append(tailor(p) if number <= 2 or 6 <= number <= 10 else p)
        faces.append(t+start)
        uv.append(tex)
        start += len(p)
    return np.vstack(points),np.vstack(faces),np.vstack(uv)


def fit(p):
    ix, weights, deltas = rig(p)
    # Transfer from forearm to wrist at the bend. The wider historical
    # reference cuff ends higher up the arm and barely rotates at the wrist.
    for arm, side in [(6,1),(29,-1)]:
        target = p*[side,1,1]-[49.62,98.95,-5.8]
        distance = target @ unit(np.array([.591,-.687,-.273]))
        mask = (np.linalg.norm(target,axis=1)<10) & (distance>-3.2)
        w = np.interp(distance[mask],[-3.2,-1.7,-.6,.9],[.07,.18,.5,.79])
        ix[mask] = [arm,arm+1,-1,-1]
        weights[mask] = np.column_stack([1-w,w,w*0,w*0])
    # The trouser tops are hidden well inside the tunic. Do not transfer the
    # large external belly deformation across the two inner leg seams there.
    trousers = np.concatenate([np.full(len(q),name.startswith("15 |")) for name,q,_,_ in PARTS])
    factor = np.where(trousers,np.clip((86-p[:,1])/14,0,1),1)
    for delta in deltas.values():
        delta *= factor[:,None]
    # The infant shape broadens the heel towards the instep. Extend both
    # the sole and the counter together, and ease the inside trouser seam.
    x,y,z = p.T
    child = deltas["infant"]
    shoe = (~trousers) & (y<15)
    spread = np.clip((z+15)/12,0,1)
    child[shoe,0] = (np.sign(x)*spread*(-1.11+.39*(abs(x)-12.7)))[shoe]
    child[shoe,1] = ((y-1.1)*.24*spread-.38)[shoe]
    child[shoe,2] = (1.52*np.clip((z-1)/10,0,1))[shoe]
    child[trousers,0] -= (np.sign(x)*np.clip((11-abs(x))/6,0,1)*(
        2.35*np.clip((19-y)/11,0,1)+1.87*taper(y-69,4)))[trousers]
    # The shortest morph needs room over the wrist and inside the upper leg.
    wrist = taper(abs(x)-48,4)*taper(y-104.5,3.8)*taper(z-.4,3.8)
    child[:,0] += .69*np.sign(x)*wrist
    child[:,2] += .65*wrist
    child[trousers,0] -= (1.45*np.sign(x)*taper(abs(x)-5,4.4)*
                           taper(y-75,4.6)*taper(z+3,8))[trousers]
    return ix,weights,deltas


def atlas(chevrons=11, *, facings=None, skip=()):
    """Generate the shared cloth atlas. Leave custom panels in skip blank."""
    diffuse = np.zeros((SIZE,SIZE,4),np.uint8)
    normal = np.zeros_like(diffuse)
    properties = np.zeros_like(diffuse)
    rng = np.random.default_rng(1897)
    # Direct attachment textures. Keep the Meiji court's blue-black and
    # gold range while allowing some extra blue in the raised wool weave.
    palette = {
        "wool": ([23,23,35], 24, 0, 220),
        "braid": ([16,16,25], 73, 0, 151),
        "cord": ([29,28,40], 91, 0, 128),
        "velvet": ([146,27,26], 52, 0, 193),
        "piping": ([90,14,18], 48, 0, 177),
        "gilt": ([192,152,84],105,188,119),
        "ochre": ([143,100,43],95,170,133),
        "gloss": ([225,185,99],117,164,104),
        "calf": ([24,23,26],111,9,78),
        "white": ([217,207,190],71,0,178),
        "black": ([13,14,17],65,2,144),
    }
    if facings:
        palette.update(facings)
    for material, (left,top,w,h) in MATERIALS.items():
        if material in skip:
            continue
        yy,xx = np.indices((h,w),dtype=np.float32)
        u = np.clip((xx+.5-GUTTER)/(w-2*GUTTER),0,1)
        v = np.clip((yy+.5-GUTTER)/(h-2*GUTTER),0,1)
        # A two-over-two wool twill, shown at both thread and ply scales.
        # The broader diagonal ribs survive the first mip reductions.
        rib = sin((xx-yy)*1.24+.26*sin(yy*.149)+.19*sin(xx*.073))
        wool = .53*sin(xx*1.71+yy*.87)*cos(yy*2.47-xx*.1)+.65*rib
        thread = cos(xx*1.52-yy*1.39)*.59+cos(yy*2.02+xx*.46)*.41
        irregular = rng.standard_normal(u.shape,dtype=np.float32)
        value = np.ones_like(u)
        depth = wool*.112+irregular*.042
        rgb = np.zeros((*u.shape,3),np.float32)
        prop = np.zeros_like(rgb)
        def paint(mask, name, elevation=0):
            color, specular, metal, rough = palette[name]
            rgb[mask] = color
            prop[mask] = (specular,metal,rough)
            if elevation:
                depth[mask] += elevation
        def dist(d,scale):
            return exp(-(d/scale)**2)
        def seam(d,width):
            ridge = dist(d,width)
            value[:] *= 1 - .46*ridge + .16*dist(d-width*1.75,width)
            depth[:] -= .43*ridge
        def stitch(d,width,along,pitch):
            stitch_mask = dist(d,width)*np.clip(.55+cos(TAU*along/pitch),0,1)
            value[:] += .31*stitch_mask
            depth[:] += .39*stitch_mask
        def folds(relief):
            depth[:] += 2.35*relief
            value[:] *= 1+.46*relief+.27*np.gradient(relief,axis=0)
        def gilt(d,radius):
            # Twisted double strands, separated by a darker central gutter.
            gold = abs(d) < radius
            edge = abs(d) / radius
            paint(gold,"gilt",.25)
            paint(gold & (edge>.83),"ochre")
            paint(gold & (abs(edge-.44)<.1),"gloss")
            turn = cos(xx*1.24+abs(d)*10.)
            depth[gold] += .69*(1-edge[gold])+.25*thread[gold]+.21*turn[gold]
            value[gold] *= 1+.16*thread[gold]+.16*turn[gold]-.24*dist(edge[gold],.13)
            value[~gold] *= 1-.3*dist(edge[~gold]-1,.38)
        def flower(x,y,r):
            angle = np.arctan2(y,x)
            radius = np.hypot(x,y)/r
            rim = .87+.16*cos(5*(angle-pi/2))-.052*cos(10*(angle-pi/2))
            petals = radius<rim
            paint(petals,"gilt",.31)
            paint(petals & ((radius<.32)|(rim-radius<.08)),"ochre")
            paint(petals & ((abs(radius-.25)<.07)|(abs(rim-radius-.12)<.046)),"gloss")
            radial = abs(cos(angle*7.5))
            paint(petals&(radial<.18)&(radius>.31)&(radius<.69),"gloss")
            depth[petals] += .27*thread[petals]+.29*radial[petals]
            value[petals] *= .91+.17*thread[petals]+.15*cos(5*angle[petals])
            paint((radius<.4)&(abs(cos(10*angle))<.44)&(radius>.26),"gloss",.27)
            paint(radius<.115,"gloss",.54)
        paint(...,"wool")
        if material == "body":
            th = (u-.5)*TAU
            y = 148.8-87.3*v
            # Applied broad black silk tape, edge-stitching and shadow around closures.
            strips = (abs(th)<.045)|(v>.968)|(u<.007)|(u>.993)
            paint(strips,"braid",.18)
            stitch(abs(th)-.033,.005,y,.55)
            stitch(v-.978,.0016,th,.033)
            depth[strips] += .18*thread[strips]
            value[strips] += .26*cos(yy[strips]*1.4)
            seam(th,.013)
            seam(abs(th)-.047,.006)
            seam(v-.967,.0028)
            seam(abs(th)-2.19-.19*np.tanh((123-y)/11),.009)
            seam(abs(th)-1.57,.009)
            # Darts below the armhole, eased folds above the belt and vent.
            side = abs(th)-1.3
            folds(chest_drape(th,y))
            seam(abs(th)-2.83-.14*dist(y-107,19),.007)
            dart = abs(th)-.966+.114*dist(y-106,16)+.16*dist(y-130,11)
            dart_tip = np.maximum(0,y-126)*.018
            seam(np.hypot(dart,dart_tip),.006)
            stitch(np.hypot(dart-.016,dart_tip),.005,y,.55)
            # Pressed coat tails, light catching raised seams down the back.
            skirt = np.clip((98-y)/23,0,1)
            folds(skirt*(.58*pressed(abs(th)-2.45+.12*skirt,.125)
                          +.51*pressed(abs(th)-1.94-.09*skirt,.105)
                          +.38*pressed(abs(th)-.86-.1*skirt,.165)))
            value *= 1-.33*dist(y-104,3)-.45*dist(y-147,3)-.35*dist(y-132,9)*dist(side-.3,.36)
            shadow = (abs(th)<1.07)
            for h0 in HEIGHTS:
                value -= .32*dist(y-h0-.42*th**2,.54)*shadow
            # Paired red backing on the rear tails and a bound left sword slit.
            back = np.minimum(u,1-u)
            paint((v>.58)&(back<(.009+.029*(v-.58)/.42)),"piping",.12)
            seam(np.hypot(back-(.009+.029*(v-.58)/.42),np.maximum(0,.58-v)*.28),.00095)
            slit = u-.752
            paint((abs(slit)<.011)&(v>.59),"braid",.18)
            seam(np.hypot(slit,np.maximum(0,.59-v)*1.5),.002)
        elif material == "sleeve":
            phi = (u-.5)*TAU
            s = v*59.7-7
            seam(abs(phi)-pi,.018)
            folds(sleeve_drape(phi-.72,s))
            seam(phi-1.57-.22*dist(s-22,8),.015)
            stitch(phi-1.602-.22*dist(s-22,8),.012,s,.48)
            seam(s-5.5-1.92*cos(phi-.72),.108)
            stitch(s-5.74-1.92*cos(phi-.72),.09,phi,.058)
            value *= 1-.40*dist(s-1,7)-.18*dist(s-24,3.3)
            value *= 1-.32*dist(s-8,4)*dist(phi+1.73,.72)
            # Keep the first braid at the cuff and the flower above the last.
            paint(s>45,"velvet",.25)
            seam(s-45,.14)
            stitch(s-45.31,.082,phi,.083)
            stitch(s-51.91,.09,phi,.084)
            seam(s-52.15,.106)
            paint(s>52.27,"piping",.18)
            rise = 5.5*np.maximum(0, 1-abs(phi)/2.9)
            pitch = 1.075
            for k in range(chevrons):
                center = 44.32-k*pitch-rise
                gilt(s-center,.357)
            flower(phi*6.7,26.03+(11-chevrons)*pitch-s,2.45)
        elif material == "leg":
            hleg = 94-87.3*v
            xleg = (u-.5)*TAU*6.9
            paint(((abs(xleg)<.44)|((abs(xleg)>1)&(abs(xleg)<3.1))),"velvet",.24)
            seam(abs(xleg)-3.13,.095)
            seam(abs(xleg)-.94,.075)
            seam(v-.975,.002)
            value *= 1-.32*dist(hleg-73.,10)
            folds(leg_drape((u-.5)*TAU+pi/2,hleg))
            crease = dist(abs(xleg)-10.84,.52)
            depth += .66*crease
            value += .18*crease-.12*dist(abs(xleg)-11.49,.37)
            stitch(abs(xleg)-3.29,.06,hleg,.46)
            stitch(v-.979,.0011,xleg,.38)
        elif material == "neck":
            paint(...,"velvet")
            # Couched gold embroidery follows the crimson collar on all edges.
            hneck = v*5.95
            xneck = (u-.5)*TAU*7.85
            edge = np.minimum(5.95-hneck,hneck)
            paint(edge<.16,"black",.16)
            gilt(edge-.46,.31)
            gilt(edge-1.01,.11)
            gilt(abs(xneck)-.47,.21)
            seam(xneck,.087)
            # Alternating leaf stitches in the gold borders, with a low
            # contrast jacquard in the red field between them.
            petals = abs(cos(3.18*xneck+.27*sin(3.72*hneck)))
            jacquard = cos(petals*3.15-abs(hneck-2.975)*3.7)
            field = (edge>1.18)&(abs(xneck)>.82)
            depth[field] += .31*jacquard[field]
            value[field] += .078*jacquard[field]+.074*wool[field]
            curls = abs(edge-.48-.165*sin(xneck*7.85))
            paint((curls<.057)&(abs(xneck)>.76),"gloss",.31)
            stitch(abs(xneck)-.83,.047,hneck,.34)
            # Double rows of gold understitching nearest the lining.
            studs = np.hypot((xneck+.23)%.46-.23,edge-.81)
            paint(studs<.078,"gloss",.15)
        elif material == "cuff":
            paint(...,"velvet")
            seam(v-.16,.014)
        elif material == "boot":
            paint(...,"calf")
            seam(v-.247-.021*sin(pi*u),.0055)
            seam(v-.274-.021*sin(pi*u),.004)
            seam(abs(u-.5)-.34+.205*dist(v-.46,.163),.006)
            seam(abs(u-.5)-.327+.205*dist(v-.46,.163),.006)
            depth += .12*sin(v*149+sin(14*u))*dist(v-.49,.119)
            value += .08*thread-.34*dist(v-.88,.16)
        elif material in ("cord","knot"):
            paint(...,"cord")
            phase = u*TAU*5 + v*TAU*19
            tread = cos(phase)*.35+cos(2*phase)*.08
            value += .78*tread+.125*thread
            depth += 1.8*tread
        elif material == "gold":
            paint(...,"gilt")
            value += .11*thread
        elif material == "white":
            paint(...,"white")
        else:
            paint(...,"black")
            if material == "sole":
                paint(abs(v-.29)<.072,"calf",.5)
                value += .11*cos(34*v)
        cloth = prop[:,:,2] >= 170
        value += .025*irregular+.05*wool
        value[cloth] += .093*irregular[cloth]+.122*wool[cloth]
        depth[cloth] += .11*wool[cloth]
        prop[:,:,2] += 7*irregular+11*wool
        dy,dx = np.gradient(depth)
        region = np.s_[top:top+h,left:left+w]
        diffuse[region][:,:,:3] = np.clip(rgb*value[:,:,None],0,255)
        diffuse[region][:,:,3] = 255
        normal[region][:] = np.clip(np.stack([127.5-dx*85,127.5-dx*85,
                                              np.full_like(dx,255),127.5+dy*85],axis=-1),0,255)
        properties[region][:,:,0] = 0
        properties[region][:,:,1:] = np.clip(prop,0,255)
    return diffuse,normal,properties


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wonsu", action="store_true", help="Build the crown prince's ten-chevron uniform")
    parser.add_argument("--out", type=Path, help="Override the output folder for fitting tests")
    args = parser.parse_args()
    rank = "wonsu" if args.wonsu else "daewonsu"
    out = args.out or OUTFITS / rank
    name = "male_outfit_korean_" + rank
    p,t,uv = build(lined=args.wonsu)
    print(f"{len(p):,} vertices, {len(t):,} triangles")
    save_mesh(out,name,p,t,uv,*fit(p))
    maps = atlas(chevrons=10 if args.wonsu else 11)
    for suffix, tex in zip(["diffuse","normal","properties"], maps):
        save_dds(out/(name+"_"+suffix+".dds"), tex)
