#!/usr/bin/env python3
"""The Fridge at 3 a.m. - one deterministic PNG, Python stdlib only.

Joke, readable at thumbnail size: inside the lit fridge at night, a big
cake sits on its plate with one wedge missing -- and that slice, on tiny
legs, is tiptoeing away to the right while a milk carton and a cheese
wedge stare at it with guilty sideways eyes. No text, no panels.
"""
import math
import os
import struct
import zlib

W = H = 1024

# palette (bold, high contrast)
NAVY = (18, 24, 54)        # night / outlines
WALL = (214, 236, 242)     # fridge interior
WALL_D = (168, 205, 219)   # interior shade
SHELF = (240, 250, 252)
SHELF_EDGE = (120, 165, 185)
GLOW = (255, 244, 190)     # fridge light
CAKE = (255, 214, 150)     # sponge
FROST = (244, 114, 160)    # pink frosting
FROST_D = (205, 72, 124)
CHERRY = (214, 40, 57)
PLATE = (255, 255, 255)
MILK = (250, 252, 255)
MILK_BLUE = (52, 120, 198)
CHEESE = (255, 196, 64)
CHEESE_D = (232, 158, 32)
WHITE = (255, 255, 255)
BLACK = (20, 20, 30)
CRUMB = (190, 130, 70)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0, x1 = max(0, int(x0)), min(self.w - 1, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h - 1, int(y1))
        row = bytes(c) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(cx - dx, y, cx + dx, y, c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def ring(self, cx, cy, r, thick, c):
        for y in range(int(cy - r - thick), int(cy + r + thick) + 1):
            for x in range(int(cx - r - thick), int(cx + r + thick) + 1):
                d = math.hypot(x - cx, y - cy)
                if r - thick <= d <= r + thick:
                    self.set(x, y, c)

    def polygon(self, pts, c):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(nodes[i], y, nodes[i + 1], y, c)

    def line(self, x1, y1, x2, y2, thick, c):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1)) + 1)
        r = thick / 2
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, c)

    def outline_ellipse(self, cx, cy, rx, ry, thick, c):
        steps = 360
        for i in range(steps + 1):
            a = 2 * math.pi * i / steps
            self.circle(cx + rx * math.cos(a), cy + ry * math.sin(a),
                        thick / 2, c)


def eyes(cv, cx, cy, gap, r, look_dx, look_dy=0):
    """Pair of cartoon eyes glancing sideways (guilty)."""
    for s in (-1, 1):
        ex = cx + s * gap
        cv.circle(ex, cy, r + 4, NAVY)
        cv.circle(ex, cy, r, WHITE)
        cv.circle(ex + look_dx, cy + look_dy, r * 0.45, BLACK)
        cv.circle(ex + look_dx + r * 0.16, cy + look_dy - r * 0.16,
                  r * 0.14, WHITE)


