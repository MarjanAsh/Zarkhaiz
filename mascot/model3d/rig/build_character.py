"""Build the rigged v3 character from params.json with MPFB (MakeHuman plugin) in Blender, and render check stills.

Usage: blender -b -P mascot/model3d/rig/build_character.py -- <params.json> <out_dir> [--save file.blend] [--size 768]
Everything that defines the character is in params.json (macros, face targets, parts, clothes), so tuning is an edit
of that file and a rerun. Stills: body_front, body_34, body_side, head_front, head_34, head_side (+ sheet.jpg).
MPFB 2.0.18 with the asset packs in its user data folder (see mascot/model3d/README.md, "Tools").
"""
import json, math, os, sys, traceback
from pathlib import Path
import bpy
from mathutils import Vector
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
from bl_ext.blender_org.mpfb.services.assetservice import AssetService
from bl_ext.blender_org.mpfb.services.locationservice import LocationService

argv = sys.argv[sys.argv.index("--") + 1:]
P = json.loads(Path(argv[0]).read_text()); OUT = Path(argv[1]); OUT.mkdir(parents=True, exist_ok=True)
SIZE = int(argv[argv.index("--size") + 1]) if "--size" in argv else 768
SAVE = argv[argv.index("--save") + 1] if "--save" in argv else None
DATA = Path(LocationService.get_user_data())


def step(name, fn):
    try:
        r = fn(); print("STEP ok", name, flush=True); return r
    except Exception:
        print("STEP FAIL", name, traceback.format_exc()[-1200:], flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
macro = TargetService.get_default_macro_info_dict()
for k, v in P["macros"].items():
    if isinstance(v, dict): macro[k].update(v)
    else: macro[k] = v
print("MACRO", macro)
base = HumanService.create_human(scale=0.1, macro_detail_dict=macro)
bpy.context.view_layer.objects.active = base


def set_targets():
    for t, w in P["targets"].items():
        TargetService.load_target(base, TargetService.target_full_path(t), weight=w, name=t)
step("targets", set_targets)
rig = step("rig", lambda: HumanService.add_builtin_rig(base, P["rig"], import_weights=True))
step("skin", lambda: HumanService.set_character_skin(str(DATA / "skins" / P["skin"]), base, skin_type="ENHANCED_SSS"))
for typ, frag in P["parts"].items():
    step("part " + typ, lambda: HumanService.add_mhclo_asset(str(DATA / frag), base, asset_type=typ, subdiv_levels=0))
for frag in P["clothes"]:
    step("clothes " + frag, lambda: HumanService.add_mhclo_asset(str(DATA / "clothes" / frag), base, asset_type="Clothes", subdiv_levels=0))

for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
    if not any(m.type == "SUBSURF" for m in o.modifiers):
        m = o.modifiers.new("subdiv", "SUBSURF"); m.levels = 1; m.render_levels = 1
    for poly in o.data.polygons: poly.use_smooth = True
arm = base.parent if base.parent and base.parent.type == "ARMATURE" else None
print("ARMATURE", arm.name if arm else None, "bones", len(arm.data.bones) if arm else 0)
print("OBJECTS", [(o.name, o.type, len(o.data.vertices) if o.type == "MESH" else "") for o in bpy.context.scene.objects])
if arm and P.get("head_scale", 1.0) != 1.0:
    arm.pose.bones["head"].scale = (P["head_scale"],) * 3
bpy.context.view_layer.update()

# ---- measure (evaluated mesh, world space) ----
dg = bpy.context.evaluated_depsgraph_get()
def world_pts(o):
    e = o.evaluated_get(dg); m = e.to_mesh(); pts = [e.matrix_world @ v.co for v in m.vertices]; e.to_mesh_clear(); return pts
allp = [p for o in bpy.context.scene.objects if o.type == "MESH" for p in world_pts(o)]
zmin = min(p.z for p in allp); zmax = max(p.z for p in allp); H = zmax - zmin
head_z = (arm.matrix_world @ arm.pose.bones["head"].head).z if arm else zmin + H * 0.87
print(f"MEASURE height {H:.3f} m, head bone z {head_z:.3f}, top {zmax:.3f}")

# ---- render ----
sc = bpy.context.scene
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
try: sc.view_settings.view_transform = "AgX"
except TypeError: sc.view_settings.view_transform = "Filmic"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.5
def light(name, loc, energy, size=3.0):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.size = size
    o = bpy.data.objects.new(name, d); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, zmin + H * 0.6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
light("key", (-2.2 * H, -2.8 * H, zmin + 1.4 * H), 300 * H * H); light("fill", (2.8 * H, -2.4 * H, zmin + 0.9 * H), 130 * H * H)
light("rim", (0, 2.8 * H, zmin + 1.6 * H), 220 * H * H)
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.lens = 85; cd.sensor_fit = "VERTICAL"
def shoot(name, yaw_deg, target_z, frame_h, aspect=1.5):
    sc.render.resolution_x, sc.render.resolution_y = SIZE, int(SIZE * aspect)
    dist = frame_h / (2 * math.tan(cd.angle_y / 2)); a = math.radians(yaw_deg)
    cam.location = (math.sin(a) * dist, -math.cos(a) * dist, target_z)
    cam.rotation_euler = (math.radians(90), 0, a)
    sc.render.filepath = str(OUT / f"{name}.png"); bpy.ops.render.render(write_still=True)
mid = zmin + H / 2
BODY_SHOTS = True
chin = head_z - 0.022 * H; hc = (zmax + chin) / 2 + 0.01 * H; hh = (zmax - chin) * 1.7
LINEUP = argv[argv.index("--lineup") + 1] if "--lineup" in argv else None
if LINEUP:
    kind, view, names = LINEUP.split(":"); typ = "Hair" if kind == "hair" else "Clothes"
    for n in names.split(","):
        d = DATA / kind if kind == "hair" else DATA / "clothes"
        f = sorted((d / n).glob("*.mhclo"))
        if not f: print("LINEUP missing", n); continue
        try:
            HumanService.add_mhclo_asset(str(f[0]), base, asset_type=typ, subdiv_levels=1)
            if view == "body": shoot(f"lu_{n}", 0, mid, H * 1.08)
            else: shoot(f"lu_{n}", 30, hc, hh, 1.0)
            obj = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.endswith("." + n)]
            for o in obj: bpy.data.objects.remove(o, do_unlink=True)
            print("LINEUP ok", n, flush=True)
        except Exception:
            print("LINEUP FAIL", n, traceback.format_exc()[-500:], flush=True)
    print("DONE", OUT); sys.exit(0)
shoot("body_front", 0, mid, H * 1.08); shoot("body_34", 40, mid, H * 1.08); shoot("body_side", 90, mid, H * 1.08)
shoot("head_front", 0, hc, hh, 1.0); shoot("head_34", 40, hc, hh, 1.0); shoot("head_side", 90, hc, hh, 1.0)
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(SAVE).resolve()))
print("DONE", OUT)
