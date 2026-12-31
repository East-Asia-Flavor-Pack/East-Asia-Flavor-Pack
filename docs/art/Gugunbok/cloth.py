"""Rest-space UVs and original cloth materials for the game Gugunbok."""
import numpy as np
from numpy import pi, sin, cos, exp

# Indices in the fitted mesh, after the old sleeves have been removed.
VEST = slice(7224, 10086)
BELT = slice(13832, 14600)
SIZE = 2048


def settle_vest(tri):
    # Shorter diagonals keep the side panels from folding inside out when
    # the left and right legs turn in opposite directions in idle2 / idle6.
    for a,b in ((9760,9676),(9704,9687),(9705,9729),(7598,7519),(7598,7653),
                (9549,9506),(9458,9469),(9614,9635),(9475,9511),(7380,7412),
                (7855,7920),(9340,9395)):
        i,j = np.flatnonzero((tri==a).any(1)&(tri==b).any(1))
        c = next(k for k in tri[i] if k not in (a,b))
        d = next(k for k in tri[j] if k not in (a,b))
        if np.roll(tri[i],-1)[tri[i]==a].item()!=b:
            a,b = b,a
        tri[i],tri[j] = (a,d,c),(c,d,b)


def layout(points, original_uv, tri):
    """Unroll the outer vest and belt. The old planar UVs mixed front and back."""
    uv = original_uv.copy()
    # Mirror every change to the lining before splitting the UV seam.
    tri = tri.copy()
    settle_vest(tri)
    outer = (tri[:,0]>=VEST.start)&(tri[:,0]<VEST.stop)
    count = VEST.stop-VEST.start
    inner = (tri[:,0]>=VEST.stop)&(tri[:,0]<VEST.stop+count)
    faces = np.vstack((tri[~inner],tri[outer,::-1]+count))
    x, y, z = points[VEST].T
    angle = np.arctan2(x, -1.35*(z+2.5))
    uv[VEST, 0] = .328125 + .58*angle/(2*pi)
    uv[VEST, 1] = .012 + .63*(150.-y)/125.
    # The torso and its back vent straddle the wrap. Split only the
    # triangles crossing the centre back and continue into the tile padding.
    cross = (faces[:, 0] >= VEST.start) & (faces[:, 0] < VEST.stop)
    cross &= np.ptp(uv[faces,0],axis=1) > .29
    back = faces[cross]
    low = uv[back,0] < .328125
    copies, remap = np.unique(back[low],return_inverse=True)
    back[low] = len(uv)+remap.ravel()
    faces[cross] = back
    extra = uv[copies].copy()
    extra[:,0] += .58
    assert np.all(extra[:,0] < .654)
    # The outside of the girdle passes through vertices 6,7,0,1,2 on
    # each ring. The return path lies inside the robe.
    corners = np.arange(8)*pi/4
    uv[BELT,0] = .254 + .318*np.repeat(np.abs(np.arange(96)/48.-1.),8)
    uv[BELT,1] = .799 - .022*np.tile(sin(corners),96)
    # The short upper fold covers the origin of the long hanging sash.
    x, y, z = points[6917:7154].T
    uv[6917:7154,0] = .914 + .012*x
    uv[6917:7154,1] = .674 + .00364*(118.-y)
    # Move the old shared edge bindings away from the scarlet cuff strip.
    uv[4737:4819,0] += .525
    return np.vstack((uv,extra)), copies, faces


def bell(d, width):
    return exp(-(d/width)**2)


def damask(u, v):
    """Tonal, staggered flower medallions with paired lozenges in between."""
    x = (u+.5*(np.floor(v).astype(int)%2))%1.-.5
    y = v%1.-.5
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    petals = .158+.055*cos(6*a)
    flower = bell(r-petals, .015)+.65*bell(r-.64*petals, .012)+bell(r, .035)
    border = bell(r-.27, .011)+.60*bell(r-.302, .009)
    diamonds = bell(abs(abs(x)-.5)+abs(y)-.12, .014)+.6*bell(abs(abs(x)-.5)+abs(y)-.072, .011)
    return flower+border+diamonds


