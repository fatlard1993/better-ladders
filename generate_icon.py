#!/usr/bin/env python3
"""Generate Better Ladders' mod menu icon: the mod's own 3D ladder, two
blocks tall, standing on its own on the grass with its shadow beside it.

Inventory-style isometric, three screen pixels to a texel. The ladder is the
mod's block model (models/block/ladder.json) drawn element by element with
vanilla's ladder texture and each face's own uv, so the rails' sides and the
rungs' tops show against open sky; nothing holds it up, because these ladders
need no wall. Its shadow on the grass is the same boxes swept along the light.

Pure stdlib PNG reader and writer (zlib + struct) so it runs without Pillow, the
same script generated art approach as the rest of the suite. Deterministic:
re-running produces identical bytes.

Usage: python3 generate_icon.py [path/to/minecraft.jar]
"""

import glob
import json
import os
import struct
import sys
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "src/main/resources/assets/better-ladders-justfatlard/icon.png")

_JAR = None


def minecraft_version():
    """The version this mod targets, so the sprite is cut from the same jar the
    mod is built against rather than whatever happens to be cached."""
    path = os.path.join(HERE, "gradle.properties")
    if not os.path.exists(path):
        return None
    for line in open(path):
        key, sep, value = line.partition("=")
        if sep and key.strip() == "minecraft_version":
            return value.strip()
    return None


def find_jar():
    """Loom caches the remapped Minecraft jars after a build; that is where the
    vanilla art comes from. Override with an argument or $MINECRAFT_JAR."""
    global _JAR
    if _JAR:
        return _JAR
    if len(sys.argv) > 1:
        _JAR = sys.argv[1]
        return _JAR
    if os.environ.get("MINECRAFT_JAR"):
        _JAR = os.environ["MINECRAFT_JAR"]
        return _JAR
    cache = os.path.expanduser("~/.gradle/caches/fabric-loom")
    names = ("minecraft-merged.jar", "minecraft-client.jar")
    found = []
    version = minecraft_version()
    if version:
        for name in names:
            found += glob.glob(os.path.join(cache, version, name))
    if not found:
        for name in names:
            found += glob.glob(os.path.join(cache, "*", name))
    if not found:
        sys.exit("no cached Minecraft jar found: build the mod once, "
                 "or pass a jar path as the first argument")
    _JAR = max(found, key=os.path.getmtime)
    return _JAR


def vanilla(name):
    """Read assets/minecraft/textures/<name> out of the vanilla jar."""
    with zipfile.ZipFile(find_jar()) as jar:
        return decode_png(jar.read("assets/minecraft/textures/" + name))


