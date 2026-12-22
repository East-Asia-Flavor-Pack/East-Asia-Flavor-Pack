"""Render Seonbi outfits on a local Victoria 3 character in Blender 4.5+.

blender --background --factory-startup -P try_on.py -- GAME OUTPUT --outfit dopo --hat 09
blender --background --factory-startup -P try_on.py -- GAME OUTPUT --matrix
blender --background --factory-startup -P try_on.py -- GAME OUTPUT --poses
Keep all portraits and the optional static scene outside the mod and game.
"""
import argparse
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import BASE, PARTS, ROBES, CAPS, SHAPES, VIEWS, fitting, options
from studio import studio, geometry, fabric, frame, group, material, image_node


def character_material(tag, part, game, grey):
    """Use game UVs, eyebrow decals and hair opacity in a Cycles approximation."""
    name = part.path.stem.removesuffix('_cap1')
    if tag in ('head','body'):
        name += '_01'
    mat, bs = material(tag, (.4,.27,.19), .56)
    link = mat.node_tree.links.new
    source = image_node(mat, part.path.with_name(name+'_diffuse.dds'), (-1060,110))
    color = source['Color']

    def tint(rgb, factor, x, multiply=False):
        mix = mat.node_tree.nodes.new('ShaderNodeMixRGB')
        mix.location = (x,70)
        if multiply:
            mix.blend_type = 'MULTIPLY'
        if isinstance(factor,float):
            mix.inputs[0].default_value = factor
        else:
            link(factor,mix.inputs[0])
        link(color,mix.inputs[1])
        mix.inputs[2].default_value = (*rgb,1.)
        return mix.outputs[0]

    if tag == 'head':
        decals = game/'gfx/models/portraits/decals/male_eyebrows'
        for i,style in enumerate(('avg_spacing_high_thickness','layer_2_avg_thickness')):
            decal = image_node(mat,decals/f'decal_male_eyebrows_{style}_diffuse.dds',(-1060,-230-i*320))
            color = tint((.08,.065,.051) if grey else (.022,.012,.008),decal['Alpha'],-630+i*240)
    if tag in ('hair','beard','mustache'):
        color = tint((.5,.48,.46) if grey else (.063,.055,.052), 1., -430, True)
        link(source['Alpha'],bs.inputs['Alpha'])
        bs.inputs['Roughness'].default_value = .68
    elif tag in ('head','body'):
        bs.inputs['Subsurface Weight'].default_value = .065
        bs.inputs['Subsurface Scale'].default_value = .007
    elif tag == 'eyes':
        color = tint((.16,.078,.041),source['Alpha'],-440,True)
        bs.inputs['Roughness'].default_value = .19
        bs.inputs['Coat Weight'].default_value = .45
    link(color,bs.inputs['Base Color'])
    return mat


def fit(args, outfit, hat, x=0., yaw=0., grey=False):
    # Reuse the common torso / facial pose reader, including its four shrink
    # targets. Bind only this pair of clothes to the two attachment origins.
    pair = {'coat': PARTS[outfit], 'helmet': PARTS[hat]}
    original = fitting.PARTS
    try:
        fitting.PARTS = pair
        pieces = fitting.fitted(args.game, args.pose, args.frame, args.shape, args.weight,
                                not args.shaved, args.hair)
    finally:
        fitting.PARTS = original
    clothes = group(ROBES[outfit] + '  |  ' + CAPS[hat])
    portrait = group('Victoria 3  |  ' + outfit)
    for tag, part in pieces.items():
        if tag in pair:
            mat = fabric(pair[tag])
            col = clothes
        else:
            mat = character_material(tag, part, args.game, grey)
            col = portrait
        obj = geometry(col, part.path.stem, part.p, part.tri, part.uv, part.n, mat)
        obj.location.x = x
        obj.rotation_euler.z = yaw


