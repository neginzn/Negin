"""3D prop stills for the Akron film. usage: python props.py jar|empty|keys|key|card|evidence OUT.png [WIDTH SAMPLES]"""
import bpy, sys, math, random
from mathutils import Vector
view, out = sys.argv[1:3]; WID = int(sys.argv[3]) if len(sys.argv) > 3 else 960; SMP = int(sys.argv[4]) if len(sys.argv) > 4 else 48
random.seed(3); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, col, rough=.5, metal=0, noise=0, scale=6, bump=0, glass=0, stretch=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Transmission Weight'].default_value = glass
    if noise or bump:
        c = t.nodes.new('ShaderNodeTexCoord'); p = t.nodes.new('ShaderNodeMapping'); p.inputs['Scale'].default_value = stretch or (1, 1, 1); z = t.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = scale; z.inputs['Detail'].default_value = 8; t.links.new(c.outputs['Object'], p.inputs['Vector']); t.links.new(p.outputs['Vector'], z.inputs['Vector'])
        if noise: r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .72; r.color_ramp.elements[0].color = (*[x * (1 - noise) for x in col], 1); r.color_ramp.elements[1].color = (*col, 1); t.links.new(z.outputs['Fac'], r.inputs['Fac']); t.links.new(r.outputs['Color'], b.inputs['Base Color'])
        if bump: u = t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .01; t.links.new(z.outputs['Fac'], u.inputs['Height']); t.links.new(u.outputs['Normal'], b.inputs['Normal'])
    return m
def fin(o, m, bev=0): o.data.materials.append(m); (lambda q: (setattr(q, 'width', bev), setattr(q, 'segments', 3)))(o.modifiers.new('b', 'BEVEL')) if bev else 0; return o
def box(loc, dim, m, bev=.004, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = dim; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return fin(o, m, bev)
def cyl(loc, r, d, m, rot=(0, 0, 0), bev=0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=64); o = bpy.context.object; bpy.ops.object.shade_auto_smooth(); return fin(o, m, bev)
def curve(pts, holes, depth, m, bev=.0015):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = depth; c.bevel_depth = bev; c.bevel_resolution = 3
    for P in [pts, *holes]: s = c.splines.new('POLY'); s.points.add(len(P) - 1); [setattr(s.points[i], 'co', (*p, 0, 1)) for i, p in enumerate(P)]; s.use_cyclic_u = True
    o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); c.materials.append(m); return o
def text(s, size, m, parent, loc, rot=(0, 0, 0), align='LEFT'):
    bpy.ops.object.text_add(); t = bpy.context.object; t.data.body = s; t.data.size = size; t.data.align_x = align; t.data.extrude = .0004; t.data.materials.append(m); t.parent = parent; t.location = loc; t.rotation_euler = rot
