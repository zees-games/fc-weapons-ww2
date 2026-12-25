"""ww2_m1_garand, its M84 scope and its M1 bayonet.

    blender -b --python tools/models/ww2_m1_garand.py -- <folder of the downloaded scene.gltf>

The rifle is Sky_Hunter's model (credits/ww2_m1_garand.json), one mesh: the bolt and operating rod are cut free, the clip goes into
the action, the origin moves to the grip. The scope and the bayonet are our own, from published measurements.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy
import kit
from mathutils import Vector

## The source is 2.0 units long, the rifle 1.105 m.
SCALE = 1.105 / 2.0
GRIP = Vector((-0.0145, -0.47, -0.09))
## Lower the clip from where the source shows it, above the gun, into the action (source units).
CLIP_DROP = Vector((0.0, 0.0, -0.236))
## Loose parts that ride with the bolt, by a point inside their bounds and their face count (source units).
MOVING = {582: "bolt", 56: "extractor", 192: "operating rod"}
## A cartridge of the clip, by its face count: the rounds are a node of their own, so the clip can leave the gun empty.
ROUND_FACES = 336
## Source units.
REAR_SIGHT, FRONT_SIGHT = Vector((-0.0145, -0.346, 0.0815)), Vector((-0.0145, 0.926, 0.0809))
BORE_X, BORE_Z = -0.0145, 0.0285
SOCKETS = {"socket_bayonet": Vector((BORE_X, 0.985, BORE_Z)), "socket_optic": Vector((-0.052, -0.27, 0.030))}


def place(p):
    return (p - GRIP) * SCALE


def islands(mesh):
    """Faces grouped by touching vertices, seams of the UV map ignored."""
    parent = {}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    key = [tuple(round(c, 5) for c in v.co) for v in mesh.vertices]
    for k in key:
        parent.setdefault(k, k)
    for poly in mesh.polygons:
        first = find(key[poly.vertices[0]])
        for v in poly.vertices[1:]:
            parent[find(key[v])] = first
    out = {}
    for poly in mesh.polygons:
        out.setdefault(find(key[poly.vertices[0]]), []).append(poly.index)
    return out.values()


def rifle(source, out):
    kit.fresh()
    bpy.ops.import_scene.gltf(filepath=str(next(Path(source).glob("*.gltf"))))
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    for ob in meshes:
        world = ob.matrix_world.copy()
        ob.parent = None
        ob.data.transform(world)
        ob.matrix_world.identity()
    for ob in [o for o in bpy.data.objects if o.type != "MESH"]:
        bpy.data.objects.remove(ob)
    clip, body = sorted(meshes, key=lambda o: len(o.data.polygons))
    moving = [i for i in islands(body.data) if len(i) in MOVING and in_action(body.data, i)]
    assert len(moving) == len(MOVING), [len(i) for i in moving]
    # Entering edit mode rebuilds the faces' selection from the vertices': clear all three kinds and pick by face.
    for kind in (body.data.vertices, body.data.edges, body.data.polygons):
        kind.foreach_set("select", [False] * len(kind))
    for island in moving:
        for i in island:
            body.data.polygons[i].select = True
    bpy.context.tool_settings.mesh_select_mode = (False, False, True)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = body
    body.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    bolt = next(o for o in bpy.context.selected_objects if o != body)
    assert len(bolt.data.polygons) == sum(MOVING), len(bolt.data.polygons)
    clip.data.transform(__import__("mathutils").Matrix.Translation(CLIP_DROP))
    for name, ob in {"body": body, "bolt": bolt, "magazine": clip}.items():
        ob.name = ob.data.name = name
        for v in ob.data.vertices:
            v.co = place(v.co)
    centre(clip)
    split_rounds(clip)
    centre(bolt)
    kit.empty("sight_rear", place(REAR_SIGHT))
    kit.empty("sight_front", place(FRONT_SIGHT))
    for name, at in SOCKETS.items():
        kit.empty(name, place(at))
    kit.shrink_images(2048)
    kit.export("ww2_m1_garand", out)


def split_rounds(clip):
    """The cartridges out of the clip's mesh into its child `rounds`, both about the clip's origin."""
    import bmesh
    picked = {i for island in islands(clip.data) if len(island) == ROUND_FACES for i in island}
    assert len(picked) == 8 * ROUND_FACES, len(picked)
    rounds = clip.copy()
    rounds.data = clip.data.copy()
    rounds.name = rounds.data.name = "rounds"
    bpy.context.collection.objects.link(rounds)
    for ob, keep in ((clip, False), (rounds, True)):
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.index in picked) != keep], context="FACES")
        bm.to_mesh(ob.data)
        bm.free()
    rounds.parent = clip
    rounds.location = (0.0, 0.0, 0.0)


def in_action(mesh, island):
    y = [mesh.vertices[v].co.y for i in island for v in mesh.polygons[i].vertices]
    return min(y) > -0.30 and max(y) < 0.16


def centre(ob):
    """Its origin to its own middle, so the hand that takes it has something to hold."""
    mid = sum((Vector(c) for c in ob.bound_box), Vector()) / 8
    for v in ob.data.vertices:
        v.co -= mid
    ob.location = mid


def scope(out):
    """M84: 2.2x, 13 inches long, a 22 mm tube, rubber eyepiece, set left of the bore so the clip still loads from above."""
    kit.fresh()
    steel = kit.material("m84_steel", (0.050, 0.052, 0.050), 0.5, 0.85, seed=3)
    mount = kit.material("m84_mount", (0.075, 0.078, 0.074), 0.6, 0.85, seed=4)
    rubber = kit.material("m84_rubber", (0.022, 0.022, 0.022), 0.9, 0.0, seed=5)
    x, z = -0.006, 0.047
    at = (x, -0.130, z)
    tube = [(0.045, 0.0118), (0.047, 0.0150), (0.052, 0.0162), (0.094, 0.0162), (0.099, 0.0150), (0.112, 0.0112), (0.160, 0.0112),
            (0.160, 0.0145), (0.192, 0.0145), (0.192, 0.0112), (0.270, 0.0112), (0.276, 0.0128), (0.326, 0.0128), (0.330, 0.0120),
            (0.330, 0.0100), (0.320, 0.0095), (0.300, 0.0095)]
    parts = [
        kit.lathe("tube", tube, steel, at),
        kit.lathe("eyecup", [(0.050, 0.0120), (0.046, 0.0166), (0.030, 0.0172), (0.012, 0.0186), (0.000, 0.0198), (0.000, 0.0180), (0.030, 0.0140), (0.048, 0.0125)], rubber, at),
        kit.lathe("windage", [(0.012, 0.0095), (0.018, 0.0095), (0.0185, 0.0085), (0.026, 0.0085), (0.027, 0.0075), (0.027, 0)], steel, (x, at[1] + 0.176, z), "x", 28),
        kit.lathe("elevation", [(0.012, 0.0095), (0.018, 0.0095), (0.0185, 0.0085), (0.026, 0.0085), (0.027, 0.0075), (0.027, 0)], steel, (x, at[1] + 0.176, z), "z", 28),
    ]
    for y in (0.004, 0.092):
        parts.append(kit.lathe("ring", [(-0.007, 0.0114), (-0.007, 0.0142), (-0.006, 0.0150), (0.006, 0.0150), (0.007, 0.0142), (0.007, 0.0114)], mount, (x, y, z)))
        parts.append(kit.box("clamp", (0.007, 0.012, 0.008), mount, (x - 0.0165, y, z)))
        parts.append(kit.lathe("screw", [(-0.0055, 0), (-0.0055, 0.0024), (0.0055, 0.0024), (0.0055, 0)], steel, (x - 0.0165, y, z), "z", 16))
        parts.append(kit.box("foot", (0.0112, 0.013, 0.030), mount, (x - 0.004, y, z - 0.024)))
    parts += [
        kit.box("rail", (0.009, 0.122, 0.013), mount, (-0.0095, 0.046, 0.013)),
        kit.box("base", (0.010, 0.074, 0.026), mount, (-0.0035, 0.034, 0.000), 0.0015),
        kit.lathe("knob", [(-0.013, 0), (-0.013, 0.0105), (-0.0115, 0.0118), (-0.004, 0.0118), (-0.002, 0.0060), (0.004, 0.0060)], steel, (-0.0105, 0.034, 0.000), "x", 24),
    ]
    for p in parts:
        kit.unwrap(p)
    kit.join("m84", parts)
    lens = kit.glass("m84_lens")
    kit.lathe("m84_glass", [(0.0, 0.0138), (0.0006, 0.0138), (0.0008, 0)], lens, (x, at[1] + 0.034, z))
    kit.lathe("m84_objective", [(0.0, 0.0095), (0.0012, 0.0070), (0.0018, 0)], lens, (x, at[1] + 0.312, z))
    kit.export("ww2_m1_garand_m84", out)


def bayonet(out):
    """M1 bayonet: a 10 inch parkerized blade with fullers, black plastic grips. The origin is the ring's centre, on the bore."""
    kit.fresh()
    steel = kit.material("bayonet_steel", (0.17, 0.175, 0.17), 0.45, 0.9, seed=6)
    guard = kit.material("bayonet_guard", (0.075, 0.078, 0.074), 0.55, 0.85, seed=7)
    grip = kit.material("bayonet_grip", (0.020, 0.018, 0.017), 0.55, 0.0, seed=8)
    z = -0.037

    def section(y, half, thick, mid=0.0):
        """Edge below, spine above, a fuller each side."""
        t, f = thick / 2, thick * 0.28
        right = [(0.0004, -half), (t, -half * 0.45), (t, half * 0.05), (f, half * 0.2), (f, half * 0.62), (t, half * 0.78), (t, half)]
        ring = right + [(-px, pz) for px, pz in reversed(right)]
        return [(px, y, z + mid + pz) for px, pz in ring]
    blade = [section(0.004, 0.0125, 0.0052), section(0.150, 0.0120, 0.0050), section(0.205, 0.0112, 0.0044), section(0.232, 0.0080, 0.0034, -0.0010),
             section(0.248, 0.0040, 0.0022, -0.0020), section(0.2575, 0.0006, 0.0010, -0.0026)]
    parts = [
        kit.loft("blade", blade, steel),
        kit.lathe("ring", [(-0.0035, 0.0070), (-0.0035, 0.0100), (0.0035, 0.0100), (0.0035, 0.0070), (-0.0035, 0.0070)], guard),
        kit.box("guard", (0.0090, 0.0060, 0.047), guard, (0, 0, z + 0.0035), 0.0012),
        kit.box("pommel", (0.0170, 0.0230, 0.0260), guard, (0, -0.1025, z), 0.003),
        kit.box("latch", (0.0060, 0.0100, 0.0060), guard, (0, -0.099, z + 0.0145), 0.001),
        kit.box("tang", (0.0060, 0.094, 0.0215), guard, (0, -0.048, z)),
    ]
    for side in (-1, 1):
        parts.append(kit.box("scale", (0.0068, 0.0860, 0.0235), grip, (side * 0.0060, -0.0470, z), 0.0026))
        for k in range(9):
            parts.append(kit.box("rib", (0.0014, 0.0030, 0.0200), grip, (side * 0.0096, -0.0830 + 0.0090 * k, z), 0.0006))
        parts.append(kit.lathe("bolt", [(0, 0), (0, 0.0034), (side * 0.0012, 0.0030), (side * 0.0012, 0)], guard, (side * 0.0094, -0.0830, z), "x", 16))
    for p in parts:
        kit.unwrap(p)
    kit.join("bayonet", parts)
    kit.export("ww2_m1_garand_bayonet", out)


if __name__ == "__main__":
    source = kit.args()[0]
    rifle(source, None)
    scope(None)
    bayonet(None)
