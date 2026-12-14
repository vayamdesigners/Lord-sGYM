"""Rig the Tripo T-pose man and give him poses, headless (bpy 5.3).
Input:  male T-pose GLB (Y-up glTF; in Blender: Z up, facing -Y, his left at +X), 1.75 m.
Output: skinned GLB with one animation clip per pose (two identical keys each), bind pose = T-pose.
Run:    blender -b -P rig-man.py -- <in.glb> <out.glb> <report.json>
        (or python rig-man.py ... with the bpy wheel from PyPI)
Poses:  relaxed, double_biceps, hands_on_hips. Edit pose_* below; joints are measured from the mesh, not hard-coded.
"""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector, Matrix

inp, out, rep_path = sys.argv[-3:]
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=inp)
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')
mesh.name = "LordsMan"
bpy.context.view_layer.update()
V = np.array([tuple(mesh.matrix_world @ v.co) for v in mesh.data.vertices])
H = V[:, 2].max()
rep = {"H": round(float(H), 3), "verts": len(V)}

def slab(axis, lo, hi, mask=None):
    m = (V[:, axis] >= lo) & (V[:, axis] < hi)
    if mask is not None: m &= mask
    return V[m]

# ---------------- arms (along +-X) ----------------
upper = V[:, 2] > 0.62 * H
J = {}
chest_band = V[(np.abs(V[:, 2] - 0.72 * H) < 0.02) & (np.abs(V[:, 0]) < 0.2)]
cx0 = 0.5 * (chest_band[:, 0].min() + chest_band[:, 0].max())
starts = {}
for s in (1, -1):
    sx = s * (V[:, 0] - cx0)
    for t in np.arange(0.08, 0.40, 0.005):
        S = V[(sx >= t) & (sx < t + 0.006) & upper]
        if len(S) > 8 and np.ptp(S[:, 2]) < 0.16: starts[s] = t; break
sh_half = 0.5 * (starts[1] + starts[-1])
rep['shoulder_half_width'] = round(float(sh_half), 3)
for s, side in ((1, 'L'), (-1, 'R')):
    sx = s * (V[:, 0] - cx0)
    arm_start = sh_half
    tip = sx[upper].max()
    def axis_at(t, w=0.012):
        S = V[(np.abs(sx - t) < w) & upper]
        return S[:, 1].mean(), S[:, 2].mean(), S
    sh_x = arm_start
    _, sh_z, _ = axis_at(arm_start + 0.05)
    sh_y, _, _ = axis_at(arm_start + 0.03)
    L = tip - sh_x
    el_t, wr_t = sh_x + 0.423 * L, sh_x + 0.755 * L
    # refine the wrist: thinnest cross-section near the proportional estimate
    best, best_t = 1e9, wr_t
    for t in np.arange(wr_t - 0.05, wr_t + 0.04, 0.004):
        _, _, S = axis_at(t, 0.004)
        if len(S) > 6:
            a = np.ptp(S[:, 1]) * np.ptp(S[:, 2])
            if a < best: best, best_t = a, t
    wr_t = best_t
    ey, ez, _ = axis_at(el_t); wy, wz, _ = axis_at(wr_t); hy, hz, _ = axis_at(tip - 0.03)
    J['shoulder.' + side] = Vector((cx0 + s * sh_x, sh_y, sh_z))
    J['elbow.' + side] = Vector((cx0 + s * el_t, ey, ez))
    J['wrist.' + side] = Vector((cx0 + s * wr_t, wy, wz))
    J['tip.' + side] = Vector((cx0 + s * (tip - 0.005), hy, hz))
    kn_t = wr_t + 0.62 * (tip - wr_t); ky, kz, _ = axis_at(kn_t)
    J['knuckle.' + side] = Vector((cx0 + s * kn_t, ky, kz))
    TH = V[(sx > wr_t + 0.01) & (sx < kn_t + 0.012) & (V[:, 1] < ky - 0.04) & upper]
    ti = TH[np.argmin(TH[:, 1])]
    J['thumb_tip.' + side] = Vector((ti[0], ti[1] + 0.008, ti[2]))
    J['thumb_base.' + side] = Vector((cx0 + s * (wr_t + 0.03), ky - 0.028, kz - 0.006))
    rep['thumb_' + side] = len(TH)
    rep['arm_' + side] = {"start": round(float(arm_start), 3), "tip": round(float(tip), 3)}

