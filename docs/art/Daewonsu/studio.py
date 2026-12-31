"""Make an editable, packed Blender portrait from the actual attachments.

Run with blender --background --factory-startup -P studio.py -- output.blend
An optional --proof after the output name also renders the fitted portrait.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector, Quaternion

if not bpy.app.background:
    raise RuntimeError("Run this script in a separate background process.")
base = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
target = Path(args[0]).resolve() if args else base / "Daewonsu.blend"
if target.exists():
    raise FileExistsError("Choose a new file to preserve edits in " + str(target))

sys.dont_write_bytecode = True
sys.path.insert(0, str(base))
from assemble import PARTS, DECORATIONS, WAIST, chamjang_parts
from rig import SHAPES, attribute
import render as studio

sc = bpy.context.scene
view = bpy.context.view_layer
chamjang = "--chamjang" in args
if chamjang:
    PARTS = chamjang_parts()
sc.name = ("Chamjang" if chamjang else "Daewonsu") + "  |  Korean Empire"
sc.unit_settings.system = 'METRIC'
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'


def group(name):
    collection = bpy.data.collections.new(name)
    sc.collection.children.link(collection)
    return collection


def move(obj, destination):
    for collection in list(obj.users_collection):
        collection.objects.unlink(obj)
    destination.objects.link(obj)


wardrobe = group("01  |  Regalia")
skeleton = group("02  |  Pose")
display = group("03  |  Mannequin")
lights = group("04  |  Studio")
stand = bpy.data.objects["Dress stand"]
labels = {
    "coat": "Tunic and trousers", "epaulettes": "Epaulettes", "aiguillette": "Aiguillette",
    "sash": "Grand cordon", "badge": "Order badge", "star": "Breast star",
    "jubilee_50": "50th birthday medal", "jubilee_40": "40th accession medal",
    "belt": "Belt", "tassels": "Belt tassels", "sword": "Sword and scabbard", "helmet": "Helmet",
}
if chamjang:
    labels["helmet"] = "Kepi"
items = {tag: bpy.data.objects[path.name] for tag, path in PARTS.items()}
for ob in list(sc.objects):
    if ob not in items.values():
        move(ob, display if ob == stand else lights)
        if ob != stand:
            ob.hide_set(True)
for col in list(sc.collection.children):
    if col not in (wardrobe,skeleton) and not col.objects and not col.children:
        bpy.data.collections.remove(col)

# PDX centimetres (+Y up) to Blender metres (+Z up).
def points(raw):
    return (attribute(raw, b'p', 3)[:, [0, 2, 1]] * .01).copy()


def bind(data):
    records = data.split(b'[[[skeleton\0', 1)[1].split(b'[[[[')[1:]
    names, parents, pivots = [], [], []
    for record in records:
        name = record.split(b'\0')[0].decode().split(':')[-1]
        idx = int(attribute(record, b'ix', 1)[0, 0])
        assert idx == len(names)
        names.append(name)
        parents.append(int(attribute(record, b'pa', 1)[0, 0]) if idx else -1)
        inverse_bind = np.eye(4)
        inverse_bind[:3] = attribute(record, b'tx', 3).T
        pivots.append(np.linalg.inv(inverse_bind)[[0, 2, 1], 3] * .01)
    return names, parents, np.array(pivots)


def make_armature(body, helmet):
    names, parents, loc = bind(body)
    head_names, _, head_loc = bind(helmet)
    arm = bpy.data.armatures.new("Portrait pivots")
    arm.display_type = 'STICK'
    obj = bpy.data.objects.new("Portrait rig", arm)
    skeleton.objects.link(obj)
    view.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bones = arm.edit_bones
    for i, name in enumerate(names):
        b = bones.new(name)
        b.head = loc[i]
        # Connect the principal limb chains, with short handles on effectors.
        children = [j for j,p in enumerate(parents) if p == i and
                    np.linalg.norm(loc[j]-loc[i]) > .012]
        tail = loc[children[0]] if children else loc[i]+[0, 0, .022]
        if name == "bn_sp_thoracic":
            tail = loc[names.index("bn_sp_cervical")]
        b.tail = tail
        if parents[i] >= 0:
            b.parent = bones[names[parents[i]]]
    # The game uses an independent facial rig. Only the skull carries this hat.
    cap = bones.new("bn_h_skull")
    cap.head = head_loc[head_names.index(cap.name)] + loc[names.index("bn_sp_thoracic")]
    cap.tail = cap.head + Vector((0,0,.085))
    cap.parent = bones["bn_sp_cervical"]
    bpy.ops.object.mode_set(mode='OBJECT')
    obj.select_set(False)
    for suffix, sign in (("l", 1), ("r", -1)):
        shoulder = obj.pose.bones["bn_"+suffix+"_shoulder"]
        axis = shoulder.bone.matrix_local.to_3x3().inverted() @ Vector((0,1,0))
        shoulder.rotation_quaternion = Quaternion(axis, math.radians(sign * 14))
        elbow = obj.pose.bones["bn_"+suffix+"_elbow"]
        bend = elbow.bone.matrix_local.to_3x3().inverted() @ Vector((1,0,0))
        elbow.rotation_quaternion = Quaternion(bend, math.radians(-9))
    return obj, names, head_names


def link_shape(key, master):
    # Each accessory follows the tunic even when other parts are hidden.
    driver = key.driver_add("value").driver
    driver.type = 'SUM'
    var = driver.variables.new()
    var.type = 'SINGLE_PROP'
    src = var.targets[0]
    src.id_type = 'KEY'
    src.id = master
    src.data_path = key.path_from_id("value")


def attach(tag, raw, number, names):
    ob, part = items[tag], PARTS[tag]
    label = f"{number:02}  {labels[tag]}"
    helmet = tag == 'helmet'
    move(ob, wardrobe)
    ob.name = label
    ob["game_mesh"] = part.name
    ob.data.name = part.name
    # Assert identical vertex order before transferring skin and shape data.
    actual = np.empty(3*len(ob.data.vertices), np.float32)
    ob.data.vertices.foreach_get('co', actual)
    xyz = points(raw)
    if helmet:
        xyz += [0, -.0589, 1.1477]
    assert np.allclose(actual.reshape(-1,3), xyz, atol=1e-6), label
    bones = attribute(raw,b'ix',4)
    weights = attribute(raw,b'w',4)
    for bone in np.unique(bones[weights>0]):
        layer = ob.vertex_groups.new(name=names[bone])
        rows, columns = np.where((bones == bone) & (weights > 0))
        for vertex, weight in zip(rows, weights[rows,columns]):
            layer.add([int(vertex)],float(weight),'REPLACE')
    if not helmet:
        ob.shape_key_add(name="Basis", from_mix=False)
        for shape in SHAPES:
            file = part.with_name(part.name+"_bs_"+shape+".mesh")
            key = ob.shape_key_add(name=shape, from_mix=False)
            key.data.foreach_set('co', points(file.read_bytes()).ravel())
            if tag != 'coat':
                link_shape(key, items['coat'].data.shape_keys)
        ob.active_shape_key_index = 1
    modifier = ob.modifiers.new("Portrait pose", 'ARMATURE')
    modifier.object = rig
    mat = ob.active_material
    mat.name = (labels[tag] if chamjang else "Orders and regalia" if tag in DECORATIONS else
                "Belt and sword" if tag in WAIST else labels[tag])
    nodes = mat.node_tree.nodes
    textures = [n for n in nodes if n.type == 'TEX_IMAGE']
    assert len(textures) == 3
    for n in textures:
        if n.image.colorspace_settings.name == 'sRGB':
            role = "Base color"
        elif any(link.to_node.type == 'NORMAL_MAP' for link in n.outputs[0].links):
            role = "Normal"
        else:
            role = "Roughness G   |   Metallic B"
        n.label = role
        n.image.name = mat.name + " - " + role
        if not n.image.packed_file:
            n.image.pack()


data = {tag: p.with_suffix(".mesh").read_bytes() for tag, p in PARTS.items()}
rig, body_names, skull_names = make_armature(data['coat'], data['helmet'])
for i, tag in enumerate(items, 1):
    attach(tag, data[tag], i, skull_names if tag == 'helmet' else body_names)
stand.vertex_groups.new(name="bn_h_skull").add(list(range(len(stand.data.vertices))),1.,'REPLACE')
stand.modifiers.new("Follow head", 'ARMATURE').object = rig
view.update()
rig.hide_set(True)
bpy.ops.object.select_all(action='DESELECT')
view.objects.active = items['coat']
items['coat'].select_set(True)

# Camera and working viewport have matching three-quarter views.
studio.specs["Fitted"] = (21,1.392,1.14,1320,1440,28)
studio.frame("Fitted")
sc.camera.name = "Portrait"
sc.camera.data.passepartout_alpha = 1
sc.render.filepath = "//" + studio.infile + "_Fitted.png"
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        space = area.spaces.active
        space.overlay.show_overlays = False
        space.shading.type = 'MATERIAL'
        space.shading.studio_light = 'courtyard.exr'
        space.shading.studiolight_rotate_z = .7
        space.shading.studiolight_background_alpha = 0
        space.shading.studiolight_intensity = 1.08
        region = space.region_3d
        region.view_perspective = 'ORTHO'
        region.view_rotation = sc.camera.rotation_euler.to_quaternion()
        region.view_location = (0,-.023,1.34)
        region.view_distance = 1.62
    elif area.type == 'PROPERTIES':
        area.spaces.active.context = 'DATA'
bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
if "--proof" in args:
    bpy.ops.render.render(write_still=True)
