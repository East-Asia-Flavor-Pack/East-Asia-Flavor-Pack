"""Blender 5.3 background render of the original EAFP helmet model."""
import bpy
from mathutils import Vector, Matrix
from pathlib import Path
from math import radians
base = Path(__file__).resolve().parent
if not bpy.app.background:
    raise RuntimeError("Use Blender's --background option")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(base/'Daewonsu_Yemo.glb'))
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.render.resolution_x=1440
sc.render.resolution_y=840
sc.render.image_settings.color_mode='RGB'
sc.cycles.samples=12
sc.cycles.use_denoising=True
sc.world=bpy.data.worlds.new("Studio")
sc.world.color=(.045,.055,.077)
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
ob=next(x for x in sc.objects if x.type=='MESH')
for i,(x,a) in enumerate([(-.157,0),(.158,62)]):
    helmet=ob if i==0 else ob.copy()
    if i:sc.collection.objects.link(helmet)
    helmet.matrix_world=Matrix.Translation(Vector((x,0,0))) @ Matrix.Rotation(radians(a),4,'Z')
target=Vector((0,0,.571))
for x,y,z,power,size in [(-.38,-.35,.32,5,.31),(.3,-.42,.13,3,.24),(-.08,.22,.21,4,.15),(.4,.2,.1,3,.22),(0,-.5,-.22,2,.34)]:
    bpy.ops.object.light_add(type='AREA',location=target+Vector((x,y,z)))
    key=bpy.context.object
    key.data.energy=power
    key.data.size=size
    key.rotation_euler=(target-key.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0,-1.2,.658))
cam=bpy.context.object
sc.camera=cam
cam.data.type='ORTHO'
cam.data.ortho_scale=.688
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=str(base/'Daewonsu_Yemo.png')
bpy.ops.render.render(write_still=True)
