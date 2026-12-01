"""Build the rigged v3 character from params.json with MPFB (MakeHuman plugin) in Blender, and render check stills.

Usage: blender -b -P mascot/model3d/rig/build_character.py -- <params.json> <out_dir> [--save file.blend] [--size 768]
           [--shots body_front,head_front,...] [--lineup kind:view:name1,name2]
Everything that defines the character is in params.json (macros, face targets from fit_metrics.py, body targets,
clothes, colours, head scale, hair), so tuning is an edit of that file and a rerun.
Order: human + targets -> bake -> rig -> skin, eyes, teeth -> clothes, glasses, beard -> face texture projection
(tex/face_proj.png from prep_face_texture.py) -> hair mesh (hair/hair.glb from prep_hair.py) -> head scale -> stills.
MPFB 2.0.18 with the asset packs in its user data folder (see mascot/model3d/README.md, "Tools").
"""
import json, math, sys, traceback
from pathlib import Path
import bpy
from mathutils import Vector
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
from bl_ext.blender_org.mpfb.services.locationservice import LocationService

argv = sys.argv[sys.argv.index("--") + 1:]
PFILE = Path(argv[0]).resolve(); P = json.loads(PFILE.read_text()); HERE = PFILE.parent
OUT = Path(argv[1]); OUT.mkdir(parents=True, exist_ok=True)
def opt(name, default=None): return argv[argv.index(name) + 1] if name in argv else default
SIZE = int(opt("--size", 768)); SAVE = opt("--save"); LINEUP = opt("--lineup")
SHOTS = opt("--shots", "body_front,body_34,body_side,head_front,head_34,head_side").split(",")
DATA = Path(LocationService.get_user_data())
C = P.get("colors", {})


def step(name, fn):
    try:
        r = fn(); print("STEP ok", name, flush=True); return r
    except Exception:
        print("STEP FAIL", name, traceback.format_exc()[-1500:], flush=True)


def mhclo(kind, name):
    f = sorted((DATA / kind / name).glob("*.mhclo")); assert f, f"no mhclo for {kind}/{name}"; return str(f[0])


def bsdf(mat): return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
def sock(node, ident, out=False): return next(s for s in (node.outputs if out else node.inputs) if s.identifier == ident)
def child(suffix): return next((o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.endswith("." + suffix)), None)


def flat(obj, rgb, rough=0.6, metallic=0.0, keep_alpha=True, sheen=0.0, spec=0.25, alpha=None):
    """Replace the base colour of every material of obj by one colour (the texture alpha stays linked)."""
    for m in obj.data.materials:
        b = bsdf(m)
        if not b: continue
        for l in list(b.inputs["Base Color"].links): m.node_tree.links.remove(l)
        b.inputs["Base Color"].default_value = (*rgb, 1.0); b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metallic
        if "Sheen Weight" in b.inputs: b.inputs["Sheen Weight"].default_value = sheen
        if "Specular IOR Level" in b.inputs: b.inputs["Specular IOR Level"].default_value = spec
        if not keep_alpha or alpha is not None:
            for l in list(b.inputs["Alpha"].links): m.node_tree.links.remove(l)
            b.inputs["Alpha"].default_value = 1.0 if alpha is None else alpha
        if alpha is not None and hasattr(m, "surface_render_method"): m.surface_render_method = "BLENDED"


# ------------------------------------------------------------------ human
bpy.ops.wm.read_factory_settings(use_empty=True)
macro = TargetService.get_default_macro_info_dict()
for k, v in P["macros"].items():
    if isinstance(v, dict): macro[k].update(v)
    else: macro[k] = v
base = HumanService.create_human(scale=0.1, macro_detail_dict=macro)
bpy.context.view_layer.objects.active = base


def set_targets():
    for t, w in {**P["targets"], **P.get("body_targets", {})}.items():
        TargetService.load_target(base, TargetService.target_full_path(t), weight=w, name=t)
