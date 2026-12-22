import bpy, bmesh, math, random
from mathutils import Vector

random.seed(7)
# ---------------------------------------------------------------- dimensions
H = 0.28            # floor surface
RUN = 1.12          # ramp run
D = 0.66            # shell depth
XW = 0.685          # shell half width
YM = D / 2
TURN = 0.33
ZE = 0.88           # wall top at outer face of front / back
T = 0.95            # roof pitch
PHI = math.atan(T)
C, S = math.cos(PHI), math.sin(PHI)
SP = H + 0.28       # arch spring line
HX, HY = -0.205, -0.036   # door pin

# ---------------------------------------------------------------- materials
def mat(n, r, g, b):
    m = bpy.data.materials.new(n)
    m.diffuse_color = (r, g, b, 1.0)
    m.roughness = 0.75
    return m

CEDAR = [mat('cedar%d' % i, *c) for i, c in enumerate([
    (0.56, 0.29, 0.105), (0.62, 0.34, 0.13), (0.50, 0.25, 0.085), (0.66, 0.38, 0.155)])]
PINE = [mat('pine%d' % i, *c) for i, c in enumerate([
    (0.70, 0.47, 0.23), (0.64, 0.41, 0.19), (0.75, 0.52, 0.27)])]
BACKING = mat('cedar_shadow', 0.36, 0.175, 0.068)
OAK = mat('oak_frame', 0.30, 0.135, 0.05)
CREAM = mat('cream_wood', 0.82, 0.68, 0.44)
TEAL = [mat('teal%d' % i, *c) for i, c in enumerate([
    (0.030, 0.205, 0.215), (0.040, 0.245, 0.250), (0.024, 0.175, 0.190)])]
NIGHT = mat('window_dark', 0.012, 0.035, 0.045)
RUST = [mat('rust%d' % i, *c) for i, c in enumerate([
    (0.34, 0.075, 0.025), (0.41, 0.105, 0.032), (0.29, 0.058, 0.020)])]
AMBER = [mat('amber%d' % i, *c) for i, c in enumerate([
    (0.55, 0.19, 0.045), (0.61, 0.23, 0.055), (0.50, 0.16, 0.038)])]
GOLD = [mat('gold%d' % i, *c) for i, c in enumerate([
    (0.76, 0.43, 0.12), (0.80, 0.49, 0.15), (0.71, 0.38, 0.10)])]
RED = mat('comb_red', 0.62, 0.035, 0.030)
IRON = mat('iron', 0.045, 0.045, 0.050)
BRASS = mat('brass', 0.80, 0.47, 0.08)
STRAW = [mat('straw%d' % i, *c) for i, c in enumerate([
    (0.82, 0.60, 0.20), (0.74, 0.50, 0.14), (0.88, 0.69, 0.30)])]
STONE = mat('stone', 0.36, 0.35, 0.32)

# ---------------------------------------------------------------- mesh kit
def clean(pts):
    out = []
    for p in pts:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > 1e-5:
            out.append((p[0], p[1]))
    while math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < 1e-5:
        out.pop()
    a = sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1]
            for i in range(len(out)))
    return out if a > 0 else out[::-1]

def inset(pts, b):
    r, n = [], len(pts)
    for i in range(n):
        p, q, s = pts[i - 1], pts[i], pts[(i + 1) % n]
        l1 = math.hypot(q[0] - p[0], q[1] - p[1]); l2 = math.hypot(s[0] - q[0], s[1] - q[1])
        n1 = (-(q[1] - p[1]) / l1, (q[0] - p[0]) / l1)
        n2 = (-(s[1] - q[1]) / l2, (s[0] - q[0]) / l2)
        k = b / max(0.15, 1 + n1[0] * n2[0] + n1[1] * n2[1])
        r.append((q[0] + (n1[0] + n2[0]) * k, q[1] + (n1[1] + n2[1]) * k))
    return r

def E(pts, ax, lo, hi, m, bev=0.0, f=None):
    """closed extrusion of a 2D outline, optional chamfer on both caps"""
    pts = clean(pts)
    if bev:
        q = inset(pts, bev)
        rings = [(q, lo), (pts, lo + bev), (pts, hi - bev), (q, hi)]
    else:
        rings = [(pts, lo), (pts, hi)]
    n, v, fc = len(pts), [], []
    for ps, d in rings:
        for a, b in ps:
            v.append((d, a, b) if ax == 'x' else (a, d, b) if ax == 'y' else (a, b, d))
    for r in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            fc.append((r * n + i, r * n + j, (r + 1) * n + j, (r + 1) * n + i))
    fc.append(tuple(range(n))[::-1])
    fc.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    if f:
        v = [f(*p) for p in v]
    return v, fc, m

