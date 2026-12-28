"""3D bedroom scene for the Akron film (Blender as a Python module: pip install bpy).
usage: python room.py body|room OUT.png [WIDTH SAMPLES]   or   python room.py body|room OUTDIR/ WIDTH SAMPLES FRAMES (camera move)
No gore on purpose: the body is fully covered by a sheet."""
import os
import bpy, sys, math, random, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
view, out = sys.argv[1:3]; WID = int(sys.argv[3]) if len(sys.argv) > 3 else 960; SMP = int(sys.argv[4]) if len(sys.argv) > 4 else 48; FR = int(sys.argv[5]) if len(sys.argv) > 5 else 0
random.seed(4); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, col, rough=.6, metal=0, noise=0, scale=8, bump=0, emit=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit[0], 1); b.inputs['Emission Strength'].default_value = emit[1]
    if noise or bump:
        c = t.nodes.new('ShaderNodeTexCoord'); z = t.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = scale; z.inputs['Detail'].default_value = 8; t.links.new(c.outputs['Object'], z.inputs['Vector'])
        if noise:
            r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .75; r.color_ramp.elements[0].color = (*[x * (1 - noise) for x in col], 1); r.color_ramp.elements[1].color = (*col, 1); t.links.new(z.outputs['Fac'], r.inputs['Fac']); t.links.new(r.outputs['Color'], b.inputs['Base Color'])
        if bump: u = t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .02; t.links.new(z.outputs['Fac'], u.inputs['Height']); t.links.new(u.outputs['Normal'], b.inputs['Normal'])
    return m
def box(n, loc, dim, m, bev=.01, rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, rot)); o = bpy.context.object; o.name = n; o.scale = dim; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bev: q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = 3
    return o
def smooth(o): bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_smooth(); o.select_set(False)
WOODS = [mat(f'w{i}', (.16 * k, .085 * k, .045 * k), .42, noise=.45, scale=3 + i, bump=.12) for i, k in enumerate((.8, 1, 1.15, .9, 1.05))]
wall = mat('wall', (.36, .37, .33), .9, noise=.18, scale=1.6, bump=.08); trim = mat('trim', (.62, .6, .55), .5); dark = mat('dark', (.07, .045, .03), .4, noise=.3, scale=5)
linen = mat('linen', (.78, .78, .76), .95, bump=.12, scale=90); blanket = mat('blanket', (.10, .16, .24), .95, noise=.3, scale=12, bump=.4); yellow = mat('yellow', (.9, .55, .01), .4); black = mat('black', (.01, .01, .01), .5); rug = mat('rug', (.18, .06, .05), 1, noise=.4, scale=14, bump=.5)
# room: x -2.3..2.3, y -1.9..1.9 ; back wall y=1.9, left wall x=-2.3
y = -2.6
while y < 1.9:
    x = -2.3 - random.random()
    while x < 2.9:
        L = random.uniform(.9, 1.7); box('plank', (x + L / 2, y + .06, -.02), (L - .004, .116, .04), random.choice(WOODS), .002); x += L
    y += .12
box('under', (0, 0, -.06), (7, 7, .02), black, 0)
box('back', (0, 1.96, 1.25), (4.8, .12, 2.5), wall, 0); box('left', (-2.36, 0, 1.25), (.12, 4, 2.5), wall, 0)
box('skirtb', (0, 1.89, .07), (4.6, .03, .14), trim); box('skirtl', (-2.29, 0, .07), (.03, 3.8, .14), trim)
# window in the left wall with blue night light
box('frame', (-2.285, .35, 1.45), (.05, 1.05, 1.25), trim); box('glass', (-2.27, .35, 1.45), (.04, .93, 1.13), mat('night', (.02, .03, .06), .1, emit=((.10, .2, .5), .45)), 0); box('mun', (-2.25, .35, 1.45), (.03, .035, 1.13), trim); box('mun2', (-2.25, .35, 1.45), (.03, .93, .035), trim)
for s in (-1, 1):
    for i in range(6): 
        bpy.ops.mesh.primitive_cylinder_add(radius=.05, depth=1.6, location=(-2.2 + .02 * (i % 2), .35 + s * (.55 + i * .055), 1.42)); o = bpy.context.object; o.data.materials.append(blanket); smooth(o)