# ---------------- legs ----------------
centre = np.abs(V[:, 0]) < 0.012
crotch = V[centre & (V[:, 2] > 0.5 * H) & (V[:, 2] < 0.62 * H), 2].min()
rep['crotch'] = round(float(crotch), 3)
def leg_centroid(z, s, w=0.015):
    S = V[(np.abs(V[:, 2] - z) < w) & (s * V[:, 0] > 0.01) & (np.abs(V[:, 0]) < 0.3)]
    return S.mean(0)
pel = V[(np.abs(V[:, 2] - (crotch + 0.08)) < 0.02) & (np.abs(V[:, 0]) < 0.15)]
pel_y = pel[:, 1].mean()
for s, side in ((1, 'L'), (-1, 'R')):
    c_hip = leg_centroid(crotch - 0.08, s)
    J['hip.' + side] = Vector((c_hip[0], pel_y, crotch + 0.055))
    ck = leg_centroid(0.285 * H, s); J['knee.' + side] = Vector((ck[0], ck[1] - 0.01, 0.285 * H))
    ca = leg_centroid(0.06 * H, s, 0.012)
    J['ankle.' + side] = Vector((ca[0], ca[1] + 0.02, 0.055 * H))
    foot = V[(V[:, 2] < 0.05) & (s * V[:, 0] > 0.01) & (np.abs(V[:, 0]) < 0.3)]
    toe_y = foot[:, 1].min()
    J['ball.' + side] = Vector((ca[0], toe_y + 0.06, 0.025))
    J['toe.' + side] = Vector((ca[0], toe_y + 0.005, 0.02))

# ---------------- spine ----------------
def torso_y(z):
    S = V[(np.abs(V[:, 2] - z) < 0.015) & (np.abs(V[:, 0]) < 0.1)]
    return 0.5 * (S[:, 1].min() + S[:, 1].max())
shz = 0.5 * (J['shoulder.L'].z + J['shoulder.R'].z)
J['pelvis'] = Vector((cx0, pel_y, crotch + 0.09))
J['spine1'] = Vector((cx0, torso_y(0.62 * H), 0.62 * H))
J['chest'] = Vector((cx0, torso_y(0.71 * H), 0.71 * H))
J['neck'] = Vector((cx0, torso_y(shz + 0.02) + 0.01, shz + 0.02))
J['head'] = Vector((cx0, torso_y(0.885 * H) + 0.01, 0.885 * H))
J['head_top'] = Vector((cx0, J['head'].y, H))
wb = V[(np.abs(V[:, 2] - 1.08) < 0.01) & (np.abs(V[:, 0] - cx0) < 0.3)]
waist_half = float(np.abs(wb[:, 0] - cx0).max()); waist_y = float(0.5 * (wb[:, 1].min() + wb[:, 1].max()))
rep['waist_half'] = round(waist_half, 3)
rep['joints'] = {k: [round(c, 3) for c in v] for k, v in J.items()}

# ---------------- armature ----------------
arm_data = bpy.data.armatures.new("LordsRig"); rig = bpy.data.objects.new("LordsRig", arm_data)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm_data.edit_bones
def bone(name, head, tail, parent=None, connect=False):
    b = eb.new(name); b.head = head; b.tail = tail
    if parent: b.parent = eb[parent]; b.use_connect = connect
    return b
