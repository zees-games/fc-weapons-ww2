"""Builds the support lane's shipped GLBs from the CC-BY-4.0 sources (credits: docs/research/support.md, source.json per id).
  blender -b --factory-startup -P tools/build_support_models.py -- <raw dir> <out dir> [id...]
<raw dir> holds ww2_<id>/gltf/scene.gltf. Writes <out dir>/ww2_<id>.glb, and ww2_<id>_round.glb for the rocket launchers.
Frame (Blender, written Y-up): guns and launchers muzzle +Y (glTF -Z), up +Z, origin at the top of the grip. Grenades stand
on +Z, origin in the palm, spoon +X. Melee lie 31 degrees off +Z toward +Y (the fc-weapons combat knife's hold). Rounds are
nose +Z with the base at the origin. Metres.
Nodes: body, magazine, bolt, trigger, bipod, spoon, pin (only those a model has), and the sight_rear and sight_front
empties the guns are aimed along (read off side-view renders; the fitted bipods are part of the gun, not accessories)."""
import bpy, bmesh, sys, math, os
import numpy as np
from mathutils import Matrix, Vector

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
S31, C31 = math.sin(math.radians(31)), math.cos(math.radians(31))
BLADE, EDGE = Vector((0, S31, C31)), Vector((0, C31, -S31))


def dp27_part(lo, hi):
    if lo[0] > 12:
        return None  # spare pan and loose cartridges lying beside the gun
    wide = max(abs(lo[0]), abs(hi[0]))
    if lo[2] > 14 and hi[2] < 23 and (wide > 4 or (wide < 4.1 and -11.5 < lo[1] and hi[1] < -3 and lo[2] > 18.4)):
        return 'magazine'
    if lo[1] > 8 and lo[2] < 9:
        return 'bipod'
    return 'body'


def mg42_belt(lo, hi):
    return 'magazine' if (lo[2] + hi[2]) / 2 > 0.07 else None  # rounds lying on the ground are left out


# fwd/up: the source's forward and up axes; tfwd/tup: where they go. origin: source point that becomes (0,0,0).
# length: real metres over the kept source extent along fwd. parts: node -> source object name prefixes (rest: body).
# Sight points, rear then front, in the shipped frame. The bazooka source has no sights: two pieces are modelled for it.
SIGHTS = {
    'bar_m1918a2': ((0, 0.055, 0.108), (0, 0.820, 0.108)),
    'bren_mk2': ((-0.025, -0.053, 0.117), (-0.025, 0.736, 0.115)),
    'mg42': ((-0.014, 0.239, 0.110), (-0.013, 0.667, 0.111)),
    'dp27': ((0, 0.065, 0.103), (0, 0.689, 0.101)),
    'bazooka_m1': ((-0.052, -0.05, 0.122), (-0.052, 0.42, 0.122)),
    'panzerschreck': ((-0.089, 0.210, 0.140), (-0.089, 0.687, 0.140)),
}

# Accessory sockets (build_ww2_smg_parts.py models what goes on them).
SOCKETS = {
    'bar_m1918a2': {'bipod': (0.0, 0.847, 0.068)},
    'bren_mk2': {'magazine': (0.0, 0.112, 0.07)},
}

