"""Woven cloth, quilting and binding atlas for the three scholar robes."""
import numpy as np
from numpy import sin, cos, exp, pi

# Diffuse colours before local occlusion. Ramie, jade silk, indigo quilted silk.
STYLE = {
    "simui": ((207,197,172), (32,32,39), (61,57,54), (49,43,45), 215),
    "dopo": ((113,157,150), (102,147,144), (49,88,83), (89,48,67), 172),
    "jungchimak": ((53,75,101), (38,55,79), (24,37,56), (55,57,72), 187),
}
SIZE = 2048
TILES = {
    "robe": (0,0,1280,1536), "sleeve": (1280,0,768,1024),
    "collar": (1280,1024,384,512), "facing": (1664,1024,384,512),
    "tie": (0,1536,384,512), "lining": (384,1536,256,512),
    "snow": (640,1536,256,512), "ink": (896,1536,256,512),
    "cord": (1152,1536,256,256), "fringe": (1152,1792,256,256),
    "jade": (1408,1536,128,256), "brass": (1408,1792,128,256),
    "shoe": (1536,1536,256,256), "sole": (1536,1792,256,256),
    "binding": (1792,1536,256,256), "silver": (1792,1792,256,256),
}


def uv(tile, u, v):
    x,y,w,h = TILES[tile]
    return np.stack([x+6+(w-12)*u, y+6+(h-12)*v], -1)/SIZE


