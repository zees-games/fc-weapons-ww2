# The SMG and pistol accessories, modelled from scratch (MIT, ours): box
# magazine, snail drum, stick magazine and two suppressors. Each is built with its origin at the
# gun's socket_<mount>, metres, muzzle +Y in Blender (-Z in Godot).
#
#   blender -b -P tools/build_ww2_smg_parts.py -- <out_dir> [part...]
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector


def steel(name, tone, rough, metal=0.85, grain=0.035):
    """A worn blued or parkerised finish as a small embedded texture."""
    rnd = random.Random(name)
    n = 512
    im = bpy.data.images.new(name, n, n)
    coarse = [[rnd.uniform(-1, 1) for _ in range(33)] for _ in range(33)]
    px = []
    for y in range(n):
        for x in range(n):
            i, j, u, v = x // 16, y // 16, (x % 16) / 16, (y % 16) / 16
            c = (coarse[j][i] * (1 - u) * (1 - v) + coarse[j][i + 1] * u * (1 - v)
                 + coarse[j + 1][i] * (1 - u) * v + coarse[j + 1][i + 1] * u * v)
            k = 1.0 + c * 0.18 + rnd.uniform(-1, 1) * grain * 3
            px += [tone[0] * k, tone[1] * k, tone[2] * k, 1.0]
    for _ in range(70):
        x, y, length = rnd.randrange(n), rnd.randrange(n), rnd.randrange(8, 60)
        for d in range(length):
            at = (((y + d // 5) % n) * n + (x + d) % n) * 4
            px[at:at + 3] = [min(1.0, c * 1.7) for c in px[at:at + 3]]
    im.pixels = px
    im.pack()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    bsdf = nodes["Principled BSDF"]
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = im
    m.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return m


def finish(bm, mat, bevel=0.0012):
    """A mesh object from [bm]: bevelled, box-mapped, shaded by edge angle."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        axis = max(range(3), key=lambda i: abs(f.normal[i]))
        a, b = [i for i in range(3) if i != axis]
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co[a] * 5.0, loop.vert.co[b] * 5.0)
    me = bpy.data.meshes.new("part")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new("part", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    if bevel:
        mod = ob.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, 2, "ANGLE"
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    ob.select_set(False)
    return ob


def tube(mat, a, b, radius, sides=48, radius_b=None, bevel=0.0012):
    """A capped cylinder or cone from [a] to [b]."""
    a, b = Vector(a), Vector(b)
    bm = bmesh.new()
    turn = Vector((0, 0, 1)).rotation_difference((b - a).normalized()).to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=radius,
                          radius2=radius if radius_b is None else radius_b,
                          depth=(b - a).length, matrix=Matrix.Translation((a + b) / 2) @ turn)
    return finish(bm, mat, bevel)


def sweep(mat, path, width, depth, bevel=0.002):
    """A rectangular box (x width, depth along the path's normal) swept through (y, z) points."""
    bm = bmesh.new()
    rings = []
    for i, p in enumerate(path):
        d = Vector(path[min(i + 1, len(path) - 1)]) - Vector(path[max(i - 1, 0)])
        d.normalize()
        side = Vector((-d.y, d.x)) * depth / 2
        rings.append([bm.verts.new((x, p[0] + s * side.x, p[1] + s * side.y))
                      for x, s in ((-width / 2, -1), (width / 2, -1), (width / 2, 1), (-width / 2, 1))])
    for a, b in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    return finish(bm, mat, bevel)


def thompson_box30():
    """The 30-round box: the gun's own 20-round one, drawn down to ten inches."""
    m = steel("blued", (0.25, 0.245, 0.26), 0.45)
    y, foot = -0.0015, -0.268
    sweep(m, [(y, -0.001), (y, foot)], 0.022, 0.038)
    # The catch rail down the back, and the pressed rib down each side.
    sweep(m, [(y - 0.021, -0.040), (y - 0.021, foot + 0.006)], 0.008, 0.005, 0.001)
    for x in (-0.0112, 0.0112):
        rib = sweep(m, [(y, -0.100), (y, foot + 0.018)], 0.0022, 0.012, 0.0008)
        rib.location.x = x
    sweep(m, [(y, foot), (y, foot - 0.007)], 0.027, 0.045)


def luger_snail():
    """TM 08, 32 rounds: a straight tower down the grip and a tilted snail drum."""
    m = steel("blued", (0.27, 0.265, 0.27), 0.45)
    lean = Vector((0.0, -0.475, -0.880))
    top = Vector((0.0, -0.002, -0.004))
    end = top + lean * 0.150
    sweep(m, [(top.y, top.z), (end.y, end.z)], 0.018, 0.034)
    c = end + lean * 0.052 + Vector((-0.012, 0.004, 0.0))
    x = lambda dx: c + Vector((dx, 0.0, 0.0))
    tube(m, x(-0.017), x(0.017), 0.061, 64)
    for s in (-1, 1):
        tube(m, x(s * 0.015), x(s * 0.020), 0.064, 64)
    for r in (0.050, 0.036):
        for side in (-0.0205, 0.0205):
            bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.0022, major_segments=64,
                                             location=c + Vector((side, 0.0, 0.0)), rotation=(0, math.pi / 2, 0))
            bpy.context.object.data.materials.append(m)
            bpy.context.object.select_set(False)
    tube(m, x(0.019), x(0.026), 0.016, 32)
    tube(m, x(-0.019), x(-0.027), 0.026, 48)
    tube(m, x(-0.026), x(-0.034), 0.010, 24)
    sweep_at = sweep(m, [(c.y - 0.030, c.z), (c.y + 0.030, c.z)], 0.005, 0.008)
    sweep_at.location.x = c.x - 0.033
    feed = end + lean * 0.006
    sweep(m, [(end.y, end.z), (feed.y + lean.y * 0.02, feed.z + lean.z * 0.02)], 0.024, 0.040)


def ppsh_stick():
    """The 35-round curved box."""
    m = steel("parkerised", (0.30, 0.30, 0.30), 0.5, 0.75)
    radius, length = 0.42, 0.215
    path = [(0.0, 0.004)]
    for i in range(0, 15):
        a = length / radius * i / 14
        path.append((radius * (1 - math.cos(a)), -radius * math.sin(a) - 0.004))
    sweep(m, path, 0.022, 0.036)
    for x in (-0.0115, 0.0115):
        rib = sweep(m, path[2:-1], 0.0025, 0.012, 0.0008)
        rib.location.x = x
    d = Vector((path[-1][0] - path[-2][0], path[-1][1] - path[-2][1])).normalized()
    foot = (path[-1][0] + d.x * 0.007, path[-1][1] + d.y * 0.007)
    sweep(m, [path[-1], foot], 0.027, 0.042)


def sten_suppressor():
    """Mk II(S): the fat casing with its laced canvas hand guard."""
    m = steel("blued", (0.19, 0.185, 0.19), 0.48)
    canvas = steel("canvas", (0.19, 0.17, 0.10), 0.95, 0.0, 0.09)
    y = lambda v: (0.0, v, 0.0)
    tube(m, y(-0.004), y(0.022), 0.0235)
    tube(m, y(0.018), y(0.262), 0.0205)
    tube(canvas, y(0.050), y(0.215), 0.0232, bevel=0.003)
    for v in (0.058, 0.207):
        tube(m, y(v - 0.004), y(v + 0.004), 0.0242)
    for i in range(9):
        tube(canvas, (-0.006, 0.070 + i * 0.015, -0.0235), (0.006, 0.082 + i * 0.015, -0.0235), 0.0016, 8, bevel=0)
    tube(m, y(0.258), y(0.274), 0.0225)
    tube(steel("bore", (0.006, 0.006, 0.006), 0.9, 0.2), y(0.2735), y(0.2748), 0.0065, bevel=0)


def m3_suppressor():
    """The OSS barrel: a perforated sleeve inside a long can, replacing the plain barrel."""
    m = steel("parkerised", (0.36, 0.355, 0.345), 0.55, 0.75)
    y = lambda v: (0.0, v, 0.0)
    tube(m, y(-0.004), y(0.030), 0.0240)
    tube(m, y(0.026), y(0.070), 0.0240, radius_b=0.0290, bevel=0)
    tube(m, y(0.068), y(0.300), 0.0290)
    for v in (0.075, 0.292):
        tube(m, y(v - 0.005), y(v + 0.005), 0.0302)
    tube(m, y(0.298), y(0.316), 0.0200)
    tube(steel("bore", (0.006, 0.006, 0.006), 0.9, 0.2), y(0.3155), y(0.3168), 0.0070, bevel=0)


def sten_mk2_bayonet():
    """Mk I for the Sten: a socket that sits in the barrel nut, a flat spring on top, the No. 4 spike."""
    m = steel("parkerised", (0.34, 0.34, 0.33), 0.45, 0.8)
    y = lambda v: (0.0, v, 0.0)
    tube(m, y(-0.012), y(0.070), 0.0100)
    tube(m, y(0.004), y(0.016), 0.0135)
    tube(m, y(0.068), y(0.100), 0.0100, radius_b=0.0065)
    tube(m, y(0.098), y(0.275), 0.0058)
    tube(m, y(0.273), y(0.303), 0.0058, radius_b=0.0008, bevel=0)
    sweep(m, [(-0.008, 0.0118), (0.060, 0.0118)], 0.006, 0.0025, 0.0006)


def bren_mk2_drum100():
    """The 100-round pan: a feed tower into the magwell, the flat drum above the sight line, a front strut."""
    m = steel("blued", (0.23, 0.23, 0.24), 0.5, 0.8)
    z = lambda v: (0.0, 0.0, v)
    sweep(m, [(0.0, -0.004), (0.0, 0.088)], 0.028, 0.068)
    tube(m, z(0.082), z(0.136), 0.122, 64, bevel=0.004)
    for low in (0.080, 0.132):
        tube(m, z(low), z(low + 0.008), 0.128, 64)
    for r in (0.095, 0.062):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.0026, major_segments=64, location=(0, 0, 0.140))
        bpy.context.object.data.materials.append(m)
        bpy.context.object.select_set(False)
    tube(m, z(0.138), z(0.150), 0.034, 40)
    tube(m, z(0.148), z(0.160), 0.009, 16)
    key = sweep(m, [(-0.030, 0.158), (0.030, 0.158)], 0.010, 0.005, 0.001)
    key.location.x = 0.0
    tube(m, (0.0, 0.112, 0.086), (0.0, 0.135, 0.036), 0.005, 16)
    tube(m, (-0.022, 0.135, 0.036), (0.022, 0.135, 0.036), 0.006, 16)


def bar_m1918a2_stripped():
    """What is left on the barrel with the bipod off: a plain retaining ring."""
    m = steel("parkerised", (0.27, 0.27, 0.27), 0.55, 0.75)
    tube(m, (0.0, -0.011, 0.0), (0.0, 0.011, 0.0), 0.0132)


PARTS = {
    "ww2_thompson_m1a1_box30": thompson_box30,
    "ww2_luger_p08_snail": luger_snail,
    "ww2_ppsh41_stick": ppsh_stick,
    "ww2_sten_mk2_suppressor": sten_suppressor,
    "ww2_m3_greasegun_suppressor": m3_suppressor,
    "ww2_bar_m1918a2_stripped": bar_m1918a2_stripped,
    "ww2_bren_mk2_drum100": bren_mk2_drum100,
    "ww2_sten_mk2_bayonet": sten_mk2_bayonet,
}


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    for part in args[1:] or PARTS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        PARTS[part]()
        obs = [o for o in bpy.data.objects if o.type == "MESH"]
        bpy.ops.object.select_all(action="DESELECT")
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bpy.ops.object.join()
        obs[0].name = part
        obs[0].data.name = part
        bpy.ops.export_scene.gltf(filepath=os.path.join(args[0], part + ".glb"), export_format="GLB",
                                  export_yup=True, export_image_format="JPEG", export_jpeg_quality=90)
        obs[0].data.calc_loop_triangles()
        print("BUILT", part, "tris", len(obs[0].data.loop_triangles))
