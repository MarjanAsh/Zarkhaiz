"""Likeness fit, step 1 (Blender): export the head of the MPFB base with every face target as a delta, and render it.

Usage: blender -b -P mascot/model3d/rig/fit_export.py -- <params.json> <out_dir> [--with-targets]
Writes <out_dir>/head.npz (basis coords + normals of the head vertices, one delta array per target, target names,
camera scale/centre) and orthographic renders fit_front.png (yaw 0) and fit_34.png (yaw 40). Macros come from
params.json; its "targets" are applied only with --with-targets (to render the fitted result the same way).
"""
import json, math, sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
from bl_ext.blender_org.mpfb.services.locationservice import LocationService

argv = sys.argv[sys.argv.index("--") + 1:]
P = json.loads(Path(argv[0]).read_text()); OUT = Path(argv[1]); OUT.mkdir(parents=True, exist_ok=True)
WITH = "--with-targets" in argv
DATA = Path(LocationService.get_user_data()); TROOT = Path(LocationService.get_mpfb_data("targets"))
CATS = ["head", "cheek", "chin", "eyes", "nose", "mouth", "forehead", "eyebrows", "ears", "neck"]

bpy.ops.wm.read_factory_settings(use_empty=True)
macro = TargetService.get_default_macro_info_dict()
for k, v in P["macros"].items():
    if isinstance(v, dict): macro[k].update(v)
    else: macro[k] = v
base = HumanService.create_human(scale=0.1, macro_detail_dict=macro)
bpy.context.view_layer.objects.active = base
if WITH:
    for t, w in {**P["targets"], **P.get("body_targets", {})}.items():
        TargetService.load_target(base, TargetService.target_full_path(t), weight=w, name=t)
n = len(base.data.vertices)
def coords(block=None):
    a = np.empty(n * 3, np.float32)
    (block.data if block else base.data.vertices).foreach_get("co", a); return a.reshape(n, 3)
if not WITH:
    # the shape as it is now (macros mixed): bake nothing, read the evaluated mix through a temporary key
    mix = base.shape_key_add(name="__mix", from_mix=True); basis = coords(mix).copy(); base.shape_key_remove(mix)
    z = basis[:, 2]; H = z.max() - z.min()
    body = np.zeros(n, bool)
    gi = base.vertex_groups["body"].index if "body" in base.vertex_groups else None
    for v in base.data.vertices:
        body[v.index] = gi is None or any(g.group == gi for g in v.groups)
    head = body & (z > z.min() + 0.80 * H)
    names, deltas = [], []
    for cat in CATS:
        for f in sorted((TROOT / cat).glob("*.target*")):
            t = f.name.split(".target")[0]
            before = set(base.data.shape_keys.key_blocks.keys())
            TargetService.load_target(base, str(f), weight=0.0, name=t)
            new = [k for k in base.data.shape_keys.key_blocks.keys() if k not in before]
            if not new: continue
            kb = base.data.shape_keys.key_blocks[new[0]]
            d = coords(kb) - coords(base.data.shape_keys.key_blocks["Basis"])
            if np.abs(d[head]).max() > 1e-5:
                names.append(t); deltas.append(d[head].astype(np.float32))
            base.shape_key_remove(kb)
    base.data.calc_loop_triangles()
    nrm = np.empty(n * 3, np.float32); base.data.vertices.foreach_get("normal", nrm); nrm = nrm.reshape(n, 3)
    print("TARGETS", len(names), "HEAD VERTS", int(head.sum()))

step_ok = True
for typ, frag in P["parts"].items():
    if typ in ("Eyes", "Eyebrows", "Eyelashes"):
        HumanService.add_mhclo_asset(str(DATA / frag), base, asset_type=typ, subdiv_levels=0)
HumanService.set_character_skin(str(DATA / "skins" / P["skin"]), base, skin_type="ENHANCED_SSS")
for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
    m = o.modifiers.new("subdiv", "SUBSURF"); m.levels = 1; m.render_levels = 1
    for poly in o.data.polygons: poly.use_smooth = True
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
e = base.evaluated_get(dg); me = e.to_mesh(); zs = [v.co.z for v in me.vertices]; e.to_mesh_clear()
zmin, zmax = min(zs), max(zs); H = zmax - zmin
cz = zmin + 0.925 * H; scale = 0.20 * H   # square frame around the head
if WITH and (OUT / "head.npz").exists():   # the fitted render uses the SAME frame as the export (targets change H)
    cz, scale = [float(x) for x in np.load(OUT / "head.npz", allow_pickle=True)["cam"][:2]]

sc = bpy.context.scene
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
sc.render.resolution_x = sc.render.resolution_y = 768
try: sc.view_settings.view_transform = "AgX"
except TypeError: pass
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
for nm, loc, en in (("key", (-1.5, -3, cz + 1), 500), ("fill", (2.5, -2.5, cz), 250)):
    d = bpy.data.lights.new(nm, "AREA"); d.energy = en; d.size = 3
    o = bpy.data.objects.new(nm, d); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, cz)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
cd = bpy.data.cameras.new("cam"); cd.type = "ORTHO"; cd.ortho_scale = scale
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
tag = "fitted" if WITH else "fit"
for nm, yaw in ((f"{tag}_front", 0), (f"{tag}_34", 40), (f"{tag}_side", 90)):
    a = math.radians(yaw); cam.location = (math.sin(a) * 3, -math.cos(a) * 3, cz); cam.rotation_euler = (math.radians(90), 0, a)
    sc.render.filepath = str(OUT / f"{nm}.png"); bpy.ops.render.render(write_still=True)
if not WITH:
    np.savez_compressed(OUT / "head.npz", basis=basis[head], normals=nrm[head], deltas=np.stack(deltas), names=np.array(names),
                        cam=np.array([cz, scale, 768.0]), head_index=np.where(head)[0])
print("DONE", OUT)