bone('hips', J['pelvis'], J['spine1'])
bone('spine', J['spine1'], J['chest'], 'hips', True)
bone('chest', J['chest'], J['neck'], 'spine', True)
bone('neck', J['neck'], J['head'], 'chest', True)
bone('head', J['head'], J['head_top'], 'neck', True)
for side, s in (('L', 1), ('R', -1)):
    bone('clavicle.' + side, J['neck'] + Vector((s * 0.025, 0.0, -0.025)), J['shoulder.' + side], 'chest')
    bone('upper_arm.' + side, J['shoulder.' + side], J['elbow.' + side], 'clavicle.' + side, True)
    bone('forearm.' + side, J['elbow.' + side], J['wrist.' + side], 'upper_arm.' + side, True)
    bone('hand.' + side, J['wrist.' + side], J['knuckle.' + side], 'forearm.' + side, True)
    mid = J['knuckle.' + side].lerp(J['tip.' + side], 0.5)
    bone('fingers.' + side, J['knuckle.' + side], mid, 'hand.' + side, True)
    bone('fingertips.' + side, mid, J['tip.' + side], 'fingers.' + side, True)
    bone('thumb.' + side, J['thumb_base.' + side], J['thumb_tip.' + side], 'hand.' + side)
    bone('thigh.' + side, J['hip.' + side], J['knee.' + side], 'hips')
    bone('shin.' + side, J['knee.' + side], J['ankle.' + side], 'thigh.' + side, True)
    bone('foot.' + side, J['ankle.' + side], J['ball.' + side], 'shin.' + side, True)
    bone('toe.' + side, J['ball.' + side], J['toe.' + side], 'foot.' + side, True)
# consistent rolls so the twist axis is sane
for b in eb:
    b.align_roll(Vector((0, -1, 0)) if abs(b.vector.normalized().z) > 0.7 else Vector((0, 0, 1)))
bpy.ops.object.mode_set(mode='OBJECT')

# ---------------- skin: heat weights on a watertight proxy, transferred to the real mesh ----------------
def only(o):
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
proxy = mesh.copy(); proxy.data = mesh.data.copy(); proxy.name = "WeightProxy"
bpy.context.scene.collection.objects.link(proxy)
for m in list(proxy.data.materials): pass
only(proxy)
proxy.data.remesh_voxel_size = 0.009
proxy.data.use_remesh_fix_poles = True
bpy.ops.object.voxel_remesh()
rep['proxy_faces'] = len(proxy.data.polygons)
for x in bpy.context.selected_objects: x.select_set(False)
proxy.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
rep['proxy_unweighted'] = sum(1 for v in proxy.data.vertices if sum(g.weight for g in v.groups) < 1e-3)
# smooth on the connected proxy; the real mesh is split along UV seams and must receive weights purely by position
only(proxy)
bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
bpy.ops.object.vertex_group_smooth(group_select_mode='ALL', factor=0.5, repeat=2, expand=0.0)
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
bpy.ops.object.mode_set(mode='OBJECT')
# real mesh: same vertex groups, filled from the proxy (nearest face, interpolated)
only(mesh)
for b in rig.data.bones: mesh.vertex_groups.new(name=b.name)
dt = mesh.modifiers.new("weights", 'DATA_TRANSFER')
dt.object = proxy; dt.use_vert_data = True; dt.data_types_verts = {'VGROUP_WEIGHTS'}
dt.vert_mapping = 'POLYINTERP_NEAREST'; dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
bpy.ops.object.modifier_apply(modifier=dt.name)
mesh.parent = rig
am = mesh.modifiers.new("Armature", 'ARMATURE'); am.object = rig
bpy.data.objects.remove(proxy, do_unlink=True)
only(mesh)
bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
bpy.ops.object.vertex_group_limit_total(limit=4)
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
bpy.ops.object.mode_set(mode='OBJECT')
unweighted = sum(1 for v in mesh.data.vertices if sum(g.weight for g in v.groups) < 1e-3)
rep['unweighted'] = unweighted
from collections import defaultdict
buckets = defaultdict(list)
for v in mesh.data.vertices: buckets[tuple(round(c, 5) for c in v.co)].append(v)
mismatch = 0
for vs in buckets.values():
    if len(vs) < 2: continue
    ref = {g.group: g.weight for g in vs[0].groups}
    for v in vs[1:]:
        cur = {g.group: g.weight for g in v.groups}
        if cur.keys() != ref.keys() or any(abs(cur[k] - ref[k]) > 1e-4 for k in ref):
            mismatch += 1
            for g in list(v.groups): mesh.vertex_groups[g.group].remove([v.index])
            for k, w in ref.items(): mesh.vertex_groups[k].add([v.index], w, 'REPLACE')
