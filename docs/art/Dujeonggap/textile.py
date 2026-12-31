"""Procedural weave, pile, silk brocade and engraved brass. UVs start at top left."""
import numpy as np

# Atlas allocation in pixels including a gutter on every side.
TILES = {
    'wool': (0,0,704,1568), 'arm': (704,0,1600,576),
    'pile': (1600,0,1824,1568), 'silk': (1824,0,2048,720),
    'lining': (704,576,1216,1024), 'indigo': (1216,576,1600,1280),
    'russet': (704,1024,1216,1568), 'linen': (1216,1280,1600,1568),
    'satin': (0,1568,1392,1760), 'braid': (0,1760,1392,1824),
    'cuff': (0,1940,282,2048), 'boot': (0,1824,368,1940), 'sole': (368,1824,624,2048),
    'leather': (624,1824,880,2048), 'ivory': (880,1824,1392,2048),
    'gilt': (1824,720,2048,944), 'bronze': (1824,944,2048,1168),
    'stud': (1824,1168,2048,1392), 'black': (1824,1392,2048,1568),
    'flower': (1392,1568,1696,1872), 'lion': (1696,1568,2048,1872),
    'knot': (1392,1872,2048,2048)
}
PAD = 7


def map_uv(key,u,v):
    x,y,r,b = TILES[key]
    return np.stack(np.broadcast_arrays(x+PAD+(r-x-2*PAD)*u,
                                        y+PAD+(b-y-2*PAD)*v),axis=-1)/2048

# sRGB, metalness, roughness. Deep seams and gilded high points are added below.
CLOTH = {
    'wool': ((149,15,30),0,208), 'arm': ((149,15,30),0,208),
    'indigo': ((36,61,94),0,168), 'russet': ((105,31,31),0,170),
    'linen': ((183,166,130),0,192), 'ivory': ((224,211,180),0,170),
    'cuff': ((216,199,162),0,164), 'pile': ((58,39,33),0,216),
    'silk': ((26,24,32),0,143), 'lining': ((51,88,126),0,160),
    'satin': ((16,55,89),0,149), 'knot': ((15,53,85),0,146),
    'braid': ((75,118,136),0,125), 'boot': ((37,32,34),0,115),
    'sole': ((25,21,21),0,171), 'leather': ((83,54,37),0,131),
    'stud': ((236,184,94),216,78), 'gilt': ((231,172,74),224,85),
    'bronze': ((162,93,31),199,102), 'black': ((31,18,16),64,75),
    'flower': ((236,177,73),216,96), 'lion': ((232,173,77),216,95)
}


def relief(name,u,v):
    """Embossed blossoms and a frontal guardian lion, cut in concentric bands."""
    from numpy import sin, cos, exp, pi
    x, y = (u-.5)/.407, (v-.5)/.407
    a, r = np.arctan2(y,x), np.hypot(x,y)
    def bead(t,width):
        return exp(-(t/width)**2)
    if name == 'stud':
        return -.27*r**3
    border = .42*bead(r-.88,.033)+.22*bead(r-.79,.012)-.28*bead(r-.84,.019)
    if name == 'gilt':
        return border+.085*sin(42*a)*bead(r-.735,.055)+.08*bead(r-.695,.021)
    if name == 'flower':
        base = .66*bead(r-.193,.055)+.8*bead(r,.12)
        for k in range(5):
            t = a-k*2*pi/5+.06
            b, c = r*cos(t),r*sin(t)
            d = np.hypot((b-.56)/.365,c/.243)
            base += .49*bead(d-1,.12)+.34*bead(d,.66)-.21*bead(c,.022)*bead(b-.615,.19)
            base += .34*bead(b-.72,.062)*bead(c,.084)
        return base
    # Paired brows, a broad nose, curled mane and fangs on the skirt bosses.
    k = abs(x)
    p = border+.32*cos(19*a+5*r)*bead(r-.67,.128)+.17*bead(r-.54,.024)
    p += .31*bead(y+.39-.17*cos(6*x),.05)*bead(x,.39)
    p += .68*bead(y+.246+.128*sin(7*k-.56),.066)*bead(k-.31,.24)
    eye = np.hypot(k-.271,(y+.093)*1.17)
    p += .53*bead(eye-.118,.028)+.87*bead(eye,.06)-.27*bead(eye-.068,.018)
    p += .62*bead(x,.115)*bead(y+.074,.29)+.83*bead(y-.113,.082)*bead(x,.23)
    p -= .67*bead(k-.106,.038)*bead(y-.15,.034)
    p += .55*bead(np.hypot(k-.21,y-.22)-.158,.04)
    p += .6*bead(y-.46+.55*x*x,.04)*bead(x,.35)
    p += .89*bead(k-.18+.04*cos(14*y),.037)*bead(y-.37,.117)
    return p


