"""Forensic body scan (hook of the Akron film): a see-through human figure, a scan line runs down it and marks every wound it passes.
usage: python scan.py human_base_meshes_bundle.blend OUTDIR/ WIDTH SAMPLES FIRST LAST STEP   (30 fps, 144 frames; the .blend is Blender Studio's CC0 'Human Base Meshes')"""
import bpy, sys, math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src, out = sys.argv[1:3]; WID, SMP, F0, F1, STEP = map(int, sys.argv[3:8]); N = 144
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; random.seed(11)
with bpy.data.libraries.load(src) as (a, b): b.objects = [n for n in a.objects if n in ('GEO-body_male_realistic',) or n.startswith('GEO-skelet')]
objs = [o for o in b.objects if o and o.type == 'MESH']; [sc.collection.objects.link(o) for o in objs]; bpy.context.view_layer.update()
def box(L): P = [o.matrix_world @ Vector(c) for o in L for c in o.bound_box]; return [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]
body = objs[[o.name for o in objs].index('GEO-body_male_realistic')]; bones = [o for o in objs if o is not body]
def bake(o, M):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(M @ o.matrix_world); me.materials.clear(); n = bpy.data.objects.new(o.name + 'B', me); [setattr(p, 'use_smooth', True) for p in me.polygons]; return n
from mathutils import Matrix
for m in body.modifiers: m.levels = m.render_levels = 2
for o in bones:
    for m in o.modifiers:
        if m.type in ('SUBSURF', 'MULTIRES'): m.levels = m.render_levels = 1
bpy.context.view_layer.update(); lo, hi = box([body]); B = bake(body, Matrix.Translation((-(lo[0] + hi[0]) / 2, 0, -lo[2])))
lo2, hi2 = box(bones); sk = 1.655 / (hi2[2] - lo2[2]); K = [bake(o, Matrix.Translation((0, .012, .02)) @ Matrix.Diagonal((sk * .93, sk, sk, 1)) @ Matrix.Translation((-(lo2[0] + hi2[0]) / 2, -(lo2[1] + hi2[1]) / 2 * 0, -lo2[2]))) for o in bones]
print('body', lo, hi, 'bones', lo2, hi2, len(bones)); [bpy.data.objects.remove(o) for o in objs]; [sc.collection.objects.link(o) for o in [B] + K]
def ghost(n, col, power, edge, base):
    """glows at its edges; brighter where the scan line is; fades out below the hips"""
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N_ = lambda k, **kw: (lambda q: ([setattr(q, a, v) for a, v in kw.items()], q)[1])(t.nodes.new(k)); L = t.links.new
    def math_(op, x, y, z=None, clamp=False):
        q = N_('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((x, y, z)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L(v, q.inputs[i])
        return q.outputs[0]
    g = N_('ShaderNodeNewGeometry'); s = N_('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], s.inputs[0]); z = s.outputs['Z']; w = N_('ShaderNodeLayerWeight'); w.inputs['Blend'].default_value = .5
    f = math_('ADD', math_('MULTIPLY', math_('POWER', w.outputs['Facing'], edge), power), base); v = N_('ShaderNodeValue'); v.name = 'scan'; d = math_('ABSOLUTE', math_('SUBTRACT', z, v.outputs[0]), 0)
    line = math_('POWER', math_('SUBTRACT', 1, math_('DIVIDE', d, .03), clamp=True), 2); trail = math_('MULTIPLY', math_('SUBTRACT', 1, math_('DIVIDE', math_('SUBTRACT', z, v.outputs[0]), .28), clamp=True), math_('GREATER_THAN', z, v.outputs[0]))
    e = math_('MULTIPLY', f, math_('ADD', 1, math_('MULTIPLY', trail, .9))); e = math_('ADD', e, math_('MULTIPLY', line, .30 if n == 'skin' else .45)); e = math_('MULTIPLY', e, math_('MULTIPLY', math_('SUBTRACT', z, .80), 5.0, clamp=True))
    em = N_('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1); L(e, em.inputs['Strength']); tr = N_('ShaderNodeBsdfTransparent'); ad = N_('ShaderNodeAddShader'); L(em.outputs[0], ad.inputs[0]); L(tr.outputs[0], ad.inputs[1]); o = N_('ShaderNodeOutputMaterial'); L(ad.outputs[0], o.inputs['Surface']); return m
skin = ghost('skin', (.10, .36, .80), .62, 2.6, .008); bone = ghost('bone', (.50, .70, .95), .085, 1.4, .014); B.data.materials.append(skin); [o.data.materials.append(bone) for o in K]
# wounds: 33 slits on the skin, found by shooting rays at the front (and some at the side) of the body
bv = BVHTree.FromObject(B, bpy.context.evaluated_depsgraph_get()); red = []; spots = []
def slit(p, n, r):
    m = bpy.data.materials.new('w'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); em = t.nodes.new('ShaderNodeEmission'); em.name = 'e'; em.inputs['Color'].default_value = (1, .012, .02, 1); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(em.outputs[0], o.inputs['Surface'])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=20, ring_count=12); q = bpy.context.object; q.data.materials.append(m); q.location = p + n * .001; q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = n.to_track_quat('Z', 'Y') @ Vector((0, 0, 1)).rotation_difference(Vector((0, 0, 1))); q.rotation_quaternion = n.to_track_quat('Z', 'Y').to_matrix().to_4x4().__matmul__(Matrix.Rotation(r, 4, 'Z')).to_quaternion(); return q
tries = 0
while len(spots) < 33 and tries < 5000:
    tries += 1; arm = random.random() < .26; x = random.choice((-1, 1)) * random.uniform(.19, .36) if arm else random.uniform(-.16, .16); z = random.uniform(.93, 1.36) if not arm else random.uniform(.85, 1.35)
    if len(spots) < 4: x, z = random.uniform(-.05, .05), random.uniform(1.37, 1.45)
    p, n, _, _ = bv.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))
    if p is None or n.y > -.25 or any((p - s[0]).length < .043 for s in spots): continue
    spots.append((p, n))