def B(x0, x1, y0, y1, z0, z1, m, bev=0.0, ax='z', f=None):
    if ax == 'x':
        return E([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], 'x', x0, x1, m, bev, f)
    if ax == 'y':
        return E([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 'y', y0, y1, m, bev, f)
    return E([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'z', z0, z1, m, bev, f)

def LATHE(prof, m, f, n=20):
    """prof: (radius, axial); first and last radius are zero"""
    v, fc = [f(0, 0, prof[0][1])], []
    mid = prof[1:-1]
    for r, z in mid:
        for i in range(n):
            a = 2 * math.pi * i / n
            v.append(f(r * math.cos(a), r * math.sin(a), z))
    v.append(f(0, 0, prof[-1][1]))
    for i in range(n):
        j = (i + 1) % n
        fc.append((0, 1 + j, 1 + i))
        for k in range(len(mid) - 1):
            a = 1 + k * n
            fc.append((a + i, a + j, a + n + j, a + n + i))
        a = 1 + (len(mid) - 1) * n
        fc.append((a + i, a + j, len(v) - 1))
    return v, fc, m

def mk(name, parts):
    if isinstance(parts, tuple):
        parts = [parts]
    bm = bmesh.new()
    mats = []
    for v, fc, m in parts:
        if m not in mats:
            mats.append(m)
        bv = [bm.verts.new(p) for p in v]
        for q in fc:
            bm.faces.new([bv[i] for i in q]).material_index = mats.index(m)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob

def arc(cx, cz, r, a0, a1, n, ry=None):
    ry = r if ry is None else ry
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cz + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def egg(cx, cz, w, h, n=28):
    return [(cx + w * math.cos(a) * (1 - 0.20 * math.sin(a)), cz + h * math.sin(a))
            for a in [2 * math.pi * i / n for i in range(n)]]

def heart(cx, cz, s, n=32):
    o = []
    for i in range(n):
        a = 2 * math.pi * i / n
        o.append((cx + s * math.sin(a) ** 3 * 1.0,
                  cz + s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16))
    return o

def clip(pts, lo, hi):
    for lim, sg in ((lo, 1), (hi, -1)):
        out = []
        for i in range(len(pts)):
            p, q = pts[i - 1], pts[i]
            dp, dq = sg * (p[0] - lim), sg * (q[0] - lim)
            if dp * dq < 0:
                k = dp / (dp - dq)
                out.append((lim, p[1] + (q[1] - p[1]) * k))
            if dq >= 0:
                out.append(q)
        pts = out
        if len(pts) < 3:
            return []
    return pts

# facade maps: u along wall, d outward, z up
FRONT = lambda u, d, z: (u, -d, z)
BACK = lambda u, d, z: (-u, D + d, z)
RIGHT = lambda u, d, z: (XW + d, u, z)
LEFT = lambda u, d, z: (-XW - d, u, z)

def plane(y):
    return ZE + T * min(y, D - y)

def topcut(x, y, z):           # outlines drawn to z=9 are trimmed to the rafter line
    return (x, y, plane(y) + z - 9) if z > 5 else (x, y, z)

# ---------------------------------------------------------------- base
i = 0
for px in (-0.60, 0.0, 0.60):
    for py in (0.065, D - 0.065):
        i += 1
        mk('BASE_post%d' % i, B(px - 0.028, px + 0.028, py - 0.028, py + 0.028, 0.0, H - 0.0295, OAK, 0.004))
        mk('FIX_pad%d' % i, LATHE([(0, 0), (0.056, 0), (0.060, 0.008), (0.055, 0.022), (0.047, 0.027), (0, 0.027)],
                                  STONE, lambda a, b, c, X=px, Y=py: (X + a, Y + b, c), 14))
for k, py in enumerate((0.065, D - 0.065)):
    mk('FIX_beam%d' % k, B(-0.655, 0.655, py - 0.018, py + 0.018, H - 0.075, H - 0.030, CEDAR[2], 0.004, 'x'))
    br = []
    for px, sg in ((-0.6, 1), (0, -1), (0, 1), (0.6, -1)):
        a = px + sg * 0.024
        pts = [(a, H - 0.072), (a + sg * 0.13, H - 0.072), (a + sg * 0.13, H - 0.086)]
        pts += [(a + sg * (0.13 - 0.114 * math.sin(t)), H - 0.086 - 0.10 * (1 - math.cos(t)))
                for t in [math.pi / 2 * j / 8 for j in range(1, 9)]] + [(a, H - 0.186)]
        br.append(E(pts, 'y', py - 0.012, py + 0.012, CEDAR[0], 0.002))
    mk('FIX_brace%d' % k, br)
mk('FIX_sidebeams', [B(sx - 0.018, sx + 0.018, 0.06, D - 0.06, H - 0.072, H - 0.030, CEDAR[2], 0.004, 'y') for sx in (-0.6, 0.6)])

# ---------------------------------------------------------------- floor
mk('FLOOR_core', B(-XW, XW, 0, D, H - 0.030, H - 0.006, OAK))
mk('FLOOR_planks', [B(-XW, XW, D * j / 6 + (0.001 if j else 0), D * (j + 1) / 6 - (0.001 if j < 5 else 0),
                      H - 0.0065, H, PINE[(j * 2) % 3], 0.001, 'x') for j in range(6)])

# ---------------------------------------------------------------- shell
def board_mat(k):
    return CEDAR[(k * 7 + k // 3) % 4]

inner = [(-0.17, H), (-0.17, SP)] + arc(0, SP, 0.17, 180, 0, 24)[1:-1] + [(0.17, SP), (0.17, H)]
mk('WALL_front_panel', E([(-0.673, H)] + inner + [(0.673, H), (0.673, 9), (-0.673, 9)], 'y', 0.012, 0.030, BACKING, 0, topcut))
mk('WALL_back_panel', B(-0.673, 0.673, D - 0.030, D - 0.012, H, 9, BACKING, 0, 'y', topcut))
for sx, nm in ((-1, 'left'), (1, 'right')):
    lo, hi = sorted((sx * 0.655, sx * 0.673))
    mk('WALL_%s_panel' % nm, E([(0.030, H), (D - 0.030, H), (D - 0.030, plane(0.03)), (YM, plane(YM)), (0.030, plane(0.03))],
                               'x', lo, hi, BACKING))
    lo, hi = sorted((sx * 0.673, sx * 0.685))
    for k in range(8):
        a, b = 0.012 + 0.0795 * k + 0.001, 0.012 + 0.0795 * (k + 1) - 0.001
        mk('WALL_%s_board%d' % (nm, k), E([(a, H), (b, H), (b, plane(b)), (a, plane(a))], 'x', lo, hi, board_mat(k + 2 + sx), 0.0025))

def fboards(nm, y0, y1, portal):
    w = (XW - 0.17) / 6
    xs = [-XW + w * j for j in range(6)] + [-0.17, -0.085, 0, 0.085] + [0.17 + w * j for j in range(7)]
    for k in range(len(xs) - 1):
        a, b = xs[k] + 0.001, xs[k + 1] - 0.001
        if portal and abs((a + b) / 2) < 0.17:
            low = [(x, SP + math.sqrt(0.17 ** 2 - x * x)) for x in [a + (b - a) * j / 8 for j in range(9)]]
        else:
            low = [(a, H), (b, H)]
        mk('WALL_%s_board%d' % (nm, k), E(low + [(b, 9), (a, 9)], 'y', y0, y1, board_mat(k + (0 if portal else 5)), 0.0025, topcut))

fboards('front', 0.0, 0.012, True)
fboards('back', D - 0.012, D, False)

# arched timber jamb / casing
R0, R1 = 0.199, 0.238
ring = [(-R0, H - 0.03)] + arc(0, SP, R0, 180, 0, 28) + [(R0, H - 0.03), (R1, H - 0.03)] + arc(0, SP, R1, 0, 180, 28) + [(-R1, H - 0.03)]
mk('WALL_casing', E(ring, 'y', -0.022, 0.0005, CREAM, 0.003))

# corner boards
n = 0
for M, L in ((FRONT, XW), (BACK, XW)):
    for sg in (-1, 1):
        a, b = sorted((sg * 0.632, sg * (XW + 0.014)))
        n += 1
        mk('WALL_corner%d' % n, B(a, b, -0.0005, 0.014, H - 0.030, ZE - 0.014 * T - 0.003, CREAM, 0.003, 'y', M))
for M in (LEFT, RIGHT):
    for a, b in ((0.0, 0.052), (D - 0.052, D)):
        n += 1
        mk('WALL_corner%d' % n, E([(a, H - 0.03), (b, H - 0.03), (b, plane(b) - 0.003), (a, plane(a) - 0.003)], 'y', -0.0005, 0.014, CREAM, 0.003, M))
    n += 1
    mk('WALL_sill%d' % n, B(0.052, D - 0.052, -0.0005, 0.012, H - 0.030, H + 0.004, CREAM, 0.003, 'y', M))
mk('WALL_sillback', B(-0.632, 0.632, -0.0005, 0.012, H - 0.030, H + 0.004, CREAM, 0.003, 'y', BACK))
mk('WALL_sillfront', [B(a, b, -0.0005, 0.012, H - 0.030, H + 0.004, CREAM, 0.003, 'y', FRONT) for a, b in ((-0.632, -R1), (R1, 0.632))])

# ---------------------------------------------------------------- windows, hatches, carvings
def window(nm, M, cu, cz):
    w, h = 0.072, 0.075
    fr = [(cu - w, cz - h), (cu + w, cz - h)] + arc(cu, cz + h * 0.5, w, 0, 180, 18)
    q = 0.056
    pn = [(cu - q, cz - h + 0.012), (cu + q, cz - h + 0.012)] + arc(cu, cz + h * 0.5, q, 0, 180, 18)
    mk('FIX_%s_frame' % nm, E(fr, 'y', -0.0005, 0.014, CREAM, 0.003, M))
    mk('FIX_%s_pane' % nm, E(pn, 'y', 0.005, 0.0155, NIGHT, 0, M))
    top = cz + h * 0.5 + q
    mk('FIX_%s_bars' % nm, [B(cu - 0.004, cu + 0.004, 0.010, 0.020, cz - h + 0.008, top + 0.004, CREAM, 0.001, 'y', M),
                            B(cu - q - 0.003, cu + q + 0.003, 0.010, 0.0195, cz + 0.022, cz + 0.030, CREAM, 0.001, 'y', M)])
    mk('FIX_%s_ledge' % nm, B(cu - 0.092, cu + 0.092, -0.0005, 0.032, cz - h - 0.016, cz - h + 0.002, OAK, 0.003, 'y', M))
    for sg in (-1, 1):
        a = cu + sg * (w + 0.006)
        b = a + sg * 0.062
        zt = cz + h * 0.5
        pts = [(a, cz - h + 0.004), (b, cz - h + 0.004), (b, zt + 0.02)]
        pts += [(a + sg * 0.062 * math.cos(t), zt + 0.02 + 0.048 * math.sin(t)) for t in [math.pi / 2 * j / 8 for j in range(1, 9)]]
        c = (a + b) / 2
        mk('FIX_%s_shutter%d' % (nm, sg + 1), [E(pts, 'y', -0.0005, 0.012, TEAL[1], 0.003, M),
            B(min(a, b) + 0.005, max(a, b) - 0.005, 0.010, 0.017, cz - h + 0.018, cz - h + 0.030, TEAL[0], 0.002, 'y', M),
            B(min(a, b) + 0.005, max(a, b) - 0.005, 0.010, 0.017, zt - 0.012, zt, TEAL[0], 0.002, 'y', M),
            E(heart(c, cz - 0.010, 0.017), 'y', 0.010, 0.0155, CREAM, 0, M)])

window('winFL', FRONT, -0.436, H + 0.33)
window('winFR', FRONT, 0.436, H + 0.33)
window('winBL', BACK, -0.40, H + 0.33)
window('winBR', BACK, 0.40, H + 0.33)

def knob(M, u, z, d0, r, m):
    p = [(0, d0), (r * 0.45, d0), (r * 0.45, d0 + r * 0.7)]
    p += [(r * math.sin(a), d0 + r * 1.45 - r * math.cos(a)) for a in [math.radians(35 + 24 * j) for j in range(6)]]
    p += [(0, d0 + r * 2.45)]
    return LATHE(p, m, lambda a, b, c: M(u + a, c, z + b), 16)

for M, nm in ((LEFT, 'hatchL'), (RIGHT, 'hatchR')):
    z0, z1 = H + 0.030, H + 0.225
    mk('FIX_%s_frame' % nm, B(YM - 0.180, YM + 0.180, -0.0005, 0.010, z0 - 0.018, z1 + 0.018, CREAM, 0.003, 'y', M))
    pl = [B(YM - 0.162 + 0.081 * j + 0.001, YM - 0.081 + 0.081 * j - 0.001, 0.008, 0.019, z0, z1, TEAL[j % 3], 0.0025, 'y', M) for j in range(4)]
    pl.append(B(YM - 0.150, YM + 0.150, 0.017, 0.025, z0 + 0.022, z0 + 0.044, TEAL[0], 0.002, 'y', M))
    mk('FIX_%s_leaf' % nm, pl)
    st = []
    for u in (YM - 0.105, YM + 0.105):
        st.append(E([(u - 0.010, z1 + 0.012), (u + 0.010, z1 + 0.012), (u + 0.007, z1 - 0.07)] + arc(u, z1 - 0.076, 0.011, 20, -200, 10) + [(u - 0.007, z1 - 0.07)],
                    'y', 0.009, 0.024, IRON, 0.002, M))
    mk('FIX_%s_straps' % nm, st)
    mk('FIX_%s_pull' % nm, knob(M, YM, z0 + 0.033, 0.024, 0.012, BRASS))
    # egg window in the gable
    cz = H + 0.60
    mk('FIX_%s_eggframe' % nm, E(egg(YM, cz, 0.088, 0.112), 'y', -0.0005, 0.016, CREAM, 0.004, M))
    mk('FIX_%s_eggpane' % nm, E(egg(YM, cz, 0.066, 0.090), 'y', 0.005, 0.0175, NIGHT, 0, M))
    mk('FIX_%s_eggbars' % nm, [B(YM - 0.0045, YM + 0.0045, 0.010, 0.022, cz - 0.094, cz + 0.094, CREAM, 0.001, 'y', M),
                               B(YM - 0.071, YM + 0.071, 0.010, 0.0215, cz - 0.0145, cz - 0.0055, CREAM, 0.001, 'y', M)])

# back: carved nest with three eggs
cz = H + 0.335
mk('FIX_carving_plaque', E(egg(0, cz, 0.158, 0.165, 40), 'y', -0.0005, 0.012, CREAM, 0.004, BACK))
mk('FIX_carving_field', E(egg(0, cz, 0.136, 0.143, 40), 'y', 0.005, 0.0135, TEAL[1], 0, BACK))
def rot_egg(cx, cz, w, h, a):
    c, s = math.cos(a), math.sin(a)
    return [(cx + x * c - z * s, cz + x * s + z * c) for x, z in egg(0, 0, w, h)]
mk('FIX_carving_eggs', [E(rot_egg(-0.048, cz + 0.010, 0.036, 0.048, 0.28), 'y', 0.010, 0.022, GOLD[1], 0.005, BACK),
                        E(rot_egg(0.048, cz + 0.010, 0.036, 0.048, -0.28), 'y', 0.010, 0.0225, AMBER[1], 0.005, BACK),
                        E(rot_egg(0.0, cz + 0.022, 0.038, 0.052, 0), 'y', 0.010, 0.027, CREAM, 0.006, BACK)])
nest = []
for j in range(5):
    hw = 0.100 - 0.0065 * j * j * 0.75
    zz = cz - 0.010 - 0.017 * j
    up = [(-hw + 2 * hw * q / 12, zz + 0.022 * ((q - 6) / 6) ** 2) for q in range(13)]
    nest.append(E([(x, z - 0.0085) for x, z in up] + [(x, z + 0.0085) for x, z in up[::-1]], 'y', 0.010, 0.030 - 0.001 * (j % 2), [OAK, GOLD[2], CEDAR[0]][j % 3], 0.003, BACK))
mk('FIX_carving_nest', nest)

# ---------------------------------------------------------------- ramp
t = H / RUN
def line(y):
    return H + y * t
def lap(d0, d1):          # ramp boards lap 4 mm over the sill so the threshold is continuous
    a, b = line(-0.002) - d0, line(-0.002) - d1
    return [(-RUN + d0 / t, 0), (-0.002, a), (0.004, a), (0.004, b), (-0.002, b), (-RUN + d1 / t, 0)]
def wedge(d0, d1, ye=-0.0004):
    return [(-RUN + d0 / t, 0), (ye, line(ye) - d0), (ye, line(ye) - d1), (-RUN + d1 / t, 0)]
mk('RAMP_core', E(lap(0.0015, 0.024), 'x', -0.166, 0.166, OAK))
for k in range(5):
    a = -0.168 + 0.0672 * k
    mk('RAMP_board%d' % k, E(lap(0.0, 0.012), 'x', a + 0.0007, a + 0.0665, CEDAR[(k * 3 + 1) % 4]))
for sg in (-1, 1):
    a, b = sorted((sg * 0.1685, sg * 0.188))
    mk('RAMP_stringer%d' % (sg + 1), E(wedge(0.0015, 0.042), 'x', a, b, CREAM))
mk('RAMP_cleats', [E([(y, line(y) - 0.004), (y + 0.018, line(y + 0.018) - 0.004), (y + 0.018, line(y + 0.018) + 0.0035), (y, line(y) + 0.0035)],
                     'x', -0.150, 0.150, OAK) for y in [-0.115 - 0.105 * j for j in range(9)]])
yl = -0.36
mk('RAMP_trestle', [B(sg * 0.150 - 0.016, sg * 0.150 + 0.016, yl - 0.016, yl + 0.016, 0, line(yl) - 0.018, OAK) for sg in (-1, 1)]
   + [B(-0.150, 0.150, yl - 0.009, yl + 0.009, 0.055, 0.080, CEDAR[0], 0, 'x')])

# ---------------------------------------------------------------- door (closed)
zb, RL = H + 0.006, 0.191
mk('DOOR_core', E([(-RL, zb), (RL, zb)] + arc(0, SP, RL, 0, 180, 28), 'y', -0.0150, -0.004, TEAL[2]))
w = 2 * RL / 5
for k in range(5):
    a, b = -RL + w * k, -RL + w * (k + 1)
    a += 0.001 if k else 0
    b -= 0.001 if k < 4 else 0
    xs = [a + (b - a) * j / 10 for j in range(11)]
    mk('DOOR_plank%d' % k, E([(a, zb), (b, zb)] + [(x, SP + math.sqrt(max(0, RL * RL - x * x))) for x in xs[::-1]],
                             'y', -0.026, -0.0145, TEAL[[0, 1, 2, 1, 0][k]], 0.0025))
ZS = (H + 0.075, H + 0.255)
mk('DOOR_backbrace', [B(-0.150, 0.150, -0.0045, 0.006, z - 0.017, z + 0.017, CREAM, 0.002, 'y') for z in (H + 0.060, H + 0.290)]
   + [E([(-0.145, H + 0.070), (-0.105, H + 0.070), (0.145, H + 0.280), (0.105, H + 0.280)], 'y', -0.0045, 0.005, CREAM, 0.002)])
for k, z in enumerate(ZS):
    pts = [(HX + 0.006, z - 0.012), (0.045, z - 0.008)] + arc(0.056, z, 0.016, -140, 140, 14) + [(0.045, z + 0.008), (HX + 0.006, z + 0.012)]
    mk('DOOR_strap%d' % k, E(pts, 'y', -0.0345, -0.0255, IRON, 0.0015))
    cyl = lambda a, b, c: (HX + a, HY + b, c)
    mk('DOOR_knuckle%d' % k, LATHE([(0, z - 0.014), (0.011, z - 0.014), (0.011, z + 0.014), (0, z + 0.014)], IRON, cyl, 18))
    fx = []
    for z0, z1 in ((z - 0.034, z - 0.0165), (z + 0.0165, z + 0.034)):
        fx.append(LATHE([(0, z0), (0.011, z0), (0.011, z1), (0, z1)], BRASS, cyl, 18))
        fx.append(B(HX - 0.030, HX - 0.002, -0.0365, -0.0205, z0 + 0.001, z1 - 0.001, BRASS, 0.001))
    mk('FIX_hinge%d' % k, fx)
mk('DOOR_knob', knob(FRONT, 0.143, H + 0.205, 0.0255, 0.0135, BRASS))
mk('DOOR_heart', E(heart(0, H + 0.360, 0.044), 'y', -0.032, -0.0255, CREAM, 0.002))

# ---------------------------------------------------------------- nests
for nm, sx in (('A', -1), ('B', 1)):
    flip = lambda x, y, z, s=sx: (s * x, y, z)
    mk(nm + '_bottom', B(0.216, 0.654, TURN - 0.187, TURN + 0.187, H - 0.004, H + 0.003, PINE[2], 0.001, 'z', flip))
    prof = [(0.216, H), (0.654, H), (0.654, H + 0.20), (0.42, H + 0.20)] + \
           [(0.32 + 0.10 * math.cos(a), H + 0.175 + 0.025 * math.sin(a)) for a in [math.pi / 2 * j / 6 for j in range(1, 6)]]
    prof = [(0.216, H), (0.654, H), (0.654, H + 0.21)] + [(0.45 - 0.234 * j / 12, H + 0.18 + 0.03 * math.cos(math.pi * j / 12)) for j in range(13)]
    for k, y in enumerate((TURN - 0.187, TURN + 0.173)):
        mk('%s_side%d' % (nm, k), E(prof, 'y', y, y + 0.014, PINE[k], 0.003, flip))
    mk(nm + '_back', B(0.640, 0.6535, TURN - 0.1735, TURN + 0.1735, H, H + 0.21, PINE[1], 0.002, 'x', flip))
    st = []
    for j in range(80):
        x, y = random.uniform(0.27, 0.59), TURN + random.uniform(-0.125, 0.125)
        a, l = random.uniform(0, math.pi), random.uniform(0.022, 0.042)
        ca, sa = math.cos(a), math.sin(a)
        z = H + 0.002 + 0.00004 * j
        st.append(B(-l, l, -0.0028, 0.0028, z, z + 0.0035, STRAW[j % 3], 0, 'z',
                    lambda p, q, r, X=x, Y=y, c=ca, s=sa, k=sx: (k * (X + p * c - q * s), Y + p * s + q * c, r)))
    mk(nm + '_straw', st)

# ---------------------------------------------------------------- roof
ZR = plane(YM) + 0.001      # 1 mm working seat
XR = 0.765
SL = (YM + 0.08) / C
def RF(u, s, n):
    return (u, YM - s * C - n * S, ZR - s * S + n * C)
def RB(u, s, n):
    return (u, YM + s * C + n * S, ZR - s * S + n * C)
def chev(s, n0, n1):
    p = [RF(0, s, n0), (0, YM, ZR + n0 / C), RB(0, s, n0), RB(0, s, n1), (0, YM, ZR + n1 / C), RF(0, s, n1)]
    return [(q[1], q[2]) for q in p]
mk('ROOF_deck', E(chev(SL, 0, 0.018), 'x', -XR, XR, PINE[1]))
mk('ROOF_rafters', [E(chev((YM - 0.055) / C, -0.030, 0.002), 'x', x - 0.013, x + 0.013, PINE[0], 0.002) for x in (-0.44, -0.15, 0.15, 0.44)])
mk('ROOF_rafter_tie', [B(x - 0.009, x + 0.009, YM - 0.155, YM + 0.155, 0.990, 1.015, PINE[2], 0.002, 'y') for x in (-0.44, -0.15, 0.15, 0.44)])
for sg in (-1, 1):
    a, b = sorted((sg * (XR - 0.004), sg * (XR + 0.016)))
    mk('ROOF_barge%d' % (sg + 1), E(chev(SL + 0.004, -0.034, 0.026), 'x', a, b, CREAM, 0.003))
    a, b = sorted((sg * (XR + 0.014), sg * (XR + 0.024)))
    mk('ROOF_boss%d' % (sg + 1), E(heart(YM, ZR + 0.006, 0.040), 'x', a, b, RED, 0.003))

def scallop_fascia(nm, y0, y1):
    N = 17
    w = 2 * XR / N
    zt = ZR - SL * S + 0.010
    pts = [(XR - 0.004, zt), (-XR + 0.004, zt)]
    low = []
    for j in range(N):
        cx = -XR + w * (j + 0.5)
        low += [(cx - w / 2 * math.cos(a) * 0.985, zt - 0.016 - 0.020 * math.sin(a)) for a in [math.pi * q / 8 for q in range(9)]]
    low = [(max(-XR + 0.004, min(XR - 0.004, x)), z) for x, z in low]
    mk(nm, E(pts + low, 'y', y0, y1, CREAM, 0.002))
scallop_fascia('ROOF_fascia_front', -0.092, -0.078)
scallop_fascia('ROOF_fascia_back', D + 0.078, D + 0.092)

def shingle_row(nm, P, u0, u1, sb, w, L, dep, pal, n0, off, tilt=0.012, th=0.007):
    parts, k = [], 0
    st = max(0.004, sb - L)
    u = u0 - w * off
    while u < u1 - 0.004:
        a, b = u + 0.001, u + w - 0.001
        c, r = (a + b) / 2, (b - a) / 2
        pts = clip([(a, st), (b, st)] + [(c + r * math.cos(q), sb - dep + dep * math.sin(q)) for q in [math.pi * j / 10 for j in range(11)]], u0, u1)
        if pts and max(p[0] for p in pts) - min(p[0] for p in pts) > 0.006:
            parts.append(E(pts, 'z', 0, th, pal[random.randrange(3)], 0.0015,
                           lambda x, s, d: P(x, s, n0 + tilt * (s - st) / (sb - st) + d)))
        u += w
    if parts:
        mk(nm, parts)

pals = [GOLD, AMBER, AMBER, RUST, RUST, RUST, RUST]
for nm, P in (('front', RF), ('back', RB)):
    for r in range(7):
        sb = SL + 0.016 - 0.080 * r
        shingle_row('ROOF_%s_shingles%d' % (nm, r), P, -XR - 0.012, XR + 0.012, sb, 2 * (XR + 0.012) / 17, 0.13, 0.036, pals[r], 0.0185, 0.5 * (r % 2))

mk('ROOF_ridgecap', E(chev(0.052, 0.030, 0.042), 'x', -XR - 0.018, XR + 0.018, OAK, 0.003))
zt = ZR + 0.042 / C
bumps = []
N = 15
for j in range(N):
    q = (j - (N - 1) / 2) / ((N - 1) / 2)
    r = 0.034 + 0.024 * (1 - q * q)
    bumps.append(E(egg(q * 0.715, zt + 0.004 + (r - 0.034) * 0.5, r * 1.12, r * 1.25, 20), 'y', YM - 0.019 - 0.001 * (j % 2), YM + 0.019 + 0.001 * (j % 2), RED, 0.007))
mk('ROOF_comb', bumps)

# belfry dormer over the door
WD, Y0, ZD, ZP = 0.150, -0.045, 0.985, 1.140
KD = (ZP - ZD) / WD
PD = math.atan(KD)
CD, SD = math.cos(PD), math.sin(PD)
def zm(y):
    return ZE + 0.001 + T * y + 0.014
def ym(z):
    return (z - ZE - 0.015) / T
v = [(-WD, Y0, zm(Y0)), (WD, Y0, zm(Y0)), (WD, Y0, ZD), (0, Y0, ZP), (-WD, Y0, ZD), (-WD, ym(ZD), ZD), (WD, ym(ZD), ZD), (0, ym(ZP), ZP)]
mk('ROOF_dormer', (v, [(0, 1, 2, 3, 4), (0, 4, 5), (1, 6, 2), (4, 3, 7, 5), (3, 2, 6, 7), (0, 5, 7, 6, 1)], CEDAR[1]))
SX = (WD + 0.034) / CD
YF = -0.128
for sg in (-1, 1):
    P = lambda u, s, n, k=sg: (k * (s * CD + n * SD), u, ZP - s * SD + n * CD)
    ze2 = ZP - SX * SD
    mk('ROOF_dormer_plate%d' % (sg + 1), E([(YF, 0), (ym(ZP), 0), (ym(ze2), SX), (YF, SX)], 'z', 0, 0.012, PINE[1], 0, P))
    mk('ROOF_dormer_barge%d' % (sg + 1), E([(0, -0.016), (SX + 0.003, -0.016), (SX + 0.003, 0.018), (0, 0.018)], 'z', YF - 0.010, YF + 0.004, CREAM, 0.002,
                                           lambda s, n, d: P(d, s, n)))
    for r in range(4):
        sb = SX + 0.010 - 0.060 * r
        shingle_row('ROOF_dormer_shingles%d_%d' % (sg + 1, r), P, YF - 0.012, ym(ZP - (sb - 0.03) * SD), sb, 0.066, 0.10, 0.026, [GOLD, AMBER, RUST, RUST][r], 0.0125, 0.5 * (r % 2), 0.010, 0.006)
mk('ROOF_dormer_ridge', LATHE([(0, YF - 0.018), (0.012, YF - 0.018), (0.016, YF - 0.012), (0.016, ym(ZP + 0.03)), (0, ym(ZP + 0.03))], RED,
                              lambda a, b, c: (a, c, ZP + 0.024 + b), 14))
mk('ROOF_belfry_frame', E([(-0.072, 0.880), (0.072, 0.880)] + arc(0, 0.985, 0.072, 0, 180, 18), 'y', Y0 - 0.008, Y0 + 0.004, CREAM, 0.002))
mk('ROOF_belfry_dark', E([(-0.057, 0.880), (0.057, 0.880)] + arc(0, 0.985, 0.057, 0, 180, 18), 'y', Y0 - 0.0095, Y0 + 0.002, NIGHT))
YB = -0.092
mk('ROOF_bell_arm', B(-0.007, 0.007, YF, Y0 + 0.004, 1.066, 1.080, OAK, 0.002, 'y'))
bell = [(0, 0.925), (0.010, 0.925), (0.011, 0.934), (0.030, 0.936), (0.0365, 0.938), (0.034, 0.946), (0.0275, 0.960), (0.0240, 0.985),
        (0.0225, 1.005), (0.0165, 1.020), (0.006, 1.027), (0.005, 1.070), (0, 1.070)]
mk('ROOF_bell', LATHE(bell, BRASS, lambda a, b, c: (a, YB + b, c), 24))

PLAN = {'x': 0.0, 'h': H, 'run': RUN, 'turn': TURN, 'hinge': [HX, HY], 'swing': -112.0,
        'A': [[0.0, TURN, 90.0], [-0.37, TURN, 90.0]],
        'B': [[0.0, TURN, -90.0], [0.37, TURN, -90.0]]}