def decode_png(data):
    """Minimal PNG reader: no interlacing, every colour type and bit depth
    vanilla actually ships. Returns rows of RGBA tuples."""
    pos = 8
    idat = b""
    width = height = depth = ctype = None
    palette = trns = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            assert interlace == 0, "interlaced PNG not supported"
        elif tag == b"PLTE":
            palette = body
        elif tag == b"tRNS":
            trns = body
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = (width * channels * depth + 7) // 8
    step = max(1, (channels * depth) // 8)
    raw = zlib.decompress(idat)
    out = bytearray(stride * height)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        filt = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if filt == 1:
            for i in range(step, stride):
                line[i] = (line[i] + line[i - step]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                b = prev[i]
                c = prev[i - step] if i >= step else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line

    pixels = []
    if depth < 8:
        per = 8 // depth
        mask = (1 << depth) - 1
        for y in range(height):
            base = y * stride
            row = []
            for x in range(width):
                i = x * channels
                value = (out[base + i // per] >> (8 - depth * (i % per + 1))) & mask
                if ctype == 3:
                    r, g, b = palette[value * 3:value * 3 + 3]
                    a = trns[value] if trns and value < len(trns) else 255
                    row.append((r, g, b, a))
                else:
                    v = value * 255 // mask
                    row.append((v, v, v, 255))
            pixels.append(row)
        return pixels

    for y in range(height):
        base = y * stride
        row = []
        for x in range(width):
            i = base + x * channels
            if ctype == 6:
                row.append(tuple(out[i:i + 4]))
            elif ctype == 2:
                row.append((out[i], out[i + 1], out[i + 2], 255))
            elif ctype == 4:
                row.append((out[i], out[i], out[i], out[i + 1]))
            elif ctype == 0:
                row.append((out[i], out[i], out[i], 255))
            else:
                r, g, b = palette[out[i] * 3:out[i] * 3 + 3]
                a = trns[out[i]] if trns and out[i] < len(trns) else 255
                row.append((r, g, b, a))
        pixels.append(row)
    return pixels


def write_png(path, pixels):
    """pixels: rows of RGBA tuples."""
    height = len(pixels)
    width = len(pixels[0])
    raw = b"".join(b"\x00" + b"".join(bytes(px) for px in row) for row in pixels)

    def chunk(tag, body):
        c = tag + body
        return struct.pack(">I", len(body)) + c + struct.pack(">I", zlib.crc32(c))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%dx%d)" % (path, width, height))


ASSETS = os.path.join(HERE, "src/main/resources/assets")
SIZE = 128
SKY = (0x8E, 0xB4, 0xEC, 0xFF)
RIM = (0x16, 0x17, 0x1C, 0xFF)
GRASS_TINT = (0x91, 0xBD, 0x59)
# Inventory lighting: tops full, the face toward +z a little down, toward +x further.
LIGHT = {"up": 1.0, "south": 0.8, "east": 0.6}


def shade(px, factor):
    return (min(255, int(px[0] * factor)), min(255, int(px[1] * factor)),
            min(255, int(px[2] * factor)), px[3])


def tint(px, colour):
    return (px[0] * colour[0] // 255, px[1] * colour[1] // 255,
            px[2] * colour[2] // 255, px[3])


def own(path):
    with open(os.path.join(ASSETS, path), "rb") as f:
        return decode_png(f.read())


def model(path):
    with open(os.path.join(ASSETS, path)) as f:
        return json.load(f)["elements"]


class Canvas:
    """A 128px square in the isometric view of an inventory block, K screen
    pixels to a texel: x runs down to the right, z down to the left, y up.
    Faces are textures laid texel for texel, sheared to the view, never
    smoothed; a depth buffer sorts what hides what."""

    def __init__(self, ox, oy, k):
        self.ox, self.oy, self.k = ox, oy, k
        self.px = [[SKY] * SIZE for _ in range(SIZE)]
        self.depth = [[None] * SIZE for _ in range(SIZE)]

    def put(self, sx, sy, d, colour):
        if 0 <= sx < SIZE and 0 <= sy < SIZE and colour[3] > 127:
            if self.depth[sy][sx] is None or d >= self.depth[sy][sx]:
                self.depth[sy][sx] = d
                self.px[sy][sx] = colour[:3] + (255,)

    def box(self, lo, hi, faces):
        """An axis-aligned box from lo to hi (x, y, z, in texels). faces maps
        "up", "south" (+z) and "east" (+x) to colour(a, b, c) of the world point
        on that face, or None to leave the face out."""
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        k = self.k
        xs = [(x - z) * k for x in (x0, x1) for z in (z0, z1)]
        ys = [((x + z) / 2 - y) * k for x in (x0, x1) for z in (z0, z1) for y in (y0, y1)]
        e = 1e-6
        for sy in range(int(min(ys)) + self.oy - 1, int(max(ys)) + self.oy + 2):
            for sx in range(int(min(xs)) + self.ox - 1, int(max(xs)) + self.ox + 2):
                X = (sx - self.ox + 0.5) / k
                Y = (sy - self.oy + 0.5) / k
                s = 2 * (Y + y1)
                x, z = (s + X) / 2, (s - X) / 2
                if faces.get("up") and x0 - e <= x < x1 + e and z0 - e <= z < z1 + e:
                    self.lay(sx, sy, x + y1 + z, faces["up"](x, y1, z), "up")
                    continue
                z = x1 - X
                y = (x1 + z) / 2 - Y
                if faces.get("east") and z0 - e <= z < z1 + e and y0 - e <= y < y1 + e:
                    self.lay(sx, sy, x1 + y + z, faces["east"](x1, y, z), "east")
                    continue
                x = X + z1
                y = (x + z1) / 2 - Y
                if faces.get("south") and x0 - e <= x < x1 + e and y0 - e <= y < y1 + e:
                    self.lay(sx, sy, x + y + z1, faces["south"](x, y, z1), "south")

    def lay(self, sx, sy, d, colour, face):
        if colour is not None:
            self.put(sx, sy, d, shade(colour, LIGHT[face]))

    def rimmed(self):
        out = [row[:] for row in self.px]
        for y in range(SIZE):
            for x in range(SIZE):
                if self.depth[y][x] is not None:
                    continue
                if any(0 <= y + dy < SIZE and 0 <= x + dx < SIZE
                       and self.depth[y + dy][x + dx] is not None
                       for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    out[y][x] = RIM
        return out


def texel(tex, u, v):
    return tex[int(v) % 16][int(u) % 16]


def face_uv(el, name, m):
    """The texel a model point m shows on the element's face, by the model
    format's own rules for which way each face's uv runs."""
    (fx, fy, fz), (tx, ty, tz) = el["from"], el["to"]
    u0, v0, u1, v1 = el["faces"][name]["uv"]
    mx, my, mz = m

    def lerp(a, b, t0, t1, t):
        return a + (b - a) * ((t - t0) / (t1 - t0) if t1 != t0 else 0)

    if name == "north":
        return lerp(u0, u1, tx, fx, mx), lerp(v0, v1, ty, fy, my)
    if name == "south":
        return lerp(u0, u1, fx, tx, mx), lerp(v0, v1, ty, fy, my)
    if name == "east":
        return lerp(u0, u1, tz, fz, mz), lerp(v0, v1, ty, fy, my)
    if name == "west":
        return lerp(u0, u1, fz, tz, mz), lerp(v0, v1, ty, fy, my)
    if name == "up":
        return lerp(u0, u1, fx, tx, mx), lerp(v0, v1, fz, tz, mz)
    return lerp(u0, u1, fx, tx, mx), lerp(v0, v1, tz, fz, mz)


def place(c, elements, tex, origin, cut=None):
    """Draw a ladder model's elements in the block at origin, turned to face
    the viewer's left (+z): the model's back, built against z = 16, goes to
    -z. cut keeps only model y in [cut0, cut1). Returns the boxes drawn."""
    bx, by, bz = origin
    boxes = []
    for el in elements:
        (fx, fy, fz), (tx, ty, tz) = el["from"], el["to"]
        if cut:
            fy, ty = max(fy, cut[0]), min(ty, cut[1])
            if fy >= ty:
                continue
        lo = (bx + 16 - tx, by + fy, bz + 16 - tz)
        hi = (bx + 16 - fx, by + ty, bz + 16 - fz)
        to_model = lambda a, b, cc: (bx + 16 - a, b - by, bz + 16 - cc)
        names = {"up": "up", "south": "north", "east": "west"}

        def painter(world_face, el=el, to_model=to_model):
            name = names[world_face]
            if name not in el["faces"]:
                return None

            def colour(a, b, cc):
                u, v = face_uv(el, name, to_model(a, b, cc))
                u0, v0, u1, v1 = el["faces"][name]["uv"]
                u = min(max(int(u), int(min(u0, u1))), int(max(u0, u1)) - 1)
                v = min(max(int(v), int(min(v0, v1))), int(max(v0, v1)) - 1)
                return tex[v][u]
            return colour
        c.box(lo, hi, {f: painter(f) for f in ("up", "south", "east")})
        boxes.append((lo, hi))
    return boxes


SHADOW = 0.62
# Sunlight from behind and above: each texel of height throws its shadow
# this far toward the viewer's left (+z), far enough that the rungs' shadows
# come apart and the ground shows a ladder.
THROW = 1.25


def textures():
    t = {n: vanilla("block/%s.png" % n) for n in ("ladder", "grass_block_side", "grass_block_top")}
    t["grass_top"] = [[tint(p, GRASS_TINT) for p in row] for row in t["grass_block_top"]]
    t["ladder_model"] = model("minecraft/models/block/ladder.json")
    return t


def build_icon():
    t = textures()
    c = Canvas(56, 92, 3)
    # Two blocks of ladder standing in open air, nothing behind them: the
    # model's back sits at z = 0, so the block it occupies starts at -1.
    boxes = []
    for y in (0, 16):
        boxes += place(c, t["ladder_model"], t["ladder"], (0, y, -1))

    # Its shadow on the ground: every box swept along the light to y = 0.
    shadows = [(lo[0], lo[2] + lo[1] * THROW, hi[0], hi[2] + hi[1] * THROW) for lo, hi in boxes]

    def ground(a, b, cc):
        colour = texel(t["grass_top"], a, cc)
        if any(x0 <= a < x1 and z0 <= cc < z1 for x0, z0, x1, z1 in shadows):
            return shade(colour, SHADOW)
        return colour

    side = t["grass_block_side"]
    # Drawn after the ladder; the depth buffer keeps the ladder in front.
    c.box((-6, -6, -6), (22, 0, 48), {
        "up": ground,
        "south": lambda a, b, cc: texel(side, a, -b),
        "east": lambda a, b, cc: texel(side, -cc, -b),
    })
    return c.rimmed()


if __name__ == "__main__":
    icon = build_icon()
    assert len(icon) == 128 and len(icon[0]) == 128, "mod menu icons are 128x128"
    write_png(OUT, icon)