spots.sort(key=lambda s: -s[0].z); W = [slit(p, n, random.uniform(-1.1, 1.1)) for p, n in spots]; print('wounds', len(W))
T0, T1 = 0, 84; ztop, zbot = 1.62, .84; scan = lambda f: ztop + (zbot - ztop) * min(1, max(0, (f - T0) / (T1 - T0))); born = [T0 + (ztop - p.z) / (ztop - zbot) * (T1 - T0) for p, n in spots]; print('BORN', [round(b_ / 30, 3) for b_ in born])
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = SMP; cy.use_denoising = False; cy.max_bounces = 1; cy.transparent_max_bounces = 40; cy.use_adaptive_sampling = False; sc.render.use_persistent_data = True
sc.render.resolution_x = WID; sc.render.resolution_y = WID * 9 // 16; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 96
for f in range(F0, F1, STEP):
    k = f / (N - 1); k = k * k * (3 - 2 * k) * .6 + k * .4; a_ = math.radians(-38 + 62 * k); r = 1.55 + .42 * k; t = Vector((0, 0, 1.40 - .11 * k)); cam.location = t + Vector((math.sin(a_) * r, -math.cos(a_) * r, .10 - .02 * k)); cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.shift_x = .19
    skin.node_tree.nodes['scan'].outputs[0].default_value = bone.node_tree.nodes['scan'].outputs[0].default_value = scan(f) if f < T1 + 4 else -1
    for q, b_ in zip(W, born):
        g = f - b_; s = 0.0001 if g < 0 else (1 + .9 * math.exp(-g / 2.5)); q.scale = (.0034 * s, .0175 * s, .0030 * s); q.data.materials[0].node_tree.nodes['e'].inputs['Strength'].default_value = 1.1 + 5 * math.exp(-max(g, 0) / 4)
    sc.render.filepath = f'{out}{f:04d}.jpg'; bpy.ops.render.render(write_still=True)
