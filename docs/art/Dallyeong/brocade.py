"""Pack the mod's crane badges and silk repeat into a new cloth atlas."""
from io import BytesIO

import numpy as np
from PIL import Image
import fabric


def badge_uv(u, v, back):
    return np.stack([1280 + 512*back + 245*u, 1547 + 490*v], -1) / 2048


def trim_uv(uv):
    # The old boot and belt UVs occupy solid swatches spaced 220 pixels apart.
    x, y = (uv*2048).T
    i = np.rint((x-120)/220)
    return np.stack([960+(x-120-220*i)*2, 1568+64*i+(y-1980)], -1) / 2048


def atlas(source):
    original = np.asarray(Image.open(BytesIO(source)).convert('RGB'))
    diffuse, normal, prop = fabric.atlas('dopo')
    # Average several repeats of the original jacquard to remove broad
    # shadows baked into the old garment. Preserve the new seams and folds.
    repeat = original[48:468, 870:1086, 1].reshape(5, 84, 4, 54).mean((0, 2))
    repeat = (repeat-repeat.mean()) / repeat.std()
    for key in ('robe', 'sleeve', 'tie', 'collar', 'facing'):
        x, y, w, h = fabric.TILES[key]
        sl = np.s_[y:y+h, x:x+w]
        cloth = diffuse[sl]
        detail = cloth[:, :, 1].astype(float) / (147 if key in ('collar', 'facing') else 157)
        grain = np.tile(repeat, (1+h//84, 1+w//54))[:h, :w]
        bound = key in ('collar', 'facing')
        color = (38, 66, 60) if bound else (39, 72, 65)
        sheen = 0.
        matte = 12. if bound else 0.
        if key == 'robe':
            # Keep a soft contact shadow where the leather belt meets the silk.
            level = 148. - (np.arange(h)[:, None]-6)/(h-12)*135.
            detail *= 1. - .24*np.exp(-((level-105.4)/3.35)**2)
            a = (np.arange(w)-6)/(w-12) * 2*np.pi - np.pi
            phase = a*12 + .6*np.sin(3*a+.04*level)+.32*np.cos(7*a-.02*level)
            sheen = np.sin(phase)*np.clip((104.-level)/28., 0., 1.)
            matte = 10.*np.clip((level-131.)/10., 0., 1.)
        elif key == 'sleeve':
            a = (np.arange(w)-6)/(w-12) * 2*np.pi - np.pi
            s = (np.arange(h)[:, None]-6)/(h-12) * 58.65 - 58.65
            fold = s+10.4+4.6*np.sin(a-.48)
            detail *= 1.-.26*np.exp(-(fold/1.7)**2)*(.52-.48*np.sin(a))
            sheen = np.clip((detail-1.)*5., -1., 1.)
            matte = 14.*np.clip((-s-40.)/12., 0., 1.)
        weight = .016 if bound else .047
        detail *= 1.+.084*sheen
        cloth[:, :, :3] = np.clip((detail * (1. + weight*grain))[:, :, None]*color, 0, 255)
        prop[sl][:, :, 1] = 48
        # Highlight the raised creases, leaving the recessed folds matte.
        rough = prop[sl][:, :, 3].astype(float) - 25 + matte - 17*sheen - 5*grain
        prop[sl][:, :, 3] = np.clip(rough, 116, 210)

    x, y, w, h = fabric.TILES['lining']
    lining = diffuse[y:y+h, x:x+w, :3]
    lining[:] = lining[:, :, 1:2].astype(float) * (np.array([21, 30, 44])/88)

    # Leather, lacquer, pale sole, gilt plaque, raised stud and edge binding.
    for i, (rgb, metal, rough) in enumerate([
            ((32, 30, 32), 0, 170), ((29, 26, 30), 0, 150), ((185, 166, 131), 0, 193),
            ((169, 124, 63), 163, 128), ((213, 174, 103), 175, 112),
            ((50, 34, 28), 0, 164), ((123, 87, 49), 112, 152)]):
        sl = np.s_[1536+64*i:1600+64*i, 896:1024]
        diffuse[sl] = (*rgb, 255)
        normal[sl] = (128, 128, 255, 127)
        prop[sl] = (0, 63, metal, rough)

    # The two embroidered panels run bottom-up on the old UV map. Keep
    # separate front and rear artwork with padding for mip filtering.
    y, x = np.mgrid[:512, :512]
    stitch = .55*np.cos(.91*(x+y)) + .45*np.sin(.76*(x-y))
    for i, left in enumerate((1431, 1737)):
        patch = original[1590:1895, left:left+291][::-1]
        image = Image.fromarray(patch).resize((490, 490), Image.Resampling.LANCZOS)
        rgb = np.pad(np.asarray(image, float), ((11, 11), (11, 11), (0, 0)), mode='edge')
        gold = np.clip((rgb[:, :, 0]-rgb[:, :, 2]-22)/50., 0., 1.)
        light = rgb.mean(2)/255.
        relief = light*2.2 + .35*gold + stitch*(.16+.21*gold)
        dy, dx = np.gradient(relief)
        sl = np.s_[1536:2048, 1024+512*i:1536+512*i]
        diffuse[sl][:, :, :3] = np.clip(rgb*(.91 + .045*stitch - .052*light)[:, :, None], 0, 255)
        normal[sl] = np.clip(np.stack([127.5-66*dx, 127.5-66*dx, 0*x+255, 127.5+66*dy], -1), 0, 255)
        prop[sl] = np.stack([0*x, 53+22*gold, 94*gold, 179-51*gold+9*stitch], -1)
    return diffuse, normal, prop
