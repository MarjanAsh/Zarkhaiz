"""Turntable stills of a GLB in Blender (Dec 1, 2026): front, 3/4, side, back and a face zoom on white.

Usage: blender -b -P mascot/model3d/turntable.py -- <model.glb> <out_dir> [--yaw DEG] [--size 1024]
  --yaw turns the model so that its face looks at the camera (find it from the first front still).
Writes <out_dir>/{front,34,side,back,face}.png and sheet.jpg (all five in one row).
Camera: 85 mm at chest height; soft three-point light, AgX view transform, transparent film (sheet on white).
"""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
glb, out = Path(argv[0]), Path(argv[1])
yaw = float(argv[argv.index("--yaw") + 1]) if "--yaw" in argv else 0.0
size = int(argv[argv.index("--size") + 1]) if "--size" in argv else 1024
out.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(glb))
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
root = bpy.data.objects.new("root", None)
bpy.context.scene.collection.objects.link(root)
for o in bpy.context.scene.objects:
    if o.parent is None and o is not root:
        o.parent = root
bpy.context.view_layer.update()

pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
height = hi.z - lo.z
root.location = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
print("bbox", tuple(round(v, 3) for v in lo), tuple(round(v, 3) for v in hi), "height", round(height, 3))

sc = bpy.context.scene
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        continue
sc.render.resolution_x, sc.render.resolution_y = size, int(size * 1.5)
sc.render.film_transparent = True  # the sheet step puts the stills on white
sc.render.image_settings.color_mode = "RGBA"
try:
    sc.view_settings.view_transform = "AgX"
except TypeError:
    sc.view_settings.view_transform = "Filmic"
world = bpy.data.worlds.new("w"); sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 0.45


def light(name, kind, loc, energy, size_=3.0):
    d = bpy.data.lights.new(name, kind); d.energy = energy
    if kind == "AREA":
        d.size = size_
    o = bpy.data.objects.new(name, d); o.location = loc
    sc.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, height * 0.55)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


light("key", "AREA", (-2.5 * height, -3 * height, 1.4 * height), 260 * height * height)
light("fill", "AREA", (3 * height, -2.5 * height, 0.9 * height), 110 * height * height)
light("rim", "AREA", (0, 3 * height, 1.6 * height), 220 * height * height)

cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam); sc.camera = cam
cam_d.lens = 85


def shoot(name, turn_deg, target_z, frame_h):
    root.rotation_euler = (0, 0, math.radians(yaw + turn_deg))
    cam_d.sensor_fit = "VERTICAL"
    dist = frame_h / (2 * math.tan(cam_d.angle_y / 2))
    cam.location = (0, -dist, target_z)
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)


full = height * 1.08
shoot("front", 0, height / 2, full)
shoot("34", 45, height / 2, full)
shoot("side", 90, height / 2, full)
shoot("back", 180, height / 2, full)
shoot("face", 0, height * 0.89, height * 0.2)

try:
    from PIL import Image
except ImportError:
    Image = None
if Image:
    ims = [Image.open(out / f"{n}.png").convert("RGB") for n in ("front", "34", "side", "back", "face")]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w * 5, h), "white")
    for i, im in enumerate(ims):
        sheet.paste(im.resize((w, h)), (i * w, 0))
    sheet.save(out / "sheet.jpg", quality=90)
print("done", out)