rep['seam_weight_fixes'] = mismatch
if unweighted:
    names = [b.name for b in rig.data.bones]
    for v in mesh.data.vertices:
        if sum(g.weight for g in v.groups) < 1e-3:
            p = mesh.matrix_world @ v.co
            best = min(names, key=lambda n: (p - (rig.matrix_world @ ((rig.data.bones[n].head_local + rig.data.bones[n].tail_local) / 2))).length)
            mesh.vertex_groups[best].add([v.index], 1.0, 'REPLACE')

# ---------------- poses ----------------
M = rig.matrix_world
def pb(n): return rig.pose.bones[n]
def world_dir(n): b = pb(n); return ((M @ b.tail) - (M @ b.head)).normalized()
def rotate_world(n, q):
    b = pb(n); mw = M @ b.matrix; head = mw.translation.copy()
    b.matrix = M.inverted() @ (Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-head) @ mw)
    bpy.context.view_layer.update()
def aim(n, target_dir):
    rotate_world(n, world_dir(n).rotation_difference(Vector(target_dir).normalized()))
def reset():
    for b in rig.pose.bones: b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
def nrm(x, y, z): return Vector((x, y, z)).normalized()
FWD = Vector((0, -1, 0))

from mathutils import Quaternion
def two_bone(S, a, b, T, pole):
    d = T - S; dist = min(d.length, a + b - 1e-4); dn = d.normalized()
    cosA = (a * a + dist * dist - b * b) / (2 * a * dist)
    perp = (pole - S); perp = (perp - dn * perp.dot(dn)).normalized()
    return S + a * (dn * cosA + perp * math.sqrt(max(0.0, 1 - cosA * cosA)))
SIDES = ((1, 'L'), (-1, 'R'))
def palm_now(n):
    b = pb(n); R = b.matrix.to_3x3() @ b.bone.matrix_local.to_3x3().inverted()
    return (M.to_3x3() @ R @ Vector((0, 0, -1))).normalized()
def twist_to(n, palm_target, max_deg=75):
    d = world_dir(n); a = palm_now(n); t = Vector(palm_target).normalized()
    a = (a - d * a.dot(d)); t = (t - d * t.dot(d))
    if a.length < 1e-4 or t.length < 1e-4: return 0
    a.normalize(); t.normalize()
    ang = math.atan2(d.dot(a.cross(t)), a.dot(t))
    lim = math.radians(max_deg); ang = max(-lim, min(lim, ang))
    rotate_world(n, Quaternion(d, ang)); return math.degrees(ang)
def curl(deg, sides=('L', 'R')):
    # rest frame (T-pose, palm down): fingers roll toward -Z about the world Y axis; split over two joints
    for s_, side in SIDES:
        if side not in sides: continue
        rotate_world('fingers.' + side, Quaternion(Vector((0, 1, 0)), math.radians(s_ * deg * 0.70)))
        rotate_world('fingertips.' + side, Quaternion(Vector((0, 1, 0)), math.radians(s_ * deg * 0.40)))
        rotate_world('thumb.' + side, Quaternion(Vector((1, 0, 0)), math.radians(22 * min(1.0, deg / 120.0))))