def textures(folder, stem):
    """Bake highlights, compression folds and seam relief into the three DDS maps."""
    from outfit_io import save_dds

    rng = np.random.default_rng(117)
    diffuse, normal, prop = [np.empty((SIZE,SIZE,4),np.uint8) for _ in range(3)]

    def panel(name, left, top, right, bottom, color, rough, spec=34, metal=0):
        x0,y0,x1,y1 = (round(i*SIZE) for i in (left,top,right,bottom))
        y,x = np.mgrid[y0:y1,x0:x1].astype(np.float32)
        u,v = x/SIZE, y/SIZE
        # Yarn relief is finer and less regular than the silhouette folds.
        noise = rng.standard_normal(x.shape,dtype=np.float32)
        warp = sin(1.64*x+.28*sin(.18*y))
        weft = cos(1.44*y+.21*cos(.13*x))
        silk = warp*.52 + weft*.41 + sin(x*.802)*cos(y*.723)*.58
        height = .105*silk+.032*noise
        shade = 1.+.036*silk+.025*noise+.013*cos(.193*x+sin(.094*y))
        gloss = rough+4.*noise+6.*silk

        def stitch(d, width, along):
            trough = bell(d,width)
            roll = bell(abs(d)-1.82*width,width)
            thread = np.maximum(cos(along*.95),0.)**.4 * bell(d-3.2*width,.65*width)
            height[:] += -.98*trough+.49*roll+.34*thread
            shade[:] *= 1.-.32*trough+.095*roll+.21*thread

        def crease(d, width, strength):
            trough = bell(d,width)*strength
            crest = bell(d-width*1.55,width*1.34)*strength
            shade[:] *= 1.-.35*trough+.117*crest
            height[:] += -3.1*trough+1.64*crest
            gloss[:] += 14.*trough-10.*crest

        if name == 'vest':
            a = (u-.328125)*(2*pi/.58)
            level = 150.-(v-.012)*125./.63
            side = np.arccos(cos(a))
            # Long flutes open below the sash. The phase follows the
            # corresponding ridges in the fitted skirt and wraps at the back.
            phase = 13.*a+.57*sin(5.*a+.04*level)+.017*level
            pleat = sin(phase)+.36*cos(19.*a-.034*level)
            fall = np.clip((116.-level)/16.,0.,1.)
            shade += fall*(.113*pleat-.19*bell(pleat+1.,.44))
            height += fall*(4.6*pleat-2.1*bell(pleat+1.,.45))
            # Bias folds pulled toward the armholes and tight waist.
            pull = .7+.012*(level-117.)+.055*sin(3.*a+.13*level)
            for n in range(3):
                d = np.minimum(side,pi-side)-pull+.31-.33*n
                crease(d,.064+.008*n,bell(level-130.+n*2.,12.))
            draw = bell(level-116.5,7.5)*(.35+.65*sin(a)**2)
            ripple = sin(22*a+.92*sin(.42*level+4*a))+.37*cos(13*a-.4*level)
            height += 2.8*draw*ripple
            shade += draw*(.15*ripple-.14)
            shade *= 1.-.42*bell(level-116.3,3.)-.31*bell(side-pi/2,.51)*bell(level-126.,10.)
            shade *= 1.-.34*bell(side,.31)*bell(level-90.,26.)
            stitch(side,.008,y)
            stitch(side-pi/2,.008,y)
            stitch(level-28.6,.106,x)
            stitch(level-29.14,.071,x)
            motif = damask(a*16/(2*pi),level/7.35+.08*pleat)
            shade += .217*motif
            height += .23*motif
            gloss -= 28.*motif
        elif name == 'sleeve':
            # Use the same material direction on each arm. V goes once
            # around the sleeve. Its ends must meet even under a bent elbow.
            a = 2*pi*(v-.669)/.16
            length = (.235-u)/.221 if left == 0 else (u-.596)/.214
            t = length*39.-15.
            shade *= 1.-.24*bell(t+15.,4.8)-.095*bell(t,8.)
            long = sin(5.*a+.043*t+.47*cos(2*a-.19*t))
            shade += .06*long
            height += .88*long
            for i,centre in enumerate((-10.,-6.,-1.6,2.6,6.5,12.)):
                d = t-centre+2.7*sin(a+i*1.28)+.87*cos(2*a+i)
                strength = (.51+.47*cos(2*a-2.31*i))*(.62 if i in (0,5) else 1.)
                crease(d,1.14+.18*cos(a),strength)
            stitch(t+14.32,.104,y)
            stitch(22.3-t,.105,y)
            stitch(21.7-t,.066,y)
            stitch(np.sin(a/2.),.012,x)
            motif = damask((t+15.)/7.2, (v-.669)*6./.16)
            height += .19*motif
            shade += .068*motif
            gloss -= 21.*motif
        elif name == 'under':
            shade *= 1.-.21*bell(v-.482,.028)
            crease(v-.487+.026*cos(42*u),.0028,.31)
            shade += .11*cos(134*u+sin(37*v))
            height += 1.12*cos(134*u+sin(37*v))
            # Short UV spans at the shoulder magnify the yarn relief.
            height *= .5
            gloss += 16.
        elif name in ('neck','collar'):
            d = (u-.8145)/.0232 if name=='neck' else (u-.1523)/.0547
            stitch(d-.11,.019,y)
            stitch(.89-d,.019,y)
            shade *= 1.-.22*bell(d,.12)-.16*bell(d-1.,.14)
        elif name == 'wrap':
            s = (u-.254)/.318
            t = (v-.777)/.044
            roll = t+.15*sin(6*s)+.055*sin(15*s+3*t)
            crease(roll-.41,.095,.9)
            crease(roll-.72,.054,.68)
            stitch(t-.057,.014,x)
            stitch(.943-t,.014,x)
            shade *= 1.-.34*bell(t-1.,.13)-.15*bell(t,.08)
        elif name == 'sash':
            across = (u-.914)/.108
            drape = across+.101*sin(v*40.)+.044*cos(v*105.)
            shade += .083*cos(9.*drape)-.16*bell(v-.759,.009)
            height += 3.6*cos(9.*drape)
            stitch(.42-abs(across),.006,y)
            stripe = bell(abs(across)-.38,.009)
            shade -= .28*stripe
            height += .45*stripe
            shade += .067*damask(across*3.,v*33.)
        elif name == 'gaiter':
            for level in (.876,.894,.92):
                crease(v-level+.005*cos(u*78.+level*90.),.003,.65)
        elif name == 'pouch':
            motif = damask((u-.215)*18.,v*29.)
            shade += .27*motif
            height += .69*motif
            gloss -= 37.*motif
            shade *= 1.-.32*bell(v-.851,.008)-.3*bell(v-.933,.008)
        elif name == 'shoe':
            shade *= 1.-.39*bell(v-.852,.016)-.36*bell(v-.985,.014)
            stitch(v-.957,.00072,x)
            stitch(v-.971,.00072,x)
            stitch(abs(u-.3984)-.0025,.00053,y)
            shade *= 1.-.19*bell(v-.964,.004)
        elif name == 'lining':
            shade *= .82+.13*cos(85*u+2*sin(v*100.))
        # Clausewitz attachment normal: G = X, A = inverted Y. Normalise
        # before packing so BC3 rounding at the deepest folds stays safe.
        dy,dx = np.gradient(height)
        scale = 124./np.sqrt(1.+dx*dx+dy*dy)
        sl = np.s_[y0:y1,x0:x1]
        diffuse[sl][:,:,:3] = np.clip(shade[...,None]*color,0,255)
        diffuse[sl][:,:,3] = 255
        normal[sl] = np.stack((127.5-dx*scale,127.5-dx*scale,0.*dx,127.5+dy*scale),-1)
        prop[sl][:,:,:3] = (0,spec,metal)
        prop[sl][:,:,3] = np.clip(gloss,0,255)

    # The remaining seams, ties and turned edges occupy narrow strips
    # outside the large panels. Keep padding for the lower mip levels.
    panel('vest',0,0,.65625,.65625,(30,39,58),163)
    panel('lining',.65625,0,1,.344,(87,34,32),195)
    panel('under',.65625,.344,1,.65625,(35,72,104),173)
    panel('neck',.807,.344,.845,.472,(29,66,94),148)
    panel('sleeve',0,.65625,.243,.839,(162,53,42),169)
    panel('sleeve',.583,.65625,.828,.839,(162,53,42),169)
    panel('lining',.243,.65625,.583,.765,(105,31,26),193)
    panel('wrap',.243,.765,.583,.839,(208,166,104),156)
    panel('linen',0,.839,.828,1,(215,207,185),219)
    panel('collar',.143,.839,.211,1,(233,226,210),194)
    panel('pouch',.211,.839,.359,1,(103,54,40),155)
    panel('shoe',.359,.839,.438,1,(183,172,153),161)
    panel('strap',.438,.839,.578,.928,(155,97,49),135)
    panel('sole',.578,.839,.738,.928,(57,39,32),196)
    panel('tie',.438,.928,.479,1,(38,50,68),202)
    panel('clasp',.51,.928,.554,1,(178,132,68),108,83,183)
    panel('piping',.594,.928,.64,1,(182,138,83),140)
    panel('rim',.014,.949,.13,.987,(117,33,29),159)
    panel('gaiter',.738,.839,.828,1,(203,199,183),231)
    panel('sash',.828,.65625,1,1,(222,191,136),163)
    for suffix, pixels in zip(('diffuse','normal','properties'),(diffuse,normal,prop)):
        save_dds(folder / f'{stem}_{suffix}.dds',pixels)