RECIPES = {
    'bar_m1918a2': dict(fwd=Y, up=Z, origin=(0, -28.5, -2.0), length=1.215,
        parts={'magazine': ('magazine',), 'bolt': ('bolt-handle',), 'trigger': ('trigger',), 'bipod': ('Bipod',)}),
    'bren_mk2': dict(fwd=-Y, up=Z, origin=(0, 0.235, -0.022), length=1.156,
        parts={'magazine': ('Magazine_Bren',), 'bolt': ('Cocking_handle',), 'trigger': ('Trigger',), 'bipod': ('Bipod',)}),
    'mg42': dict(fwd=-Y, up=Z, origin=(-0.105, 0.672, 0.108), length=1.22, drop=('Plane.006', 'BezierCurve.004'),
        parts={'bipod': ('MG42Body_Low.002',)}, islands={'BezierCurve.003': mg42_belt}, drum=((-0.008, 0.557, 0.098), 0.074, 0.09),
        level=(0.45, 0.06)),
    'dp27': dict(fwd=Y, up=Z, origin=(0, -23.5, 8.6), length=1.27, islands={'dp_27': dp27_part}, level=(14, 5)),
    'bazooka_m1': dict(fwd=X, up=Z, origin=(0.19, 0, -0.065), length=1.37, round=('Rocket_', 'Tail_'),
        parts={'trigger': ('Trigger_L',)}, repaint='bazooka'),
    'panzerschreck': dict(fwd=-X, up=Z, origin=(-0.14, 0.153, -0.075), length=1.64, round=('defaultMaterial@Cylinder.000',),
        matte=('Main', 'Rocket')),
    'mk2_grenade': dict(fwd=Z, up=-Y, tfwd=Z, tup=X, origin=(0, 0, -0.07), length=0.111, tex=1024,
        parts={'spoon': ('a_low',), 'pin': ('b_low', 'c_low')},
        blank=('MK2_Grant', (1530, 1182, 1885, 1318), 1176)),
    'stielhandgranate': dict(fwd=Y, up=X, tfwd=Z, tup=Y, origin=(0, -8.5, 0), length=0.356, tex=1024),
    'molotov': dict(fwd=Z, up=-Y, tfwd=Z, tup=-Y, origin=(0, 0, 5.0), length=0.315, tex=1024),
    'trench_knife': dict(fwd=Y, up=-Z, tfwd=BLADE, tup=EDGE, origin=(0, -0.6, 0.083), length=0.30, tex=1024,
        drop=('defaultMaterial.001',)),
    'entrenching_spade': dict(fwd=-Y, up=X, tfwd=BLADE, tup=EDGE, origin=(0, 5.0, 0), length=0.70, tex=1024),
}


def matches(o, parent, keys):
    for k in keys:
        if '@' in k:
            name, par = k.split('@')
            if o == name and parent == par:
                return True
        elif o.startswith(k):
            return True
    return False