def light(kind, loc, tgt, e, col, size=1):
    d = bpy.data.lights.new('l', kind); d.energy = e; d.color = col; o = bpy.data.objects.new('l', d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if kind == 'AREA': d.size = size
    if kind == 'SPOT': d.spot_size = size; d.spot_blend = .8; d.shadow_soft_size = .06
steel = mat('steel', (.62, .63, .65), .22, 1, bump=.05, scale=60); brass = mat('brass', (.72, .5, .2), .28, 1, bump=.05, scale=50); black = mat('black', (.012, .012, .013), .4); yellow = mat('yellow', (.9, .55, .01), .4)
if view in ('jar', 'empty'):
    wood = mat('wood', (.21, .115, .06), .45, noise=.45, scale=3, bump=.1, stretch=(6, 6, .7)); inner = mat('inner', (.30, .2, .12), .7, noise=.3, scale=4, stretch=(1, 6, 6)); wall = mat('wall', (.42, .4, .33), .9, noise=.15, scale=2); top = mat('top', (.05, .05, .055), .25, noise=.4, scale=60); white = mat('white', (.75, .74, .7), .35); plate = mat('pl', (.7, .72, .74), .25)
    box((0, .42, 1), (6, .05, 4), wall, 0); box((0, .1, -.02), (6, .66, .05), top, .008); box((0, -.02, -.5), (6, .6, .9), wood, .004)
    w, h, d = .62, .82, .36; z0 = .62; opens = {1: 1.95} if view == 'jar' else {0: 1.7, 1: 2.0, 2: 1.55, 3: 1.85}
    for i in range(4):
        x = (i - 1.5) * (w + .012); g = .018
        for lo, di in (((x - w / 2 + g / 2, .2, z0 + h / 2), (g, d, h)), ((x + w / 2 - g / 2, .2, z0 + h / 2), (g, d, h)), ((x, .2, z0 + g / 2), (w, d, g)), ((x, .2, z0 + h - g / 2), (w, d, g)), ((x, .375, z0 + h / 2), (w, .012, h)), ((x, .21, z0 + h * .5), (w - .04, d - .04, g))): box(lo, di, inner, .001)
        e = bpy.data.objects.new('hinge', None); sc.collection.objects.link(e); left = i % 2 == 0 if view == 'empty' else True; e.location = (x - w / 2 if left else x + w / 2, .02, z0 + h / 2); sg = 1 if left else -1
        for lo, di in (((sg * w / 2, -.011, 0), (w - .006, .02, h - .006)), ((sg * .045, -.026, 0), (.075, .014, h - .01)), ((sg * (w - .045), -.026, 0), (.075, .014, h - .01)), ((sg * w / 2, -.026, h / 2 - .045), (w - .17, .014, .08)), ((sg * w / 2, -.026, -h / 2 + .045), (w - .17, .014, .08))): o = box(lo, di, wood, .003); o.parent = e
        o = cyl((sg * (w - .05), -.055, -h / 2 + .14), .008, .11, steel); o.parent = e
        e.rotation_euler = (0, 0, -sg * opens.get(i, 0))
        if view == 'jar' and i == 1:
            jx, jy, jz = x + .02, .16, z0 + g
            gl = cyl((jx, jy, jz + .15), .098, .27, mat('glass', (.93, 1, .97), .03, glass=1), bev=.012); cyl((jx, jy, jz + .3), .09, .035, steel, bev=.005)
            for k in range(26): a = k * 2.4; r = .052 * math.sqrt(k / 26); cyl((jx + r * math.cos(a), jy + r * math.sin(a), jz + .12 + .02 * math.sin(k * 5)), .017, .17, mat(f'cash{k}', (.20 * random.uniform(.8, 1.2), .33, .2), .85, noise=.45, scale=90, bump=.2), (random.uniform(-.13, .13), random.uniform(-.13, .13), 0))
        if view == 'jar' and i == 1:
            for q in range(3): cyl((x - .1 + q * .1, .22, z0 + h * .5 + .06), .04, .1, plate, bev=.004)
    if view == 'jar': cam = ((.12, -1.85, 1.22), (-.12, .15, 1.0), 38); light('SPOT', (1.0, -2.3, 1.7), (-.25, .1, .98), 190, (1, .94, .84), .62)
    else: cam = ((.75, -2.75, 1.25), (0, .1, .98), 34); light('SPOT', (1.4, -3.0, 1.9), (0, .1, 1), 380, (1, .95, .87), 1.0)
    light('AREA', (-2.4, -1.4, 2.2), (0, 0, 1), 22, (.45, .62, 1), 1.4)
else:
    desk = mat('desk', (.035, .036, .04), .32, noise=.4, scale=9, bump=.06, stretch=(1, 8, 1)); box((0, 0, -.02), (6, 6, .04), desk, 0)
    def key(m, loc, rot):
        R = .036; ring = [(R * math.cos(a) * 1.0, R * math.sin(a) * .92) for a in [math.radians(20 + i * 320 / 40) for i in range(41)]]; p = ring + [(.045, -.0095), (.052, -.0095)]
        cuts = [0, .004, .0015, .006, .002, .0055, .001, .004]; x = .055; blade = []
        for c in cuts: blade += [(x, -.0085 + c), (x + .005, -.0085 + c)]; x += .0085
        blade += [(.128, -.003), (.131, .002), (.127, .0085), (.045, .0095)]; o = curve(p + blade, [[(-.018 + .008 * math.cos(a), .008 * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]]], .0012, m, .0007); o.location = loc; o.rotation_euler = rot
        g = curve([(.05, .0025), (.12, .0025), (.12, .0045), (.05, .0045)], [], .0002, black, 0); g.parent = o; g.location = (0, 0, .0019); return o
    if view in ('keys', 'key'):
        key(steel, (-.12, .02, .003), (0, 0, .35)); 
        if view == 'keys': key(brass, (.045, -.012, .003), (0, 0, .12))
        bpy.ops.mesh.primitive_torus_add(major_radius=.03, minor_radius=.0014, location=(-.16, .012, .006), rotation=(.12, .1, 0)); bpy.context.object.data.materials.append(steel); bpy.ops.object.shade_smooth()
        cam = ((.03, -.36, .26), (.012, .012, 0), 40) if view == 'keys' else ((-.05, -.22, .13), (-.07, .03, 0), 50); light('AREA', (-.4, .5, .5), (0, 0, 0), 5, (.7, .82, 1), .35); light('AREA', (.55, -.1, .45), (0, 0, 0), 3.2, (1, .8, .6), .2)
    elif view == 'card':
        o = box((0, 0, .012), (.0856, .054, .0009), mat('card', (.02, .16, .10), .32, 0), .0004, (.12, 0, -.16)); gold = mat('gold', (.8, .6, .25), .3, 1); wh = mat('wh', (.75, .75, .75), .4, .6); chip = box((-.026, .006, .0007), (.0125, .0095, .0006), gold, .0003); chip.parent = o
        for y in (-.0022, .0022): b = box((-.026, .006 + y, .00102), (.0125, .0003, .0001), black, 0); b.parent = o
        text('BANK CARD', .006, wh, o, (-.036, .017, .0006)); text('••••  ••••  ••••  ••••', .0072, wh, o, (-.036, -.0085, .0006)); text('GARY BALLIS', .0052, wh, o, (-.036, -.02, .0006))
        cam = ((.0, -.15, .11), (0, .001, .008), 50); light('AREA', (-.3, .4, .4), (0, 0, 0), 3.2, (.75, .85, 1), .35); light('AREA', (.4, -.15, .4), (0, 0, 0), 2.4, (1, .85, .68), .2)
    else:
        blade = mat('blade', (.30, .31, .33), .30, 1, noise=.35, scale=26, bump=.12, stretch=(1, 14, 1)); edge = mat('edge', (.75, .77, .8), .16, 1)
        def knife(loc, rot, L):
            b = curve([(0, .013)] + [(L * u, -.017 + .030 * max(0, (u - .45) / .55) ** 2.2) for u in [i / 24 for i in range(25)]][::1] + [(L * .8, .0152), (L * .4, .0158), (0, .016)], [], .0008, blade, .0006); e = curve([(.004, -.0165)] + [(L * u, -.0165 + .030 * max(0, (u - .45) / .55) ** 2.2) for u in [i / 24 for i in range(1, 25)]] + [(L * u, -.0165 + .030 * max(0, (u - .45) / .55) ** 2.2 + .0055 * (1 - u ** 6)) for u in [i / 24 for i in range(24, 0, -1)]] + [(.004, -.011)], [], .0002, edge, 0); e.parent = b; e.location = (0, 0, .0014); b.location = loc; b.rotation_euler = rot
            h = curve([(-.125, -.013), (-.115, -.019), (0, -.015), (.012, -.016), (.012, .016), (0, .017), (-.115, .015), (-.125, .009)], [], .007, black, .003); h.parent = b
            for x in (-.09, -.055, -.02): c = cyl((x, 0, 0), .0035, .0215, steel); c.parent = b
        knife((.12, .075, .010), (0, 0, .10), .21); knife((.13, .0, .010), (0, 0, -.05), .19); knife((.11, -.075, .010), (0, 0, .04), .17)
        gold = mat('gold', (.8, .6, .25), .3, 1); wh = mat('wh', (.8, .8, .8), .5)
        for i, (c, x, y, r) in enumerate((((.01, .07, .35), -.2, .045, .35), ((.4, .02, .03), -.185, .015, .12), ((.01, .27, .12), -.17, -.03, -.12))):
            o = box((x, y, .002 + i * .0022), (.0856, .054, .0012), mat(f'card{i}', c, .45), .0004, (0, 0, r)); chip = box((-.024, .006, .0008), (.012, .009, .0005), gold, .0002); chip.parent = o; text('0000 0000 0000 0000', .0062, wh, o, (-.034, -.009, .0008)); text('GARY BALLIS', .0048, wh, o, (-.034, -.02, .0008))
        for n, x, y, r in ((1, -.20, -.115, .2), (2, .015, .12, -.05)):
            w, d, h = .021, .018, .05; me = bpy.data.meshes.new('t'); me.from_pydata([(-w, -d, 0), (w, -d, 0), (w * .72, 0, h), (-w * .72, 0, h), (-w, d, 0), (w, d, 0)], [], [(0, 1, 2, 3), (3, 2, 5, 4)]); o = bpy.data.objects.new('tent', me); sc.collection.objects.link(o); o.location = (x, y, .001); o.rotation_euler = (0, 0, r); me.materials.append(yellow); o.modifiers.new('s', 'SOLIDIFY').thickness = .0012; text(str(n), .038, black, o, (0, -d + .003, .009), (math.atan2(h, d), 0, 0), 'CENTER')
        cam = ((.02, -.5, .47), (.035, .012, 0), 34); light('AREA', (-.5, .6, .7), (0, 0, 0), 9, (.7, .82, 1), .5); light('AREA', (.8, -.2, .6), (0, 0, 0), 8, (1, .84, .66), .25); light('AREA', (.35, .75, .45), (.2, 0, 0), 3.4, (.85, .92, 1), .35)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.03, .04, .07, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .3
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = cam[2]; c.data.clip_start = .01; c.location = cam[0]; c.rotation_euler = (Vector(cam[1]) - Vector(cam[0])).to_track_quat('-Z', 'Y').to_euler(); c.data.dof.use_dof = True; c.data.dof.focus_distance = (Vector(cam[1]) - Vector(cam[0])).length; c.data.dof.aperture_fstop = 5.6 if view in ('jar', 'empty') else 9
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = SMP; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 8; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03
sc.render.resolution_x = WID; sc.render.resolution_y = WID * 9 // 16; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .4; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
