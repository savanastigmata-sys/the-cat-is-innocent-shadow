import os, sys, math, zlib, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

S = 2            # supersample factor
W = H = 1024 * S
buf = bytearray(W * H * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

def fill_all(col):
    buf[:] = bytes(col) * (W * H)

def px(x, y, col):
    x, y = int(x * S), int(y * S)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i+3] = bytes(col)

def rect(x0, y0, x1, y1, col):
    for y in range(int(y0*S), int(y1*S)):
        row = y * W * 3
        seg = bytes(col) * (int(x1*S) - int(x0*S))
        buf[row+int(x0*S)*3: row+int(x1*S)*3] = seg

def ellipse(cx, cy, rx, ry, col, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot)
    R = max(rx, ry)
    for y in range(int((cy-R)*S), int((cy+R)*S)):
        for x in range(int((cx-R)*S), int((cx+R)*S)):
            dx, dy = x/S-cx, y/S-cy
            u, v = dx*ca+dy*sa, -dx*sa+dy*ca
            if (u/rx)**2 + (v/ry)**2 <= 1.0 and 0 <= x < W and 0 <= y < H:
                i = (y*W+x)*3; buf[i:i+3] = bytes(col)

def poly(pts, col):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)*S), int(max(ys)*S)):
        y = yy / S
        nodes = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]+pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y-y1) * (x2-x1) / (y2-y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            for x in range(max(0, int(a*S)), min(W, int(b*S))):
                i = (yy*W+x)*3; buf[i:i+3] = bytes(col)

def line(x1, y1, x2, y2, w, col):
    n = max(2, int(math.hypot(x2-x1, y2-y1) * 2))
    for k in range(n+1):
        t = k / n
        ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, w/2, col)

def curve(pts, w, col):
    # Catmull-Rom through pts
    p = [pts[0]] + pts + [pts[-1]]
    for i in range(len(p)-3):
        for k in range(40):
            t = k/40; t2, t3 = t*t, t*t*t
            x = .5*((2*p[i+1][0])+(-p[i][0]+p[i+2][0])*t+(2*p[i][0]-5*p[i+1][0]+4*p[i+2][0]-p[i+3][0])*t2+(-p[i][0]+3*p[i+1][0]-3*p[i+2][0]+p[i+3][0])*t3)
            y = .5*((2*p[i+1][1])+(-p[i][1]+p[i+2][1])*t+(2*p[i][1]-5*p[i+1][1]+4*p[i+2][1]-p[i+3][1])*t2+(-p[i][1]+3*p[i+1][1]-3*p[i+2][1]+p[i+3][1])*t3)
            ellipse(x, y, w/2, w/2, col)

def arc(cx, cy, r, a0, a1, w, col):
    n = 60
    prev = None
    for k in range(n+1):
        a = a0 + (a1-a0)*k/n
        pt = (cx+r*math.cos(a), cy+r*math.sin(a))
        if prev: line(prev[0], prev[1], pt[0], pt[1], w, col)
        prev = pt

# ---------- the innocent cat, front-facing, prim ----------
def cat(cx, base, scale=1.0, body="F59A3C", dark="D97A26", cream="FFF3DF"):
    b, d, cr = C(body), C(dark), C(cream)
    def X(v): return cx + v*scale
    def Y(v): return base + v*scale
    # tail curled neatly around the front
    curve([(X(120),Y(-30)),(X(185),Y(-8)),(X(120),Y(28)),(X(-40),Y(34)),(X(-150),Y(18))], 34*scale, d)
    curve([(X(150),Y(6)),(X(90),Y(26)),(X(-10),Y(30))], 10*scale, b)
    # body: a tidy pear
    ellipse(X(0), Y(-150), 138*scale, 165*scale, b)
    ellipse(X(0), Y(-120), 82*scale, 118*scale, cr)
    # haunches + front legs pressed together
    ellipse(X(-118), Y(-42), 58*scale, 74*scale, b, .4)
    ellipse(X(118), Y(-42), 58*scale, 74*scale, b, -.4)
    ellipse(X(-26), Y(-98), 24*scale, 96*scale, b)
    ellipse(X(26), Y(-98), 24*scale, 96*scale, b)
    ellipse(X(-26), Y(-8), 34*scale, 20*scale, cr)
    ellipse(X(26), Y(-8), 34*scale, 20*scale, cr)
    line(X(-26), Y(-22), X(-26), Y(-4), 5*scale, d)
    line(X(26), Y(-22), X(26), Y(-4), 5*scale, d)
    # ears
    poly([(X(-118),Y(-392)),(X(-128),Y(-512)),(X(-34),Y(-448))], b)
    poly([(X(118),Y(-392)),(X(128),Y(-512)),(X(34),Y(-448))], b)
    poly([(X(-104),Y(-412)),(X(-110),Y(-482)),(X(-52),Y(-440))], C("F6B8C1"))
    poly([(X(104),Y(-412)),(X(110),Y(-482)),(X(52),Y(-440))], C("F6B8C1"))
    # head
    ellipse(X(0), Y(-372), 142*scale, 122*scale, b)
    ellipse(X(0), Y(-322), 78*scale, 56*scale, cr)
    # forehead stripes
    for dx in (-46, 0, 46):
        line(X(dx), Y(-486), X(dx), Y(-446), 13*scale, d)
    # serene closed eyes: two calm arcs, a little too calm
    arc(X(-56), Y(-392), 30*scale, math.radians(15), math.radians(165), 9*scale, C("33241A"))
    arc(X(56), Y(-392), 30*scale, math.radians(15), math.radians(165), 9*scale, C("33241A"))
    # tiny nose + prim mouth
    poly([(X(-13),Y(-348)),(X(13),Y(-348)),(X(0),Y(-332))], C("E56B7F"))
    arc(X(-16), Y(-330), 16*scale, math.radians(10), math.radians(150), 6*scale, C("33241A"))
    arc(X(16), Y(-330), 16*scale, math.radians(30), math.radians(170), 6*scale, C("33241A"))
    # whiskers, perfectly level
    for sgn in (-1, 1):
        for dy, tilt in ((-356, -8), (-338, 2), (-320, 12)):
            line(X(sgn*70), Y(dy), X(sgn*178), Y(dy+tilt), 5*scale, C("8A5A33"))
    # blush of innocence
    ellipse(X(-96), Y(-330), 26*scale, 15*scale, C("F8B26A"))
    ellipse(X(96), Y(-330), 26*scale, 15*scale, C("F8B26A"))

