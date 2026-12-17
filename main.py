"""Night Shift Operator mission patch — draws /output/entry.png.

Stdlib only. Renders at 2x and box-downsamples for clean edges.
Composition A from CANDIDATES.md: navy circular patch, orange rim,
cream crescent moon, robot-operator head, orbit ring, block lettering.
"""

import math
import os
import struct
import zlib

S = 2            # supersample factor
W = H = 1024
NAVY = (13, 27, 56)
NAVY2 = (20, 42, 82)
ORANGE = (255, 122, 26)
CREAM = (255, 240, 214)
TEAL = (45, 212, 191)
RED = (232, 64, 64)

px = bytearray(W * S * H * S * 3)


def put(x, y, c):
    if 0 <= x < W * S and 0 <= y < H * S:
        i = (y * W * S + x) * 3
        px[i:i + 3] = bytes(c)


def fill(c):
    for i in range(0, len(px), 3):
        px[i:i + 3] = bytes(c)


def disc(cx, cy, r, c):
    cx, cy, r = cx * S, cy * S, r * S
    for y in range(int(cy - r), int(cy + r) + 1):
        dx = math.sqrt(max(0.0, r * r - (y - cy) ** 2))
        for x in range(int(cx - dx), int(cx + dx) + 1):
            put(x, y, c)


def ring(cx, cy, r, wdt, c):
    disc(cx, cy, r, c)
    disc(cx, cy, r - wdt, NAVY)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * S), int(y1 * S)):
        for x in range(int(x0 * S), int(x1 * S)):
            put(x, y, c)


def rrect(x0, y0, x1, y1, rad, c):
    rect(x0 + rad, y0, x1 - rad, y1, c)
    rect(x0, y0 + rad, x1, y1 - rad, c)
    for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad),
                   (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
        disc(cx, cy, rad, c)


def thick_line(x0, y0, x1, y1, wdt, c):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for i in range(steps + 1):
        t = i / steps
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, wdt / 2, c)


def ellipse_ring(cx, cy, rx, ry, tilt, wdt, c, gap=None):
    for deg in range(0, 3600):
        a = math.radians(deg / 10)
        if gap and gap[0] < deg / 10 < gap[1]:
            continue
        ex, ey = rx * math.cos(a), ry * math.sin(a)
        x = cx + ex * math.cos(tilt) - ey * math.sin(tilt)
        y = cy + ex * math.sin(tilt) + ey * math.cos(tilt)
        disc(x, y, wdt / 2, c)


# 5x7 bitmap font for the letters we need.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ":": [".....", "..#..", "..#..", ".....", "..#..", "..#..", "....."],
    " ": ["....."] * 7,
}


def text(s, cx, cy, scale, c, tracking=2):
    wdt = len(s) * (5 + tracking) * scale - tracking * scale
    x = cx - wdt / 2
    for ch in s:
        glyph = FONT[ch]
        for row, line in enumerate(glyph):
            for col, bit in enumerate(line):
                if bit == "#":
                    rect(x + col * scale, cy + row * scale,
                         x + (col + 1) * scale, cy + (row + 1) * scale, c)
        x += (5 + tracking) * scale


def star(cx, cy, r, c):
    thick_line(cx - r, cy, cx + r, cy, 5, c)
    thick_line(cx, cy - r, cx, cy + r, 5, c)
    disc(cx, cy, 5, c)


def draw():
    fill((8, 14, 32))
    # Patch body: orange rim, cream stitch ring, navy field.
    disc(512, 512, 496, ORANGE)
    disc(512, 512, 462, CREAM)
    disc(512, 512, 448, NAVY)
    # Stitch dashes on the cream ring.
    for deg in range(0, 360, 6):
        a = math.radians(deg)
        disc(512 + 455 * math.cos(a), 512 + 455 * math.sin(a), 4, NAVY)
    # Stars.
    for x, y, r in ((250, 300, 16), (790, 270, 13), (720, 690, 15),
                    (270, 700, 12), (640, 210, 10), (350, 190, 10)):
        star(x, y, r, CREAM)
    for x, y in ((300, 430), (760, 470), (680, 790), (330, 800), (820, 590)):
        disc(x, y, 6, TEAL)
    # Crescent moon behind the operator, upper left.
    disc(392, 430, 215, CREAM)
    disc(478, 392, 190, NAVY)
    # Orbit ring sweeping behind/in front, with a satellite.
    ellipse_ring(512, 540, 360, 118, -0.32, 13, ORANGE, gap=(150, 235))
    sx, sy = 806, 402
    rrect(sx - 34, sy - 20, sx + 34, sy + 20, 8, CREAM)
    rect(sx - 78, sy - 13, sx - 40, sy + 13, TEAL)
    rect(sx + 40, sy - 13, sx + 78, sy + 13, TEAL)
    disc(sx, sy, 9, RED)
    # Robot operator head: bold cream shell, navy face, glowing eye.
    thick_line(512, 300, 512, 382, 16, CREAM)          # antenna stem
    disc(512, 282, 26, ORANGE)                          # antenna beacon
    disc(512, 282, 11, CREAM)
    rrect(372, 382, 652, 668, 72, CREAM)                # head shell
    rrect(404, 420, 620, 628, 52, NAVY)                 # face plate
    disc(512, 512, 58, TEAL)                            # single eye
    disc(512, 512, 34, NAVY)
    disc(512, 512, 17, CREAM)
    rect(452, 592, 572, 606, TEAL)                      # mouth grille
    for gx in range(466, 566, 24):
        rect(gx, 586, gx + 7, 612, NAVY)
    # Headset: band over the shell + ear cups + mic boom.
    ellipse_ring(512, 520, 168, 158, 0.0, 20, ORANGE, gap=(0, 180))
    rrect(330, 492, 386, 592, 24, ORANGE)
    rrect(638, 492, 694, 592, 24, ORANGE)
    thick_line(664, 584, 596, 646, 15, ORANGE)
    disc(588, 650, 17, RED)
    # Collar / shoulders.
    rrect(420, 676, 604, 724, 22, ORANGE)
    disc(512, 700, 15, CREAM)
    # Lettering: huge, crisp, correctly spelled.
    text("NIGHT SHIFT", 512, 142, 9, CREAM, tracking=2)
    text("OPERATOR", 512, 786, 10, ORANGE, tracking=2)
    text("AI-03:00", 512, 884, 5, TEAL, tracking=2)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            for ch in range(3):
                total = 0
                for dy in range(S):
                    base = ((y * S + dy) * W * S + x * S) * 3 + ch
                    for dx in range(S):
                        total += px[base + dx * 3]
                out[(y * W + x) * 3 + ch] = total // (S * S)
    return bytes(out)


def write_png(path, rgb):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main() -> None:
    draw()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png", downsample())


if __name__ == "__main__":
    main()
