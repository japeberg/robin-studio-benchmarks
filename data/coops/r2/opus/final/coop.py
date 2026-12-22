import bpy
import math
import random

# Nestbell: compact timber hen coop, closed and assembled, metres, +Z up.
rng = random.Random(7)

H = 0.26        # floor surface
RUN = 1.25      # ramp run
WT = 0.82       # wall top
TURN = 0.46
NX, NY = 0.255, 0.96
HX, HY = -0.209, -0.027
SL = H / RUN

PLAN = {
    "x": 0.0, "h": H, "run": RUN, "turn": TURN,
    "hinge": [HX, HY], "swing": -108.0,
    "A": [[0.0, TURN, 90.0], [-NX, TURN, 90.0], [-NX, TURN, 0.0], [-NX, NY, 0.0]],
    "B": [[0.0, TURN, -90.0], [NX, TURN, -90.0], [NX, TURN, 0.0], [NX, NY, 0.0]],
}


def lin(hx):
    out = []
    for i in (0, 2, 4):
        c = int(hx[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


MATS = {}
for key, col in {
    "honey1": "D79A52", "honey2": "CB8B43", "honey3": "E0A860",
    "floor1": "C49A66", "floor2": "B98D59", "pale": "E2BC82",
    "chest1": "7E3A1D", "chest2": "8C4423", "chest3": "733218",
    "cream": "F2E3C0", "teal1": "1D4A54", "teal2": "265A65",
    "teal3": "316B75", "tealdark": "12333B", "red": "C32D30",
    "brass": "DBA437", "iron": "33302E", "glass": "22343B",
    "straw1": "E8C865", "straw2": "D6AF48", "stone": "9B958A",
}.items():
    mt = bpy.data.materials.new("Nestbell_" + key)
    mt.diffuse_color = lin(col)
    MATS[key] = mt

HONEY = ("honey1", "honey2", "honey3")
CHEST = ("chest1", "chest2", "chest3")
TEAL = ("teal1", "teal2", "teal3")


class Obj:
    """Collects closed solids, each wound outward, into one mesh object."""

    def __init__(self, name):
        self.name = name
        self.v = []
        self.f = []
        self.mi = []
        self.mats = []

    def add(self, verts, faces, mat):
        vol = 0.0
        for f in faces:
            a = verts[f[0]]
            for i in range(1, len(f) - 1):
                b, c = verts[f[i]], verts[f[i + 1]]
                vol += (a[0] * (b[1] * c[2] - b[2] * c[1])
                        + a[1] * (b[2] * c[0] - b[0] * c[2])
                        + a[2] * (b[0] * c[1] - b[1] * c[0]))
        if vol < 0:
            faces = [list(reversed(f)) for f in faces]
        if mat not in self.mats:
            self.mats.append(mat)
        k = self.mats.index(mat)
        n = len(self.v)
        self.v.extend(verts)
        for f in faces:
            self.f.append([i + n for i in f])
            self.mi.append(k)

    def done(self):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(MATS[m])
        for p, k in zip(me.polygons, self.mi):
            p.material_index = k
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def loft(o, a, b, mat):
    n = len(a)
    faces = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
    for i in range(n):
        j = (i + 1) % n
        faces.append([j, i, i + n, j + n])
    o.add(list(a) + list(b), faces, mat)


def prism(o, axis, pts, t0, t1, mat):
    def w(p, t):
        if axis == 0:
            return (t, p[0], p[1])
        if axis == 1:
            return (p[0], t, p[1])
        return (p[0], p[1], t)
    loft(o, [w(p, t0) for p in pts], [w(p, t1) for p in pts], mat)


def rect(a0, a1, b0, b1, c=0.0):
    if c <= 0:
        return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    return [(a0 + c, b0), (a1 - c, b0), (a1, b0 + c), (a1, b1 - c),
            (a1 - c, b1), (a0 + c, b1), (a0, b1 - c), (a0, b0 + c)]


def box(o, x0, x1, y0, y1, z0, z1, mat, c=0.003):
    d = [x1 - x0, y1 - y0, z1 - z0]
    ax = d.index(max(d))
    r = [(x0, x1), (y0, y1), (z0, z1)]
    p, q = [r[i] for i in range(3) if i != ax]
    c = min(c, 0.3 * min(p[1] - p[0], q[1] - q[0]))
    prism(o, ax, rect(p[0], p[1], q[0], q[1], c), r[ax][0], r[ax][1], mat)


def circ(cx, cy, r, n=20):
    return [(cx + r * math.cos(2 * math.pi * i / n),
             cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def heart(cx, cz, s, n=28):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        pts.append((cx + s * 16 * math.sin(t) ** 3 / 17,
                    cz + s * (13 * math.cos(t) - 5 * math.cos(2 * t)
                              - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17))
    return pts


def egg(cx, cz, a, b, n=28):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        pts.append((cx + a * math.sin(t) * (1 - 0.18 * math.cos(t)),
                    cz + b * math.cos(t)))
    return pts


def lathe(o, prof, fn, mat, n=20):
    """prof: (radius, height), first and last on the axis."""
    v = [fn(0.0, 0.0, prof[0][1])]
    mid = prof[1:-1]
    for r, z in mid:
        for i in range(n):
            t = 2 * math.pi * i / n
            v.append(fn(r * math.cos(t), r * math.sin(t), z))
    v.append(fn(0.0, 0.0, prof[-1][1]))
    last = len(v) - 1
    f = []
    for i in range(n):
        j = (i + 1) % n
        f.append([0, 1 + i, 1 + j])
        for k in range(len(mid) - 1):
            a, b = 1 + k * n, 1 + (k + 1) * n
            f.append([a + j, a + i, b + i, b + j])
        e = 1 + (len(mid) - 1) * n
        f.append([last, e + j, e + i])
    o.add(v, f, mat)


def tube(o, cx, cy, ro, ri, z0, z1, mat, n=20):
    a, b = circ(cx, cy, ro, n), circ(cx, cy, ri, n)
    v = ([(p[0], p[1], z0) for p in a] + [(p[0], p[1], z1) for p in a]
         + [(p[0], p[1], z0) for p in b] + [(p[0], p[1], z1) for p in b])
    f = []
    for i in range(n):
        j = (i + 1) % n
        o0, o1, i0, i1 = 0, n, 2 * n, 3 * n
        f.append([o0 + i, o0 + j, o1 + j, o1 + i])
        f.append([o1 + i, o1 + j, i1 + j, i1 + i])
        f.append([i1 + i, i1 + j, i0 + j, i0 + i])
        f.append([i0 + i, i0 + j, o0 + j, o0 + i])
    o.add(v, f, mat)


def lp(o, fn, pts, d0, d1, mat):
    """Prism on a wall face: pts are (along, z), d is outward depth."""
    loft(o, [fn(p[0], p[1], d0) for p in pts],
         [fn(p[0], p[1], d1) for p in pts], mat)


# ------------------------------------------------------------------ base
for ix, px in enumerate((-0.50, 0.50)):
    for iy, py in enumerate((0.07, 0.65, 1.235)):
        o = Obj("BASE_post_%d%d" % (ix, iy))
        box(o, px - 0.0275, px + 0.0275, py - 0.0275, py + 0.0275,
            -0.002, H - 0.029, "chest1", 0.004)
        loft(o, [(p[0], p[1], -0.006) for p in rect(px - .05, px + .05, py - .05, py + .05, .012)],
             [(p[0], p[1], 0.036) for p in rect(px - .042, px + .042, py - .042, py + .042, .012)],
             "stone")
        o.done()

for s, tag in ((-1, "L"), (1, "R")):
    o = Obj("FIX_beam_" + tag)
    xa, xb = sorted((s * 0.478, s * 0.522))
    box(o, xa, xb, 0.02, 1.285, 0.168, H - 0.029, "chest2")
    for py, d in ((0.07, 1), (0.65, -1), (0.65, 1), (1.235, -1)):
        prism(o, 0, [(py + d * .02, .065), (py + d * .02, .098),
                     (py + d * .115, .185), (py + d * .115, .152)],
              s * 0.5 - 0.012, s * 0.5 + 0.012, "chest3")
    o.done()
o = Obj("FIX_crossbeams")
for py in (0.07, 0.65, 1.235):
    box(o, -0.495, 0.495, py - 0.018, py + 0.018, 0.174, H - 0.0295, "chest2")
o.done()

# ----------------------------------------------------------------- floor
# The deck nose laps 3 mm over the ramp head so the threshold is continuous.
FY = -0.003
o = Obj("FLOOR_deck")
box(o, -0.565, 0.565, FY, 1.305, H - 0.03, H - 0.004, "floor2", 0)
nb = 10
for i in range(nb):
    a = FY if i == 0 else 1.305 * i / nb
    b = 1.305 * (i + 1) / nb
    box(o, -0.5645, 0.5645, a, b, H - 0.010, H,
        ("floor1", "floor2", "pale")[i % 3], 0)
o.done()

# ----------------------------------------------------------------- walls
ZB = H - 0.003
ZT = WT - 0.002
for s, tag in ((-1, "L"), (1, "R")):
    o = Obj("WALL_side_" + tag)
    xa, xb = sorted((s * 0.53, s * 0.548))
    box(o, xa, xb, 0.002, 1.303, ZB, ZT, "pale", 0)
    xa, xb = sorted((s * 0.546, s * 0.565))
    for i in range(10):
        a = 1.305 * i / 10
        box(o, xa, xb, a, a + 0.1305, ZB, ZT, HONEY[rng.randrange(3)], 0.004)
    xa, xb = sorted((s * 0.525, s * 0.563))
    box(o, xa, xb, 0.002, 1.303, WT - 0.028, WT, "honey2", 0)
    o.done()

o = Obj("WALL_back")
box(o, -0.545, 0.545, 1.27, 1.288, ZB, ZT, "pale", 0)
for i in range(9):
    a = -0.545 + 1.09 * i / 9
    box(o, a, a + 1.09 / 9, 1.286, 1.305, ZB, ZT, HONEY[rng.randrange(3)], 0.004)
box(o, -0.525, 0.525, 1.267, 1.303, WT - 0.028, WT, "honey2", 0)
o.done()

for s, tag in ((-1, "L"), (1, "R")):
    o = Obj("WALL_front_" + tag)
    xa, xb = sorted((s * 0.165, s * 0.545))
    box(o, xa, xb, 0.014, 0.034, ZB, ZT, "pale", 0)
    for i in range(3):
        a = xa + 0.38 * i / 3
        box(o, a, a + 0.38 / 3, 0.0, 0.016, ZB, ZT, HONEY[rng.randrange(3)], 0.004)
    o.done()
o = Obj("WALL_front_header")
box(o, -0.166, 0.166, 0.014, 0.034, H + 0.46, ZT, "pale", 0)
box(o, -0.165, 0.165, 0.0, 0.016, H + 0.46, ZT, "honey2", 0.003)
box(o, -0.525, 0.525, 0.002, 0.036, WT - 0.028, WT, "honey2", 0)
o.done()

o = Obj("WALL_door_casing")
box(o, -0.275, -0.225, -0.018, 0.002, H + 0.002, H + 0.494, "cream")
box(o, 0.198, 0.248, -0.018, 0.002, H + 0.002, H + 0.494, "cream")
box(o, -0.290, 0.263, -0.021, 0.002, H + 0.494, H + 0.545, "cream", 0.004)
o.done()

# --------------------------------------------------------- static trim
o = Obj("FIX_corner_boards")
for s in (-1, 1):
    xa, xb = sorted((s * 0.538, s * 0.583))
    box(o, xa, xb, -0.018, 0.045, H + 0.004, WT - 0.012, "cream", 0.004)
    box(o, xa, xb, 1.260, 1.323, H + 0.004, WT - 0.012, "cream", 0.004)
o.done()

o = Obj("FIX_sill_bands")
for s in (-1, 1):
    xa, xb = sorted((s * 0.563, s * 0.587))
    box(o, xa, xb, -0.020, 1.325, H - 0.05, H + 0.018, "chest2", 0.004)
box(o, -0.586, 0.586, 1.303, 1.327, H - 0.049, H + 0.017, "chest2", 0.004)
box(o, -0.586, -0.276, -0.022, 0.002, H - 0.049, H + 0.017, "chest2", 0.004)
box(o, 0.249, 0.586, -0.022, 0.002, H - 0.049, H + 0.017, "chest2", 0.004)
box(o, -0.290, 0.290, -0.020, -0.001, H - 0.088, H - 0.029, "chest1", 0.003)
o.done()


def window(name, fn, zc, w, hh, shutters):
    o = Obj("FIX_window_" + name)
    a, b = w / 2, hh / 2
    f = 0.018
    lp(o, fn, rect(-a - .004, a + .004, zc - b - .004, zc + b + .004), -0.003, 0.004, "glass")
    lp(o, fn, rect(-a - f, -a, zc - b, zc + b), -0.003, 0.014, "cream")
    lp(o, fn, rect(a, a + f, zc - b, zc + b), -0.003, 0.014, "cream")
    lp(o, fn, rect(-0.0045, 0.0045, zc - b, zc + b), -0.003, 0.0095, "cream")
    lp(o, fn, rect(-a, a, zc - 0.0045, zc + 0.0045), -0.003, 0.0105, "cream")
    lp(o, fn, rect(-a - f - .008, a + f + .008, zc - b - .020, zc - b), -0.003, 0.024, "cream")
    lp(o, fn, [(-a - f - .008, zc + b), (a + f + .008, zc + b), (a + f + .008, zc + b + .016),
               (0, zc + b + .048), (-a - f - .008, zc + b + .016)], -0.003, 0.018, "cream")
    lp(o, fn, heart(0, zc + b + .023, 0.011, 20), 0.017, 0.0215, "red")
    if shutters:
        for s in (-1, 1):
            u0, u1 = sorted((s * (a + f + .003), s * (a + f + .061)))
            um = (u0 + u1) / 2
            lp(o, fn, rect(u0, um - .001, zc - b + .001, zc + b - .001), -0.003, 0.010, "teal2")
            lp(o, fn, rect(um + .001, u1, zc - b + .001, zc + b - .001), -0.003, 0.010, "teal3")
            for dz in (-b + .026, b - .026):
                lp(o, fn, rect(u0 + .003, u1 - .003, zc + dz - .008, zc + dz + .008),
                   0.002, 0.015, "teal1")
            lp(o, fn, heart(um, zc + .002, 0.017, 20), 0.002, 0.0145, "cream")
    o.done()


def side_fn(s, yc):
    return lambda u, z, d: (s * (0.565 + d), yc + u, z)


def back_fn(xc):
    return lambda u, z, d: (xc + u, 1.305 + d, z)


def front_fn(xc):
    return lambda u, z, d: (xc + u, -d, z)


for s, tag in ((-1, "L"), (1, "R")):
    window("side_%s1" % tag, side_fn(s, 0.36), 0.52, 0.17, 0.18, True)
    window("side_%s2" % tag, side_fn(s, 0.945), 0.52, 0.17, 0.18, True)
    window("back_" + tag, back_fn(s * 0.30), 0.52, 0.15, 0.18, True)
    window("front_" + tag, front_fn(s * 0.415), 0.53, 0.105, 0.17, False)

o = Obj("FIX_back_egg")
lp(o, back_fn(0), egg(0, 0.525, 0.076, 0.100), -0.003, 0.008, "chest1")
lp(o, back_fn(0), egg(0, 0.525, 0.064, 0.087), 0.004, 0.013, "cream")
lp(o, back_fn(0), heart(0, 0.518, 0.031), 0.010, 0.018, "red")
o.done()

# ------------------------------------------------------- hinged entrance
DZ0, DZ1 = H + 0.004, H + 0.483
HZ = (H + 0.100, H + 0.385)
o = Obj("DOOR_leaf")
box(o, -0.194, 0.184, -0.018, -0.005, DZ0 + .001, DZ1 - .001, "chest3", 0)
for i in range(4):
    a = -0.195 + 0.095 * i
    box(o, a, a + 0.095, HY, -0.014, DZ0, DZ1, CHEST[(i * 2) % 3], 0.003)
o.done()

# ledged and braced inner face, seen when the door stands open
o = Obj("DOOR_inner_brace")
box(o, -0.150, 0.150, -0.006, 0.004, H + 0.075, H + 0.110, "honey2", 0.002)
box(o, -0.150, 0.150, -0.006, 0.004, H + 0.370, H + 0.405, "honey2", 0.002)
prism(o, 1, [(-0.145, H + .108), (-0.105, H + .108), (0.145, H + .372), (0.105, H + .372)],
      -0.006, 0.0025, "honey1")
prism(o, 1, heart(-0.075, H + 0.300, 0.030), -0.006, 0.0015, "cream")
o.done()

for k, z in enumerate(HZ):
    o = Obj("DOOR_strap_%d" % k)
    tube(o, HX, HY, 0.011, 0.0062, z - 0.017, z + 0.017, "iron")
    # strap starts clear of the bore so the fixed pin turns freely
    box(o, HX + 0.0075, 0.105, -0.034, -0.0262, z - 0.012, z + 0.012, "iron", 0.002)
    prism(o, 1, circ(0.110, z, 0.020), -0.0345, -0.0260, "iron")
    for bx in (-0.165, -0.075, 0.015, 0.110):
        prism(o, 1, circ(bx, z, 0.0055, 12), -0.0385, -0.0330, "brass")
    o.done()
    o = Obj("FIX_hinge_%d" % k)
    prism(o, 2, circ(HX, HY, 0.0036, 14), z - 0.040, z + 0.040, "brass")
    for sg in (-1, 1):
        za, zb = sorted((z + sg * 0.020, z + sg * 0.036))
        prism(o, 2, circ(HX, HY, 0.011, 20), za, zb, "iron")
        box(o, -0.262, HX - 0.002, -0.030, -0.017, za + .001, zb - .001, "iron", 0.001)
    box(o, -0.266, -0.227, -0.023, -0.016, z - 0.038, z + 0.038, "iron", 0.001)
    o.done()

o = Obj("DOOR_egg_emblem")
prism(o, 1, egg(-0.005, H + 0.243, 0.068, 0.090), -0.0315, -0.0255, "honey3")
prism(o, 1, egg(-0.005, H + 0.243, 0.059, 0.080), -0.0350, -0.0260, "cream")
prism(o, 1, heart(-0.005, H + 0.236, 0.029), -0.0395, -0.0330, "red")
o.done()
o = Obj("DOOR_knob")
lathe(o, [(0, 0.0255), (0.017, 0.0255), (0.017, 0.031), (0.007, 0.034), (0.007, 0.042),
          (0.013, 0.046), (0.0155, 0.053), (0.012, 0.060), (0, 0.063)],
      lambda a, b, c: (0.145 + a, -c, H + 0.243 + b), "brass")
o.done()


# ------------------------------------------------------------------ ramp
def line(y):
    return H * (y + RUN) / RUN


def wedge(o, off, thick, x0, x1, mat):
    # toe beds a few mm into the ground, head tucks under the deck nose
    zt0, zb0 = -0.002, -0.004
    ya = -RUN + (zt0 - off) / SL
    yb = -RUN + (zb0 + thick - off) / SL
    ye = -0.001
    prism(o, 0, [(ya, zt0), (ya, zb0), (yb, zb0),
                 (ye, line(ye) + off - thick), (ye, line(ye) + off)],
          x0, x1, mat)


o = Obj("RAMP_boards")
wedge(o, -0.004, 0.018, -0.189, 0.189, "chest3")
for i in range(3):
    a = -0.19 + 0.38 * i / 3
    wedge(o, 0.0, 0.020, a + 0.001, a + 0.38 / 3 - 0.001, HONEY[i])
o.done()
o = Obj("RAMP_stringers")
wedge(o, -0.0005, 0.052, -0.212, -0.188, "chest2")
wedge(o, -0.0005, 0.052, 0.188, 0.212, "chest2")
o.done()
# treads are let in almost flush; only their ends stand proud, outside the path
o = Obj("RAMP_cleats")
for i in range(11):
    y = -0.115 - 0.098 * i
    a, b = y - 0.011, y + 0.011
    prism(o, 0, [(a, line(a) - .008), (b, line(b) - .008),
                 (b, line(b) + .0004), (a, line(a) + .0004)],
          -0.177, 0.177, "cream")
    for s in (-1, 1):
        xa, xb = sorted((s * 0.176, s * 0.207))
        prism(o, 0, [(a, line(a) - .007), (b, line(b) - .007), (b, line(b) + .004),
                     (b - .003, line(b) + .006), (a + .003, line(a) + .006),
                     (a, line(a) + .004)], xa, xb, "cream")
o.done()
o = Obj("RAMP_trestle")
for s in (-1, 1):
    box(o, s * 0.2 - 0.016, s * 0.2 + 0.016, -0.516, -0.484, 0.0, line(-0.5) - 0.030, "chest1")
box(o, -0.2, 0.2, -0.510, -0.490, 0.060, 0.088, "chest1")
o.done()


# ------------------------------------------------------------ nest boxes
def nest(role, s, wood, motif):
    def bx(o, a, b, *r):
        xa, xb = sorted((s * a, s * b))
        box(o, xa, xb, *r)
    o = Obj(role + "_bottom")
    bx(o, 0.021, 0.522, 0.746, 1.259, H - 0.012, H + 0.003, "straw2", 0)
    for i in range(70):
        cx = s * rng.uniform(0.07, 0.475)
        cy = rng.uniform(0.785, 1.205)
        t = rng.uniform(0, math.pi)
        L, W = rng.uniform(0.018, 0.030), 0.0022
        c, q = math.cos(t), math.sin(t)
        pts = [(cx + u * c - v * q, cy + u * q + v * c)
               for u, v in ((-L, -W), (L, -W), (L, W), (-L, W))]
        prism(o, 2, pts, H + 0.001, H + 0.0045 + 0.0015 * rng.random(), "straw1")
    o.done()
    o = Obj(role + "_walls")
    prof = [(0.745, H - 0.004), (1.260, H - 0.004), (1.260, H + 0.25), (1.06, H + 0.25),
            (0.98, H + 0.235), (0.88, H + 0.185), (0.80, H + 0.17), (0.745, H + 0.165)]
    for a, b in ((0.020, 0.035), (0.508, 0.523)):
        xa, xb = sorted((s * a, s * b))
        prism(o, 0, prof, xa, xb, wood)
    bx(o, 0.022, 0.521, 1.245, 1.261, H - 0.004, H + 0.249, wood, 0)
    bx(o, 0.018, 0.525, 1.241, 1.263, H + 0.247, H + 0.262, "cream")
    pts = heart(s * NX, H + 0.165, 0.040) if motif == "red" else egg(s * NX, H + 0.165, 0.034, 0.045)
    prism(o, 1, pts, 1.240, 1.247, motif)
    o.done()


nest("A", -1, "chest2", "red")
nest("B", 1, "honey2", "cream")

# ------------------------------------------------------------------ roof
RB = WT + 0.0005
TAN = 0.9
TH = math.atan(TAN)
CO, SI = math.cos(TH), math.sin(TH)
Y0, Y1 = -0.13, 1.43


def zu(x):
    return WT + 0.03 + (0.565 - x) * TAN


def zt(x):
    return zu(x) + 0.0296


o = Obj("ROOF_frame")
for s in (-1, 1):
    xa, xb = sorted((s * 0.520, s * 0.572))
    box(o, xa, xb, 0.0, 1.305, RB, WT + 0.032, "honey2", 0)
o.done()

for s, tag in ((-1, "L"), (1, "R")):
    o = Obj("ROOF_deck_" + tag)
    prism(o, 1, [(0, zu(0)), (s * 0.70, zu(0.70)), (s * 0.70, zt(0.70)), (0, zt(0))],
          Y0, Y1, "tealdark")
    o.done()
    o = Obj("ROOF_eave_" + tag)
    xa, xb = sorted((s * 0.697, s * 0.712))
    box(o, xa, xb, Y0, Y1, zu(0.705) - 0.014, zu(0.705) + 0.026, "cream")
    for i in range(9):
        y = -0.03 + 1.36 * i / 8
        prism(o, 1, [(s * 0.605, zu(0.605) - 0.028), (s * 0.675, zu(0.675) - 0.024),
                     (s * 0.698, zu(0.698) - 0.004), (s * 0.698, zu(0.698) + 0.006),
                     (s * 0.605, zu(0.605) + 0.006)], y - 0.012, y + 0.012, "chest2")
    o.done()

    # fish-scale shingles, individually cut, staggered course by course
    for k in range(9):
        o = Obj("ROOF_shingles_%s%d" % (tag, k))
        butt = 0.972 - 0.105 * k
        top = max(0.005, butt - 0.150)
        L = butt - top
        step = (Y1 - Y0) / 16
        if k % 2 == 0:
            cells = [(Y0 + step * i, step) for i in range(16)]
        else:
            cells = [(Y0, step / 2)]
            cells += [(Y0 + step * (i + 0.5), step) for i in range(15)]
            cells += [(Y1 - step / 2, step / 2)]
        for ya, wd in cells:
            yc = ya + wd / 2
            hw = wd / 2 - 0.0014
            poly = [(-hw, 0.0), (hw, 0.0)]
            for i in range(9):
                t = math.pi * i / 8
                poly.append((hw * math.cos(t), L - 0.032 + 0.032 * math.sin(t)))
            lift = rng.uniform(-0.0008, 0.0012)
            lo, hi = [], []
            for a, b in poly:
                bb = top + b
                for lst, n in ((lo, -0.002), (hi, 0.005 + 0.012 * b / L + lift)):
                    lst.append((s * (bb * CO + n * SI), yc + a, zt(0) - bb * SI + n * CO))
            loft(o, lo, hi, TEAL[rng.randrange(3)])
        o.done()

for tag, yb0, yb1, yf, sg in (("front", -0.003, 0.038, -0.002, -1),
                              ("back", 1.267, 1.308, 1.307, 1)):
    o = Obj("ROOF_gable_" + tag)
    prism(o, 1, [(-0.565, RB), (0.565, RB), (0.565, zu(0.565) + .004), (0, zu(0) + .004),
                 (-0.565, zu(0.565) + .004)], yb0, yb1, "pale")
    nb = 5
    for s in (-1, 1):
        for i in range(nb):
            a, b = 0.565 * i / nb + 0.0012, 0.565 * (i + 1) / nb - 0.0012
            ya, yb = sorted((yf, yf + sg * 0.008))
            prism(o, 1, [(s * a, RB + .001), (s * b, RB + .001), (s * b, zu(b) + .005),
                         (s * a, zu(a) + .005)], ya, yb, HONEY[(i + (s > 0)) % 3])
    o.done()

    face = yf + sg * 0.008

    def gfn(u, z, d, face=face, sg=sg):
        return (u, face + sg * d, z)

    o = Obj("ROOF_gable_trim_" + tag)
    lp(o, gfn, rect(-0.566, 0.566, RB + 0.0015, WT + 0.036), -0.003, 0.012, "cream")
    zc = WT + 0.205
    lp(o, gfn, circ(0, zc, 0.092, 32), -0.003, 0.012, "cream")
    lp(o, gfn, circ(0, zc, 0.072, 32), 0.004, 0.0145, "glass")
    if tag == "front":
        lp(o, gfn, rect(-0.005, 0.005, zc - .074, zc + .074), 0.006, 0.0195, "cream")
        lp(o, gfn, rect(-0.074, 0.074, zc - .005, zc + .005), 0.006, 0.0205, "cream")
    else:
        for i in range(5):
            dz = -0.048 + 0.024 * i
            hw = math.sqrt(0.074 ** 2 - dz ** 2)
            lp(o, gfn, rect(-hw, hw, zc + dz - .006, zc + dz + .006), 0.006, 0.0205, "honey3")
    for s in (-1, 1):
        lp(o, gfn, heart(s * 0.205, WT + 0.105, 0.030), -0.002, 0.009, "red")
    o.done()

for tag, ya, yb, sg in (("front", -0.150, -0.129, -1), ("back", 1.429, 1.450, 1)):
    o = Obj("ROOF_bargeboard_" + tag)
    for s in (-1, 1):
        prism(o, 1, [(0, zu(0) - .045), (s * 0.716, zu(0.716) - .045),
                     (s * 0.716, zt(0.716) + .022), (0, zt(0) + .022)], ya, yb, "cream")
        for i in range(12):
            x = 0.045 + 0.0585 * i
            prism(o, 1, circ(s * x, zu(x) - 0.043, 0.032, 20), ya + .002, yb - .002, "cream")
            prism(o, 1, circ(s * x, zu(x) - 0.047, 0.0085, 12),
                  *(sorted(((ya if sg < 0 else yb) + sg * .002,
                            (ya if sg < 0 else yb) - sg * .006))), "teal2")
    f = ya if sg < 0 else yb
    y2, y3 = sorted((f - sg * 0.004, f + sg * 0.009))
    prism(o, 1, heart(0, zu(0) - 0.018, 0.052), y2, y3, "red")
    o.done()

o = Obj("ROOF_ridge")
prism(o, 1, [(-0.055, zt(0.055) + .018), (0, zt(0) - 0.06), (0.055, zt(0.055) + .018),
             (0.012, zt(0) + 0.034), (-0.012, zt(0) + 0.034)], -0.154, 1.454, "teal1")
o.done()

# little belfry with a brass nest bell
BY = 0.65
o = Obj("ROOF_belfry")
box(o, -0.086, 0.086, BY - 0.086, BY + 0.086, 1.300, 1.438, "honey1", 0.004)
box(o, -0.100, 0.100, BY - 0.100, BY + 0.100, 1.434, 1.450, "cream", 0.003)
for sx in (-1, 1):
    for sy in (-1, 1):
        px, py = sx * 0.075, BY + sy * 0.075
        box(o, px - 0.009, px + 0.009, py - 0.009, py + 0.009, 1.448, 1.553, "cream", 0.002)
box(o, -0.120, 0.120, BY - 0.120, BY + 0.120, 1.548, 1.560, "cream", 0.003)
loft(o, [(p[0], BY + p[1], 1.558) for p in rect(-.128, .128, -.128, .128)],
     [(p[0], BY + p[1], 1.582) for p in rect(-.092, .092, -.092, .092)], "teal1")
loft(o, [(p[0], BY + p[1], 1.578) for p in rect(-.097, .097, -.097, .097)],
     [(p[0], BY + p[1], 1.652) for p in rect(-.012, .012, -.012, .012)], "teal2")
fp = []
for i in range(11):
    t = math.pi * i / 10
    r = 0.0 if i in (0, 10) else 0.020 * math.sin(t) * (1 - 0.18 * math.cos(t))
    fp.append((r, 1.668 + 0.026 * math.cos(t)))
lathe(o, fp, lambda a, b, c: (a, BY + b, c), "cream")
o.done()

o = Obj("ROOF_bell")
lathe(o, [(0, 1.542), (0.012, 1.540), (0.023, 1.531), (0.028, 1.512), (0.033, 1.490),
          (0.046, 1.473), (0.046, 1.467), (0, 1.467)],
      lambda a, b, c: (a, BY + b, c), "brass", 28)
prism(o, 2, circ(0, BY, 0.005, 12), 1.538, 1.551, "iron")
lathe(o, [(0, 1.474), (0.008, 1.471), (0.011, 1.464), (0.008, 1.457), (0, 1.454)],
      lambda a, b, c: (a, BY + b, c), "iron", 14)
o.done()