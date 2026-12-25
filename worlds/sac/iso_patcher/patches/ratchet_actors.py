"""Build Ratchet's optional slot 7 actors from the player's USA disc."""
import io
import struct
import zipfile


def _chunks(data):
    offset = 0
    while offset < len(data):
        tag, size = struct.unpack_from("<4sI", data, offset)
        end = offset + size + 4
        if size < 4 or end > len(data):
            raise ValueError(f"Bad actor chunk {tag!r}")
        yield tag, data[offset + 8:end]
        offset = end


def _pack(parts):
    return b"".join(struct.pack("<4sI", tag, len(data) + 4) + data for tag, data in parts)


def _one(values):
    value, = values
    return value


def _actor(archive, path, name):
    form, = _chunks(archive.read(path))
    if form[0] != b"FORM":
        raise ValueError("Expected a cooked actor")
    parts = list(_chunks(form[1]))
    geo = _one(data for tag, data in parts if tag == b"GEOB" and data[45:89].split(b"\0")[0] == name)
    return parts, geo


def _bones(geo):
    skeleton = _one(data for tag, data in _chunks(geo) if tag == b"SKEL")
    header, records = _chunks(skeleton)
    if records[0] != b"BONS" or len(records[1]) != header[1][1] * 76:
        raise ValueError("Unexpected skin bone layout")
    return [records[1][i+44:i+76].split(b"\0")[0] for i in range(0, len(records[1]), 76)]


def _remap(mesh, source, target, vertex_base=0):
    # MPAL maps the mesh's local blend indices to skeleton indices. Only
    # referenced bones need a match (standard Ratchet has two unused nodes).
    def submesh(data):
        for tag, chunk in _chunks(data):
            payload = chunk
            if tag == b"MPAL":
                ids = struct.unpack("<64H", payload)
                payload = struct.pack("<64H", *(target.index(source[i]) if i != 65535 else i for i in ids))
            if tag == b"MHDR" and vertex_base:
                pos, = struct.unpack_from("<I", payload, 19)
                payload = payload[:19] + struct.pack("<I", pos - vertex_base) + payload[23:]
            yield tag, payload
    return _pack((tag, _pack(submesh(data)) if tag == b"SMSH" else data) for tag, data in _chunks(mesh))


def _convert(parts, geo, jail, robot, instance, *, standard):
    source, target = _bones(geo), _bones(jail)
    if len(target) != 112 or len(source) != (114 if standard else 79):
        raise ValueError("Unexpected Ratchet rig")
    # Both files use the name and geometry hashes the slot 7 loader requests.
    skeleton = _one(v for k, v in _chunks(jail) if k == b"SKEL")
    lods = [v for k, v in _chunks(geo) if k == b"GLOD"]
    header = geo[8:33] + robot[33:89] + geo[89:92]
    geometry = _pack([(b"GEOH", header), (b"SKEL", skeleton), *((b"GLOD", v) for v in lods)])
    meshes = [_one(v for k, v in parts if k == b"MESH" and v[25:29] == lod[1:5]) for lod in lods]
    subs = [s for mesh in meshes for k, s in _chunks(mesh) if k == b"SMSH"]
    materials = {s[14:18] for s in subs}
    mats = [v for k, v in parts if k == b"MATL" and v[29:33] in materials]
    if len(mats) != len(materials):
        raise ValueError("Missing skin materials")
    table = dict(parts)[b"TBLK"]
    cook = dict(parts)[b"COOK"]
    start = 0
    if standard:
        textures = [v for k, v in parts if k == b"TEXR"]
    else:
        # Extract just the robot's indexed texture, CLUT and vertex packets
        # from Klunk's Lair. Offsets are relative to each COOK sub-block.
        tex = bytearray(_one(v for k, v in parts if k == b"TEXR" and b"KlunkRatchet_C.tga" in v))
        pixels, = struct.unpack_from("<I", tex, 92)
        palette, = struct.unpack_from("<I", tex, 156)
        if palette - pixels != 0x4000 or any(m[9:13] != tex[9:13] for m in mats):
            raise ValueError("Unexpected robot texture")
        struct.pack_into("<I", tex, 92, 0)
        struct.pack_into("<I", tex, 156, 0x4000)
        textures = [bytes(tex)]
        image = table[pixels:palette + 1024]
        packets = [struct.unpack_from("<II", s, 27) for s in subs]
        start = min(pos for pos, size in packets)
        end = (max(pos + size for pos, size in packets) + 63) & ~63
        base, = struct.unpack_from("<I", cook, 32)
        vertices = table[base + start:base + end]
        if len(vertices) != end - start or len(image) != 0x4400:
            raise ValueError("Truncated robot data")
        table = image + vertices
        cook = struct.pack("<10I", 3, 0, 0, len(table), 2, 0, len(image), 1, len(image), len(vertices))
    body = _pack([(b"PLAT", dict(parts)[b"PLAT"]), (b"COOK", cook),
                  *((b"TEXR", v) for v in textures), *((b"MATL", v) for v in mats),
                  *((b"MESH", _remap(v, source, target, start)) for v in meshes),
                  (b"GEOB", geometry), (b"GINS", instance), (b"TBLK", table)])
    return _pack([(b"FORM", body)])


def add_ratchet_actors(data):
    stream = io.BytesIO(data)
    with zipfile.ZipFile(stream, "a") as archive:
        _, jail = _actor(archive, "Actors/Ratchet/RatchetJail.san.cooked", b"RatchetJail")
        boss, robot = _actor(archive, "Levels/Level10_Boss/Level.san.cooked", b"KlunkRatchet")
        normal, ratchet = _actor(archive, "Actors/Ratchet/Ratchet.san.cooked", b"Ratchet")
        instance = _one(v for k, v in boss if k == b"GINS" and b"KlunkRatchet\0" in v)
        for folder, parts, geo in (("Klunk", boss, robot), ("Agent", normal, ratchet)):
            actor = _convert(parts, geo, jail, robot, instance, standard=folder == "Agent")
            info = zipfile.ZipInfo(f"Actors/{folder}Ratchet/KlunkRatchet.san.cooked")
            info.create_system = 0
            info.external_attr = 0x20
            # The PS2 archive reader hangs on stored entries; it needs Deflate.
            archive.writestr(info, actor, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return stream.getvalue()