def atlas(style):
    rgb, trim, dark, cord, rough = STYLE[style]
    colors = dict(robe=rgb, sleeve=rgb, collar=trim, facing=trim, tie=rgb, lining=dark,
                  snow=(223,216,199), ink=(29,28,35), cord=cord, fringe=cord,
                  jade=(114,155,139), brass=(166,125,69), shoe=(33,33,38), sole=(50,40,29),
                  binding=(170,149,111), silver=(171,168,151))
    diffuse, normal, prop = [np.empty((SIZE,SIZE,4),np.uint8) for _ in range(3)]
    rng = np.random.default_rng(1891)
    for key,(x,y,w,h) in TILES.items():
        yy,xx = np.mgrid[:h,:w].astype(np.float32)
        u,v = (xx-6)/(w-12),(yy-6)/(h-12)
        noise = rng.standard_normal((h,w),dtype=np.float32)
        def bell(d,r):
            return exp(-(d/r)**2)
        # Irregular warp spacing and alternating yarn crossings.
        s = xx*1.38+.19*sin(yy*.12)
        t = yy*1.47+.32*cos(xx*.055)
        thread = .45*cos(s)+.34*sin(t)+.55*sin(s*.51)*cos(t*.49)
        grain = .026*noise+.037*thread+.017*sin(s*.17+.5*sin(t*.048))
        depth = .107*thread+.037*noise
        light = 1+grain
        gloss,metal,r = 42,0,rough
        def seam(d,scale,along):
            valley = bell(d,scale)
            ridge = bell(abs(d)-scale*1.7,scale*.85)
            stitch = np.maximum(cos(along*.95),0)**.38 * bell(d-scale*3.1,scale*.6)
            depth[:] += -.72*valley+.31*ridge+.35*stitch
            light[:] *= 1-.24*valley+.076*ridge+.09*stitch
        if key in ('robe','sleeve','tie','collar','facing'):
            # Tiny tone-on-tone lozenges in the jade-coloured silk.
            if style == 'dopo':
                a = cos((xx-yy)*.198)+cos((xx+yy)*.198)
                pattern = bell(abs(a)-1.13,.21)+.66*bell(abs(a)-1.86,.19)
                light += .034*pattern
                depth += .12*pattern
            if key in ('collar','tie','facing'):
                seam(u-.073,.009,yy)
                seam(.927-u,.009,yy)
                light *= 1-.18*bell(u,.07)-.27*bell(1.-u,.058)
                r -= 18
            elif style == 'jungchimak':
                seam((xx+3*sin(yy*.007))%22-11,1.35,yy)
                light += .04*cos(xx*2*pi/22)
            if key == 'robe':
                a = (u-.5)*2*pi
                level = 148-v*135
                side = abs(a)
                seam(side-pi/2,.009,yy)
                seam(side-pi+.002,.006,yy)
                light *= 1-.23*bell(side-1.49,.45)*bell(level-124,13)
                light *= 1-.32*bell(level-146,3.9)-.16*bell(level-110,3.4)
                hem = {'dopo':13.,'simui':19.,'jungchimak':23.}[style]
                light *= 1-.14*bell(level-hem,2.6)
                seam(level-hem-1.2,.115,xx)
                # The cloth gathers at the waist and fans out under the arm.
                bias = side-.69+.012*(level-121)+.045*sin(a*5)
                for edge,mask in [(bias,bell(level-127,10)),(bias+.23,bell(level-121,6))]:
                    trough = bell(edge,.056)*mask
                    light += .085*bell(edge-.12,.086)*mask-.185*trough
                    depth -= trough*1.57
                light -= .12*bell(side-.81,.5)*bell(level-116-4.3*sin(a*2.7),1.25)
                # Short compression folds along the belt fade toward the lapel.
                draw = bell(side-1.06,.63)*bell(level-117,6.6)
                fan = sin(19*a+1.42*cos(.41*level-3*a)+.68*sin(7*a+level*.27))
                light += draw*(.108*fan-.13*bell(fan+.86,.26))
                depth += draw*fan*1.9
                # Fine vertical assembly seams of the twelve gores of the simui.
                if style=='simui':
                    seam(np.where(level<107,(a+pi/12)%(pi/6)-pi/12,1.),.006,yy)
                fall = np.clip((111-level)/42,0,1)
                fold = sin(13*a+sin(a*4+level*.051)*.69)+.31*sin(24*a+level*.03)
                light += fall*(fold*.06-.105*bell(fold+1,.32))
                depth += fold*fall*1.15
                light -= .19*bell(side-.72,.24)*bell(level-139,7)
            elif key=='sleeve':
                seam(v-.24,.0023,xx)
                seam(v-.938,.003,xx)
                light *= 1-.22*bell(v-.05,.16)-.12*bell(v-.49,.11)
                light += .069*cos(10*pi*u+1.72*v)
                # Unequal diagonal folds on the inside and outside of the elbow.
                a = (u-.5)*2*pi
                for i,edge in enumerate([.32+.062*sin(2*a),.44-.072*cos(a-.3),
                                         .517+.078*sin(a),.584-.061*cos(2*a-.2),
                                         .673+.081*sin(a+.7),.76-.044*cos(2*a)]):
                    strength = (.58+.37*cos(2*a+1.94*i))*(.68 if i in (0,5) else 1.)
                    edge += .011*sin(a*4+i)
                    groove = bell(v-edge,.018)*strength
                    light += .098*bell(v-edge-.028,.02)*strength-.27*groove
                    depth -= groove*2.88
        elif key in ('cord','fringe'):
            gloss,r = 78,136
            wave = cos(2*pi*(u*5+(v*24 if key=='cord' else .17*sin(v*14))))
            line = sin(u*135+sin(v*7.2))
            light += .19*wave+.112*line
            depth += .52*wave+.18*line
            if key=='fringe':
                light *= 1-.4*bell(v,.09)
        elif key in ('jade','brass','silver','shoe','sole'):
            gloss,r = 91,108
            if key in ('brass','silver'):
                metal,r = 193,96
            if key=='jade':
                light += .14*sin(v*17+sin(u*8))
            if key=='sole':
                r = 185
                light -= .35*bell(v-.4,.036)
            depth *= .24
        elif key=='ink':
            gloss,r = 68,167
            seam(u-.058,.009,yy)
            seam(.942-u,.009,yy)
        elif key=='lining':
            light *= .84
        dy,dx=np.gradient(depth)
        sl=np.s_[y:y+h,x:x+w]
        diffuse[sl][:,:,:3]=np.clip(light[:,:,None]*colors[key],0,255)
        diffuse[sl][:,:,3]=255
        normal[sl]=np.clip(np.stack([127.5-dx*81,127.5-dx*81,255+0*dy,127.5+dy*81],-1),0,255)
        prop[sl]=np.clip(np.stack([noise*0,noise+gloss,noise*0+metal,r+thread*9+noise*4],-1),0,255)
    return diffuse,normal,prop
