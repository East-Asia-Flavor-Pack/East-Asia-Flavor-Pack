"""Render a fitted *still* using a local Victoria 3 installation (Blender 4.5+).

blender --background --factory-startup --python-exit-code 1 -P try_on.py -- GAME OUTPUT
Use an output folder outside the mod. The game's meshes and DDS stay local.
"""
import argparse
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector

sys.dont_write_bytecode = True
base = Path(__file__).resolve().parent
sys.path.insert(0,str(base))
import fitting
from assemble import WONSU_PARTS, DECORATIONS, WAIST, chamjang_parts
from rig import SHAPES

parser = argparse.ArgumentParser()
parser.add_argument('game', type=Path)
parser.add_argument('out', type=Path)
uniform = parser.add_mutually_exclusive_group()
uniform.add_argument('--wonsu', type=Path, metavar='GLB', help="Use the crown prince's assembled model")
uniform.add_argument('--chamjang', type=Path, metavar='GLB', help="Use the chamjang's assembled model")
parser.add_argument('--pose', default='idle5_1')
parser.add_argument('--frame', type=int, default=0)
parser.add_argument('--shape', choices=SHAPES)
parser.add_argument('--weight', type=float, default=1.)
parser.add_argument('--hair', default='european_04_cap1')
parser.add_argument('--shaved', action='store_true')
parser.add_argument('--without', nargs='+', choices=DECORATIONS + WAIST, default=[])
parser.add_argument('--views', nargs='+', default=['portrait','front','side','back'])
parser.add_argument('--draft', action='store_true')
parser.add_argument('--scene', action='store_true')
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
args.out = args.out.resolve()
if args.out.is_relative_to(base.parents[2]) or args.out.is_relative_to(args.game.resolve()):
    parser.error('Save the fitting test outside the game and mod folders.')
args.out.mkdir(exist_ok=True,parents=True)
if args.wonsu:
    fitting.PARTS = WONSU_PARTS
elif args.chamjang:
    fitting.PARTS = chamjang_parts()
import render as studio

sc = studio.sc
bpy.data.objects.remove(bpy.data.objects['Dress stand'],do_unlink=True)
models = args.game/'gfx/models/portraits'
material = {}
for tag, part in fitting.PARTS.items():
    old = bpy.data.objects[part.name]
    material[tag] = old.active_material
    bpy.data.objects.remove(old,do_unlink=True)
pieces = fitting.fitted(args.game,args.pose,args.frame,args.shape,args.weight,not args.shaved,args.hair)
garments = bpy.data.collections.new("Chamjang" if args.chamjang else "Wonsu" if args.wonsu else "Daewonsu")
character = bpy.data.collections.new("Victoria 3  |  Local fitting")
sc.collection.children.link(garments)
sc.collection.children.link(character)


def appearance(tag, mesh):
    """Approximate the portrait shader in Cycles, with the original asset UVs."""
    name = mesh.path.stem.removesuffix('_cap1')
    if tag in ('head','body'):
        name += '_01'
    m = studio.mat(tag,(.4,.27,.19),.56)
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    bs = nodes['Principled BSDF']
    def image(path, y=0):
        node = nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(path.resolve()),check_existing=True)
        node.image.alpha_mode='CHANNEL_PACKED'
        node.location=(-980,y)
        return node.outputs
    color = image(mesh.path.with_name(name+'_diffuse.dds'))
    col = color['Color']
    if tag == 'head':
        for i,style in enumerate(('avg_spacing_high_thickness','layer_2_avg_thickness')):
            decal = image(models/'decals/male_eyebrows'/('decal_male_eyebrows_'+style+'_diffuse.dds'),-320-i*310)
            mix = nodes.new('ShaderNodeMixRGB')
            mix.location=(-610+210*i,-180)
            link(decal['Alpha'],mix.inputs[0])
            link(col,mix.inputs[1])
            mix.inputs[2].default_value=(.022,.012,.008,1.)
            col=mix.outputs[0]
    if tag in ('hair','beard','mustache'):
        dark = nodes.new('ShaderNodeMixRGB')
        dark.location=(-420,0)
        dark.blend_type='MULTIPLY'
        dark.inputs[0].default_value=1.
        link(col,dark.inputs[1])
        dark.inputs[2].default_value=(.063,.055,.052,1.)
        col=dark.outputs[0]
        link(color['Alpha'],bs.inputs['Alpha'])
        bs.inputs['Roughness'].default_value=.68
    elif tag in ('head','body'):
        bs.inputs['Subsurface Weight'].default_value=.065
        bs.inputs['Subsurface Scale'].default_value=.007
    elif tag == 'eyes':
        iris = nodes.new("ShaderNodeMixRGB")
        iris.location=(-410,0)
        iris.blend_type='MULTIPLY'
        link(color['Alpha'],iris.inputs[0])
        link(col,iris.inputs[1])
        iris.inputs[2].default_value=(.16,.078,.041,1.)
        col=iris.outputs[0]
        bs.inputs['Roughness'].default_value=.19
        bs.inputs['Coat Weight'].default_value=.45
    link(col,bs.inputs['Base Color'])
    return m


for tag, mesh in pieces.items():
    if tag in args.without:
        continue
    data = bpy.data.meshes.new(mesh.path.stem)
    xyz = mesh.p[:,[0,2,1]]*.01
    tri = mesh.tri[:,::-1]
    data.from_pydata(xyz.tolist(),[],tri.tolist())
    data.polygons.foreach_set("use_smooth",np.ones(len(tri),bool))
    uv = mesh.uv[tri.ravel()].copy()
    uv[:,1]=1.-uv[:,1]
    data.uv_layers.new(name="UVMap").data.foreach_set("uv",uv.ravel())
    data.normals_split_custom_set_from_vertices(mesh.n[:,[0,2,1]].tolist())
    data.update()
    obj=bpy.data.objects.new(tag,data)
    (garments if tag in material else character).objects.link(obj)
    data.materials.append(material[tag] if tag in material else appearance(tag,mesh))

studio.specs.update({
    'portrait': (6,1.408,1.08,1200,1440,24),
    'front': (0,.954,2.05,986,1650,14),
    'side': (84,.95,2.10,1070,1520,14),
    'back': (175,.952,2.05,940,1520,14),
    'other': (-76,.95,2.10,1070,1520,14),
    'collar': (-26,1.54,.57,1090,1120,16),
    'hip': (36,.933,.76,980,1110,16)
})
for ob in list(sc.objects):
    if ob.type in ('CAMERA','LIGHT') or ob.name in ('Plane','Cylinder'):
        ob.hide_set(True)
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        space=area.spaces.active
        space.shading.type='MATERIAL'
        space.overlay.show_overlays=False
        space.region_3d.view_rotation=Vector((-.15,1,-.052)).to_track_quat('-Z','Y')
        space.region_3d.view_perspective='ORTHO'
        space.region_3d.view_distance=1.66
        space.region_3d.view_location=(0,0,1.33)
sc.cycles.transparent_max_bounces=24
sc.render.resolution_percentage=58 if args.draft else 100
for i,key in enumerate(args.views):
    studio.frame(key)
    if args.draft:
        sc.cycles.samples=5
    sc.render.filepath=str(args.out/(key+'.png'))
    if args.scene and i==0:
        path=args.out/'Fitting.blend'
        if path.exists():
            raise FileExistsError(path)
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    bpy.ops.render.render(write_still=True)
