"""Procedural silk and embroidery for the UV layout of the EAFP robe."""
from io import BytesIO
from pathlib import Path

import cv2
import numpy as np
from numpy import cos, pi, sin
from PIL import Image
from resvg_py import svg_to_bytes

import fabric

HERE = Path(__file__).resolve().parent


def embroidery(name):
    """Read the supplied RGBA roundel. Premultiply before filtering its rim."""
    with Image.open(HERE / name) as src:
        if src.mode != 'RGBA' or src.width != src.height:
            raise ValueError(f'Expected a square RGBA roundel: {name}')
        return np.asarray(src.convert('RGBa'))


def damask():
    """Keep the robe's existing staggered, tone-on-tone cloud repeat."""
    svg = """<svg xmlns="http://www.w3.org/2000/svg"
             xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 400 400">
        <defs>
    <g id="cloud" stroke-width="5" stroke="#dda742" fill="#332b29">
      <path d="M-90 45C-54 31-54-1-21 7C-46 -2-42-38-14-29C-8-69 47-48 41-21C78-31 80 16 50 13C39 39 9 12-14 14C-42 15-52 48-90 45Z"/>
      <path d="M-29-14Q-23-25-11-14C-6-44 24-46 25-24C26-7 5-9 10-23M39-9Q57-18 56 0M-14 1Q6-6 24 7" stroke="#ffc964" fill="none"/>
      <path d="M-34 28C-4 2 17 47 54 24C26 59-5 25-34 28Z" stroke="none" fill="#c8903a"/>
    </g>
        </defs>
        <use xlink:href="#cloud" transform="translate(106 96) rotate(-13) scale(1.12)"/>
        <use xlink:href="#cloud" transform="translate(294 296) rotate(13) scale(-1.12 1.12)"/>
        <g fill="none" stroke="#ddb155" stroke-width="4">
            <path d="M43 182C114 120 145 232 246 140Q261 126 301 126Q260 137 261 157
              Q253 182 211 180M357 382C286 320 255 432 154 340Q139 326 99 326Q140 337 139 357Q147 382 189 380"/>
        </g></svg>"""
    data = svg_to_bytes(svg_string=svg, width=512, height=512, skip_system_fonts=True)
    tile = np.asarray(Image.open(BytesIO(data)).convert('RGBA'))
    return (tile[..., 0] + .32*tile[..., 3]).astype(np.float32)/339.


def stitch(maps, badge, x, y):
    # Normalized coordinates in the plane of the embroidery, before draping.
    # Sample above the final texel rate so fine gold outlines survive mipmaps.
    # Only the top of either UV island carries embroidery.
    rows = np.where((np.abs(y) < 1.02).any(axis=1))[0]
    band = slice(max(0, rows[0]-1), rows[-1]+2)
    x, y = x[band], y[band]
    h, w = np.broadcast_shapes(x.shape, y.shape)
    px, py = np.broadcast_arrays(x, y)
    uv = np.stack([px, py], -1).astype(np.float32)
    uv = cv2.resize(uv, (w*3, h*3), interpolation=cv2.INTER_LINEAR)
    coords = (uv+1.)*(len(badge)/2)-.5
    threads = cv2.remap(badge, coords, None, cv2.INTER_LINEAR)
    threads = cv2.resize(threads, (w, h), interpolation=cv2.INTER_AREA)
    # At the side seams, interpolating between the front and back UVs can
    # sample the opposite edge of the embroidery. Keep those texels bare.
    threads[np.abs(px) > 1.] = 0
    alpha = threads[..., 3:4].astype(np.float32) / 255.
    color = threads[..., :3].astype(np.float32)
    color /= np.maximum(alpha, 1./255.)
    # Both the red and the gilt on the king's badge have a strong red
    # channel. Only the gold has a comparably strong green channel.
    gold = np.clip((color[..., 1]-42.)/167., 0., 1.)
    i, j = np.mgrid[:h, :w]
    grain = .48*sin(2.45*i+1.74*j) + .37*sin(1.86*i-1.93*j) + .15*cos(.67*i+.27*j)
    # Set fine ochre outlines down into the stitching so they survive
    # both game-size mipmaps and bright specular highlights.
    relief = np.clip((color[..., 1]-166.)/45., 0., 1.)
    sheen = .93 + .05*cos(11*px+7*py) + .021*sin(38*px+24*py) + .055*grain
    sheen -= .19*gold*(1.-relief)
    color *= sheen[..., None]
    dy, dx = np.gradient(.84*gold + .45*relief + (.05+.19*gold)*grain + .55*alpha[..., 0])
    normal = np.stack([127.5-86*dx, 127.5-86*dx, 255+0*dx, 127.5+86*dy], -1)
    prop = np.stack([0*gold, 46+43*gold, 100*gold, 164-42*relief+10*grain], -1)
    for layer, target in zip(maps, (color, normal, prop)):
        dest = layer[band, :, :target.shape[-1]]
        dest[:] = np.clip(dest*(1.-alpha) + target*alpha, 0, 255)


