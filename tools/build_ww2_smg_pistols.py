"""Build the SMG and pistol models from the raw Sketchfab downloads.

blender -b -P tools/build_ww2_smg_pistols.py -- <out_dir> [--split] <id>...

Raw files live in $WW2_SRC/ww2_<id>/x/. Output follows the pack contract:
metres, origin at the grip, muzzle -Z in Godot (+Y in Blender), moving parts
as their own nodes. Parts are picked as "<object>#<n>" loose pieces, n counting
from the piece with the most faces; "<object>" alone takes every piece.
--split writes <id>_split.glb with every loose piece apart, for choosing picks.
"""
import glob
import math
import os
import sys

import bmesh
import bpy
import mathutils
import numpy as np

SRC = os.environ.get("WW2_SRC", "/home/gamedev/scratch/ww2-src")
W = "Bullet_Shell_low_MA_1_WaltherP38_0#%d"
# rot: turn about Z that puts the muzzle on +Y. length: real overall length.
# origin: the grip, as fractions of the gun without its magazine (from the rear,
# from the bottom). mag: (rear offset, bottom height, lean) as the same
# fractions, for magazines the source does not have in place.
CFG = {
    "m1911a1": {"rot": -90, "length": 0.216, "origin": (0.17, 0.36), "base": "frame",
                "groups": {"slide": ["%s_1911slide_0" % n for n in (
                               "Slide", "Iron Sights", "Barrel Bushing", "Plug", "Exctractor",
                               "Firing Pin", "Firing Pin Stop")],
                           "magazine": ["%s_1911magazine_0" % n for n in (
                               "Magazine", "Magazine Follower", "Bullet", "Bullet Casing", "Bullet Primer")],
                           "hammer": ["Hammer_1911frame_0"], "trigger": ["Trigger_1911frame_0"]}},
    "luger_p08": {"satin": True, "rot": 90, "length": 0.222, "origin": (0.17, 0.35), "base": "frame",
                  "groups": {"slide": ["defaultMaterial.001", "defaultMaterial.002", "defaultMaterial.003"],
                             "magazine": ["defaultMaterial.004"], "trigger": ["defaultMaterial"]}},
    "walther_p38": {"satin": True, "rot": 0, "length": 0.216, "origin": (0.17, 0.38), "base": "frame",
                    # Lies on its side in the source scene, right side up.
                    "lie": {"fwd": (-0.541, 0.841, 0.0), "right": (0.0, 0.0, 1.0), "below": -0.28},
                    "drop": [W % 14],
                    "groups": {"slide": [W % n for n in (5, 23, 28, 36, 38, 43, 46, 50, 52, 54)],
                               "hammer": [W % 11], "trigger": [W % 9]},
                    # No magazine is in the gun: a spare from the scene goes in.
                    # pieces, baseplate piece, baseplate spot (forward, up), lean.
                    "spare": {"pieces": [W % n for n in (4, 19, 27)], "foot": W % 19,
                              "at": (-0.808, -0.262), "lean": 14.0, "scale": 0.85}},
    "tt33": {"satin": True, "rot": 180, "length": 0.196, "origin": (0.18, 0.38), "base": "frame",
             "drop": ["Object_2#1", "Object_2#2", "Object_2#25"] + ["Object_2#%d" % n for n in range(7, 21)],
             "groups": {"slide": ["Object_3#0"], "magazine": ["Object_2#3", "Object_2#24"],
                        "trigger": ["Object_3#2"]},
             "mag_lift": 0.124},
    "thompson_m1a1": {"rot": 180, "length": 0.813, "origin": (0.43, 0.415), "base": "body",
                      "drop": ["bullet_M1A1_Thompson_0"],
                      "groups": {"bolt": ["bolt_M1A1_Thompson_0"], "magazine": ["mag_M1A1_Thompson_0"],
                                 "trigger": ["trigger_M1A1_Thompson_0"]}},
    "mp40": {"rot": 90, "length": 0.833, "origin": (0.3, 0.16), "base": "body",
             # The floor plate is its own piece: it leaves with the magazine.
             "absorb": "magazine",
             "groups": {"magazine": ["Object_3#5"], "bolt": ["Object_3#2", "Object_3#7"]}},
    "ppsh41": {"rot": -90, "length": 0.843, "origin": (0.344, 0.5), "base": "body",
               "groups": {"magazine": ["Circle.004_Material.001_0"],
                          "bolt": ["ppsh-41_3_low.006_Material.001_0#14"],
                          "trigger": ["ppsh-41_3_low.008_Material.001_0"]}},
    "sten_mk2": {"satin": True, "rot": 0, "length": 0.762, "origin": (0.35, 0.56), "base": "body",
                 "groups": {"magazine": ["Object_20"], "bolt": ["Object_14#1"]}},
    "m3_greasegun": {"rot": -90, "length": 0.757, "origin": (0.19, 0.32), "base": "body",
                     "groups": {"magazine": ["m3_low.004_DefaultMaterial_0"]},
                     # The source's front blade tops out below the peep: draw it up
                     # to the sight line. (half width, y from, y to, z above, new top)
                     "post": (0.0015, 0.32, 0.37, 0.158, 0.169)},
}


