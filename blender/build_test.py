"""Bangun scene tes 3 detik untuk render farm GitHub Actions.

Scene dibangun dari kode (tanpa .blend biner di git) supaya tiap
job paralel membangun scene yang persis sama. Hasil: kubus oranye
berputar, bola teal memantul, torus krem berputar, di atas lantai
netral — cukup untuk membuktikan pipeline frame-per-frame jalan.

Jalankan:  blender -b --python blender/build_test.py
Lalu render: blender -b blender/scene_test.blend -o blender/renders/frame_ -s 1 -e 90 -a

Override untuk pratinjau lokal kecil:
  RENDER_W=270 RENDER_H=480 blender -b --python blender/build_test.py
"""

import math
import os

import bpy

FPS = 30
FRAME_START = 1
FRAME_END = 90  # 3 detik @ 30 fps
RES_X = int(os.environ.get("RENDER_W", "1080"))
RES_Y = int(os.environ.get("RENDER_H", "1920"))


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        for item in list(block):
            block.remove(item)


def make_material(name, color, roughness=0.55):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def add_cube():
    bpy.ops.mesh.primitive_cube_add(size=1.6, location=(0, 0, 1.1))
    cube = bpy.context.active_object
    cube.name = "Kubus"
    bevel = cube.modifiers.new(name="Bevel", type="BEVEL")
    bevel.width = 0.08
    bevel.segments = 3
    cube.data.materials.append(make_material("Oranye", (0.91, 0.42, 0.09)))
    # Putar 360 derajat selama 90 frame.
    cube.rotation_euler = (0, 0, 0)
    cube.keyframe_insert(data_path="rotation_euler", frame=FRAME_START)
    cube.rotation_euler = (0, 0, math.radians(360))
    cube.keyframe_insert(data_path="rotation_euler", frame=FRAME_END)
    return cube


def add_sphere():
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.55, location=(1.5, 0.4, 0.55))
    sphere = bpy.context.active_object
    sphere.name = "Bola"
    sphere.data.materials.append(make_material("Teal", (0.05, 0.45, 0.45)))
    # Memantul: naik-turun dua kali selama 3 detik.
    for frame in range(FRAME_START, FRAME_END + 1, 15):
        t = (frame - FRAME_START) / (FRAME_END - FRAME_START)
        sphere.location.z = 0.55 + abs(math.sin(t * math.pi * 2)) * 0.9
        sphere.keyframe_insert(data_path="location", frame=frame)
    return sphere


def add_torus():
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.7, minor_radius=0.22, location=(-1.5, -0.3, 1.0)
    )
    torus = bpy.context.active_object
    torus.name = "Torus"
    torus.data.materials.append(make_material("Krem", (0.95, 0.85, 0.65)))
    torus.rotation_euler = (math.radians(60), 0, 0)
    torus.keyframe_insert(data_path="rotation_euler", frame=FRAME_START)
    torus.rotation_euler = (math.radians(60), 0, math.radians(-360))
    torus.keyframe_insert(data_path="rotation_euler", frame=FRAME_END)
    return torus


def add_ground():
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Lantai"
    ground.data.materials.append(make_material("LantaiAbu", (0.85, 0.83, 0.80), 0.9))
    return ground


def add_camera_and_lights():
    bpy.ops.object.camera_add(location=(0, -7.5, 3.2))
    camera = bpy.context.active_object
    camera.name = "Kamera"
    camera.rotation_euler = (math.radians(68), 0, 0)
    bpy.context.scene.camera = camera

    bpy.ops.object.light_add(type="SUN", location=(4, -4, 8))
    sun = bpy.context.active_object
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))

    bpy.ops.object.light_add(type="AREA", location=(-4, -3, 5))
    area = bpy.context.active_object
    area.data.energy = 350
    area.data.size = 4
    area.rotation_euler = (math.radians(60), 0, math.radians(-30))


def configure_render():
    scene = bpy.context.scene
    # EEVEE Next di Blender 4.2+; fallback ke nama lama bila perlu.
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            continue
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.frame_start = FRAME_START
    scene.frame_end = FRAME_END
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = "blender/renders/frame_"
    scene.render.film_transparent = False
    world = bpy.data.worlds["World"] if "World" in bpy.data.worlds else bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.96, 0.94, 0.90, 1.0)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.7


def main():
    clear_scene()
    add_ground()
    add_cube()
    add_sphere()
    add_torus()
    add_camera_and_lights()
    configure_render()
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scene_test.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    print(f"Scene tes tersimpan: {out_path} ({RES_X}x{RES_Y}, {FRAME_START}-{FRAME_END} @ {FPS}fps)")


if __name__ == "__main__":
    main()
