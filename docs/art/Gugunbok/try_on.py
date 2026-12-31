"""Render the actual skinned officer, not the unrigged concept model.

Blender 4.5+: blender -b --factory-startup -P try_on.py -- GAME OUTPUT
Use --original with the previous coat, its .asset and DDS maps. The old
helmet and baton meshes are optional when only the clothing changed.
"""
import argparse
import math
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'Seonbi'), str(HERE)]
from try_on import character_material
from studio import OUTFITS, fitting, studio, group, geometry, material, image_node, fabric, frame
from baton import PROP, deungchae

PARTS = {
    'coat': OUTFITS / 'gugunbok/male_outfit_korean_gugunbok',
    'helmet': OUTFITS.parents[1] / 'male_headgear/korean_lia/04/male_headgear_korean_eafp_04',
}


def outfit(args, x, angle, pose, moment, shape=None, old=False):
    """Keep the body, pose, lighting and camera identical across versions."""
    sources = {}
    for key, stem in PARTS.items():
        folder = args.original if old else (args.folder if key == 'coat' else args.hat)
        if old and key == 'helmet' and not (folder/stem.with_suffix('.mesh').name).is_file():
            folder = args.hat
        sources[key] = folder/stem.name if folder else stem
    previous = fitting.PARTS
    try:
        fitting.PARTS = sources
        parts = fitting.fitted(args.game, pose, moment, shape, .45, not args.shaved,
                               'european_04_cap1')
    finally:
        fitting.PARTS = previous
    if pose.startswith('idle2_'):
        prop_folder = args.original if old and (args.original/PROP.name).is_file() else None
        parts['baton'] = deungchae(args.game, pose, moment, folder=prop_folder)
    label = ('Original' if old else 'Fitted') + ' | ' + pose
    uniform, model = group(label), group('Victoria 3 | ' + label)
    for k, obj in parts.items():
        col = uniform
        if k in PARTS:
            # The previous coat has a different UV layout. Never show it
            # with the current atlas, even if the mesh names match.
            stem = sources[k]
            if old and k == 'coat' and not stem.with_suffix('.asset').is_file():
                raise FileNotFoundError('Include the original .asset and DDS files with the old coat')
            mat = fabric(stem if stem.with_suffix('.asset').is_file() else PARTS[k])
        elif k == 'baton':
            mat, shader = material('등채', (.4,.26,.12), .52)
            src = image_node(mat, obj.path.with_name(obj.path.stem+'_diffuse.dds'), (-450,170))
            mat.node_tree.links.new(src['Color'], shader.inputs['Base Color'])
        else:
            mat = character_material(k, obj, args.game, shape == 'old')
            col = model
        # The game's backface culling selects the outward fabric of coincident
        # double-sided panels. Separate them by 0.1 mm in the Cycles preview.
        surface = obj.p + obj.n*.005 if k == 'coat' else obj.p
        mesh = geometry(col, obj.path.stem, surface, obj.tri, obj.uv, obj.n, mat)
        mesh.location.x = x
        mesh.rotation_euler.z = math.radians(angle)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('game', type=Path)
    cli.add_argument('out', type=Path)
    for key in ('folder','hat','original'):
        cli.add_argument('--'+key, type=Path)
    cli.add_argument('--draft', action='store_true')
    cli.add_argument('--shaved', action='store_true')
    cli.add_argument('--scene', action='store_true')
    cli.add_argument('--views', nargs='+', default=['officer','poses','reverse','builds'])
    args = cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    args.out = args.out.resolve()
    if any(args.out.is_relative_to(path.resolve()) for path in (args.game, HERE.parents[2])):
        cli.error('Keep previews containing game assets outside the mod and game.')
    args.out.mkdir(parents=True, exist_ok=True)
    views = {
        'officer': [(0,'idle2_1',150)],
        'poses': [(0,'idle2_1',150), (-32,'idle4_1',150), (16,'idle8_1',150)],
        'reverse': [(-80,'idle2_2',80), (64,'idle6_1',150), (162,'idle5_1',150)],
        'builds': [(0,'idle2_2',120,s) for s in ('thin','fat','old')],
        'cuffs': [(0,'idle2_1',150), (-51,'idle4_1',150), (58,'idle6_1',150)],
        'rest': [(0,'idle1_1',0), (80,'idle1_1',0), (178,'idle1_1',0)],
        'comparison': [(a,'idle2_1',150,None,o) for a in (0,-80) for o in (True,False)],
        'detail': [(a,'idle2_1',150,None,o) for a in (0,-70) for o in (True,False)],
        'heels': [(178,'idle1_1',0,None,o) for o in (True,False)],
    }
    for key in args.views:
        if key not in views or (key in ('comparison','detail','heels') and not args.original):
            cli.error('Unknown view or missing --original for comparison')
        sc = studio()
        sc.name = '구군복 | ' + key
        items = views[key]
        count = len(items)
        portrait = key in ('officer','detail')
        spacing = .59 if key == 'heels' else (.96 if portrait else 1.02)
        for i, item in enumerate(items):
            outfit(args, spacing*(i-(count-1)/2), *item)
        frame(sc, 'portrait' if portrait else 'front')
        scale = 1.14 if portrait else 2.1
        if key == 'cuffs':
            scale = .87
            sc.camera.location.z += .211
        elif key == 'heels':
            scale = .39
            sc.camera.location.z -= .788
        sc.camera.data.ortho_scale = max(scale, spacing*count)
        width = (1200 if count==1 else 650)*count
        sc.render.resolution_x = width
        sc.render.resolution_y = round(width*scale/(spacing*count))
        sc.render.resolution_percentage = 50 if args.draft else 100
        sc.cycles.samples = 4 if args.draft else (26 if count==1 else 16)
        sc.render.filepath = str(args.out/(key+'.png'))
        bpy.context.view_layer.update()
        if args.scene and key == 'officer':
            if (args.out/'Officer.blend').exists():
                raise FileExistsError(args.out/'Officer.blend')
            bpy.ops.wm.save_as_mainfile(filepath=str(args.out/'Officer.blend'), compress=True)
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()