def atlas():
    import cv2
    rng = np.random.default_rng(9586)
    rgb = np.full((2048,2048,4),255,np.uint8)
    prop = rgb.copy()
    normal = np.full_like(rgb,128)
    normal[:,:,2] = 255
    for name,(x,y,right,bottom) in TILES.items():
        w,h = right-x,bottom-y
        tint,metal,rough = CLOTH[name]
        j,i = np.mgrid[:h,:w].astype(np.float32)
        u,v = (i-PAD)/(w-2*PAD),(j-PAD)/(h-2*PAD)

        def noise(dx,dy):
            shape = max(2,round(h/dy)),max(2,round(w/dx))
            return cv2.resize(rng.standard_normal(shape,dtype=np.float32),(w,h),interpolation=cv2.INTER_CUBIC)

        fuzz = noise(1,1)
        nap = noise(14,18)
        warp = np.sin(i*2.31+.15*nap)*np.cos(j*2.04+.33*nap)
        tone = 1+.029*nap+.037*noise(61,89)+.045*fuzz+.032*warp
        height = .05*fuzz+.086*warp+.077*nap
        if name == 'pile':
            # Tapered locks and interleaved warm and black bands. Along V is the cut edge.
            flow = j+2.1*np.sin(i*.032+np.sin(j*.042))+.33*np.sin(i*.083+j*.094)
            hair = cv2.remap(noise(23,1.1),i,flow,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
            locks = noise(51,6)
            shade = .22*np.cos(v*37+1.4*np.sin(v*18))+.21*noise(118,63)
            tone = 1.16+shade+.163*locks+.4*hair+.19*fuzz+.325*np.cos(u*3.1)
            height = .2*locks+.32*hair+.119*fuzz
        if name in ('wool','arm'):
            tone += .032*noise(4,7)+.014*noise(2,3)
            height += .06*noise(2,2)
        if name in ('silk','satin','knot','indigo','russet','braid'):
            # Tonal silk damask with small four-petal roundels, not additional studs.
            cell = 75 if name!='knot' else 102
            b = (i/cell+j/cell)%1-.5
            c = (i/cell-j/cell)%1-.5
            r = np.hypot(b,c)
            rose = np.cos(4*np.arctan2(c,b)+.04)
            damask = np.exp(-((r-.26-.074*rose)/.026)**2)+.73*np.exp(-((r-.11)/.033)**2)
            tone += (.254 if name in ('satin','knot') else .057)*damask
            height += .085*damask
            if name == 'knot':
                tone += .47*np.exp(-((v-.926)/.026)**2)+.36*np.exp(-((v-.84)/.016)**2)
            if name == 'braid':
                tone += .23*np.cos(i*.65-j*.63)
        if metal>120:
            emboss = relief(name,u,v) if name!='bronze' else 0.
            tone = .938+.038*nap+.033*fuzz+.32*emboss
            height = .021*fuzz+2.8*emboss
        if name in ('boot','leather','sole'):
            height = .08*noise(3,3)+.032*fuzz
        dy,dx = np.gradient(height)
        k = 127.5/np.sqrt(1+dx*dx+dy*dy)
        patch = np.s_[y:bottom,x:right]
        rgb[patch][:,:,:3] = np.clip(np.asarray(tint)*np.maximum(.24,tone[...,None]),0,255)
        prop[patch][:,:,1] = 154 if metal else 74
        prop[patch][:,:,2] = metal
        prop[patch][:,:,3] = np.clip(rough+3*nap+5*fuzz,18,244)
        normal[patch][:,:,0] = normal[patch][:,:,1] = np.rint(127.5-dx*k)
        normal[patch][:,:,3] = np.rint(127.5-dy*k)
    yield 'diffuse',rgb
    yield 'normal',normal
    yield 'properties',prop