# bed: head at the back wall
BX = -1.05; box('headb', (BX, 1.84, .62), (1.6, .07, 1.15), dark, .02); box('base', (BX, .85, .2), (1.5, 1.95, .24), dark, .02); m = box('matt', (BX, .85, .45), (1.45, 1.9, .26), linen, .07)
for i, (px, r) in enumerate(((-1.4, .12), (-.72, -.18))):
    o = box('pil', (px, 1.5, .66), (.62, .4, .15), linen, 0, r); o.modifiers.new('s', 'SUBSURF').levels = 4; o.modifiers['s'].render_levels = 4; d = o.modifiers.new('d', 'DISPLACE'); tx = bpy.data.textures.new('t', 'CLOUDS'); tx.noise_scale = .18; d.texture = tx; d.strength = .05; smooth(o)
def cloth(n, loc, sx, sy, nx, ny, m, rot=0, stiff=8, frames=70):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=nx, y_subdivisions=ny, size=1, location=loc, rotation=(0, 0, rot)); o = bpy.context.object; o.name = n; o.scale = (sx, sy, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for v in o.data.vertices: v.co.z += .02 * math.sin(v.co.x * 9 + v.co.y * 5) + random.uniform(-.004, .004)
    o.data.materials.append(m); c = o.modifiers.new('c', 'CLOTH'); s = c.settings; s.quality = 7; s.mass = .25; s.tension_stiffness = s.compression_stiffness = 12; s.bending_stiffness = .25; s.air_damping = 1.5; c.collision_settings.distance_min = .006; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .004; c.point_cache.frame_end = frames; return o
def collide(o, th=.01): o.modifiers.new('col', 'COLLISION'); o.collision.thickness_outer = th; o.collision.cloth_friction = 25
bed = bpy.data.objects['matt']; collide(bed); base = bpy.data.objects['base']; collide(base)
fl = box('floorcol', (0, 0, -.01), (7, 7, .02), black, 0); fl.hide_render = True; collide(fl)
cl = [cloth('duvet', (BX + .28, .35, .85), 1.75, 1.35, 90, 70, blanket, .28)]
# covered body on the floor, right of the bed
if view == 'body':
    P = []
    def blob(loc, r, sc3): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=32, ring_count=20); o = bpy.context.object; o.scale = sc3; P.append(o)
    def limb(a, b, r1, r2, n=9):
        for i in range(n): k = i / (n - 1); blob([a[j] + (b[j] - a[j]) * k for j in range(3)], r1 + (r2 - r1) * k, (1, 1, 1))
    blob((0, .84, .115), .1, (.85, 1.12, 1.1)); blob((0, .86, .2), .02, (1, 1, 1)); blob((0, .42, .13), .2, (1, .95, .62)); blob((0, .18, .125), .18, (.98, 1.1, .68)); blob((0, -.03, .115), .175, (1, .85, .62)); limb((-.09, -.1, .09), (-.12, -.5, .1), .085, .065); limb((-.12, -.5, .1), (-.13, -.88, .06), .062, .045); limb((.09, -.1, .09), (.17, -.5, .12), .085, .065); limb((.17, -.5, .12), (.15, -.88, .06), .062, .045)
    limb((-.13, -.9, .05), (-.17, -.93, .2), .042, .034, 6); limb((.15, -.9, .05), (.2, -.93, .2), .042, .034, 6); limb((-.24, .5, .09), (-.3, .16, .06), .05, .04); limb((-.3, .16, .06), (-.27, -.14, .05), .04, .035); limb((.24, .5, .09), (.33, .2, .06), .05, .04); limb((.33, .2, .06), (.3, -.1, .05), .04, .035)
    for o in P: o.select_set(True)
    bpy.context.view_layer.objects.active = P[0]; bpy.ops.object.join(); b = bpy.context.object; b.name = 'body'; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); r = b.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .018; bpy.ops.object.modifier_apply(modifier='r'); b.location = (.95, -.2, 0); b.rotation_euler = (0, 0, -.32); collide(b, .008); b.hide_render = True
    cl.append(cloth('sheet', (.95, -.2, .42), 1.12, 2.35, 100, 200, linen, -.32))
