#!/usr/bin/env python3
"""Scales the textures of a pack model down, in the glb and in the copies Godot extracted beside it.

	python3 tools/shrink_textures.py <model.glb> <size> [image name prefix...]

With no prefix every image is scaled. An image no larger than <size> is left alone, byte for byte.
The KHR_materials_specular map is dropped: Godot does not read it, so it only ships.
"""
import io
import json
import os
import struct
import sys

from PIL import Image


def main(path: str, size: int, prefixes: list[str]) -> None:
	data = open(path, "rb").read()
	length = struct.unpack("<I", data[12:16])[0]
	doc = json.loads(data[20:20 + length])
	blob = data[28 + length:]
	stem = os.path.splitext(path)[0]
	for material in doc.get("materials", []):
		material.get("extensions", {}).pop("KHR_materials_specular", None)
	for key in ("extensionsUsed", "extensionsRequired"):
		if key in doc:
			doc[key] = [e for e in doc[key] if e != "KHR_materials_specular"]
			if not doc[key]:
				del doc[key]
	views = [blob[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]] for v in doc["bufferViews"]]
	for image in doc.get("images", []):
		name = image.get("name", "")
		beside = "%s_%s.jpg" % (stem, name)
		if "specularf0" in name:
			views[image["bufferView"]] = None
			for extra in (beside, beside + ".import"):
				if os.path.exists(extra):
					os.remove(extra)
			continue
		if prefixes and not name.startswith(tuple(prefixes)):
			continue
		picture = Image.open(io.BytesIO(views[image["bufferView"]]))
		if max(picture.size) <= size:
			continue
		scale = size / max(picture.size)
		picture = picture.convert("RGB").resize((round(picture.width * scale), round(picture.height * scale)), Image.LANCZOS)
		out = io.BytesIO()
		picture.save(out, "JPEG", quality=92)
		views[image["bufferView"]] = out.getvalue()
		if os.path.exists(beside):
			open(beside, "wb").write(out.getvalue())
	_drop_images(doc, views)
	packed = bytearray()
	kept = []
	remap = {}
	for index, (view, content) in enumerate(zip(doc["bufferViews"], views)):
		if content is None:
			continue
		packed += b"\0" * (-len(packed) % 4)
		view["byteOffset"] = len(packed)
		view["byteLength"] = len(content)
		packed += content
		remap[index] = len(kept)
		kept.append(view)
	doc["bufferViews"] = kept
	for holder in doc.get("accessors", []) + doc.get("images", []):
		if "bufferView" in holder:
			holder["bufferView"] = remap[holder["bufferView"]]
	packed += b"\0" * (-len(packed) % 4)
	doc["buffers"][0]["byteLength"] = len(packed)
	head = json.dumps(doc, separators=(",", ":")).encode()
	head += b" " * (-len(head) % 4)
	with open(path, "wb") as f:
		f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(head) + len(packed)))
		f.write(struct.pack("<I4s", len(head), b"JSON") + head)
		f.write(struct.pack("<I4s", len(packed), b"BIN\0") + packed)


def _drop_images(doc: dict, views: list) -> None:
	"""Takes the specular images and their textures out, renumbering what points at the rest."""
	images = doc.get("images", [])
	keep = [i for i, image in enumerate(images) if "specularf0" not in image.get("name", "")]
	if len(keep) == len(images):
		return
	new_image = {old: new for new, old in enumerate(keep)}
	textures = doc.get("textures", [])
	kept_textures = [i for i, texture in enumerate(textures) if texture["source"] in new_image]
	new_texture = {old: new for new, old in enumerate(kept_textures)}
	doc["images"] = [images[i] for i in keep]
	doc["textures"] = [textures[i] for i in kept_textures]
	for texture in doc["textures"]:
		texture["source"] = new_image[texture["source"]]
	for material in doc.get("materials", []):
		pbr = material.get("pbrMetallicRoughness", {})
		for holder in (material, pbr):
			for key in [k for k in holder if k.endswith("Texture")]:
				holder[key]["index"] = new_texture[holder[key]["index"]]


if __name__ == "__main__":
	if len(sys.argv) < 3:
		sys.exit(__doc__)
	main(sys.argv[1], int(sys.argv[2]), sys.argv[3:])
