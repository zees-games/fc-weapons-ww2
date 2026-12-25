"""Small modelling kit for this pack's Blender scripts: lathed and bevelled parts, worn-metal materials, clean export.

Blender axes: +Y to the muzzle, +Z up, +X right; the exporter turns that into the pack's -Z forward, +Y up. Metres.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

MODELS = Path(__file__).resolve().parents[2] / "addons/fc_weapons_ww2/assets/models"
TEXTURE = 512


def args():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _noise(size, seed):
    """Tiling 0..1 noise with grain at several scales."""
    rng = np.random.default_rng(seed)
    out = np.zeros((size, size))
    for step, share in ((64, 0.35), (16, 0.3), (4, 0.2), (1, 0.15)):
        small = rng.random((size // step, size // step))
        big = np.kron(small, np.ones((step, step)))
        for axis in (0, 1):
            big = sum(np.roll(big, k * max(step // 4, 1), axis) for k in range(4)) / 4
        out += share * big
    return (out - out.min()) / (out.max() - out.min())


def _image(name, rgb, colour):
    img = bpy.data.images.new(name, TEXTURE, TEXTURE)
    img.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    img.pixels = np.dstack([rgb, np.ones(rgb.shape[:2])]).astype(np.float32).ravel()
    img.pack()
    return img


def material(name, colour, rough, metal, vary=0.25, seed=1):
    """A PBR material with grain: base colour and roughness each vary by [vary] of their value."""
    noise = _noise(TEXTURE, seed)[..., None]
    base = np.clip(np.array(colour)[None, None, :] * (1 - vary + 2 * vary * noise), 0, 1)
    orm = np.dstack([np.ones_like(noise), np.clip(rough * (1 + vary * (1 - 2 * noise)), 0, 1), np.full_like(noise, metal)])
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree, bsdf = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = _image(name + "_base", base, True)
    tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = _image(name + "_orm", orm, False)
    split = tree.nodes.new("ShaderNodeSeparateColor")
    tree.links.new(tex.outputs["Color"], split.inputs[0])
    tree.links.new(split.outputs[1], bsdf.inputs["Roughness"])
    tree.links.new(split.outputs[2], bsdf.inputs["Metallic"])
    return m


def glass(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.05, 0.08, 0.10, 1)
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["Alpha"].default_value = 0.25
    m.blend_method = "BLEND"
    return m


def _object(name, bm, mat, at, smooth):
    mesh = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    ob = bpy.data.objects.new(name, mesh)
    ob.location = at
    bpy.context.scene.collection.objects.link(ob)
    if smooth:
        mesh.shade_smooth()
        mod = ob.modifiers.new("edges", "EDGE_SPLIT")
        mod.split_angle = math.radians(35)
    return ob


def lathe(name, profile, mat, at=(0, 0, 0), axis="y", segs=40):
    """Turns [(along, radius)...] about [axis] through [at]; radius 0 closes an end."""
    bm = bmesh.new()
    turn = {"y": lambda a, u, v: (u, a, v), "x": lambda a, u, v: (a, u, v), "z": lambda a, u, v: (u, v, a)}[axis]
    rings = []
    for along, r in profile:
        n = 1 if r == 0 else segs
        rings.append([bm.verts.new(turn(along, r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs))) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            face = [a[k % len(a)], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k % len(b)]]
            bm.faces.new(list(dict.fromkeys(face)))
    return _object(name, bm, mat, at, True)


def box(name, size, mat, at=(0, 0, 0), bevel=0.0008):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, profile=0.6, affect="EDGES")
    return _object(name, bm, mat, at, True)


def loft(name, sections, mat, at=(0, 0, 0)):
    """Joins closed outlines, each [(x, y, z)...] of one length; the ends are capped."""
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in s] for s in sections]
    for a, b in zip(rings, rings[1:]):
        for k in range(len(a)):
            bm.faces.new([a[k], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k]])
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    return _object(name, bm, mat, at, True)


def unwrap(ob, metres=0.08):
    """Box-projected UVs: one texture tile to [metres], so the grain is the same size on every part."""
    mesh = ob.data
    uv = mesh.uv_layers.new(name="UVMap") if not mesh.uv_layers else mesh.uv_layers[0]
    for poly in mesh.polygons:
        n = [abs(c) for c in poly.normal]
        u, v = {0: (1, 2), 1: (0, 2), 2: (1, 0)}[n.index(max(n))]
        for li in poly.loop_indices:
            p = mesh.vertices[mesh.loops[li].vertex_index].co + ob.location
            uv.data[li].uv = (p[u] / metres, p[v] / metres)


def join(name, parts):
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        bpy.context.view_layer.objects.active = p
        p.select_set(True)
        for mod in list(p.modifiers):
            bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = ob.data.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return ob


def empty(name, at):
    ob = bpy.data.objects.new(name, None)
    ob.location = at
    bpy.context.scene.collection.objects.link(ob)
    return ob


def shrink_images(limit):
    for img in bpy.data.images:
        if max(img.size) > limit:
            img.scale(limit, limit)


def export(wid, out=None):
    path = Path(out) if out else MODELS / f"{wid}.glb"
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True, export_image_format="JPEG",
                              export_jpeg_quality=92, export_animations=False, export_apply=True)
    print("WROTE", path, path.stat().st_size)