def atlas():
    maps = fabric.atlas('dopo')
    cloud = damask()
    badge = embroidery('sajoryongbo.png')
    for key in ('robe', 'sleeve', 'tie', 'collar', 'facing', 'lining', 'jade', 'brass', 'ink', 'binding'):
        x, y, w, h = fabric.TILES[key]
        tile = [image[y:y+h, x:x+w] for image in maps]
        diffuse, normal, prop = tile
        i, j = np.mgrid[:h, :w].astype(np.float32)
        u, v = (j-5.5)/(w-12), (i-5.5)/(h-12)
        if key in ('jade', 'brass', 'ink', 'binding'):
            if key == 'jade':
                vein = sin(12*u+6*v+sin(15*v)) + .45*cos(25*u-6*v)
                bevel = np.clip(1.-.22*(np.abs(2*u-1)**5+np.abs(2*v-1)**5), .66, 1.)
                diffuse[..., :3] = (bevel*(.99+.035*vein))[..., None]*(196, 207, 182)
            elif key == 'brass':
                diffuse[..., :3] = (198, 148, 70)
            elif key == 'binding':
                diffuse[..., :3] = (155, 140, 114)
            else:
                diffuse[..., :3] = (23, 23, 29)
            continue
        if key == 'lining':
            diffuse[..., :3] = diffuse[..., 1:2].astype(float) * (np.array([18, 24, 40])/88)
            continue

        bound = key in ('facing', 'collar')
        base = (17, 27, 44) if bound else (20, 33, 56)
        light = diffuse[..., 1].astype(np.float32) / (147 if bound else 157)
        # Match the repeat to the density of the torso and sleeve UV islands.
        period = {'robe': 189., 'sleeve': 277., 'collar': 146.}.get(key, 212.)
        pattern = cv2.remap(cloud, j*512/period, i*512/period,
                            cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        a = 2*pi*(u-.5)
        if key == 'robe':
            level = 148.-135.*v
            light *= 1.-.27*np.exp(-((level-105.4)/3.74)**2)
            light *= 1.+.08*sin(a*12+.6*sin(3*a+.04*level))*np.clip((104-level)/28., 0., 1.)
        diffuse[..., :3] = (light*(1.+pattern*(.16 if bound else .32)))[..., None]*base
        prop[..., 1] = 47+pattern*18
        prop[..., 3] = np.clip(prop[..., 3].astype(float)-12.-38.*pattern, 101, 200)

        if key == 'robe':
            # Map each roundel to about 24 cm at chest height. The seam at
            # the centre back wraps through u=0 and u=1 with matching padding.
            horizontal = a - pi*np.sign(a)*np.floor(np.abs(a)/pi+.5)
            width = np.interp(level, [109,118,126,133,140], [17.8,18.8,19.8,20.7,21.4])
            depth = np.where(abs(a) > pi/2, 126., 123.)
            stitch(tile, badge, horizontal*width/12., (depth-level)/12.)
        elif key == 'sleeve':
            # Arc length along the outer sleeve in idle1_1. The shoulder cap
            # stretches the first 6 cm of the pattern and gathers the next 8.
            s = v*58.65
            arc = np.interp(s, [0, 2, 4, 5, 6, 7.6, 10.8, 14.1, 17.3, 23.7],
                            [0, 3, 6.6, 8.7, 10.2, 11.7, 13.6, 16., 19.2, 26.1])
            radius = np.interp(s, [0, 4, 10, 23], [4.5, 8.5, 8.35, 8.1])
            stitch(tile, badge, (a+.17)*radius/9.6, (arc-13.86)/9.4)
    return maps