def split_islands(ob, rule):
    """Welds the mesh and returns [(part, object)], one object per part the rule names; a None part is left out."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    part_of = {}
    for v in bm.verts:
        if v.index in part_of:
            continue
        stack, island = [v], [v]
        part_of[v.index] = ''
        while stack:
            a = stack.pop()
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in part_of:
                    part_of[b.index] = ''
                    stack.append(b)
                    island.append(b)
        part = rule([min(q.co[i] for q in island) for i in range(3)], [max(q.co[i] for q in island) for i in range(3)])
        for q in island:
            part_of[q.index] = part
    out = []
    for part in sorted({p for p in part_of.values() if p is not None}):
        c = bm.copy()
        c.verts.ensure_lookup_table()
        bmesh.ops.delete(c, geom=[q for q in c.verts if part_of[q.index] != part], context='VERTS')
        me = ob.data.copy()
        c.to_mesh(me)
        c.free()
        n = bpy.data.objects.new(ob.name + '_' + part, me)
        bpy.context.scene.collection.objects.link(n)
        out.append((part, n))
    bm.free()
    bpy.data.objects.remove(ob, do_unlink=True)
    return out


def drum_images(size=1024):
    """The drum's own maps: worn field-grey paint. v runs along the lathe profile (face centre to face centre)."""
    rng = np.random.default_rng(42)

    def noise(cell):
        n = rng.random((size // cell + 2, size // cell + 2)).astype(np.float32)
        x = np.arange(size) / cell
        i, f = x.astype(int), (x % 1).astype(np.float32)
        a = n[i] * (1 - f[:, None]) + n[i + 1] * f[:, None]
        return a[:, i] * (1 - f) + a[:, i + 1] * f

    grime, speck = noise(96) * 0.6 + noise(24) * 0.4, noise(3)
    base = np.array((0.36, 0.38, 0.32), np.float32)[None, None, :] * (0.78 + 0.34 * grime + 0.1 * speck)[:, :, None]
    rough = 0.5 + 0.22 * grime
    wear = np.clip((noise(6) * 0.6 + noise(40) * 0.4 - 0.63) * 9, 0, 1)
    for _ in range(260):  # scratches
        x, y, n = rng.integers(size), rng.integers(size), int(rng.integers(8, 60))
        slope = rng.uniform(-0.4, 0.4)
        for k in range(n):
            wear[int(y + k * slope) % size, (x + k) % size] = max(wear[int(y + k * slope) % size, (x + k) % size], 0.7)
    base = base * (1 - wear[:, :, None]) + np.array((0.56, 0.55, 0.51), np.float32) * wear[:, :, None]
    rough = rough * (1 - wear) + 0.36 * wear
    rgb = np.dstack((np.clip(base, 0, 1), np.ones((size, size), np.float32)))
    mr = np.dstack((np.ones((size, size)), rough, 0.3 + 0.55 * wear, np.ones((size, size)))).astype(np.float32)
    out = []
    for name, data, space in (('drum_baseColor', rgb, 'sRGB'), ('drum_metallicRoughness', mr, 'Non-Color')):
        img = bpy.data.images.new(name, size, size, alpha=False)
        img.colorspace_settings.name = space
        img.pixels.foreach_set(data.astype(np.float32).ravel())
        img.file_format = 'PNG'
        img.filepath_raw = os.path.join(bpy.app.tempdir, name + '.png')
        img.save()
        img.pack()
        out.append(img)
    return out


def drum_material():
    m = bpy.data.materials.new('drum_steel')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    base, mr = drum_images()
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = base
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    t2 = nt.nodes.new('ShaderNodeTexImage')
    t2.image = mr
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(t2.outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], b.inputs['Roughness'])
    nt.links.new(sep.outputs['Blue'], b.inputs['Metallic'])
    return m


def make_drum(centre, radius, depth):
    """The MG42's belt drum (Gurttrommel), axis along the source's bore (Y): own work, the source has a loose belt only.
    A pressed steel can (rolled rims, stepped faces, hub), a strap with a latch and rivets on each face, a feed throat."""
    half, r = depth * 0.5, radius
    face = [(0.0, 1.16), (0.14, 1.16), (0.17, 1.02), (0.30, 1.02), (0.33, 0.90), (0.50, 0.90), (0.54, 1.04), (0.60, 1.04),
            (0.64, 0.90), (0.82, 0.90), (0.86, 1.02), (0.93, 1.06), (0.99, 1.06), (1.0, 0.98), (0.965, 0.92)]
    wall = [(0.965, 0.40), (0.99, 0.36), (0.99, 0.28), (0.965, 0.24)]
    profile = [(x * r, y * half) for x, y in face + wall]
    profile += [(x, -y) for x, y in reversed(profile)]
    cx, cy, cz = centre
    seg = 48
    length = [0.0]
    for (r0, y0), (r1, y1) in zip(profile, profile[1:]):
        length.append(length[-1] + math.hypot(r1 - r0, y1 - y0))
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    rings = []
    for pr, py in profile:
        rings.append([bm.verts.new((cx + pr * math.cos(2 * math.pi * k / seg), cy + py, cz + pr * math.sin(2 * math.pi * k / seg)))
                      for k in range(seg if pr > 0 else 1)])
    for i in range(len(profile) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(seg):
            quad = [(a, k, i), (b, k, i + 1), (b, k + 1, i + 1), (a, k + 1, i)]
            verts, uvs = [], []
            for ring, j, row in quad:
                v = ring[j % len(ring)]
                if v not in verts:
                    verts.append(v)
                    uvs.append((j / seg * 2.0, length[row] / length[-1]))
            f = bm.faces.new(verts)
            for loop, at in zip(f.loops, uvs):
                loop[uv].uv = at

    def part(made, at):
        faces = {f for v in made['verts'] for f in v.link_faces}
        for f in faces:
            for loop in f.loops:
                loop[uv].uv = (at[0] + (loop.vert.co.x - cx) * 2.0 + (loop.vert.co.y - cy), at[1] + (loop.vert.co.z - cz) * 2.0)

    def box(c, size, turn=0.0):
        mat = Matrix.Translation((cx + c[0], cy + c[1], cz + c[2])) @ Matrix.Rotation(turn, 4, 'Y') @ Matrix.Diagonal((*size, 1.0))
        part(bmesh.ops.create_cube(bm, size=1.0, matrix=mat), (0.3, 0.7))

    def stud(c, sr, d):
        mat = Matrix.Translation((cx + c[0], cy + c[1], cz + c[2])) @ Matrix.Rotation(math.pi / 2, 4, 'X')
        part(bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=sr, radius2=sr * 0.7, depth=d, matrix=mat), (0.6, 0.45))

    turn = math.radians(38)
    for side in (-1.0, 1.0):
        y = side * half * 1.08
        box((0, y, 0), (r * 1.72, depth * 0.07, r * 0.17), turn)
        for t in (-0.74, -0.48, 0.48, 0.74):
            stud((math.cos(turn) * r * t, y + side * depth * 0.06, -math.sin(turn) * r * t), r * 0.045, depth * 0.06)
        box((math.cos(turn) * r * 0.86, y + side * depth * 0.05, -math.sin(turn) * r * 0.86), (r * 0.16, depth * 0.11, r * 0.24), turn)
        stud((0, y + side * depth * 0.09, 0), r * 0.1, depth * 0.14)
        for k in range(10):
            a = 2 * math.pi * (k + 0.5) / 10
            stud((math.cos(a) * r * 0.74, side * half * 0.93, math.sin(a) * r * 0.74), r * 0.035, depth * 0.07)
    box((0, 0, r * 0.99), (r * 0.62, depth * 0.72, r * 0.2))
    box((0, 0, r * 1.11), (r * 0.40, depth * 0.56, r * 0.08))
    for y in (-0.33, 0.33):
        box((r * 0.32, depth * y, r * 1.02), (r * 0.08, depth * 0.09, r * 0.2))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('drum')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(drum_material())
    me.set_sharp_from_angle(angle=math.radians(35))
    for f in me.polygons:
        f.use_smooth = True
    o = bpy.data.objects.new('drum', me)
    bpy.context.scene.collection.objects.link(o)
    return o


def matte_paint(prefixes):
    """A source that shines like lacquered metal: issued weapons are painted flat, so the roughness map is lifted and the
    paint's metalness all but removed (G roughness, B metallic)."""
    for img in bpy.data.images:
        if not (img.name.startswith(prefixes) and 'metallicRoughness' in img.name):
            continue
        a = pixels(img)
        a[:, :, 1] = 0.64 + 0.3 * a[:, :, 1]
        a[:, :, 2] *= 0.18
        img.pixels.foreach_set(a.ravel())
        img.update()


def pixels(img):
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def blank(prefix, box, row):
    """Paints the source author's watermark off a material's maps: box (x0, y0, x1, y1), rows counted from the top, is
    filled column by column from the clean row `row` above it (keeps the normal map's curvature)."""
    for img in bpy.data.images:
        if not img.name.startswith(prefix):
            continue
        a = pixels(img)
        h = a.shape[0]
        x0, y0, x1, y1 = box
        src = np.median(a[h - row:h - row + 16, x0 - 24:x1 + 24], axis=0)
        src = np.stack([np.convolve(src[:, c], np.ones(49) / 49, 'valid') for c in range(4)], 1)
        a[h - y1:h - y0, x0:x1] = src[:x1 - x0][None]
        img.pixels.foreach_set(a.ravel())
        img.update()


def repaint_bazooka():
    """The source is a wrecked, rusted-through tube (alpha holes): repainted as an issued olive-drab one."""
    od = np.array((0.29, 0.32, 0.19), np.float32)
    for img in bpy.data.images:
        base = img.name.startswith(('Bazooka_baseColor', 'Rocket_baseColor'))
        mr = img.name.startswith(('Bazooka_metallicRoughness', 'Rocket_metallicRoughness'))
        if not (base or mr):
            continue
        a = pixels(img)
        h, w = a.shape[:2]
        # Blender rows run bottom up: the tube's islands are the upper 82 % and left 83 % of the image.
        sel = np.ones((h, w), bool) if img.name.startswith('Rocket') else np.zeros((h, w), bool)
        sel[int(h * 0.18):, :int(w * 0.83)] = True
        lum = a[:, :, :3].mean(2)
        noise = np.random.default_rng(7).random((h // 4 + 1, w // 4 + 1)).astype(np.float32)
        noise = np.repeat(np.repeat(noise, 4, 0), 4, 1)[:h, :w]
        if base:
            shade = 0.9 + 0.12 * noise + 0.12 * np.clip(lum - lum[sel].mean(), -0.3, 0.3)
            a[:, :, :3][sel] = (od[None, None, :] * shade[:, :, None])[sel]
        else:
            a[:, :, 1][sel] = 0.58 + 0.08 * noise[sel]  # roughness
            a[:, :, 2][sel] = 0.15  # metallic: paint
        a[:, :, 3] = 1.0
        img.pixels.foreach_set(a.ravel())
        img.update()
    for m in bpy.data.materials:
        if m.use_nodes:
            b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if b:
                for l in list(b.inputs['Alpha'].links):
                    m.node_tree.links.remove(l)
                b.inputs['Alpha'].default_value = 1.0


def make_sights(rear, front):
    """The bazooka's side sights, own work: a notched rear plate and a front post, each on an arm off the tube."""
    m = bpy.data.materials.new('sight_steel')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.04, 0.045, 0.035, 1)
    b.inputs['Metallic'].default_value = 0.5
    b.inputs['Roughness'].default_value = 0.55
    bm = bmesh.new()

    def box(centre, size):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(centre) @ Matrix.Diagonal((*size, 1.0)))

    for point, notched in ((Vector(rear), True), (Vector(front), False)):
        x, y, z = point
        arm_z = z - 0.025
        box((x / 2 - 0.006, y, arm_z), (abs(x) - 0.012, 0.012, 0.006))
        if notched:
            for side in (-0.006, 0.006):
                box((x + side, y, z - 0.011), (0.006, 0.004, 0.022))
            box((x, y, z - 0.016), (0.018, 0.004, 0.012))
        else:
            box((x, y, z - 0.0125), (0.004, 0.006, 0.025))
    me = bpy.data.meshes.new('sights')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new('sights', me)
    bpy.context.scene.collection.objects.link(o)
    return o


def join(objs, name, parent):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = ob.data.name = name
    ob.parent = parent
    vs = [v.co for v in ob.data.vertices]
    print('NODE', name, 'tris', sum(len(p.vertices) - 2 for p in ob.data.polygons),
          'bounds', [round(min(v[i] for v in vs), 3) for i in range(3)], [round(max(v[i] for v in vs), 3) for i in range(3)])
    return ob


def export(path, groups, root_name, marks=()):
    root = bpy.data.objects.new(root_name, None)
    bpy.context.scene.collection.objects.link(root)
    obs = [join(objs, part, root) for part, objs in sorted(groups.items())]
    for name, at in marks:
        e = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = at
        e.parent = root
        obs.append(e)
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs + [root]:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
        export_texcoords=True, export_normals=True, export_materials='EXPORT', export_image_format='JPEG', export_jpeg_quality=92)
    for o in obs + [root]:
        o.name = 'done_' + o.name
    print('WROTE', path, os.path.getsize(path))


