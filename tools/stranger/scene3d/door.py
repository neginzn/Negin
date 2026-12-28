"""House door seen from inside a dark hallway (Akron film).
usage: python door.py front|back open|closed OUT.jpg WIDTH SAMPLES            (still)
       python door.py back open OUTDIR/ WIDTH SAMPLES FIRST LAST STEP          (camera walks to the open door, 10 fps, 40 frames)"""
import bpy, sys, math, random
from mathutils import Vector
side, state, out = sys.argv[1:4]; WID, SMP = map(int, sys.argv[4:6]); mv = list(map(int, sys.argv[6:9])); op = state == 'open'; random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, col, rough=.6, metal=0, noise=0, scale=8, bump=0, emit=0, stretch=(1, 1, 1)):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    if noise or bump:
        c = t.nodes.new('ShaderNodeTexCoord'); p = t.nodes.new('ShaderNodeMapping'); p.inputs['Scale'].default_value = stretch; z = t.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = scale; z.inputs['Detail'].default_value = 9; t.links.new(c.outputs['Object'], p.inputs['Vector']); t.links.new(p.outputs[0], z.inputs['Vector'])
        r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .68; r.color_ramp.elements[0].color = (*[x * (1 - noise) for x in col], 1); r.color_ramp.elements[1].color = (*col, 1); t.links.new(z.outputs['Fac'], r.inputs['Fac']); t.links.new(r.outputs['Color'], b.inputs['Base Color'])
        if bump: u = t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .01; t.links.new(z.outputs['Fac'], u.inputs['Height']); t.links.new(u.outputs['Normal'], b.inputs['Normal'])
    return m
def box(loc, dim, m, par=None, bev=.004, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = dim; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bev: q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = 2
    if par: o.parent = par
    return o
def cyl(loc, r, d, m, par=None, rot=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=40); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.parent = par; return o
wall = mat('wall', (.34, .33, .27) if side == 'front' else (.36, .40, .38), .9, noise=.45, scale=2.2, bump=.25); trim = mat('trim', (.55, .52, .46), .5, noise=.35, scale=6, bump=.1); dcol = mat('door', (.62, .60, .54) if side == 'front' else (.20, .29, .33), .45, noise=.4, scale=5, bump=.15, stretch=(6, 1, 1)); brass = mat('brass', (.75, .55, .25), .28, 1); steel = mat('steel', (.6, .6, .62), .3, 1); dark = mat('dark', (.01, .01, .012), .9)
W2, HT = .46, 2.06
for x0, x1 in ((-3, -W2 - .0), (W2, 3)): box(((x0 + x1) / 2, .07, 1.35), (x1 - x0, .14, 2.7), wall, bev=0)
box((0, .07, (HT + 2.7) / 2), (2 * W2, .14, 2.7 - HT), wall, bev=0)
for s in (-1, 1): box((s * (W2 + .05), -.012, HT / 2 + .02), (.10, .035, HT + .04), trim); box((s * (W2 + 1.33), -.012, .07), (2.45, .03, .14), trim); box((s * 1.45, -2.4, 1.35), (.1, 4.9, 2.7), wall, bev=0); box((s * 1.39, -2.4, .07), (.03, 4.8, .14), trim)
box((0, -.012, HT + .07), (2 * W2 + .24, .04, .12), trim); box((0, -2.4, 2.75), (3.2, 5.2, .1), wall, bev=0)
wood = [mat(f'w{i}', (.16 + .03 * i, .085 + .015 * i, .045 + .008 * i), .32, noise=.5, scale=5, bump=.15, stretch=(9, .6, 1)) for i in range(4)]
for i in range(22): box((-1.4 + i * .133, -2.4, -.012), (.130, 5.0, .024), random.choice(wood), bev=.002)
# outside: porch boards, railing, posts, pale misty morning
porch = mat('porch', (.25, .25, .25), .8, noise=.4, scale=6)
for i in range(16): box((0, .2 + i * .115, -.03), (4, .11, .03), porch, bev=.002)
for x in [-2 + .16 * i for i in range(26)]: box((x, 2.0, .45), (.035, .035, .8), trim)
box((0, 2.0, .88), (4.2, .07, .06), trim); box((0, 2.0, .1), (4.2, .06, .05), trim); box((.72, 2.0, 1.3), (.12, .12, 2.6), trim)
sky = mat('sky', (.55, .70, .86), 1, emit=1.15 if op else .5); box((0, 14, 4), (40, .1, 16), sky, bev=0); box((0, 9, -.3), (40, 14, .1), mat('grass', (.07, .09, .05), 1, noise=.5, scale=3), bev=0)
def tree(x, y, h, g):
    m = mat('bark', (g * .82, g * .95, g * 1.1), 1, emit=.8)   # pale = far away in the mist
    def br(p, d, L, r, n):
        q = p + d * L; bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r * .66, depth=L * 1.04, location=(p + q) / 2, rotation=d.to_track_quat('Z', 'Y').to_euler(), vertices=12); bpy.context.object.data.materials.append(m)
        if n: [br(q, (d + Vector((random.uniform(-.55, .55), random.uniform(-.2, .2), random.uniform(-.05, .35)))).normalized(), L * random.uniform(.66, .85), r * .64, n - 1) for _ in range(2 if n > 3 else 3)]
    br(Vector((x, y, -.3)), Vector((.03, 0, 1)), h, .10, 5)
