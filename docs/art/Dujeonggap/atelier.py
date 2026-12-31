"""Blender 4.5. Build a portable armour study, or render local fitting tests."""
import argparse
import math
from pathlib import Path
import sys
import tempfile

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
ART = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ART / 'Seonbi'))
import studio


def display(out, draft):
    target = out / 'Dujeonggap.blend'
    if target.exists():
        raise FileExistsError(target)
    scene = studio.studio()
    scene.name = 'Dujeonggap  |  조선 후기 두정갑'
    rig, pivot = studio.armature(*(studio.PARTS[k].with_suffix('.mesh') for k in ('coat', '04')))
    coat = studio.garment('coat', studio.group('01  |  두정갑'), rig, pivot)
    hat = studio.garment('04', studio.group('02  |  전립'), rig, pivot)
    studio.mannequin(rig)
    paper = bpy.data.materials['Paper'].node_tree.nodes
    ramp = next(n.color_ramp for n in paper if n.type == 'VALTORGB')
    ramp.elements[0].color = (.023, .036, .043, 1.)
    ramp.elements[1].color = (.038, .055, .064, 1.)
    scene.objects['Rim'].data.energy = 145
    # Relative hints for unpacking. The six DDS buffers travel in the file.
    for image in bpy.data.images:
        if image.packed_file:
            image.filepath_raw = '//' + image.name
            image.packed_files[0].filepath = image.filepath_raw
    coat.active_shape_key_index = 0
    coat.select_set(True)
    bpy.context.view_layer.objects.active = coat
    bpy.context.view_layer.update()
    for area in bpy.context.screen.areas:
        if area.type == 'PROPERTIES':
            area.spaces.active.context = 'DATA'

    # Rotate lights and paper with the full-length views. Use a higher
    # camera for the relief to see the casting along the shoulder seam.
    studio.VIEWS.update(front=(0, .94, 2.035, 1100, 1680, 22),
                        side=(-90, .94, 2.035, 1100, 1680, 22),
                        back=(180, .94, 2.035, 1100, 1680, 22),
                        chest=(18, 1.236, .879, 1580, 1200, 26),
                        dragon=(-24, 1.433, .319, 1540, 1050, 32))
    for view in ('front', 'side', 'back', 'chest', 'dragon'):
        studio.frame(scene, view, draft=draft)
        hat.hide_render = view in ('chest', 'dragon')
        if view == 'front':
            scene.render.filepath = '//Dujeonggap_front.png'
            bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
        if view == 'dragon':
            cam = scene.camera
            focus = Vector((-.198, -.025, 1.426))
            cam.location = focus + Vector((-.64, -2.1, 1.25))
            cam.rotation_euler = (focus - cam.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = str(out / f'Dujeonggap_{view}.png')
        bpy.ops.render.render(write_still=True)


def fitting(out, game, draft):
    """Local screenshots only. No game geometry is saved in an editable file."""
    import try_on
    for name, pose, moment, angle in [
            ('front', 'idle1_1', 0, 0), ('side', 'idle1_1', 0, 90),
            ('back', 'idle1_1', 0, 180), ('rest', 'rest', 0, 163),
            ('officer', 'idle2_1', 150, -19), ('idle4', 'idle4_1', 150, 20),
            ('idle6', 'idle6_1', 150, -30), ('idle8', 'idle8_1', 150, 15),
            ('idle7', 'idle7_2', 150, 180), ('idle5', 'idle5_2', 150, 161)]:
        scene = studio.studio()
        args = argparse.Namespace(game=game, pose=pose, frame=moment, shape=None,
                                  weight=1., shaved=True, hair='european_04_cap1')
        try_on.fit(args, 'coat', '04', yaw=-math.radians(angle))
        studio.VIEWS['fitting'] = (0, .96, 2.105, 856, 1320, 8)
        studio.frame(scene, 'fitting', draft=draft)
        scene.render.filepath = str(out / f'{name}.png')
        bpy.ops.render.render(write_still=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out', type=Path)
    cli.add_argument('--model', type=Path, default=studio.OUTFITS / 'dujeonggap')
    cli.add_argument('--fit', type=Path, metavar='GAME', help='Only render local tests in TEMP')
    cli.add_argument('--draft', action='store_true')
    args = cli.parse_args(sys.argv[sys.argv.index('--') + 1:])
    out = args.out.resolve()
    studio.ROBES['coat'] = '두정갑'
    studio.CAPS['04'] = '전립'
    studio.PARTS['coat'] = args.model.resolve() / 'male_outfit_korean_dujeonggap'
    studio.PARTS['04'] = studio.OUTFITS.parents[1] / 'male_headgear/korean_lia/04/male_headgear_korean_eafp_04'
    if args.fit:
        if not out.is_relative_to(Path(tempfile.gettempdir()).resolve()) or any(
                out.is_relative_to(p.resolve()) for p in (ART.parents[1], args.fit)):
            cli.error('Fitting renders must stay in a temporary folder outside the game and mod.')
    out.mkdir(exist_ok=True, parents=True)
    if args.fit:
        fitting(out, args.fit.resolve(), args.draft)
    else:
        display(out, args.draft)


if __name__ == '__main__':
    main()
