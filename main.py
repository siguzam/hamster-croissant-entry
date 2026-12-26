import os
import struct
import zlib

W = H = 1024
pixels = bytearray(W * H * 3)


def blend(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        pixels[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, int(y0)), min(H, int(y1))):
        for x in range(max(0, int(x0)), min(W, int(x1))):
            blend(x, y, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(max(0, int(cy - ry)), min(H, int(cy + ry + 1))):
        for x in range(max(0, int(cx - rx)), min(W, int(cx + rx + 1))):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                blend(x, y, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    xs = [p[0] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        for x in range(max(0, int(min(xs))), min(W, int(max(xs)) + 1)):
            inside = False
            j = len(points) - 1
            for i, (xi, yi) in enumerate(points):
                xj, yj = points[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi:
                    inside = not inside
                j = i
            if inside:
                blend(x, y, color)


def line(x0, y0, x1, y1, width, color):
    steps = max(abs(int(x1 - x0)), abs(int(y1 - y0)), 1)
    for n in range(steps + 1):
        t = n / steps
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), width // 2, color)


def png_chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)


def save_png(path):
    raw = b"".join(b"\0" + bytes(pixels[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    png = b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", struct.pack(">2I5B", W, H, 8, 2, 0, 0, 0)) + png_chunk(b"IDAT", zlib.compress(raw, 9)) + png_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    print(len(png))


# Cozy morning kitchen base.
rect(0, 0, W, H, (235, 190, 137))
rect(0, 0, W, 610, (239, 198, 151))
rect(0, 0, W, 24, (212, 157, 108))
# Window and glowing panes.
rect(65, 75, 390, 355, (117, 81, 62))
rect(80, 90, 375, 340, (171, 211, 222))
rect(94, 104, 222, 326, (251, 221, 150))
rect(230, 104, 361, 326, (194, 222, 216))
line(227, 92, 227, 338, 12, (242, 223, 189))
line(80, 218, 375, 218, 12, (242, 223, 189))
circle(160, 157, 32, (255, 240, 174))
# Cabinets and open shelf.
rect(650, 78, 952, 350, (171, 104, 69))
rect(670, 98, 932, 330, (202, 143, 94))
rect(652, 225, 950, 239, (125, 75, 53))
rect(604, 365, 985, 384, (132, 79, 51))
rect(616, 379, 970, 393, (183, 113, 65))
rect(0, 595, W, 1024, (165, 101, 62))
rect(0, 615, W, 1024, (181, 119, 73))
# Countertop fills the lower scene.
rect(0, 700, W, 1024, (183, 124, 78))
rect(0, 700, W, 731, (129, 76, 49))
for yy in (790, 890, 990):
    line(0, yy, W, yy - 13, 4, (161, 100, 62))
# Small shelf props, plant, and mug.
rect(734, 177, 847, 190, (236, 190, 125))
rect(745, 141, 761, 177, (109, 148, 91))
rect(777, 127, 792, 177, (128, 163, 98))
rect(810, 149, 824, 177, (99, 139, 86))
ellipse(895, 350, 38, 25, (75, 124, 81))
line(895, 350, 895, 302, 7, (74, 115, 72))
ellipse(872, 317, 20, 10, (104, 153, 88))
ellipse(916, 328, 20, 10, (93, 143, 85))
rect(842, 667, 916, 730, (235, 218, 187))
ellipse(879, 665, 37, 13, (248, 233, 207))
ellipse(919, 688, 15, 19, (235, 218, 187))

# A broad curved croissant silhouette, with the inner crescent cut away.
ellipse(665, 570, 285, 203, (104, 58, 39))
ellipse(674, 555, 245, 168, (227, 145, 65))
ellipse(666, 510, 168, 112, (181, 111, 58))
ellipse(671, 493, 145, 87, (181, 119, 69))
# Lift the upper inner edge into a deep, readable crescent hollow.
ellipse(651, 449, 188, 117, (239, 198, 151))
# Pointed ends cap the crescent.
polygon([(390, 560), (421, 470), (493, 507), (485, 584)], (208, 124, 57))
polygon([(838, 536), (891, 446), (918, 558), (862, 614)], (204, 113, 50))
polygon([(398, 548), (423, 489), (463, 523), (455, 562)], (247, 187, 103))
polygon([(864, 536), (888, 479), (901, 552), (873, 581)], (242, 177, 91))
# Toasted segment ridges follow the arcing body.
for x, y, rx, ry in ((475, 534, 35, 108), (535, 501, 35, 117), (600, 482, 34, 117), (668, 477, 34, 113), (734, 487, 34, 108), (795, 508, 33, 95), (846, 533, 27, 70)):
    ellipse(x, y, rx, ry, (160, 88, 48))
    ellipse(x + 5, y - 4, rx - 10, ry - 13, (239, 166, 81))
    ellipse(x - 7, y - 18, 9, 25, (255, 210, 126))
# Soft tabletop contact shadow and buttery highlights.
ellipse(672, 699, 271, 34, (131, 78, 52))
ellipse(675, 685, 245, 15, (150, 88, 51))
line(514, 401, 584, 385, 8, (255, 219, 142))
line(709, 376, 754, 389, 7, (255, 217, 137))
circle(567, 396, 8, (255, 231, 165))

# Tiny determined hamster leaning hard into the impossible pull.
ellipse(296, 690, 88, 66, (91, 57, 43))
ellipse(295, 681, 77, 58, (199, 139, 91))
ellipse(294, 689, 61, 44, (230, 185, 132))
# Rounded ears, inner ear, cheeks and muzzle.
circle(250, 631, 27, (185, 124, 82))
circle(251, 634, 15, (231, 165, 147))
circle(328, 632, 24, (185, 124, 82))
circle(329, 635, 13, (231, 165, 147))
ellipse(247, 687, 32, 28, (237, 190, 146))
ellipse(331, 689, 33, 29, (237, 190, 146))
ellipse(291, 704, 37, 27, (247, 218, 177))
circle(296, 698, 5, (75, 48, 43))
# Squeezed shut eyes and tiny whiskers.
line(266, 665, 281, 660, 5, (64, 43, 38))
line(307, 660, 321, 665, 5, (64, 43, 38))
line(259, 707, 231, 701, 2, (112, 76, 57))
line(260, 714, 235, 717, 2, (112, 76, 57))
line(323, 707, 346, 700, 2, (112, 76, 57))
# Braced feet and toes.
ellipse(252, 736, 28, 13, (107, 66, 48))
ellipse(322, 741, 26, 12, (107, 66, 48))
line(238, 734, 237, 744, 3, (241, 192, 153))
line(250, 735, 250, 745, 3, (241, 192, 153))
# Harness around the torso; taut rope runs straight to pastry.
line(314, 671, 338, 721, 8, (89, 57, 44))
line(310, 670, 334, 718, 4, (220, 173, 105))
line(330, 689, 469, 619, 8, (74, 52, 43))
line(330, 685, 468, 615, 3, (224, 191, 137))
# Backward motion strokes and airborne effort droplets.
line(157, 658, 212, 670, 5, (119, 76, 53))
line(143, 687, 199, 689, 4, (119, 76, 53))
line(169, 717, 215, 706, 4, (119, 76, 53))
ellipse(229, 619, 7, 12, (117, 184, 204))
ellipse(207, 637, 6, 10, (117, 184, 204))
ellipse(353, 611, 6, 10, (117, 184, 204))
# Crumbs, a little plate, and scattered kitchen crumbs.
ellipse(429, 723, 74, 14, (229, 215, 190))
ellipse(429, 720, 55, 8, (193, 159, 119))
for x, y, r in ((378, 704, 6), (402, 681, 5), (448, 692, 7), (472, 675, 4), (523, 719, 5), (561, 701, 4), (188, 759, 5), (370, 757, 4)):
    circle(x, y, r, (211, 151, 82))
polygon([(408, 650), (419, 642), (424, 655)], (225, 171, 95))
polygon([(482, 667), (492, 659), (494, 672)], (225, 171, 95))

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
save_png(os.path.join(out_dir, "entry.png"))