def vase(cx, cy, col, rot=0.0, scale=1.0):
    pts = [(-26,-95),(26,-95),(20,-62),(52,-10),(44,78),(18,100),(-18,100),(-44,78),(-52,-10),(-20,-62)]
    ca, sa = math.cos(rot), math.sin(rot)
    poly([(cx+(x*ca-y*sa)*scale, cy+(x*sa+y*ca)*scale) for x, y in pts], col)

def scene_a():
    # A: the shadow confesses
    fill_all(C("F7E8C9"))
    rect(0, 748, 1024, 1024, C("C98B5A"))
    rect(0, 748, 1024, 762, C("A96F42"))
    for x in range(0, 1024, 170):
        line(x, 762, x-60, 1024, 5, C("B57A4C"))
    # rug under the saint
    ellipse(320, 872, 290, 92, C("7FB3A8"))
    ellipse(320, 872, 238, 70, C("9CC8BE"))
    # window light patch on the wall: this is why there is a shadow
    poly([(430,60),(1024,60),(1024,748),(560,748)], C("FBEFD2"))
    # giant shadow on the wall: profile cat mid-crime, paw on a tipping vase
    sh = C("3A4468")
    curve([(560,690),(470,720),(430,640),(480,560)], 46, sh)          # shadow tail
    ellipse(640, 560, 150, 185, sh)                                    # shadow body
    ellipse(660, 330, 118, 104, sh)                                    # shadow head
    poly([(575,272),(565,150),(655,215)], sh)                          # ear
    poly([(715,240),(775,140),(790,262)], sh)                          # ear
    # side table the vase stood on, in shadow
    rect(828, 512, 992, 534, sh)
    rect(856, 534, 876, 748, sh)
    rect(946, 534, 966, 748, sh)
    line(720, 520, 842, 430, 52, sh)                                   # reaching leg
    ellipse(850, 424, 34, 30, sh)                                      # paw on vase
    vase(902, 408, sh, rot=0.48, scale=1.05)                           # tipping vase
    # flowers spilling from the shadow vase mouth
    curve([(948,318),(972,272),(1000,252)], 13, sh)
    curve([(936,330),(940,278),(916,248)], 13, sh)
    ellipse(1004, 246, 27, 27, sh)
    ellipse(912, 240, 24, 24, sh)
    ellipse(966, 222, 20, 20, sh)
    # the real vase, in pieces on the floor beneath its shadow
    teal, teal2 = C("1F8A8C"), C("146B6E")
    poly([(800,918),(880,884),(896,936),(824,952)], teal)
    poly([(912,930),(968,900),(986,946),(930,958)], teal2)
    poly([(852,958),(916,946),(928,982),(866,990)], teal)
    poly([(760,950),(806,936),(818,968),(772,978)], teal2)
    curve([(872,884),(850,830),(884,792)], 9, C("3E7C4F"))             # fallen stem
    ellipse(888, 782, 26, 18, C("E56B7F"), .6)                         # fallen flower
    ellipse(862, 800, 18, 13, C("F2A0B0"), -.5)
    cat(318, 884, 1.02)

def write_png(path):
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        for x in range(1024):
            acc = [0, 0, 0]
            for dy in range(S):
                base = ((y*S+dy)*W + x*S) * 3
                for dx in range(S):
                    i = base + dx*3
                    acc[0] += buf[i]; acc[1] += buf[i+1]; acc[2] += buf[i+2]
            raw += bytes((acc[0]//(S*S), acc[1]//(S*S), acc[2]//(S*S)))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)

def main():
    scene_a()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"))

if __name__ == "__main__":
    main()