def pieces(ob):
    """Loose pieces of a mesh as lists of face indices, biggest first."""
    me = ob.data
    co = [v.co for v in me.vertices]
    ext = max(max(c[i] for c in co) - min(c[i] for c in co) for i in range(3))
    par = list(range(len(co)))

    def root(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    seen = {}
    for i, c in enumerate(co):
        key = tuple(round(x / (ext * 2e-5)) for x in c)
        if key in seen:
            par[root(i)] = root(seen[key])
        else:
            seen[key] = i
    for p in me.polygons:
        for v in p.vertices[1:]:
            par[root(v)] = root(p.vertices[0])
    out = {}
    for p in me.polygons:
        out.setdefault(root(p.vertices[0]), []).append(p.index)
    return sorted(out.values(), key=lambda f: -len(f))


def cut(ob, faces, name):
    """A copy of ob holding only the given faces."""
    new = ob.copy()
    new.data = ob.data.copy()
    new.name = name
    bpy.context.collection.objects.link(new)
    keep = set(faces)
    bm = bmesh.new()
    bm.from_mesh(new.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context="FACES")
    bm.to_mesh(new.data)
    bm.free()
    return new


def load(wid, rot):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = glob.glob("%s/ww2_%s/x/**/*.gltf" % (SRC, wid), recursive=True)[0]
    bpy.ops.import_scene.gltf(filepath=path)
    spin = mathutils.Matrix.Rotation(math.radians(rot), 4, "Z")
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    world = {o.name: spin @ o.matrix_world for o in meshes}
    for o in meshes:
        o.parent = None
        o.data = o.data.copy()
        o.data.transform(world[o.name])
        o.matrix_world = mathutils.Matrix.Identity(4)
    for o in [o for o in bpy.data.objects if o.type != "MESH"]:
        bpy.data.objects.remove(o)
    return meshes


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    out_dir = args.pop(0)
    split = "--split" in args
    for wid in [a for a in args if a != "--split"]:
        cfg = CFG[wid]
        meshes = load(wid, cfg["rot"])
        parts = []
        for o in meshes:
            for n, faces in enumerate(pieces(o)):
                parts.append((o.name, n, cut(o, faces, "%s#%d" % (o.name, n))))
            bpy.data.objects.remove(o)
        if split:
            export(os.path.join(out_dir, wid + "_split.glb"))
        else:
            build(wid, cfg, parts, out_dir)


# Iron sights as (forward, height) of the rear notch and the front post, and the
# origin of each accessory, in final Blender metres (y forward, z up).
SIGHTS = {
    "m1911a1": ((0.005, 0.086), (0.168, 0.086)),
    "luger_p08": ((-0.030, 0.087), (0.170, 0.087)),
    "walther_p38": ((-0.025, 0.071), (0.170, 0.066)),
    "tt33": ((-0.025, 0.074), (0.149, 0.073)),
    "thompson_m1a1": ((-0.075, 0.124), (0.445, 0.124)),
    "mp40": ((0.172, 0.150), (0.556, 0.154)),
    "ppsh41": ((0.110, 0.094), (0.480, 0.097)),
    "sten_mk2": ((0.015, 0.080), (0.305, 0.078)),
    "m3_greasegun": ((-0.035, 0.169), (0.340, 0.169)),
}
SOCKETS = {
    "luger_p08": {"magazine": (0.0, 0.047, 0.065)},
    "thompson_m1a1": {"magazine": (0.0, 0.140, 0.101)},
    "ppsh41": {"magazine": (0.0, 0.219, 0.057)},
    "sten_mk2": {"muzzle": (0.0, 0.400, 0.0519), "bayonet": (0.0, 0.495, 0.0519)},
    "m3_greasegun": {"muzzle": (0.0, 0.405, 0.1129)},
}


def empties(wid, x):
    """The sight line and the accessory sockets the rig reads."""
    rear, front = SIGHTS[wid]
    at = {"sight_rear": (x,) + rear, "sight_front": (x,) + front}
    at.update({"socket_" + m: p for m, p in SOCKETS.get(wid, {}).items()})
    for name, where in at.items():
        e = bpy.data.objects.new(name, None)
        e.location = where
        bpy.context.scene.collection.objects.link(e)


def stand_up(parts, keep):
    """For a gun photographed lying on its left-side-up: keep its pieces and
    turn it upright, barrel along +Y."""
    import numpy as np
    out = []
    for name, n, ob in parts:
        c = sum((v.co for v in ob.data.vertices), mathutils.Vector()) / len(ob.data.vertices)
        if "%s#%d" % (name, n) in keep:
            out.append((name, n, ob))
        else:
            bpy.data.objects.remove(ob)

    def axes(obs):
        a = np.array([v.co[:] for o in obs for v in o.data.vertices])
        w, v = np.linalg.eigh(np.cov((a - a.mean(0)).T))
        return v

    side = axes([o for _, _, o in out])[:, 0]
    side = mathutils.Vector(side.tolist())
    if side.z < 0:
        side.negate()
    barrel = next(o for name, n, o in out if "%s#%d" % (name, n) == keep[0])
    fwd = mathutils.Vector(axes([barrel])[:, 2].tolist())
    return out, side, fwd


def export(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True,
                              export_image_format="JPEG", export_jpeg_quality=92)


def match(selectors, name, n):
    return name in selectors or "%s#%d" % (name, n) in selectors


def bounds(obs):
    co = [v.co for o in obs for v in o.data.vertices]
    return (mathutils.Vector([min(c[i] for c in co) for i in range(3)]),
            mathutils.Vector([max(c[i] for c in co) for i in range(3)]))


def seat(obs, foot, spare, turn):
    """Stand a loose magazine up in the grip, baseplate down."""
    import numpy as np
    for o in obs:
        o.data.transform(turn)
    a = np.array([v.co[:] for o in obs for v in o.data.vertices])
    mid = a.mean(0)
    vec = np.linalg.eigh(np.cov((a - mid).T))[1]
    long = mathutils.Vector(vec[:, 2].tolist())
    thin = mathutils.Vector(vec[:, 0].tolist())
    heel = sum((v.co for v in foot.data.vertices), mathutils.Vector()) / len(foot.data.vertices)
    centre = mathutils.Vector(mid.tolist())
    if long.dot(centre - heel) < 0:
        long.negate()
    wide = thin.cross(long)
    lean = math.radians(spare["lean"])
    up = mathutils.Vector((0.0, math.sin(lean), math.cos(lean)))
    side = mathutils.Vector((1.0, 0.0, 0.0))
    frm = mathutils.Matrix((thin, wide, long))
    to = mathutils.Matrix((side, side.cross(up), up)).transposed()
    low = min((v.co - centre).dot(long) for o in obs for v in o.data.vertices)
    at = mathutils.Vector((0.0, spare["at"][0], spare["at"][1]))
    move = (mathutils.Matrix.Translation(at) @ (to @ frm).to_4x4()
            @ mathutils.Matrix.Scale(spare["scale"], 4)
            @ mathutils.Matrix.Translation(-(centre + long * low)))
    for o in obs:
        o.data.transform(move)


def build(wid, cfg, parts, out_dir):
    kept = []
    lie = cfg.get("lie")
    spare = cfg.get("spare")
    loose, foot = [], None
    for name, n, ob in parts:
        if spare and match(spare["pieces"], name, n):
            loose.append(ob)
            if match([spare["foot"]], name, n):
                foot = ob
            continue
        gone = match(cfg.get("drop", []), name, n)
        if lie:
            lo, hi = bounds([ob])
            gone = gone or "Walther" not in name or (lo.y + hi.y) / 2 > lie["below"]
        if gone:
            bpy.data.objects.remove(ob)
            continue
        node = next((g for g, sel in cfg["groups"].items() if match(sel, name, n)), cfg["base"])
        kept.append((node, ob))
    if lie:
        right = mathutils.Vector(lie["right"]).normalized()
        fwd = mathutils.Vector(lie["fwd"]).normalized()
        turn = mathutils.Matrix((right, fwd, right.cross(fwd))).to_4x4()
        for _, ob in kept:
            ob.data.transform(turn)
    if spare:
        seat(loose, foot, spare, turn)
        kept += [("magazine", o) for o in loose]
    if "absorb" in cfg:
        lo, hi = bounds([o for g, o in kept if g == cfg["absorb"]])
        pad = (hi - lo) * 0.05

        def inside(ob):
            a, b = bounds([ob])
            mid = (a + b) / 2
            return all(lo[i] - pad[i] <= mid[i] <= hi[i] + pad[i] for i in range(3))

        kept = [(cfg["absorb"] if g == cfg["base"] and inside(o) else g, o) for g, o in kept]
    solid = [o for g, o in kept if g != "magazine"]
    lo, hi = bounds(solid)
    k = cfg["length"] / (hi.y - lo.y)
    # Centre on the bore, not on whatever handle sticks out of one side.
    ahead = [v.co.x for o in solid for v in o.data.vertices if v.co.y > hi.y - (hi.y - lo.y) * 0.01]
    at = mathutils.Vector(((min(ahead) + max(ahead)) / 2, lo.y + (hi.y - lo.y) * cfg["origin"][0],
                           lo.z + (hi.z - lo.z) * cfg["origin"][1]))
    move = mathutils.Matrix.Scale(k, 4) @ mathutils.Matrix.Translation(-at)
    top = cfg.get("top")
    if top:
        line = lo.z + (hi.z - lo.z) * top[1]
        kept = [(top[0] if g == cfg["base"] and bounds([o])[0].z > line else g, o) for g, o in kept]
    for node, ob in kept:
        ob.data.transform(move)
        if node == "magazine" and "mag_lift" in cfg:
            ob.data.transform(mathutils.Matrix.Translation((0.0, 0.0, cfg["mag_lift"])))
        if "post" in cfg:
            half, y0, y1, above, top_z = cfg["post"]
            tip = [v for v in ob.data.vertices if abs(v.co.x) < half and y0 < v.co.y < y1 and v.co.z > above]
            rise = top_z - max((v.co.z for v in tip), default=top_z)
            for v in tip:
                v.co.z += rise
    for node in sorted({g for g, _ in kept}):
        obs = [o for g, o in kept if g == node]
        bpy.ops.object.select_all(action="DESELECT")
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1:
            bpy.ops.object.join()
        obs[0].name = node
        obs[0].data.name = node
    if cfg.get("satin"):
        satin()
    shrink()
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lo, hi = bounds(meshes)
    tip = [v.co for o in meshes for v in o.data.vertices if v.co.y > hi.y - 0.004]
    bore = sum(tip, mathutils.Vector()) / len(tip)
    empties(wid, bore.x)
    export(os.path.join(out_dir, "ww2_" + wid + ".glb"))
    print("BUILT", wid, "nodes", sorted(o.name for o in meshes),
          "muzzle %.3f offset (%.4f, %.4f, 0)" % (hi.y, bore.x, bore.z),
          "godot y %.3f..%.3f rear z %.3f" % (lo.z, hi.z, -lo.y))


def satin():
    """Near-black full metal reads as a flat silhouette with nothing to reflect:
    half the metalness and a lifted colour map let the light model the steel."""
    feeds = {"Base Color": set(), "Metallic": set()}
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        for link in m.node_tree.links:
            if link.to_node.type != "BSDF_PRINCIPLED" or link.to_socket.name not in feeds:
                continue
            node = link.from_node
            while node.type != "TEX_IMAGE" and any(i.is_linked for i in node.inputs):
                node = next(i for i in node.inputs if i.is_linked).links[0].from_node
            if node.type == "TEX_IMAGE":
                feeds[link.to_socket.name].add(node.image)
    for name, images in feeds.items():
        for im in images:
            px = np.empty(len(im.pixels), dtype=np.float32)
            im.pixels.foreach_get(px)
            if name == "Metallic":
                px[2::4] *= 0.5
            else:
                for c in range(3):
                    px[c::4] = px[c::4] ** 0.78
            im.pixels.foreach_set(px)
            im.update()
            im.pack()


def shrink():
    """Colour maps at 2048, the rest at 1024: sharp on screen, small in the pack."""
    colour = set()
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        for link in m.node_tree.links:
            if link.from_node.type == "TEX_IMAGE" and link.to_socket.name == "Base Color":
                colour.add(link.from_node.image)
    for im in bpy.data.images:
        cap = 2048 if im in colour else 1024
        if max(im.size) > cap:
            f = cap / max(im.size)
            im.scale(int(im.size[0] * f), int(im.size[1] * f))
            im.pack()


if __name__ == "__main__":
    main()
