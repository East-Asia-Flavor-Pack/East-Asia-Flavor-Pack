"""Render the three views from the repository root with Blender 4.5 (PowerShell).

& 'E:/Program Files/Blender Foundation/Blender 4.5/blender.exe' -b --factory-startup docs/art/Chamjang/Chamjang.blend --python-exit-code 1 -P docs/art/Chamjang/views.py

This renders Chamjang_Views.png beside the blend file without saving the scene.
"""
import math
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector


def pose(rig):
    # Keep some shoulder volume as the arms lower so that the fringe
    # clears the tip of the longest chevron in profile.
    angles = (("shoulder", 28.2), ("deltoid", -8), ("elbow", 2.3))
    for side, sign in (("l", 1), ("r", -1)):
        for joint, degrees in angles:
            bone = rig.pose.bones[f"bn_{side}_{joint}"]
            axis = bone.bone.matrix_local.to_3x3().inverted() @ Vector((0, 1, 0))
            bone.rotation_quaternion = Quaternion(axis, math.radians(sign * degrees))
    bpy.context.view_layer.update()


def arrange(scene):
    pose(scene.objects["Portrait rig"])
    # Share the posed geometry and packed materials across the three views.
    # The profile turns six degrees toward the camera to separate the shoes.
    views = ((-.71, 0), (.032, -84), (.71, 180))
    graph = bpy.context.evaluated_depsgraph_get()
    for name in ("01  Tunic and trousers", "02  Epaulettes", "03  Kepi", "Dress stand"):
        original = scene.objects[name]
        mesh = bpy.data.meshes.new_from_object(original.evaluated_get(graph))
        if name == "Dress stand":
            # End the display neck inside the collar, above the small opening
            # at the centre back. Only the hidden base of the render copy moves.
            for vertex in mesh.vertices:
                if vertex.co.z < 1.475:
                    vertex.co.z = 1.475 + .1 * (vertex.co.z - 1.475)
            mesh.update()
        original.hide_render = True
        for x, angle in views:
            item = bpy.data.objects.new(f"{name} | {angle}", mesh)
            scene.collection.objects.link(item)
            item.location.x = x
            item.rotation_euler.z = math.radians(angle)


def sweep(scene):
    # Tangent joins on a quarter-circle keep the floor shadow continuous.
    floor = -.0061  # Lowest point of the soles, in metres.
    profile = [(-5, floor)]
    for i in range(41):
        angle = (math.pi / 2) * i / 40
        profile.append((.88 + .8 * math.sin(angle), floor + .8 * (1 - math.cos(angle))))
    profile.append((1.68, 5))
    vertices = [(x, y, z) for y, z in profile for x in (-6, 6)]
    faces = [(i, i + 1, i + 3, i + 2) for i in range(0, len(vertices) - 2, 2)]
    mesh = bpy.data.meshes.new("Seamless paper")
    mesh.from_pydata(vertices, [], faces)
    for face in mesh.polygons:
        face.use_smooth = True
    paper = bpy.data.materials.new("Slate")
    paper.use_nodes = True
    shader = paper.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (.027, .036, .044, 1)
    shader.inputs["Roughness"].default_value = .49
    shader.inputs["Specular IOR Level"].default_value = .19
    mesh.materials.append(paper)
    scene.collection.objects.link(bpy.data.objects.new(mesh.name, mesh))


def studio(scene):
    for obj in bpy.data.collections["04  |  Studio"].objects:
        if obj != scene.camera:
            obj.hide_render = True
    sweep(scene)
    scene.world.color = (.093, .111, .146)

    def softbox(name, position, target, size, power, color, spread=96):
        lamp = bpy.data.lights.new(name, 'AREA')
        lamp.shape = 'RECTANGLE'
        lamp.spread = math.radians(spread)
        lamp.size, lamp.size_y = size
        lamp.color, lamp.energy = color, power
        obj = bpy.data.objects.new(name, lamp)
        scene.collection.objects.link(obj)
        obj.location = position
        obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

    softbox("Key", (-2.1, -2.12, 3.15), (0, 0, 1.24), (1.4, 1.8), 67, (1, .91, .79))
    softbox("Fill", (2.65, -2.5, 1.95), (0, 0, 1.1), (1.65, 2.2), 88, (.77, .88, 1), 145)
    softbox("Crown", (0, .72, 2.9), (0, -.2, 1.24), (2.95, .46), 27, (1, .89, .75))
    softbox("Rim", (2.25, .84, 1.94), (0, 0, 1.3), (.46, 2.01), 49, (.72, .85, 1))
    softbox("Bounce", (0, -2.3, .65), (0, 0, 1.05), (2.8, .66), 35, (1, .92, .84), 145)
    softbox("Edge", (-2.4, .82, 1.59), (0, 0, 1.08), (.46, 1.78), 36, (1, .9, .74))
    softbox("Wash", (0, .86, .88), (0, 1.68, .98), (1.6, .57), 49, (.81, .915, 1), 145)
    softbox("Floor", (0, .23, 1.9), (0, .38, 0), (2.68, .26), 22, (.92, .95, 1), 145)

    camera = scene.camera
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = 2.34
    target = Vector((0, 0, .88))
    camera.location = target + Vector((0, -4, .305))
    camera.rotation_euler = (target - camera.location).to_track_quat('-Z', 'Y').to_euler()


def render(scene):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    pref = bpy.context.preferences.addons["cycles"].preferences
    try:
        pref.compute_device_type = 'OPTIX'
        devices = pref.get_devices_for_type('OPTIX')
        for device in devices:
            device.use = device.type == 'OPTIX'
        if any(device.use for device in devices):
            scene.cycles.device = 'GPU'
    except TypeError:
        pass  # OptiX is optional.
    scene.cycles.use_denoising = True
    scene.cycles.samples = 64
    scene.cycles.adaptive_threshold = .012
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.resolution_x = 3744
    scene.render.resolution_y = 3264
    scene.render.resolution_percentage = 100
    scene.render.filepath = "//Chamjang_Views.png"
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    if not bpy.app.background or Path(bpy.data.filepath).name != "Chamjang.blend":
        raise RuntimeError("Run in background with Chamjang.blend as shown above.")
    arrange(bpy.context.scene)
    studio(bpy.context.scene)
    render(bpy.context.scene)