tree(-.75, 8.5, 1.2, .20); tree(.35, 12, 1.5, .36); tree(-2.2, 11, 1.4, .30)
# the door itself: six raised panels, knob, bolt; hinged at the left
hinge = bpy.data.objects.new('hinge', None); sc.collection.objects.link(hinge); hinge.location = (-W2 + .004, .05, 0); w = 2 * W2 - .008; box((w / 2, 0, HT / 2), (w, .042, HT - .012), dcol, hinge)
for z, h in ((.42, .52), (1.10, .56), (1.72, .36)):
    for x in (.27, .73): box((w * x, -.022, z), (w * .36, .012, h), dcol, hinge, .006); box((w * x, -.030, z), (w * .28, .012, h - .09), dcol, hinge, .010)
cyl((w - .07, -.045, .98), .012, .06, brass, hinge); bpy.ops.mesh.primitive_uv_sphere_add(radius=.031, location=(w - .07, -.085, .98), segments=40, ring_count=24); k = bpy.context.object; k.data.materials.append(brass); bpy.ops.object.shade_smooth(); k.parent = hinge; cyl((w - .07, -.024, .98), .034, .008, brass, hinge)
cyl((w - .07, -.026, 1.16), .030, .012, brass, hinge); box((w - .07, -.040, 1.16), (.012, .018, .042) if op else (.042, .018, .012), brass, hinge, .003)
box((w - .02, -.028, 1.36), (.11, .012, .038), steel, hinge); 
if not op: box((W2 + .03, -.034, 1.36), (.05, .016, .05), steel); cyl((W2 - .03, -.040, 1.36), .008, .12, steel, rot=(0, math.pi / 2, 0))
box((1.0, -.02, 1.5), (.42, .025, .55), dark); box((1.0, -.036, 1.5), (.34, .006, .46), mat('pic', (.3, .27, .2), .3, noise=.7, scale=3), bev=0)
def light(kind, loc, tgt, e, col, size=.4):
    d = bpy.data.lights.new('l', kind); d.energy = e; d.color = col; o = bpy.data.objects.new('l', d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if kind == 'AREA': d.size = size
    if kind == 'SPOT': d.spot_size = 1.0; d.spot_blend = .9; d.shadow_soft_size = .06
    return o
if op: light('AREA', (.35, 3.0, 2.6), (.1, -1.2, 0), 520, (.72, .85, 1), .7); light('AREA', (1.2, -2.6, 2.5), (-.4, 0, 1), 16, (.55, .68, 1), 1.2); light('AREA', (0, 1.6, 1.9), (0, 0, .9), 60, (.7, .85, 1), 1.0)
else: light('SPOT', (.9, -2.4, 1.9), (.12, 0, 1.12), 95, (1, .86, .66)); light('AREA', (0, -3, 2.4), (0, 0, 1), 7, (.6, .7, 1), 1.5)
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs['Color'].default_value = (.5, .65, .85, 1); wd.node_tree.nodes['Background'].inputs['Strength'].default_value = .25 if op else .03
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = SMP; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 6; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05; sc.render.use_persistent_data = not mv
sc.render.resolution_x = WID; sc.render.resolution_y = WID * 9 // 16; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .1; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
def look(p, t, lens): cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
if mv:
    for f in range(*mv):
        k = f / 39; look((.62 - .30 * k, -4.3 + 1.35 * k, 1.42 - .05 * k), (.0, 0, .98 + .06 * k), 25); hinge.rotation_euler.z = -math.radians(66 + 13 * math.sin(k * 2.4)); sc.render.filepath = f'{out}{f:04d}.jpg'; bpy.ops.render.render(write_still=True)
else:
    hinge.rotation_euler.z = -math.radians(58) if op else 0; look(*(((.55, -3.0, 1.45), (-.02, 0, 1.02), 29) if op else ((.42, -1.75, 1.34), (.10, 0, 1.10), 34))); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