step("targets", set_targets)
step("bake targets", lambda: TargetService.bake_targets(base))
rig = step("rig", lambda: HumanService.add_builtin_rig(base, P["rig"], import_weights=True))
step("skin", lambda: HumanService.set_character_skin(str(DATA / "skins" / P["skin"]), base, skin_type="MAKESKIN"))
for typ, frag in P["parts"].items():
    step("part " + typ, lambda: HumanService.add_mhclo_asset(str(DATA / frag), base, asset_type=typ, subdiv_levels=0))
if not LINEUP:
    for name in P["clothes"]:
        step("clothes " + name, lambda: HumanService.add_mhclo_asset(mhclo("clothes", name), base, asset_type="Clothes", subdiv_levels=0))
    for key in ("glasses", "beard"):
        if P.get(key):
            step(key, lambda: HumanService.add_mhclo_asset(mhclo("clothes", P[key]), base, asset_type="Clothes", subdiv_levels=0))
arm = base.parent if base.parent and base.parent.type == "ARMATURE" else None
print("ARMATURE", arm.name if arm else None, "bones", len(arm.data.bones) if arm else 0)

# ------------------------------------------------------------------ materials
def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


def trim_beard(b):
    """Fade the beard out above a cheek line (mouth corner -> front of the ear) and below the jaw line (chin -> ear lobe):
    his beard is short and boxed. The fade is a vertex attribute multiplied into the alpha, so the edge stays soft."""
    meta = json.loads((HERE / "tex" / "face_proj.png.json").read_text()); bt = P.get("beard_shape", {})
    eg = base.vertex_groups.get("ears")
    ev = [v.co for v in base.data.vertices if any(g.group == eg.index and g.weight > 0.5 for g in v.groups)]
    yf = min(q.y for q in ev); ze = sum(q.z for q in ev) / len(ev); zl = min(q.z for q in ev)
    zm, xm, xh, zc = meta["z_mouth"], meta["x_mouth_half"], meta["x_face_half"], meta["z_chin"]
    co = [b.matrix_world @ v.co for v in b.data.vertices]; y0 = min(q.y for q in co)
    col = b.data.color_attributes.new("keep", "FLOAT_COLOR", "POINT")
    for i, q in enumerate(co):
        t = min(1.0, max(0.0, (abs(q.x) - xm) / max(1e-4, xh - xm))) ** bt.get("cheek_curve", 1.6)
        z_up = (zm + bt.get("mouth_dz", -0.004)) * (1 - t) + (ze + bt.get("ear_dz", -0.006)) * t
        if q.y > yf - 0.022: z_up = max(z_up, ze + 0.03)                    # sideburn in front of the ear
        u = min(1.0, max(0.0, (q.y - y0) / max(1e-4, yf - y0)))
        z_low = (zc + bt.get("chin_dz", -0.010)) * (1 - u) + (zl + bt.get("lobe_dz", -0.012)) * u
        k = ss(z_low - 0.006, z_low + 0.006, q.z) * (1.0 - ss(z_up - 0.008, z_up + 0.006, q.z))
        col.data[i].color = (k, k, k, 1.0)
    for m in b.data.materials:
        bb = bsdf(m); nt = m.node_tree; al = bb.inputs["Alpha"]
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "keep"
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
        if al.links: nt.links.new(al.links[0].from_socket, mul.inputs[0])
        else: mul.inputs[0].default_value = 1.0
        nt.links.new(at.outputs["Fac"], mul.inputs[1]); nt.links.new(mul.outputs[0], al)