# rug, nightstand, lamp, chair
box('stand', (.12, 1.62, .28), (.45, .4, .56), dark, .015); box('drawer', (.12, 1.415, .36), (.38, .02, .18), dark, .008)
bpy.ops.mesh.primitive_cylinder_add(radius=.05, depth=.26, location=(.12, 1.65, .69)); bpy.context.object.data.materials.append(trim); bpy.ops.mesh.primitive_cone_add(radius1=.15, radius2=.1, depth=.2, location=(.12, 1.65, .92)); o = bpy.context.object; o.data.materials.append(mat('shade', (.8, .6, .35), .9, emit=((1, .55, .22), 5))); smooth(o)
box('dress', (1.75, 1.62, .45), (.95, .48, .9), dark, .015)
for i in range(3): box('dr', (1.75, 1.37, .18 + i * .28), (.87, .02, .24), dark, .008)
def tent(n, x, y, r):
    me = bpy.data.meshes.new('t'); w, d, h = .055, .045, .125; me.from_pydata([(-w, -d, 0), (w, -d, 0), (w * .72, 0, h), (-w * .72, 0, h), (-w, d, 0), (w, d, 0)], [], [(0, 1, 2, 3), (3, 2, 5, 4)]); o = bpy.data.objects.new('tent', me); sc.collection.objects.link(o); o.location = (x, y, .004); o.rotation_euler = (0, 0, r); me.materials.append(yellow); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .003
    bpy.ops.object.text_add(); t = bpy.context.object; t.data.body = str(n); t.data.size = .1; t.data.align_x = 'CENTER'; t.data.extrude = .0008; t.data.materials.append(black); t.parent = o; t.location = (0, -d + .006, .022); t.rotation_euler = (math.atan2(h, d), 0, 0)
if view == 'body': [tent(*q) for q in ((1, .1, -.95, .1), (2, 1.72, -.75, .35), (3, .2, .55, -.1), (4, 1.65, .75, .2))]
else: [tent(*q) for q in ((2, 1.0, -.35, .35),)]
def light(kind, loc, tgt, e, col, size=1):
    d = bpy.data.lights.new('l', kind); d.energy = e; d.color = col; o = bpy.data.objects.new('l', d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if kind == 'AREA': d.size = size; o.visible_camera = o.visible_glossy = False
    if kind == 'SPOT': d.spot_size = size; d.spot_blend = .7; d.shadow_soft_size = .08
light('AREA', (-2.1, .35, 1.6), (.8, -.3, 0), 45, (.42, .6, 1), 1.0); light('POINT', (.12, 1.62, .95), (0, 0, 0), 9, (1, .6, .3))
light('SPOT', (2.4, -2.6, 2.1) if view == 'body' else (2.6, -2.4, 2.9), (.9, -.1, .1) if view == 'body' else (-.2, .4, .2), 330 if view == 'body' else 230, (1, .95, .88), .75 if view == 'body' else 1.15)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.03, .045, .08, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
sc.frame_end = 70
for f in range(1, 71): sc.frame_set(f)
dg = bpy.context.evaluated_depsgraph_get()
for o in cl:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n = bpy.data.objects.new(o.name + 'S', me); n.matrix_world = o.matrix_world; sc.collection.objects.link(n); n.modifiers.new('th', 'SOLIDIFY').thickness = .004 if o.name == 'sheet' else .02; n.modifiers.new('s', 'SUBSURF').render_levels = 1; [setattr(p, 'use_smooth', True) for p in me.polygons]; o.hide_render = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cd = cam.data; cd.lens = 30 if view == 'body' else 28
A, B, TA, TB = ((2.55, -2.75, 1.25), (2.05, -2.45, 1.0), (.62, -.05, .28), (.72, -.1, .22)) if view == 'body' else ((2.5, -2.7, 2.9), (1.9, -2.15, 2.45), (-.45, .55, .6), (-.5, .6, .6))
def place(k): k = k * k * (3 - 2 * k); p, t = Vector(A).lerp(Vector(B), k), Vector(TA).lerp(Vector(TB), k); cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = SMP; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 5; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04; sc.render.use_persistent_data = True
sc.render.resolution_x = WID; sc.render.resolution_y = WID * 9 // 16; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .55; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.image_settings.file_format = 'JPEG' if FR else 'PNG'; sc.render.image_settings.quality = 95
SP = {'wall': (-.35, 1.89, 1.25), 'floor': (.45, .35, .01), 'floor2': (-.4, -.75, .01), 'floor3': (.9, .6, .01), 'bed': (-1.0, .75, .68)}; track = []
for i in range(FR or 1):
    place(i / (FR - 1) if FR else 0); bpy.context.view_layer.update(); track.append({k: [round(q, 5) for q in world_to_camera_view(sc, cam, Vector(v))[:2]] for k, v in SP.items()}); sc.render.filepath = f'{out}{i:04d}.jpg' if FR else out; os.environ.get('TRACK') or bpy.ops.render.render(write_still=True)
if FR: json.dump(track, open(out + 'track.json', 'w'))
