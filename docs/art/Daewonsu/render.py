"""Studio views of assembled attachments. Run in a separate Blender process."""
import argparse
import bpy
import math
import sys
from mathutils import Vector
from pathlib import Path

base=Path(__file__).resolve().parent
infile='Daewonsu'
# try_on.py also imports this studio with its own fitting options.
parser = argparse.ArgumentParser(add_help=False)
parser.add_argument('--wonsu', '--chamjang', dest='uniform', type=Path)
options, _ = parser.parse_known_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
if options.uniform:
    base, infile = options.uniform.resolve().parent, options.uniform.stem
if not bpy.app.background:
    raise RuntimeError("Run with blender --background in a separate process")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(base/(infile+'.glb')))
sc=bpy.context.scene
sc.world=bpy.data.worlds.new('Gallery')
sc.world.color=(.16,.164,.19)
sc.render.engine='CYCLES'
sc.cycles.use_denoising=True
sc.cycles.max_bounces=4
sc.cycles.diffuse_bounces=2
sc.cycles.glossy_bounces=2
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
try:
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX'
    devices=pref.get_devices_for_type('OPTIX')
    for device in devices: device.use=device.type=='OPTIX'
    if any(d.use for d in devices): sc.cycles.device='GPU'
except Exception as err:
    print(err)


def mat(name, c, rough=.7, metal=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*c,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    return m


def stand():
    # A featureless linen milliner's block indicates the intended separation
    # between the independent head and torso origins.
    m=mat('Linen',(.10,.084,.072),.88)
    profile=[(139,5.2,5,-2),(151,5.25,5.5,-2.8),(154,4.72,5.07,-3.3),
             (154.3,4.94,5.4,-4.25),(154.6,5,6.4,-5.8),(155,5.3,8.4,-7.1),
             (155.65,5.84,9.68,-7.15),(157.8,6.55,10.7,-6.69),(161,7.21,10.8,-6.45),
             (164,7.95,10.13,-6.53),(166,7.79,9.42,-6.52),(169,6.85,8.23,-5.95),
             (171.4,4.51,5.84,-5.85),(172,2.8,3,-5.5),(172.57,.1,.1,-5.5)]
    v=[];f=[]
    for j,(z,rx,ry,y) in enumerate(profile):
        for i in range(64):
            a=i*math.pi/32
            v.append((rx*math.cos(a)*.01,(y+ry*math.sin(a))*.01,z*.01))
            if j:
                n=64*j+i
                k=64*j+(i+1)%64
                f.append((n-64,k-64,k,n))
    me=bpy.data.meshes.new('Dress stand')
    me.from_pydata(v,[],f)
    ob=bpy.data.objects.new(me.name,me)
    sc.collection.objects.link(ob)
    for poly in me.polygons: poly.use_smooth=True
    ob.modifiers.new("Curves",'SUBSURF').levels=2
    me.materials.append(m)
stand()
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.0065))
bpy.context.object.data.materials.append(mat('Floor',(.075,.072,.068)))
bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=3.25,depth=10,location=(0,0,3))
bpy.context.object.data.materials.append(mat('Background',(.075,.085,.098)))
def lamp(loc,target,power,size,color):
    bpy.ops.object.light_add(type='AREA',location=loc)
    ob=bpy.context.object
    ob.data.energy=power;ob.data.shape='DISK';ob.data.size=size
    ob.data.color=color
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
lamp((-1.5,-2.1,2.83),(0,0,1.25),104,1.72,(1,.90,.78))
lamp((1.94,-1.8,1.59),(0,0,1.13),83,1.45,(.76,.85,1))
lamp((-.8,1.2,2.65),(0,0,1.36),145,1.2,(1,.88,.72))
lamp((.88,.76,1.9),(0,0,1.56),55,.6,(.8,.92,1))
lamp((0,-1.5,.55),(0,0,1.24),18,1.3,(1,.92,.85))
bpy.ops.object.camera_add()
cam=bpy.context.object
sc.camera=cam
cam.data.type='ORTHO'
specs={
 'Portrait': (18,1.404,1.127,1260,1360,18),
 'Full': (-7,.951,2.05,1190,1750,16)
}
def frame(key):
    angle,z,s,w,h,samples=specs[key]
    a=math.radians(angle)
    target=Vector((0,-.023,z))
    cam.location = target+Vector((2.51*math.sin(a),-2.51*math.cos(a),.119))
    cam.data.ortho_scale=s
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.cycles.samples=samples
    sc.render.filepath=str(base/(infile+'_'+key+'.png'))


if __name__ == "__main__":
    for key in specs:
        frame(key)
        bpy.ops.render.render(write_still=True)