def arm_ik(side, s, T, pole):
    S = M @ pb('upper_arm.' + side).head
    a = (M @ pb('upper_arm.' + side).tail - S).length
    b = (M @ pb('forearm.' + side).tail - M @ pb('forearm.' + side).head).length
    E = two_bone(S, a, b, T, pole)
    aim('upper_arm.' + side, E - S)
    aim('forearm.' + side, T - (M @ pb('forearm.' + side).head))
def flex(side, s):
    aim('clavicle.' + side, nrm(s, 0.0, 0.10))
    aim('upper_arm.' + side, nrm(s, -0.16, 0.12))
    aim('forearm.' + side, nrm(-s * 0.62, -0.18, 1.0))
    aim('hand.' + side, nrm(-s * 0.85, -0.15, 0.5))
    twist_to('forearm.' + side, Vector((-s * 0.5, -0.85, 0.0)), 45)
    twist_to('hand.' + side, Vector((-s * 0.9, -0.4, 0.0)), 85)
def on_hip(side, s):
    aim('clavicle.' + side, nrm(s, 0.05, -0.05))
    S = M @ pb('upper_arm.' + side).head
    T = Vector((cx0 + s * (waist_half + 0.055), waist_y + 0.035, 1.12))
    arm_ik(side, s, T, S + Vector((s * 1.0, 0.45, -0.25)))
    aim('hand.' + side, nrm(-s * 0.18, -0.50, -0.85))
    twist_to('hand.' + side, Vector((-s, 0.0, 0.0)), 80)
def hang(side, s, spread=12, bend=14):
    aim('clavicle.' + side, nrm(s, 0.02, -0.12))
    u = nrm(s * math.sin(math.radians(spread)), -0.04, -math.cos(math.radians(spread)))
    aim('upper_arm.' + side, u)
    aim('forearm.' + side, (u * math.cos(math.radians(bend)) + FWD * math.sin(math.radians(bend))).normalized())
    aim('hand.' + side, (world_dir('forearm.' + side) + Vector((-s * 0.06, -0.03, 0))).normalized())
    twist_to('hand.' + side, Vector((-s, 0.15, 0)), 60)

def pose_relaxed():
    curl(22)
    rotate_world('hips', Quaternion(Vector((0, 1, 0)), math.radians(1.5)))
    for s, side in SIDES: hang(side, s)

def pose_double_biceps():
    curl(120)
    rotate_world('chest', Quaternion(Vector((1, 0, 0)), math.radians(-4)))
    for s, side in SIDES: flex(side, s)

def pose_hands_on_hips():
    curl(38)
    rotate_world('chest', Quaternion(Vector((1, 0, 0)), math.radians(-3)))
    for s, side in SIDES: on_hip(side, s)

POSES = [("relaxed", pose_relaxed), ("double_biceps", pose_double_biceps), ("hands_on_hips", pose_hands_on_hips)]
rig.animation_data_create()
for name, fn in POSES:
    reset(); fn()
    act = bpy.data.actions.new(name); act.use_fake_user = True
    rig.animation_data.action = act
    for b in rig.pose.bones:
        b.rotation_mode = 'QUATERNION'
        for f in (1, 2):
            b.keyframe_insert('rotation_quaternion', frame=f); b.keyframe_insert('location', frame=f)
    # record where the hands ended up, to check for body intersections later
    rep['pose_' + name] = {side: [round(c, 3) for c in (M @ pb('hand.' + side).head)] for side in ('L', 'R')}
reset()
rig.animation_data.action = bpy.data.actions['relaxed']
bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 2

bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=True, export_animation_mode='ACTIONS',
                          export_skins=True, export_yup=True, export_apply=False, export_force_sampling=True,
                          export_image_format='WEBP', export_texcoords=True, export_normals=True, export_def_bones=False)
json.dump(rep, open(rep_path, 'w'), indent=1)
print("DONE", json.dumps({k: rep[k] for k in ('H', 'verts', 'unweighted', 'crotch')}))