def draw():
    cv = Canvas(W, H, NAVY)

    # --- fridge interior: rounded-ish box of cold light in the dark ---
    cv.rect(56, 40, 968, 984, WALL)
    cv.rect(56, 40, 968, 120, WALL_D)            # top shade
    cv.rect(56, 40, 96, 984, WALL_D)             # left shade
    cv.rect(928, 40, 968, 984, WALL_D)           # right shade
    # fridge light bulb + glow at top centre (kept modest so it reads
    # as a lamp, not a UFO hovering over the top shelf)
    cv.ellipse(512, 140, 190, 58, GLOW)
    cv.circle(512, 108, 34, GLOW)
    cv.circle(512, 108, 34, (255, 230, 130))
    cv.ring(512, 108, 34, 5, NAVY)
    cv.rect(488, 62, 536, 80, NAVY)              # bulb socket

    # moon + stars seen... no window in a fridge: instead a small clock
    # showing 3 o'clock on the back wall, top-right. No text needed.
    cv.circle(842, 208, 62, NAVY)
    cv.circle(842, 208, 54, WHITE)
    cv.line(842, 208, 842, 172, 9, NAVY)         # minute hand up (12)
    cv.line(842, 208, 876, 208, 11, CHERRY)      # hour hand right (3)
    cv.circle(842, 208, 8, NAVY)

    # --- top shelf: sleepy background jars (simple silhouettes) ---
    cv.rect(96, 330, 928, 352, SHELF)
    cv.rect(96, 352, 928, 366, SHELF_EDGE)
    # jar 1
    cv.rect(150, 226, 238, 330, (170, 220, 180))
    cv.rect(142, 206, 246, 228, NAVY)
    eyes(cv, 194, 278, 22, 15, 7, 3)             # glancing right/down
    # jar 2 (jam)
    cv.rect(286, 246, 362, 330, (240, 150, 170))
    cv.rect(278, 228, 370, 248, CHERRY)
    eyes(cv, 324, 292, 20, 14, 7, 3)
    # egg carton hint: three eggs
    for i, ex in enumerate((470, 545, 620)):
        cv.ellipse(ex, 292, 34, 42, WHITE)
        cv.outline_ellipse(ex, 292, 34, 42, 5, NAVY)
    eyes(cv, 545, 292, 18, 13, 6, 3)             # middle egg watches too

    # --- main shelf (the stage) ---
    cv.rect(96, 742, 928, 766, SHELF)
    cv.rect(96, 766, 928, 782, SHELF_EDGE)
    # bottom darkness below shelf
    cv.rect(96, 782, 928, 944, (140, 180, 198))
    cv.ellipse(512, 860, 300, 46, (120, 162, 182))

    # --- milk carton standing guard, left ---
    mx, my = 150, 742                            # base-left on shelf
    cv.rect(mx, my - 250, mx + 130, my, MILK)    # body
    cv.polygon([(mx, my - 250), (mx + 65, my - 322), (mx + 130, my - 250)],
               MILK_BLUE)                        # gable top
    cv.rect(mx, my - 160, mx + 130, my - 96, MILK_BLUE)   # label band
    cv.circle(mx + 65, my - 128, 24, WHITE)      # droplet badge
    cv.polygon([(mx + 65, my - 156), (mx + 46, my - 120),
                (mx + 84, my - 120)], MILK_BLUE)
    # outline
    cv.line(mx, my - 250, mx, my, 7, NAVY)
    cv.line(mx + 130, my - 250, mx + 130, my, 7, NAVY)
    cv.line(mx, my, mx + 130, my, 7, NAVY)
    cv.line(mx, my - 250, mx + 65, my - 322, 7, NAVY)
    cv.line(mx + 65, my - 322, mx + 130, my - 250, 7, NAVY)
    eyes(cv, mx + 65, my - 205, 30, 20, 10, 2)   # staring right at slice
    # guard arms: one pointing right
    cv.line(mx + 130, my - 180, mx + 196, my - 214, 13, NAVY)
    cv.circle(mx + 200, my - 216, 13, NAVY)

    # --- the big cake, centre, one wedge missing ---
    cx, cy = 520, 640                            # cake centre
    # plate
    cv.ellipse(cx, 736, 250, 34, NAVY)
    cv.ellipse(cx, 730, 250, 34, PLATE)
    cv.ellipse(cx, 728, 196, 24, (220, 235, 242))
    # cake body: side + top
    cv.rect(cx - 210, cy - 60, cx + 210, cy + 84, CAKE)
    cv.ellipse(cx, cy + 84, 210, 44, CAKE)      # bottom curve
    cv.ellipse(cx, cy - 60, 210, 58, FROST)     # frosted top
    # frosting drips down the side
    for dx, ln in ((-190, 44), (-130, 66), (-60, 40), (20, 62),
                   (95, 42), (165, 60)):
        cv.rect(cx + dx - 22, cy - 64, cx + dx + 22, cy - 64 + ln, FROST)
        cv.circle(cx + dx, cy - 64 + ln, 22, FROST)
    # sponge layer stripe
    cv.rect(cx - 210, cy + 30, cx + 210, cy + 48, FROST_D)
    # outline sides/bottom
    cv.line(cx - 210, cy - 60, cx - 210, cy + 84, 8, NAVY)
    cv.line(cx + 210, cy - 60, cx + 210, cy + 84, 8, NAVY)
    cv.outline_ellipse(cx, cy - 60, 210, 58, 8, NAVY)
    # cherries on top
    for dx, dy in ((-140, -78), (-45, -96), (55, -92), (140, -74)):
        cv.circle(cx + dx, cy + dy, 25, NAVY)
        cv.circle(cx + dx, cy + dy, 21, CHERRY)
        cv.circle(cx + dx - 7, cy + dy - 7, 6, WHITE)
    # THE MISSING WEDGE: a triangular notch cut out of the cake's
    # right side, point toward the cake's centre -- the classic
    # "one slice is gone" silhouette. The notch is filled with the
    # fridge-wall colour (empty space) and only its two cut edges
    # are outlined, in exposed-sponge pale yellow just inside them.
    notch = [(cx + 214, cy - 88), (cx + 214, cy + 96), (cx + 24, cy + 4)]
    cv.polygon(notch, WALL)
    # (No sponge strip along the cut: it read as a tongue/ramp. The
    # clean triangular notch makes the cake look like an open mouth
    # chasing its own runaway slice -- the joke lands faster.)
    cv.line(cx + 214, cy - 88, cx + 24, cy + 4, 8, NAVY)    # upper cut
    cv.line(cx + 24, cy + 4, cx + 214, cy + 96, 8, NAVY)    # lower cut
    # cake's own worried eyes, looking right at the escapee
    eyes(cv, cx - 105, cy + 6, 34, 23, 11, 0)
    cv.line(cx - 150, cy + 52, cx - 62, cy + 52, 8, NAVY)  # flat mouth

    # crumb trail from cake to the runaway slice
    for (x, y, r) in ((760, 726, 9), (792, 736, 7), (724, 738, 6),
                      (820, 728, 6)):
        cv.circle(x, y, r, CRUMB)

    # --- the runaway slice, right, on tiny legs ---
    sx, sy = 852, 640                            # slice tip area
    # legs first (behind body): mid-stride
    cv.line(sx - 18, sy + 74, sx - 52, sy + 118, 14, NAVY)
    cv.line(sx - 52, sy + 118, sx - 24, sy + 122, 14, NAVY)   # foot
    cv.line(sx + 34, sy + 74, sx + 66, sy + 104, 14, NAVY)
    cv.line(sx + 66, sy + 104, sx + 94, sy + 98, 14, NAVY)    # foot
    # wedge body: tall frosted back on the right, tip pointing left
    cv.polygon([(sx - 78, sy + 66), (sx + 62, sy - 92),
                (sx + 62, sy + 76)], CAKE)
    cv.polygon([(sx - 78, sy + 66), (sx + 62, sy - 92),
                (sx + 62, sy - 58), (sx - 40, sy + 60)], FROST)
    cv.rect(sx + 34, sy - 92, sx + 62, sy + 76, FROST)         # frosted back
    cv.line(sx - 78, sy + 66, sx + 62, sy - 92, 8, NAVY)
    cv.line(sx + 62, sy - 92, sx + 62, sy + 76, 8, NAVY)
    cv.line(sx + 62, sy + 76, sx - 78, sy + 66, 8, NAVY)
    # cherry riding on top
    cv.circle(sx + 44, sy - 112, 25, NAVY)
    cv.circle(sx + 44, sy - 112, 21, CHERRY)
    cv.circle(sx + 37, sy - 119, 6, WHITE)
    # slice's eyes looking back left (caught!)
    eyes(cv, sx + 2, sy + 18, 24, 17, -8, -2)
    cv.circle(sx + 2, sy + 52, 9, NAVY)          # little "o" mouth

    # motion lines behind the slice
    for dy in (-30, 6, 42):
        cv.line(sx - 128, sy + dy, sx - 92, sy + dy, 9, NAVY)

    # --- cheese wedge witness, bottom shelf front-right ---
    # (small, below main shelf, looking up)
    chx, chy = 770, 924
    # tall enough to read as a cheese wedge, not a flat doorstop
    cv.polygon([(chx - 118, chy), (chx + 118, chy - 118), (chx + 118, chy)],
               CHEESE)
    cv.line(chx - 118, chy, chx + 118, chy - 118, 7, NAVY)
    cv.line(chx + 118, chy - 118, chx + 118, chy, 7, NAVY)
    cv.line(chx + 118, chy, chx - 118, chy, 7, NAVY)
    for hx, hy, hr in ((chx + 62, chy - 34, 16), (chx - 8, chy - 18, 12),
                       (chx + 90, chy - 14, 10)):
        cv.circle(hx, hy, hr, CHEESE_D)
    eyes(cv, chx + 34, chy - 62, 22, 15, 6, -6)  # looking up-right

    # sleepy "Z" shapes top-left? No text: three fading dots instead.
    for i, (zx, zy, zr) in enumerate(((150, 170, 10), (196, 138, 14),
                                      (252, 100, 19))):
        cv.ring(zx, zy, zr, 5, WALL_D)

    return cv