def materials():
    for name in P["clothes"]:
        o = child(name)
        if o: flat(o, C["shoes"] if "shoes" in name else C["suit"], rough=0.3 if "shoes" in name else 0.85, keep_alpha=False,
                   spec=0.5 if "shoes" in name else 0.12)
    g = child(P.get("glasses") or "-")
    if g:
        for m in g.data.materials:
            b = bsdf(m); nt = m.node_tree; tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
            for l in list(b.inputs["Base Color"].links): nt.links.remove(l)
            b.inputs["Base Color"].default_value = (*C.get("glasses", [0.70, 0.74, 0.78]), 1.0)
            b.inputs["Roughness"].default_value = 0.08; b.inputs["Metallic"].default_value = 0.35
            for l in list(b.inputs["Alpha"].links): nt.links.remove(l)
            if tex:
                mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.5; mr.inputs["From Max"].default_value = 0.9
                mr.inputs["To Min"].default_value = P.get("lens_alpha", 0.04); mr.inputs["To Max"].default_value = P.get("glasses_alpha", 0.6)
                nt.links.new(tex.outputs["Alpha"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Alpha"])
            if hasattr(m, "surface_render_method"): m.surface_render_method = "BLENDED"
    b = child(P.get("beard") or "-")
    if b:
        flat(b, C.get("hair", [0.02, 0.014, 0.012]), rough=0.7, spec=0.08)
        if P.get("beard_offset") is not None:      # pull the hair cards onto the face: a short boxed beard, not long strands
            sw = b.modifiers.new("hug", "SHRINKWRAP"); sw.target = base; sw.wrap_method = "NEAREST_SURFACEPOINT"
            sw.wrap_mode = "ABOVE_SURFACE"; sw.offset = P["beard_offset"]
        if P.get("beard_trim", True): trim_beard(b)
    t = child("teeth_base")
    if t: flat(t, C.get("teeth", [0.80, 0.77, 0.70]), rough=0.3, keep_alpha=False, spec=0.4)
    for n in ("eyebrow", "eyelashes"):
        for o in [o for o in bpy.context.scene.objects if o.type == "MESH" and n in o.name]:
            flat(o, C.get("hair", [0.02, 0.014, 0.012]), rough=0.6, spec=0.1)
if not LINEUP: step("materials", materials)


# ------------------------------------------------------------------ face texture projection
def project_face():
    tex = HERE / "tex" / "face_proj.png"; meta = json.loads(Path(str(tex) + ".json").read_text())
    cz, scale = meta["cz"], meta["scale"]; me = base.data
    uv = me.uv_layers.new(name="proj", do_init=False)
    for loop in me.loops:
        co = me.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (co.x / scale + 0.5, (co.z - cz) / scale + 0.5)
    col = me.color_attributes.new("projmask", "FLOAT_COLOR", "POINT")
    zt, zc, xh = meta["z_forehead_top"], meta["z_chin"], meta["x_face_half"]
    for v in me.vertices:
        f = ss(0.22, 0.60, -v.normal.y)                                   # facing the projection camera
        f *= 1.0 - ss(zt - 0.004, zt + 0.012, v.co.z)                      # stop at the hairline
        f *= ss(zc - 0.030, zc - 0.008, v.co.z)                            # stop under the chin (no collar on the neck)
        f *= 1.0 - ss(xh * 0.93, xh * 1.06, abs(v.co.x))                   # stop before the ears and the hair at the sides
        col.data[v.index].color = (f, f, f, 1.0)
    img = bpy.data.images.load(str(tex)); skin = meta["skin_srgb"]
    for m in me.materials:
        b = bsdf(m)
        if not b: continue
        nt = m.node_tree; bc = b.inputs["Base Color"]
        src = bc.links[0].from_socket if bc.links else None
        tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"
        sock(tint, "Factor_Float").default_value = 1.0
        if src: nt.links.new(src, sock(tint, "A_Color"))
        sock(tint, "B_Color").default_value = (*C.get("skin_tint", [1, 1, 1]), 1.0)
        uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "proj"
        ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = img; ti.extension = "EXTEND"; nt.links.new(uvn.outputs["UV"], ti.inputs["Vector"])
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "projmask"
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        nt.links.new(at.outputs["Fac"], sock(mix, "Factor_Float"))
        nt.links.new(sock(tint, "Result_Color", True), sock(mix, "A_Color")); nt.links.new(ti.outputs["Color"], sock(mix, "B_Color"))
        nt.links.new(sock(mix, "Result_Color", True), bc)
        b.inputs["Roughness"].default_value = 0.55
        if "Subsurface Weight" in b.inputs:
            b.inputs["Subsurface Weight"].default_value = 0.12; b.inputs["Subsurface Radius"].default_value = (0.012, 0.006, 0.004)
if not LINEUP and (HERE / "tex" / "face_proj.png").exists(): step("face projection", project_face)


# ------------------------------------------------------------------ hair
def add_hair():
    """Import hair/hair.glb (rest-pose coordinates), rebuild it as one clean smooth surface, tuck the skull inside it,
    paint the scalp under it dark, and hang it on the head bone."""
    import bmesh
    from mathutils.bvhtree import BVHTree
    hp = P["hair"]; f = HERE / hp["file"]
    before = set(bpy.context.scene.objects); bpy.ops.import_scene.gltf(filepath=str(f))
    new = [o for o in bpy.context.scene.objects if o not in before]; h = next(o for o in new if o.type == "MESH")
    for o in new:
        if o is not h: bpy.data.objects.remove(o, do_unlink=True)
    h.name = "Human.hair"; h.parent = None
    bpy.ops.object.select_all(action="DESELECT"); h.select_set(True); bpy.context.view_layer.objects.active = h
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    so = h.modifiers.new("thick", "SOLIDIFY"); so.thickness = hp.get("thickness", 0.006); so.offset = 0.0
    rm = h.modifiers.new("remesh", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = hp.get("voxel", 0.0022); rm.use_smooth_shade = True
    sm = h.modifiers.new("smooth", "CORRECTIVE_SMOOTH"); sm.factor = 0.6; sm.iterations = hp.get("smooth", 12); sm.use_only_smooth = True
    for m in list(h.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    if len(h.data.polygons) > hp.get("max_faces", 90000):
        de = h.modifiers.new("dec", "DECIMATE"); de.ratio = hp.get("max_faces", 90000) / len(h.data.polygons); bpy.ops.object.modifier_apply(modifier=de.name)
    for poly in h.data.polygons: poly.use_smooth = True
    m = bpy.data.materials.new("hair"); m.use_nodes = True; b = bsdf(m)
    b.inputs["Base Color"].default_value = (*C.get("hair", [0.02, 0.014, 0.012]), 1.0); b.inputs["Roughness"].default_value = 0.5
    if "Specular IOR Level" in b.inputs: b.inputs["Specular IOR Level"].default_value = 0.25
    nt = m.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = tuple(hp.get("strand_scale", [420, 22, 420])); nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 3.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = hp.get("strand_bump", 0.6); bp.inputs["Distance"].default_value = 0.0015
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    cr = nt.nodes.new("ShaderNodeMix"); cr.data_type = "RGBA"; hc_ = C.get("hair", [0.02, 0.014, 0.012])
    sock(cr, "A_Color").default_value = (*[c * 0.55 for c in hc_], 1.0); sock(cr, "B_Color").default_value = (*[min(1.0, c * 2.6) for c in hc_], 1.0)
    nt.links.new(nz.outputs["Fac"], sock(cr, "Factor_Float")); nt.links.new(sock(cr, "Result_Color", True), b.inputs["Base Color"])
    h.data.materials.clear(); h.data.materials.append(m)
    # skull inside the hair: ray from the head centre through each skull vertex; pull it in where the hair is close
    me = base.data; hg = base.vertex_groups.get("head")
    dgl = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(h, dgl)
    meta = json.loads((HERE / hp["file"]).with_name("hair.json").read_text())
    zb = meta["model"]["z_eyes"] + 0.012
    idx = [v.index for v in me.vertices if hg and any(g.group == hg.index and g.weight > 0.5 for g in v.groups) and v.co.z > zb]
    cx = sum(me.vertices[i].co.x for i in idx) / len(idx); cy = sum(me.vertices[i].co.y for i in idx) / len(idx)
    c = Vector((cx, cy, zb + 0.02)); margin = hp.get("tuck", 0.007); k = {}
    for i in idx:
        d = me.vertices[i].co - c; r = d.length
        hit = bvh.ray_cast(c, d.normalized())
        if hit[0] is not None:
            rin = (hit[0] - c).length
            if r > rin - margin: k[i] = max(0.6, (rin - margin) / r)
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    fac = {i: k.get(i, 1.0) for i in idx}; covered = set(k)
    for _ in range(4):                                        # soften the edge of the tucked area
        nf = {}
        for i in idx:
            nb = [e.other_vert(bm.verts[i]).index for e in bm.verts[i].link_edges]
            vals = [fac.get(j, 1.0) for j in nb] + [fac[i]]
            nf[i] = min(fac[i], sum(vals) / len(vals)) if i in covered else sum(vals) / len(vals)
        fac = nf
    for i in idx:
        v = bm.verts[i]; v.co = c + (v.co - c) * fac[i]
    bm.to_mesh(me); bm.free(); me.update()
    col = me.color_attributes.get("scalpmask") or me.color_attributes.new("scalpmask", "FLOAT_COLOR", "POINT")
    for v in me.vertices: col.data[v.index].color = (0, 0, 0, 1)
    for i in covered: col.data[i].color = (1, 1, 1, 1)
    sg = base.vertex_groups.get("scalp")                      # MPFB's own hair area: short hair at the back and sides
    if sg:
        for v in me.vertices:
            wgt = max([g.weight for g in v.groups if g.group == sg.index] or [0.0])
            if wgt > 0.0 and v.co.z < meta["model"]["z_eyes"] + 0.10:
                cur = col.data[v.index].color[0]; col.data[v.index].color = (max(cur, wgt),) * 3 + (1,)
    eg = base.vertex_groups.get("ears")                       # sideburns: a strip in front of each ear, joining hair and beard
    if eg:
        for side in (1, -1):
            ev = [v.co for v in me.vertices if v.co.x * side > 0 and any(g.group == eg.index and g.weight > 0.5 for g in v.groups)]
            if not ev: continue
            yf = min(q.y for q in ev); zc_ = sum(q.z for q in ev) / len(ev); xe = sum(q.x for q in ev) / len(ev)
            for v in me.vertices:
                if v.co.x * side > abs(xe) * 0.62 and yf - 0.024 < v.co.y < yf + 0.004 and zc_ - 0.022 < v.co.z < zc_ + 0.05 \
                        and not any(g.group == eg.index and g.weight > 0.5 for g in v.groups):
                    col.data[v.index].color = (1, 1, 1, 1)
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()      # soften the painted edge
    vals = [col.data[i].color[0] for i in range(len(me.vertices))]
    for _ in range(2):
        vals = [(vals[v.index] * 2 + sum(vals[e.other_vert(v).index] for e in v.link_edges)) / (2 + len(v.link_edges)) if vals[v.index] > 0 or any(vals[e.other_vert(v).index] > 0 for e in v.link_edges) else 0.0 for v in bm.verts]
    bm.free()
    for i, x in enumerate(vals): col.data[i].color = (x, x, x, 1)
    for mt in me.materials:
        bb = bsdf(mt)
        if not bb: continue
        nt = mt.node_tree; bc = bb.inputs["Base Color"]; src = bc.links[0].from_socket if bc.links else None
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "scalpmask"
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; nt.links.new(at.outputs["Fac"], sock(mix, "Factor_Float"))
        if src: nt.links.new(src, sock(mix, "A_Color"))
        sock(mix, "B_Color").default_value = (*C.get("hair", [0.02, 0.014, 0.012]), 1.0); nt.links.new(sock(mix, "Result_Color", True), bc)
    print("HAIR faces", len(h.data.polygons), "skull vertices tucked", len(k), "of", len(idx))
    if arm:
        mw = h.matrix_world.copy(); h.parent = arm; h.parent_type = "BONE"; h.parent_bone = "head"; h.matrix_world = mw
    bpy.context.view_layer.objects.active = base
if not LINEUP and P.get("hair") and (HERE / P["hair"]["file"]).exists(): step("hair", add_hair)

# ------------------------------------------------------------------ small parts stuck on the suit and the glasses
def stick(name, target, x, z, outline, faces, mat, lift=0.004, at_y=None):
    """A small flat mesh on the front of target at (x, z): found by a ray from the front (or placed at depth at_y),
    weighted like the nearest vertex."""
    from mathutils.bvhtree import BVHTree
    if at_y is None:
        bvh = BVHTree.FromObject(target, bpy.context.evaluated_depsgraph_get())
        hit = bvh.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
        assert hit[0] is not None, f"nothing under the ray for {name}"
        p0, n = hit[0], hit[1]
    else:
        p0, n = Vector((x, at_y, z)), Vector((0, -1, 0))
    pts = [tuple(p0 + Vector((dx, 0, dz)) + n * lift) for dx, dz in outline]
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], faces); me.update(); me.materials.append(mat)
    o = bpy.data.objects.new("Human." + name, me); bpy.context.scene.collection.objects.link(o)
    near = min(target.data.vertices, key=lambda v: ((target.matrix_world @ v.co) - p0).length_squared)
    for g in near.groups:
        o.vertex_groups.new(name=target.vertex_groups[g.group].name).add(list(range(len(pts))), g.weight, "REPLACE")
    o.parent = arm; md = o.modifiers.new("Armature", "ARMATURE"); md.object = arm; return o


def small_parts():
    suit = child(P["clothes"][0])
    gold = bpy.data.materials.new("gold"); gold.use_nodes = True; b = bsdf(gold)
    b.inputs["Base Color"].default_value = (0.80, 0.56, 0.16, 1); b.inputs["Metallic"].default_value = 0.55; b.inputs["Roughness"].default_value = 0.38
    sh = arm.data.bones["shoulder01.L"].head_local; sp = arm.data.bones["spine02"].head_local
    x = sh.x * P.get("pocket_x", 0.52); z = sp.z + (sh.z - sp.z) * P.get("pocket_z", 0.45); wd, ht = 0.052, 0.042
    stick("pocket", suit, x, z, [(-wd / 2, 0), (wd / 2, 0), (wd * 0.12, ht), (-wd * 0.22, ht * 0.62)], [(0, 1, 2), (0, 2, 3)], gold)
    dark = bpy.data.materials.new("button"); dark.use_nodes = True; b = bsdf(dark)
    b.inputs["Base Color"].default_value = (0.03, 0.03, 0.035, 1); b.inputs["Roughness"].default_value = 0.25
    r = 0.011; ring = [(0.0, 0.0)] + [(r * math.cos(i * math.pi / 6), r * math.sin(i * math.pi / 6)) for i in range(12)]
    fan = [(0, i + 1, (i + 1) % 12 + 1) for i in range(12)]
    for i, zf in enumerate(P.get("buttons_z", [0.602, 0.548])):
        stick(f"button{i}", suit, P.get("buttons_x", 0.006), zf * 1.69, ring, fan, dark, lift=0.003)
    g = child(P.get("glasses") or "-")
    if g and P.get("glasses_top_bar", True):               # his frame has a straight second bar across the top
        co = [g.matrix_world @ v.co for v in g.data.vertices]; yfr = min(q.y for q in co)
        fr = [q for q in co if q.y < yfr + 0.012]; w_ = max(q.x for q in fr) - min(q.x for q in fr); zt = max(q.z for q in fr)
        gm = g.data.materials[0].copy(); bb = bsdf(gm)
        for l in list(bb.inputs["Alpha"].links): gm.node_tree.links.remove(l)
        bb.inputs["Alpha"].default_value = P.get("glasses_alpha", 0.6)
        hw, th = w_ * P.get("top_bar_width", 0.30), 0.0016
        stick("glassbar", g, 0.0, zt - 0.004, [(-hw, -th / 2), (hw, -th / 2), (hw, th / 2), (-hw, th / 2)], [(0, 1, 2), (0, 2, 3)], gm, lift=0.0, at_y=yfr + 0.001)
if not LINEUP and arm and P.get("pocket", True): step("small parts", small_parts)

# ------------------------------------------------------------------ face shape keys
def face_shapes():
    from bl_ext.blender_org.mpfb.services.faceservice import FaceService
    FaceService.load_targets(base, load_microsoft_visemes=True, load_meta_visemes=False, load_arkit_faceunits=True)
    FaceService.interpolate_targets(base)
    keys = [k.name for k in base.data.shape_keys.key_blocks]
    print("SHAPEKEYS", len(keys), keys[:70])
if not LINEUP and P.get("face_shapes", True): step("face shape keys", face_shapes)


def set_keys(values):
    """values: {shape key name: weight} on the body and on every child that carries the same key."""
    for o in [o for o in bpy.context.scene.objects if o.type == "MESH" and o.data.shape_keys]:
        for k in o.data.shape_keys.key_blocks:
            if k.name != "Basis": k.value = values.get(k.name, 0.0)


def relax_arms(deg):
    """Swing both arms down from the A-pose in the frontal plane (for the sheet; the rest pose stays the A-pose)."""
    from mathutils import Matrix
    for side, sgn in ((".L", 1), (".R", -1)):
        pb = arm.pose.bones.get("upperarm01" + side) or arm.pose.bones.get("shoulder01" + side)
        head = arm.matrix_world @ pb.head
        for sign in (1, -1):
            R = Matrix.Translation(head) @ Matrix.Rotation(math.radians(deg) * sign * sgn, 4, "Y") @ Matrix.Translation(-head)
            old = pb.matrix.copy(); pb.matrix = arm.matrix_world.inverted() @ R @ arm.matrix_world @ old
            bpy.context.view_layer.update()
            hand = arm.pose.bones["wrist" + side]; z_new = (arm.matrix_world @ hand.head).z
            pb.matrix = old; bpy.context.view_layer.update(); z_old = (arm.matrix_world @ hand.head).z
            if z_new < z_old:
                pb.matrix = arm.matrix_world.inverted() @ R @ arm.matrix_world @ old; bpy.context.view_layer.update(); break
if not LINEUP and arm and P.get("relax_arms"): step("relax arms", lambda: relax_arms(P["relax_arms"]))

# ------------------------------------------------------------------ finish
for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
    if o.name not in ("Human.hair", "Human.pocket", "Human.glassbar") and not o.name.startswith("Human.button") and not any(m.type == "SUBSURF" for m in o.modifiers):
        m = o.modifiers.new("subdiv", "SUBSURF"); m.levels = 1; m.render_levels = 1
    for poly in o.data.polygons: poly.use_smooth = True
if arm and P.get("head_scale", 1.0) != 1.0:
    arm.data.pose_position = "POSE"
    pb = arm.pose.bones["head"]; pb.scale = (P["head_scale"],) * 3
    arm.update_tag(); base.update_tag()
bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
print("OBJECTS", [(o.name, len(o.data.vertices)) for o in bpy.context.scene.objects if o.type == "MESH"])

dg = bpy.context.evaluated_depsgraph_get()
def world_z(o):
    e = o.evaluated_get(dg); m = e.to_mesh(); zs = [(e.matrix_world @ v.co).z for v in m.vertices]; e.to_mesh_clear(); return zs
allz = [z for o in bpy.context.scene.objects if o.type == "MESH" for z in world_z(o)]
zmin, zmax = min(allz), max(allz); H = zmax - zmin
head_z = (arm.matrix_world @ arm.pose.bones["head"].head).z if arm else zmin + H * 0.87
print(f"MEASURE height {H:.3f} m, head bone z {head_z:.3f}, top {zmax:.3f}")

sc = bpy.context.scene
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
try: sc.view_settings.view_transform = P.get("view_transform", "Standard")
except TypeError: pass
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.35
def light(name, loc, energy, size=3.0):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.size = size
    o = bpy.data.objects.new(name, d); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, zmin + H * 0.6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
light("key", (-2.0 * H, -2.8 * H, zmin + 1.3 * H), 120 * H * H); light("fill", (2.6 * H, -2.4 * H, zmin + 0.9 * H), 60 * H * H)
light("rim", (0, 2.8 * H, zmin + 1.6 * H), 90 * H * H)
cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.lens = 85; cd.sensor_fit = "VERTICAL"
def shoot(name, yaw_deg, target_z, frame_h, aspect=1.5):
    sc.render.resolution_x, sc.render.resolution_y = SIZE, int(SIZE * aspect)
    dist = frame_h / (2 * math.tan(cd.angle_y / 2)); a = math.radians(yaw_deg)
    cam.location = (math.sin(a) * dist, -math.cos(a) * dist, target_z)
    cam.rotation_euler = (math.radians(90), 0, a)
    sc.render.filepath = str(OUT / f"{name}.png"); bpy.ops.render.render(write_still=True)
mid = zmin + H / 2
hg = base.vertex_groups.get("head"); hs = P.get("head_scale", 1.0)
hz = [(base.matrix_world @ v.co).z for v in base.data.vertices if hg and any(g.group == hg.index and g.weight > 0.6 for g in v.groups)]
chin = head_z + (min(hz) - head_z) * hs if hz else head_z - 0.03 * H; hc = (zmax + chin) / 2; hh = (zmax - chin) * 1.25
print(f"HEAD chin z {chin:.3f}, head height incl. hair {zmax - chin:.3f}, heads tall {H / (zmax - chin):.2f}")
VIEWS = {"body_front": (0, mid, H * 1.08, 1.5), "body_34": (40, mid, H * 1.08, 1.5), "body_side": (90, mid, H * 1.08, 1.5),
         "body_back": (180, mid, H * 1.08, 1.5), "head_front": (0, hc, hh, 1.0), "head_34": (40, hc, hh, 1.0),
         "head_side": (90, hc, hh, 1.0), "head_34r": (-40, hc, hh, 1.0), "head_sider": (-90, hc, hh, 1.0), "head_back": (180, hc, hh, 1.0)}
if LINEUP:
    kind, view, names = LINEUP.split(":"); typ = {"hair": "Hair", "eyebrows": "Eyebrows"}.get(kind, "Clothes")
    for n in names.split(","):
        try:
            HumanService.add_mhclo_asset(mhclo(kind, n), base, asset_type=typ, subdiv_levels=1)
            if view == "body": shoot(f"lu_{n}", 0, mid, H * 1.08)
            else: shoot(f"lu_{n}", 30, hc, hh, 1.0)
            for o in [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.endswith("." + n)]:
                bpy.data.objects.remove(o, do_unlink=True)
            print("LINEUP ok", n, flush=True)
        except Exception:
            print("LINEUP FAIL", n, traceback.format_exc()[-500:], flush=True)
else:
    for s in SHOTS:
        shoot(s, *VIEWS[s])
    for name, vals in P.get("expr_tests", {}).items():
        set_keys(vals); bpy.context.view_layer.update(); shoot("expr_" + name, *VIEWS["head_front"]); set_keys({})
if SAVE:
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=str(Path(SAVE).resolve()))
print("DONE", OUT)
