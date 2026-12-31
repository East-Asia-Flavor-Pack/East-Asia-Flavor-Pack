"""Create the editable prince's robe and a three-view plate.

Pass --game GAME after OUTPUT to also render the two roundels side by side.
Neither the king's mesh nor the game pose is written to the Blender scene.
"""
import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Quaternion, Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / 'Seonbi'))
import studio


def pair(game, out):
    scene = studio.studio()
    body, _ = studio.fitting.transform(game, 'idle1_1', 0)
    for label, model, cloth, x, angle in (
        ('임금', 'imperial_02', 'imperial_01', -.376, 12),
        ('왕세자', 'gonryongpo_seja', 'gonryongpo_seja', .376, -12),
    ):
        path = studio.OUTFITS / model / ('male_outfit_korean_' + model + '.mesh')
        coat = studio.fitting.Surface(path, body)
        mat = studio.fabric(studio.OUTFITS / cloth / ('male_outfit_korean_' + cloth))
        item = studio.geometry(studio.group(label), label, coat.p, coat.tri, coat.uv, coat.n, mat)
        item.location.x = x
        item.rotation_euler.z = math.radians(angle)
    studio.VIEWS['roundels'] = (0, 1.194, 1.55, 2100, 970, 18)
    studio.frame(scene, 'roundels')
    scene.render.filepath = str(out / 'Yongbo.png')
    bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--game', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    out = args.out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    target = out / 'Gonryongpo.blend'
    if target.exists():
        raise FileExistsError(target)
    scene = studio.studio()
    scene.name = '왕세자 곤룡포'
    key = 'gonryongpo_seja'
    stem = studio.OUTFITS / key / ('male_outfit_korean_' + key)
    studio.ROBES[key] = scene.name
    studio.PARTS[key] = stem
    # The studio helper reads two head joints from the mod's own cap rig.
    rig, pivot = studio.armature(stem.with_suffix('.mesh'), studio.PARTS['09'].with_suffix('.mesh'))
    robe = studio.garment(key, studio.group('01  |  왕세자 곤룡포'), rig, pivot)
    for side, sign in (('l', 1), ('r', -1)):
        bone = rig.pose.bones['bn_' + side + '_shoulder']
        axis = bone.bone.matrix_local.to_3x3().inverted() @ Vector((0, 1, 0))
        bone.rotation_quaternion = Quaternion(axis, math.radians(sign * 24.))
    robe.select_set(True)
    bpy.context.view_layer.objects.active = robe
    studio.VIEWS['robe'] = (8, .764, 1.685, 1024, 1500, 18)
    studio.frame(scene, 'robe')
    scene.render.filepath = '//Gonryongpo_Front.png'
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)

    # Keep only the editable single garment in the saved scene.
    posed = robe.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = bpy.data.meshes.new_from_object(posed)
    robe.hide_render = True
    for x, angle in ((-.738, 5), (0., -82), (.738, 174)):
        item = bpy.data.objects.new(str(angle), mesh)
        scene.collection.objects.link(item)
        item.location.x = x
        item.rotation_euler.z = math.radians(angle)
    studio.VIEWS['plate'] = (0, .764, 2.66, 2400, 1560, 16)
    studio.frame(scene, 'plate')
    scene.render.filepath = str(out / 'Gonryongpo.png')
    bpy.ops.render.render(write_still=True)
    if args.game:
        pair(args.game, out)


if __name__ == '__main__':
    main()