def sheet(args):
    """Render either the nine pairings or six different game poses at equal scale."""
    if args.poses:
        rows = [
            [('simui','10','idle4_1',.16), ('dopo','09','idle8_1',-.28), ('jungchimak','11','idle2_1',.32)],
            [('jungchimak','09','idle6_1',-.82), ('simui','11','idle7_2',1.68), ('dopo','10','idle5_1',3.04)],
        ]
    else:
        rows = [[(key,cap,args.pose,(1-col)*.245) for col,cap in enumerate(CAPS)] for key in ROBES]
    size, height, gap = 600, (1376 if args.poses else 668), 10
    if args.draft:
        size,height,gap = size//2,height//2,gap//2
    w, h = 3*size + 4*gap, len(rows)*(height+gap)+gap
    pixels = np.empty((h,w,4), dtype=np.float32)
    pixels[:] = (.90,.87,.81,1.)
    with TemporaryDirectory(dir=args.out) as tmp:
        for row, entries in enumerate(rows):
            scene = studio()
            for col, (robe,cap,pose,yaw) in enumerate(entries):
                shot = argparse.Namespace(**vars(args))
                shot.pose = pose
                if args.poses:
                    shot.frame = 150
                fit(shot,robe,cap,(col-1)*(.895 if args.poses else .84),yaw,args.grey)
            frame(scene,'front' if args.poses else 'portrait',lineup=True,draft=args.draft)
            scene.camera.data.ortho_scale = 2.685 if args.poses else 2.52
            scene.render.resolution_percentage = 100
            scene.render.resolution_x = 3*size
            scene.render.resolution_y = height
            scene.render.filepath = str(Path(tmp)/f'row{row}.png')
            bpy.ops.render.render(write_still=True)
            # Blender's image buffer starts at the bottom. Read back the AgX
            # PNG so saving the assembled grid applies no second view transform.
            image = bpy.data.images.load(scene.render.filepath)
            strip = np.empty((height,3*size,4), dtype=np.float32)
            image.pixels.foreach_get(strip.ravel())
            bpy.data.images.remove(image)
            y = h - (row+1)*(height+gap)
            for col in range(3):
                x = gap + col*(size+gap)
                pixels[y:y+height,x:x+size] = strip[:,col*size:(col+1)*size]
    sheet = bpy.data.images.new('Seonbi',width=w,height=h)
    sheet.pixels.foreach_set(pixels.ravel())
    sheet.filepath_raw = str(args.out/('poses.png' if args.poses else 'matrix.png'))
    sheet.file_format = 'PNG'
    sheet.save()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('game', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--pose', default='idle1_1')
    parser.add_argument('--frame', type=int, default=0)
    parser.add_argument('--shape', choices=SHAPES)
    parser.add_argument('--weight', type=float, default=1.)
    parser.add_argument('--hair', default='european_04_cap1')
    parser.add_argument('--grey', action='store_true')
    parser.add_argument('--shaved', action='store_true')
    layout = parser.add_mutually_exclusive_group()
    layout.add_argument('--lineup', action='store_true')
    layout.add_argument('--matrix', action='store_true', help='Render all nine portraits into matrix.png')
    layout.add_argument('--poses', action='store_true', help='Render six idle poses into poses.png')
    parser.add_argument('--views', choices=VIEWS, nargs='+', default=['portrait','front'])
    parser.add_argument('--draft', action='store_true')
    parser.add_argument('--scene', action='store_true')
    args = options(parser)
    args.out = args.out.resolve()
    if args.out.is_relative_to(BASE.parents[2]) or args.out.is_relative_to(args.game.resolve()):
        parser.error('Save the fitting test outside the game and mod folders.')
    if args.lineup and set(args.views) - {'front','portrait'}:
        parser.error('The lineup supports portrait and front views.')
    if (args.matrix or args.poses) and args.scene:
        parser.error('Use --scene for a single model or lineup. Contact sheets combine multiple scenes.')
    path = args.out/'Fitting.blend'
    if args.scene and path.exists():
        raise FileExistsError(path)
    args.out.mkdir(exist_ok=True,parents=True)
    if args.matrix or args.poses:
        return sheet(args)
    scene = studio()
    if args.lineup:
        fit(args,'simui','10',-.81,.19,True)
        fit(args,'dopo','09',0.,0.,args.grey)
        fit(args,'jungchimak','11',.81,-.19,args.grey)
    else:
        fit(args,args.outfit,args.hat,grey=args.grey)
    for i,key in enumerate(args.views):
        frame(scene, key, args.lineup, args.draft)
        scene.render.filepath = str(args.out/(key+'.png'))
        if args.scene and i == 0:
            bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()