def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)                            # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def verify_png(data):
    """Read-back validation: signature, IHDR size, and IDAT integrity.

    Raises ValueError on any mismatch so a corrupt entry fails loudly
    here instead of silently at judging time.
    """
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("bad PNG signature")
    if data[12:16] != b"IHDR":
        raise ValueError("missing IHDR")
    w, h = struct.unpack(">II", data[16:24])
    if (w, h) != (W, H):
        raise ValueError(f"unexpected dimensions {w}x{h}")
    # walk chunks, checking every CRC, and inflate the image data
    pos, idat = 8, bytearray()
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        (crc,) = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])
        if zlib.crc32(tag + body) & 0xFFFFFFFF != crc:
            raise ValueError(f"CRC mismatch in {tag!r}")
        if tag == b"IDAT":
            idat += body
        pos += 12 + length
    raw = zlib.decompress(bytes(idat))
    if len(raw) != H * (1 + W * 3):
        raise ValueError("inflated scanline data has wrong length")
    return True


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.getcwd()
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        # fall back to cwd if the requested output dir is unusable
        out_dir = os.getcwd()
    path = os.path.join(out_dir, "entry.png")
    data = png_bytes(draw())
    verify_png(data)
    with open(path, "wb") as f:
        f.write(data)
    # read back from disk and verify what actually landed
    with open(path, "rb") as f:
        on_disk = f.read()
    if on_disk != data:
        raise ValueError("entry.png on disk differs from generated bytes")
    verify_png(on_disk)
    print(f"wrote {path} ({len(data)} bytes, {W}x{H}, verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
