"""Corgi Astronaut Slurping Ramen in Zero Gravity.

Entry for Corgi Astronaut Slurping Ramen in Zero Gravity. A cheerful corgi in a white spacesuit floats beside a porthole overlooking Earth, slurping ramen whose noodles escape upward in zero gravity.
Drawn with a tiny pure-Python rasterizer (standard library only)
and written as entry.png, 800x800, deterministic.
"""

import os, struct, zlib, math

W = H = 800
px = bytearray(W * H * 3)

def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(c)

def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i+k] = int(px[i+k] * (1 - a) + c[k] * a)

def rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            put(x, y, c)

def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy-ry), int(cy+ry+1)):
        for x in range(int(cx-rx), int(cx+rx+1)):
            if ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1:
                if a >= 1: put(x, y, c)
                else: blend(x, y, c, a)

def ring(cx, cy, rx, ry, thick, c):
    for y in range(int(cy-ry-thick), int(cy+ry+thick+1)):
        for x in range(int(cx-rx-thick), int(cx+rx+thick+1)):
            d = ((x-cx)/rx)**2 + ((y-cy)/ry)**2
            if 1 - thick/max(rx,ry) <= d <= 1 + thick/max(rx,ry):
                put(x, y, c)

def tri(p1, p2, p3, c):
    minx = int(min(p1[0], p2[0], p3[0])); maxx = int(max(p1[0], p2[0], p3[0]))
    miny = int(min(p1[1], p2[1], p3[1])); maxy = int(max(p1[1], p2[1], p3[1]))
    def sign(a, b, p): return (p[0]-b[0])*(a[1]-b[1]) - (a[0]-b[0])*(p[1]-b[1])
    for y in range(miny, maxy+1):
        for x in range(minx, maxx+1):
            d1 = sign(p1, p2, (x, y)); d2 = sign(p2, p3, (x, y)); d3 = sign(p3, p1, (x, y))
            if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                put(x, y, c)

def line(x0, y0, x1, y1, thick, c):
    steps = int(max(abs(x1-x0), abs(y1-y0))) + 1
    for s in range(steps+1):
        t = s / steps
        ellipse(x0 + (x1-x0)*t, y0 + (y1-y0)*t, thick, thick, c)

def save_png(path):
    raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)

def out_dir():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    return out

def draw():
    # deep space cabin wall
    for y in range(H):
        t = y / H
        rect(0, y, W, y+1, (int(18+30*t), int(24+34*t), int(58+60*t)))
    # stars
    seed = 7
    for i in range(140):
        seed = (seed * 1103515245 + 12345) % 2147483648
        x = seed % W; y = (seed // 977) % H
        ellipse(x, y, 2, 2, (230, 238, 255))
    # round window with Earth, upper right
    ellipse(600, 210, 168, 168, (10, 16, 44))
    ellipse(600, 210, 150, 150, (36, 96, 196))          # ocean
    ellipse(545, 165, 62, 40, (66, 178, 96))            # continents
    ellipse(660, 250, 55, 34, (66, 178, 96))
    ellipse(615, 120, 40, 24, (88, 196, 112))
    ellipse(560, 270, 70, 20, (240, 248, 255), 0.85)    # clouds
    ellipse(665, 150, 58, 17, (240, 248, 255), 0.85)
    ring(600, 210, 162, 162, 13, (196, 208, 224))       # porthole rim
    for ang in range(0, 360, 45):
        ellipse(600+162*math.cos(math.radians(ang)), 210+162*math.sin(math.radians(ang)), 7, 7, (120, 134, 154))
    # floating ramen droplets and stray noodles
    for (x, y) in [(150,150),(205,105),(120,300),(700,470),(665,540),(95,520)]:
        ellipse(x, y, 9, 12, (255, 196, 86))
    # corgi body in a white spacesuit, centre-left, tilted as if floating
    ellipse(360, 520, 150, 128, (244, 247, 252))        # suit torso
    ellipse(360, 560, 104, 84, (226, 233, 244))
    rect(300, 470, 420, 540, (214, 224, 238))           # chest pack
    ellipse(330, 500, 15, 15, (232, 72, 72))
    ellipse(375, 500, 15, 15, (72, 200, 120))
    ellipse(352, 528, 12, 12, (250, 196, 64))
    # stubby legs kicking
    ellipse(268, 640, 56, 34, (244, 247, 252))
    ellipse(452, 646, 56, 34, (244, 247, 252))
    ellipse(238, 652, 30, 24, (232, 140, 66))
    ellipse(484, 656, 30, 24, (232, 140, 66))
    # arms reaching for the cup
    line(470, 500, 560, 452, 30, (244, 247, 252))
    line(252, 506, 196, 430, 30, (244, 247, 252))
    ellipse(566, 448, 30, 30, (232, 140, 66))           # paw on cup
    ellipse(190, 424, 30, 30, (232, 140, 66))
    # helmet bubble
    ellipse(360, 322, 168, 168, (190, 224, 250), 0.35)
    # corgi head: orange, white muzzle blaze, tall ears
    tri((262, 268), (238, 128), (330, 206), (216, 118, 52))
    tri((458, 268), (482, 128), (390, 206), (216, 118, 52))
    tri((272, 240), (258, 160), (312, 208), (250, 176, 140))
    tri((448, 240), (462, 160), (408, 208), (250, 176, 140))
    ellipse(360, 330, 128, 112, (238, 148, 70))
    ellipse(360, 392, 78, 58, (255, 244, 230))          # muzzle
    ellipse(360, 300, 34, 66, (255, 244, 230))          # blaze
    ellipse(306, 322, 17, 22, (38, 30, 28))             # eyes, delighted arcs of joy
    ellipse(414, 322, 17, 22, (38, 30, 28))
    ellipse(312, 314, 6, 7, (255, 255, 255))
    ellipse(420, 314, 6, 7, (255, 255, 255))
    ellipse(360, 378, 26, 18, (52, 36, 34))             # nose
    ellipse(360, 424, 34, 22, (146, 62, 58))            # open slurping mouth
    ellipse(360, 434, 24, 12, (238, 130, 140))          # tongue
    ellipse(272, 386, 26, 16, (250, 160, 140), 0.8)     # blush
    ellipse(448, 386, 26, 16, (250, 160, 140), 0.8)
    ring(360, 322, 168, 168, 10, (210, 228, 244))       # helmet rim
    ellipse(268, 218, 52, 26, (255, 255, 255), 0.45)    # glass shine
    # ramen cup floating at paw height, noodles escaping upward in zero gravity
    tri((548, 420), (648, 420), (628, 522), (250, 250, 252))
    tri((548, 420), (648, 420), (640, 462), (232, 72, 72))
    ellipse(598, 420, 52, 15, (255, 214, 120))          # broth surface
    for dx in (-30, -12, 6, 24):
        pts = [(598+dx+16*math.sin((420-y)/38.0), y) for y in range(420, 300, -8)]
        for i in range(len(pts)-1):
            line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 5, (255, 224, 140))
    # one noodle strand reaching the mouth
    pts = [(372+30*math.sin((440-y)/46.0), y) for y in range(440, 352, -8)]
    for i in range(len(pts)-1):
        line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 5, (255, 224, 140))
    # chopsticks
    line(612, 408, 700, 300, 6, (146, 96, 52))
    line(592, 412, 664, 292, 6, (146, 96, 52))
    ellipse(598, 486, 26, 26, (255, 255, 255))          # egg on the cup label
    ellipse(598, 486, 13, 13, (250, 176, 48))

def main():
    draw()
    save_png(os.path.join(out_dir(), "entry.png"))

if __name__ == "__main__":
    main()
