"""Build an editable set of three robes and three caps from the mod's PDX files.

blender --background --factory-startup -P studio.py -- OUTPUT.blend [--proof]
The active controller's two integer properties switch wardrobe items in both
viewport and render. No installation of Victoria 3 is needed for this scene.
"""
import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Quaternion, Vector
import numpy as np

sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parent
search_path = sys.path.copy()
try:
    sys.path.insert(0, str(BASE.parent / 'Daewonsu'))
    import fitting
    from poses import _skeleton, bind_matrices, bone_names
    from rig import OUTFITS, SHAPES, attribute
finally:
    sys.path[:] = search_path

ROBES = {'simui': '심의', 'dopo': '도포', 'jungchimak': '중치막'}
CAPS = {'09': '정자관', '10': '복건', '11': '방건'}
PARTS = {
    **{k: OUTFITS / 'seonbi' / ('male_outfit_korean_' + k) for k in ROBES},
    **{k: OUTFITS.parents[1] / 'male_headgear/korean_lia' / k / ('male_headgear_korean_eafp_' + k)
       for k in CAPS},
}


def options(parser):
    parser.add_argument('--outfit', choices=ROBES, default='simui')
    parser.add_argument('--hat', choices=CAPS, default='10')
    return parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])


def group(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def material(name, color, roughness):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Roughness'].default_value = roughness
    return m, shader


def image_node(m, path, xy, packed=False, data=False):
    node = m.node_tree.nodes.new('ShaderNodeTexImage')
    node.location = xy
    image = node.image = bpy.data.images.load(str(path.resolve()), check_existing=True)
    image.alpha_mode = 'CHANNEL_PACKED'
    if data:
        image.colorspace_settings.name = 'Non-Color'
    if packed and not image.packed_file:
        image.pack()
    return node.outputs


def fabric(stem):
    """Feed original DDS channels to Principled BSDF, preserving source UVs."""
    m, bs = material(stem.name, (.5,.5,.5), .7)
    link = m.node_tree.links.new

    def texture(suffix, x, y):
        path = stem.with_name(stem.name + '_' + suffix + '.dds')
        return image_node(m, path, (x, y), packed=True, data=suffix!='diffuse')

    def node(kind, x, y):
        obj = m.node_tree.nodes.new('ShaderNode' + kind)
        obj.location = (x, y)
        return obj

    diffuse = texture('diffuse', -600, 360)
    link(diffuse['Color'], bs.inputs['Base Color'])
    if 'portrait_attachment_alpha_to_coverage' in stem.with_suffix('.asset').read_text(encoding='utf-8-sig'):
        link(diffuse['Alpha'], bs.inputs['Alpha'])
    props = texture('properties', -600, 10)
    channels = node('SeparateColor', -300, 10)
    link(props['Color'], channels.inputs[0])
    link(channels.outputs['Blue'], bs.inputs['Metallic'])
    link(props['Alpha'], bs.inputs['Roughness'])
    # Unpack the Clausewitz G, 1 - A tangent normal and recover positive Z.
    n = texture('normal', -1550, -400)
    xy = node('SeparateColor', -1240, -400)
    link(n['Color'], xy.inputs[0])
    vec = node('CombineXYZ', -1040, -395)
    link(xy.outputs['Green'], vec.inputs['X'])
    link(n['Alpha'], vec.inputs['Y'])
    xy2 = node('VectorMath', -860, -400)
    xy2.operation = 'DISTANCE'
    link(vec.outputs[0], xy2.inputs[0])
    xy2.inputs[1].default_value = (.5,.5,0)
    # z encoded in [0,1] = .5 + sqrt(.25 - squared distance from .5,.5).
    def math_node(x, y, op, a, b=None):
        obj = node('Math', x, y)
        obj.operation = op
        for index, value in enumerate((a,b)):
            if isinstance(value, float):
                obj.inputs[index].default_value = value
            elif value is not None:
                link(value, obj.inputs[index])
        return obj.outputs[0]
    r = xy2.outputs['Value']
    g = math_node(-840, -230, 'SUBTRACT', 1., n['Alpha'])
    r2 = math_node(-680, -415, 'MULTIPLY', r, r)
    z2 = math_node(-500, -415, 'SUBTRACT', .25, r2)
    z = math_node(-320, -415, 'SQRT', z2)
    rgb = node('CombineColor', 40, -315)
    link(xy.outputs['Green'], rgb.inputs[0])
    link(g, rgb.inputs[1])
    link(math_node(-140, -415, 'ADD', .5, z), rgb.inputs[2])
    normal = node('NormalMap', 245, -315)
    link(rgb.outputs[0], normal.inputs['Color'])
    link(normal.outputs['Normal'], bs.inputs['Normal'])
    bs.location = (455, 290)
    m.node_tree.nodes['Material Output'].location = (800, 290)
    return m


def geometry(col, name, p, tri, uv, n, mat):
    """Swap PDX +Y up to Blender +Z up, centimetres to metres."""
    data = bpy.data.meshes.new(name)
    faces = tri[:,::-1]
    data.from_pydata((p[:,[0,2,1]] * .01).tolist(), [], faces.tolist())
    data.polygons.foreach_set('use_smooth', np.ones(len(faces), bool))
    loops = uv[faces.ravel()].copy()
    loops[:,1] = 1. - loops[:,1]
    data.uv_layers.new(name='UVMap').data.foreach_set('uv', loops.ravel())
    data.normals_split_custom_set_from_vertices(n[:,[0,2,1]].tolist())
    data.update()
    obj = bpy.data.objects.new(name, data)
    col.objects.link(obj)
    data.materials.append(mat)
    return obj


def studio():
    if not bpy.app.background:
        raise RuntimeError('Run with --background in a separate Blender process.')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = 'Seonbi  |  조선 선비'
    scene.unit_settings.system = 'METRIC'
    scene.world = bpy.data.worlds.new('Ambient daylight')
    scene.world.color = (.15,.16,.175)
    scene.render.engine = 'CYCLES'
    scene.cycles.use_denoising = True
    scene.cycles.transparent_max_bounces = 24
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    pref = bpy.context.preferences.addons['cycles'].preferences
    if 'OPTIX' in {kind[0] for kind in pref.get_device_types(bpy.context)}:
        pref.compute_device_type = 'OPTIX'
        devices = pref.get_devices_for_type('OPTIX')
        for device in devices:
            device.use = device.type == 'OPTIX'
        if any(device.use for device in devices):
            scene.cycles.device = 'GPU'
    # Seamless sweep of warm-grey paper with fine fibres.
    col = group('05  |  Studio')
    profile = [(-6.,-.007)] + [(1.+math.sin(a),.993-math.cos(a)) for a in np.linspace(0,math.pi/2,24)] + [(2.,6.)]
    data = bpy.data.meshes.new('Backdrop')
    data.from_pydata([(x,y,z) for y,z in profile for x in (-6.,6.)], [],
                     [(i,i+1,i+3,i+2) for i in range(0,2*len(profile)-2,2)])
    col.objects.link(bpy.data.objects.new('Backdrop', data))
    m, bs = material('Paper', (.25,.25,.25), .92)
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    grain = nodes.new('ShaderNodeTexNoise')
    grain.location = (-660,270)
    grain.inputs['Scale'].default_value = 890
    tint = nodes.new('ShaderNodeValToRGB')
    tint.location = (-420,240)
    tint.color_ramp.elements[0].color = (.075,.087,.078,1.)
    tint.color_ramp.elements[1].color = (.114,.132,.119,1.)
    link(grain.outputs['Fac'], tint.inputs[0])
    link(tint.outputs[0], bs.inputs['Base Color'])
    data.materials.append(m)
    for name, loc, energy, width, tint in [
        ('Key', (-1.7,-2.25,2.84), 126, 1.9, (1,.89,.76)),
        ('Fill', (2.05,-1.7,1.65), 68, 1.65, (.77,.87,1)),
        ('Rim', (-.5,1.15,2.7), 112, 1.4, (1,.89,.73)),
        ('Edge', (1.2,1.,2.1), 50, .72, (.79,.92,1)),
        ('Bounce', (0,-1.75,.6), 16, 1.4, (1,.95,.87)),
    ]:
        light = bpy.data.lights.new(name, 'AREA')
        ob = bpy.data.objects.new(name,light)
        col.objects.link(ob)
        light.energy, light.shape, light.size, light.color = energy, 'DISK', width, tint
        ob.location = loc
        ob.rotation_euler = (Vector((0,0,1.3))-ob.location).to_track_quat('-Z','Y').to_euler()
    # Rotate the backdrop and its lights together for the rear and side
    # cameras, keeping the paper sweep behind the model for every shot.
    stage = bpy.data.objects.new('Studio pivot', None)
    for ob in col.objects:
        ob.parent = stage
    col.objects.link(stage)
    cam = bpy.data.objects.new('Portrait', bpy.data.cameras.new('Portrait'))
    col.objects.link(cam)
    cam.data.type = 'ORTHO'
    scene.camera = cam
    bpy.context.view_layer.update()
    for ob in col.objects:
        ob.hide_set(True)
    return scene


VIEWS = {
    'portrait': (10,1.406,1.135,1200,1440,22),
    'front': (0,.958,2.085,1040,1600,16),
    'side': (74,.958,2.085,1040,1600,14),
    'back': (176,.958,2.085,1040,1600,14),
    'collar': (-24,1.55,.77,1050,1160,18),
    'hat': (25,1.69,.51,1300,1200,20),
}


def frame(scene, view='portrait', lineup=False, draft=False):
    a, z, scale, w, h, samples = VIEWS[view]
    if lineup:
        a, w, h = 0, 2280, 1180 if view == 'portrait' else 1720
        scale = max(2.53, scale*w/h)
    scene.objects['Studio pivot'].rotation_euler.z = math.radians(a) if view in ('side','back') else 0.
    cam = scene.camera
    target = Vector((0,-.023,z))
    cam.location = target + Vector((2.7*math.sin(math.radians(a)), -2.7*math.cos(math.radians(a)), .112))
    cam.rotation_euler = (target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = scale
    scene.render.resolution_x, scene.render.resolution_y = w,h
    scene.render.resolution_percentage = 50 if draft else 100
    scene.cycles.samples = 5 if draft else samples
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.shading.type = 'MATERIAL'
            space.shading.studio_light = 'courtyard.exr'
            space.shading.studiolight_background_alpha = 0
            region = space.region_3d
            region.view_perspective = 'ORTHO'
            region.view_rotation = cam.rotation_euler.to_quaternion()
            region.view_location = target
            region.view_distance = 1.65*scale

def armature(body, head):
    names, parents, _ = _skeleton(body)
    loc = bind_matrices(body)[:,[0,2,1],3] * .01
    rig = bpy.data.objects.new('Portrait rig', bpy.data.armatures.new('Portrait joints'))
    rig.data.display_type = 'STICK'
    group('03  |  Pose').objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bones = rig.data.edit_bones
    for i, name in enumerate(names):
        bone = bones.new(name)
        bone.head = loc[i]
        child = next((j for j, parent in enumerate(parents) if parent == i and
                      np.linalg.norm(loc[j]-loc[i]) > .012), None)
        bone.tail = loc[child] if child is not None else loc[i]+[0.,0.,.02]
        if parents[i] >= 0:
            bone.parent = bones[parents[i]]
    pivot = loc[names.index('bn_sp_thoracic')]
    # The lower tips of the bokgeon follow the torso attachment, even when
    # the wearer turns their head. Keep its original game group for editing.
    root = bones.new('head_root')
    root.head = pivot
    root.tail = root.head + Vector((0,0,.03))
    root.parent = bones['bn_sp_thoracic']
    skull = bones.new('bn_h_skull')
    skull.head = pivot + bind_matrices(head)[bone_names(head).index(skull.name),[0,2,1],3]*.01
    skull.tail = skull.head + Vector((0,0,.08))
    skull.parent = bones['bn_sp_cervical']
    bpy.ops.object.mode_set(mode='OBJECT')
    for side, sign in [('l',1),('r',-1)]:
        joint = rig.pose.bones['bn_'+side+'_shoulder']
        axis = joint.bone.matrix_local.to_3x3().inverted() @ Vector((0,1,0))
        joint.rotation_quaternion = Quaternion(axis, math.radians(11*sign))
    rig.select_set(False)
    rig.hide_set(True)
    return rig, pivot[[0,2,1]]*100


def skinned(obj, rig, name):
    obj.vertex_groups.new(name=name).add(list(range(len(obj.data.vertices))),1.,'REPLACE')
    obj.modifiers.new('Portrait pose', 'ARMATURE').object = rig


def mannequin(rig):
    # Linen head block, deliberately separate from game character geometry.
    mesh = bpy.data.meshes.new('Linen stand')
    rows = [(1.37,.055,-.015,.05),(1.52,.053,-.028,.057),(1.54,.05,-.065,.084),
            (1.565,.058,-.073,.10),(1.64,.08,-.065,.108),(1.68,.075,-.065,.096),
            (1.73,.043,-.059,.05),(1.74,.001,-.054,.001)]
    p = [(rx*math.cos(a), y+ry*math.sin(a), z)
         for z,rx,y,ry in rows for a in np.arange(48)*math.tau/48]
    faces = [(j+i,j+(i+1)%48,j+(i+1)%48+48,j+i+48)
             for j in range(0,len(p)-48,48) for i in range(48)]
    mesh.from_pydata(p, [], faces)
    for poly in mesh.polygons:
        poly.use_smooth = True
    mesh.materials.append(material('Linen', (.13,.102,.079), .95)[0])
    obj = bpy.data.objects.new(mesh.name,mesh)
    group('04  |  Mannequin').objects.link(obj)
    obj.modifiers.new('Round edges','SUBSURF').levels = 2
    skinned(obj, rig, 'bn_h_skull')


def garment(key, col, rig, pivot):
    stem = PARTS[key]
    path = stem.with_suffix('.mesh')
    raw = path.read_bytes()
    p,n,uv,t = (attribute(raw,k,w) for k,w in [(b'p',3),(b'n',3),(b'u0',2),(b'tri',3)])
    obj = geometry(col, stem.name, p + pivot if key in CAPS else p, t, uv, n, fabric(stem))
    obj['game_mesh'] = stem.name
    names = bone_names(path)
    indices = attribute(raw,b'ix',1).reshape(len(p),-1)
    weights = attribute(raw,b'w',1).reshape(indices.shape)
    for joint in np.unique(indices[weights>0]):
        assert names[joint] in rig.data.bones, names[joint]
        layer = obj.vertex_groups.new(name=names[joint])
        for i, j in zip(*np.where((indices==joint) & (weights>0))):
            layer.add([int(i)],float(weights[i,j]),'REPLACE')
    obj.modifiers.new('Portrait pose','ARMATURE').object = rig
    if key in ROBES:
        obj.shape_key_add(name='Basis', from_mix=False)
        for name in SHAPES:
            buf = stem.with_name(stem.name+'_bs_'+name+'.mesh').read_bytes()
            target = obj.shape_key_add(name=name,from_mix=False)
            target.data.foreach_set('co', (attribute(buf,b'p',3)[:,[0,2,1]]*.01).ravel())
        obj.active_shape_key_index = 1
    return obj


def selection(controller, label, choices, default, rig, pivot):
    col = group(label)
    controller[label] = list(choices).index(default)+1
    legend = '   ·   '.join(f'{i} {v}' for i,v in enumerate(choices.values(),1))
    controller.id_properties_ui(label).update(min=1,max=len(choices),description=legend)
    for i,(key,name) in enumerate(choices.items(),1):
        obj = garment(key,col,rig,pivot)
        obj.name = f'{i}  {name}  |  {key}'
        for prop in ('hide_render','hide_viewport'):
            drv = obj.driver_add(prop).driver
            var = drv.variables.new()
            var.name = 'pick'
            var.type = 'SINGLE_PROP'
            var.targets[0].id = controller
            var.targets[0].data_path = f'["{label}"]'
            drv.expression = f'pick != {i}'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('target', type=Path)
    parser.add_argument('--proof', action='store_true')
    args = options(parser)
    target = args.target.resolve()
    if target.exists():
        raise FileExistsError(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    scene = studio()
    rig,pivot = armature(PARTS[args.outfit].with_suffix('.mesh'), PARTS[args.hat].with_suffix('.mesh'))
    ctrl = bpy.data.objects.new('00  |  의관 선택  ·  Custom Properties',None)
    ctrl.empty_display_size = .04
    scene.collection.objects.link(ctrl)
    selection(ctrl, '01  |  옷', ROBES, args.outfit, rig, pivot)
    selection(ctrl, '02  |  관', CAPS, args.hat, rig, pivot)
    mannequin(rig)
    frame(scene)
    ctrl.select_set(True)
    bpy.context.view_layer.objects.active = ctrl
    bpy.context.view_layer.update()
    for area in bpy.context.screen.areas:
        if area.type == 'PROPERTIES':
            area.spaces.active.context = 'OBJECT'
    scene.render.filepath = '//preview.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    if args.proof:
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()