def build(wid, raw, out):
    R = RECIPES[wid]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(raw, 'ww2_' + wid, 'gltf', 'scene.gltf'))
    sc = bpy.context.scene
    items = []  # (part, object, is_round)
    meshes = [(o, o.name, o.parent.name if o.parent else '', o.matrix_world.copy()) for o in sc.objects if o.type == 'MESH']
    for o, name, parent, world in meshes:
        o.data = o.data.copy()
        o.data.transform(world)
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
    for o in [o for o in sc.objects if o.type != 'MESH']:
        bpy.data.objects.remove(o, do_unlink=True)
    for o, name, parent, _w in meshes:
        if matches(name, parent, R.get('drop', ())):
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        rule = next((f for k, f in R.get('islands', {}).items() if name.startswith(k)), None)
        if rule:
            items += [(part, n, False) for part, n in split_islands(o, rule)]
            continue
        if matches(name, parent, R.get('round', ())):
            items.append(('body', o, True))
            continue
        part = next((p for p, keys in R.get('parts', {}).items() if matches(name, parent, keys)), 'body')
        items.append((part, o, False))
    if 'drum' in R:
        items.append(('magazine', make_drum(*R['drum']), False))

    fwd, up = R['fwd'].copy(), R['up'].copy()
    if 'level' in R:  # the source rests tilted on its bipod: its forward axis is the barrel's principal axis
        back, below = R['level']
        body = next(o for p, o, _r in items if p == 'body')
        v = max((q.co for q in body.data.vertices), key=lambda c: c.dot(fwd))
        pts = np.array([q.co for q in body.data.vertices if (v - q.co).dot(fwd) < back and abs(q.co.z - v.z) < below])
        _u, _s, vt = np.linalg.svd(pts - pts.mean(0))
        axis = Vector(vt[0].tolist())
        axis = axis if axis.dot(fwd) > 0 else -axis
        axis.x = 0.0
        print('LEVEL pitch', round(math.degrees(math.asin(axis.normalized().z)), 2))
        fwd = axis.normalized()
    up = (up - fwd * up.dot(fwd)).normalized()
    tfwd = R.get('tfwd', Y).normalized()
    tup = R.get('tup', Z)
    tup = (tup - tfwd * tup.dot(tfwd)).normalized()

    def basis(f, u):
        return Matrix((f.cross(u), f, u)).transposed()

    turn = (basis(tfwd, tup) @ basis(fwd, up).transposed()).to_4x4()
    along = [q.co.dot(fwd) for _p, o, r in items if not r for q in o.data.vertices]
    S = R['length'] / (max(along) - min(along))
    TO = Matrix.Scale(S, 4) @ turn @ Matrix.Translation(-Vector(R['origin']))
    for _p, o, _r in items:
        o.data.transform(TO)
        o.data.update()
    if R.get('repaint') == 'bazooka':
        repaint_bazooka()
    if 'matte' in R:
        matte_paint(R['matte'])
    if 'blank' in R:
        blank(*R['blank'])
    tex = R.get('tex', 2048)
    for img in bpy.data.images:
        if img.name.startswith('drum_'):
            continue
        if img.size[0] > tex or img.size[1] > tex:
            f = tex / max(img.size)
            img.scale(max(1, int(img.size[0] * f)), max(1, int(img.size[1] * f)))
        if img.size[0]:
            img.pack()

    if wid == 'bazooka_m1':
        items.append(('body', make_sights(*SIGHTS[wid]), False))  # already in the shipped frame
    groups, rounds = {}, {}
    for part, o, is_round in items:
        (rounds if is_round else groups).setdefault(part, []).append(o)
    print('==', wid, 'scale', round(S, 6))
    marks = tuple(zip(('sight_rear', 'sight_front'), SIGHTS.get(wid, ())))
    marks += tuple(('socket_' + m, p) for m, p in SOCKETS.get(wid, {}).items())
    export(os.path.join(out, 'ww2_%s.glb' % wid), groups, 'ww2_' + wid, marks)
    if rounds:
        objs = rounds['body']
        pts = [q.co.copy() for o in objs for q in o.data.vertices]
        lo = Vector([min(p[i] for p in pts) for i in range(3)])
        hi = Vector([max(p[i] for p in pts) for i in range(3)])
        stand = Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Translation((-(lo.x + hi.x) / 2, -lo.y, -(lo.z + hi.z) / 2))
        for o in objs:
            o.data.transform(stand)
        export(os.path.join(out, 'ww2_%s_round.glb' % wid), rounds, 'ww2_%s_round' % wid)


args = sys.argv[sys.argv.index('--') + 1:]
os.makedirs(args[1], exist_ok=True)
for wid in args[2:] or list(RECIPES):
    build(wid, args[0], args[1])
