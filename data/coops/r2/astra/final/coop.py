import bpy
import math
import random

PLAN = {
    "x": 0.0,
    "h": 0.244,
    "run": 1.0,
    "turn": 0.336,
    "hinge": [-0.246, -0.078],
    "swing": -105.0,
    "A": [
        [-0.012, 0.351, 35.0],
        [-0.081, 0.412, 47.0],
        [-0.183, 0.510, 39.0],
        [-0.229, 0.564, 19.0],
        [-0.242, 0.612, 0.0],
        [-0.242, 0.821, 0.0]
    ],
    "B": [
        [0.012, 0.351, -35.0],
        [0.081, 0.412, -47.0],
        [0.183, 0.510, -39.0],
        [0.229, 0.564, -19.0],
        [0.242, 0.612, 0.0],
        [0.242, 0.821, 0.0]
    ]
}

rng = random.Random(27183)
pi = math.pi
sin = math.sin
cos = math.cos
sqrt = math.sqrt
H = 0.244
D = 1.20

def paint(name, rgb):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (rgb[0], rgb[1], rgb[2], 1.0)
    return m

walnut = paint("Black walnut", (0.123, 0.042, 0.018))
bark = paint("Smoked oak", (0.211, 0.075, 0.030))
oak = paint("English oak", (0.365, 0.145, 0.049))
oaklight = paint("Oak end grain", (0.485, 0.223, 0.078))
edge = paint("Freshly cut cedar", (0.660, 0.345, 0.127))
cedar = [
    paint("Honey cedar", (0.646, 0.318, 0.099)),
    paint("Cider cedar", (0.587, 0.256, 0.068)),
    paint("Sunlit cedar", (0.707, 0.374, 0.127)),
    paint("Apricot cedar", (0.653, 0.292, 0.083)),
    paint("Golden cedar", (0.732, 0.400, 0.154))
]
grain = paint("Cedar grain", (0.462, 0.183, 0.051))
palegrain = paint("Wood glint", (0.784, 0.432, 0.169))
pine = [
    paint("Pine heart", (0.592, 0.332, 0.142)),
    paint("Pine sap", (0.665, 0.398, 0.180)),
    paint("Pine amber", (0.535, 0.283, 0.111))
]
straw = paint("Nest maple", (0.792, 0.510, 0.214))
cream = paint("Buttermilk enamel", (0.935, 0.792, 0.491))
ivory = paint("Warm porcelain", (0.990, 0.903, 0.666))
ochre = paint("Marigold", (0.972, 0.478, 0.041))
gold = paint("Sweet corn", (1.000, 0.713, 0.136))
red = paint("Rowan berry", (0.672, 0.075, 0.027))
copper = paint("Beaten copper", (0.679, 0.225, 0.065))
copperlight = paint("Polished copper", (0.900, 0.406, 0.108))
copperdark = paint("Oxidized copper", (0.361, 0.106, 0.037))
iron = paint("Forged iron", (0.038, 0.054, 0.056))
ironedge = paint("Gunmetal", (0.092, 0.125, 0.120))
brass = paint("Old brass", (0.664, 0.375, 0.084))
brasslight = paint("Burnished brass", (0.919, 0.618, 0.190))
teal = [
    paint("Millpond", (0.022, 0.226, 0.222)),
    paint("Mallard", (0.018, 0.188, 0.188)),
    paint("Kingfisher", (0.026, 0.253, 0.241)),
    paint("Sea glass", (0.036, 0.277, 0.254))
]
tealdark = paint("Deep water", (0.009, 0.090, 0.099))
tealedge = paint("Painted moulding", (0.049, 0.332, 0.294))
mint = paint("Sage leaves", (0.321, 0.637, 0.399))
leaflight = paint("Linden leaves", (0.596, 0.789, 0.362))
roofcolors = [
    paint("Blue spruce", (0.030, 0.136, 0.163)),
    paint("Deep fjord", (0.021, 0.105, 0.137)),
    paint("Petrol blue", (0.034, 0.158, 0.183)),
    paint("Rainwashed blue", (0.046, 0.180, 0.194)),
    paint("Juniper", (0.027, 0.143, 0.151)),
    paint("Blue slate", (0.039, 0.135, 0.168))
]
roofshadow = paint("Shingle shadow", (0.010, 0.047, 0.063))
glass = paint("Evening glass", (0.062, 0.178, 0.202))
glasslight = paint("Reflected sky", (0.176, 0.363, 0.385))
glassdeep = paint("Deep reflection", (0.032, 0.100, 0.123))
stone = paint("River stone", (0.296, 0.272, 0.214))
stonetop = paint("Honed stone", (0.413, 0.383, 0.298))

WORLD = ((0,0,0), (1,0,0), (0,1,0), (0,0,1))
FRONT = ((0,0,0), (1,0,0), (0,0,1), (0,-1,0))
BACK = ((0,D,0), (-1,0,0), (0,0,1), (0,1,0))
RIGHT = ((0.56,0.6,0), (0,1,0), (0,0,1), (1,0,0))
LEFT = ((-0.56,0.6,0), (0,-1,0), (0,0,1), (-1,0,0))
SLOPE = ((0,0,H), (1,0,0), (0,1,H), (0,0,1))

verts = []
faces = []
fmats = []

def point(f, u, v, w):
    o, a, b, c = f
    return tuple(o[i] + a[i]*u + b[i]*v + c[i]*w for i in range(3))

def face(ids, mat):
    faces.append(tuple(ids))
    fmats.append(mat)

def finish(name):
    if not verts:
        return
    mesh = bpy.data.meshes.new(name + "_woodwork")
    mesh.from_pydata(verts, [], faces)
    slots = {}
    for m in fmats:
        if m.name not in slots:
            slots[m.name] = len(slots)
            mesh.materials.append(m)
    for p, m in zip(mesh.polygons, fmats):
        p.material_index = slots[m.name]
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    verts.clear()
    faces.clear()
    fmats.clear()

def area(p):
    return sum(p[i][0]*p[(i+1)%len(p)][1] -
               p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))

def loft(f, rings, mat, side=None):
    if area(rings[0][0]) < 0:
        rings = [(list(reversed(p)), z) for p,z in rings]
    n = len(rings[0][0])
    base = len(verts)
    for p,z in rings:
        verts.extend(point(f,x,y,z) for x,y in p)
    face([base+i for i in reversed(range(n))], mat)
    for k in range(len(rings)-1):
        a = base+k*n
        b = a+n
        for i in range(n):
            j = (i+1)%n
            face((a+i,a+j,b+j,b+i), side if side else mat)
    a = base+(len(rings)-1)*n
    face([a+i for i in range(n)], mat)

def slab(f, p, a, b, mat, side=None):
    loft(f, [(p,a),(p,b)], mat, side)

def quad(x0,x1,y0,y1):
    return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]

def rect(f,x0,x1,y0,y1,a,b,m,bev=0,side=None):
    p = quad(x0,x1,y0,y1)
    if bev > 0:
        t = min(bev,(x1-x0)*0.22,(y1-y0)*0.22,(b-a)*0.7)
        q = quad(x0+t,x1-t,y0+t,y1-t)
        loft(f,[(p,a),(p,b-t),(q,b)],m,side)
    else:
        slab(f,p,a,b,m,side)

def box(x0,x1,y0,y1,z0,z1,m,bev=0):
    rect(WORLD,x0,x1,y0,y1,z0,z1,m,bev)

def circle(x,y,r,n=24,phase=0):
    return [(x+r*cos(phase+2*pi*i/n), y+r*sin(phase+2*pi*i/n))
            for i in range(n)]

def disc(f,x,y,r,a,b,m,n=24,bev=0):
    p = circle(x,y,r,n)
    if bev:
        t = min(bev,0.4*r,0.7*(b-a))
        loft(f,[(p,a),(p,b-t),(circle(x,y,r-t,n),b)],m)
    else:
        slab(f,p,a,b,m)

def ring(f,x,y,ri,ro,a,b,m,n=32):
    k = len(verts)
    for d,r in [(a,ro),(b,ro),(a,ri),(b,ri)]:
        verts.extend(point(f,u,v,d) for u,v in circle(x,y,r,n))
    for i in range(n):
        j = (i+1)%n
        face((k+i,k+j,k+n+j,k+n+i),m)
        face((k+2*n+j,k+2*n+i,k+3*n+i,k+3*n+j),m)
        face((k+n+i,k+n+j,k+3*n+j,k+3*n+i),m)
        face((k+j,k+i,k+2*n+i,k+2*n+j),m)

def ribbon(f, lower, upper, a,b,m,side=None):
    if area(lower+list(reversed(upper))) < 0:
        lower,upper = upper,lower
    n = len(lower)
    k = len(verts)
    for d in (a,b):
        for p in (lower,upper):
            verts.extend(point(f,x,y,d) for x,y in p)
    for i in range(n-1):
        j = i+1
        face((k+i,k+n+i,k+n+j,k+j),m)
        face((k+2*n+i,k+2*n+j,k+3*n+j,k+3*n+i),m)
        face((k+i,k+j,k+2*n+j,k+2*n+i),side or m)
        face((k+n+j,k+n+i,k+3*n+i,k+3*n+j),side or m)
    face((k+n,k,k+2*n,k+3*n),side or m)
    face((k+n-1,k+2*n-1,k+4*n-1,k+3*n-1),side or m)

def bar(f,x0,y0,x1,y1,w,a,b,m):
    dx = x1-x0
    dy = y1-y0
    t = 0.5*w/sqrt(dx*dx+dy*dy)
    px,py = -dy*t,dx*t
    slab(f,[(x0-px,y0-py),(x1-px,y1-py),
            (x1+px,y1+py),(x0+px,y0+py)],a,b,m)

def leaf(f,x0,y0,x1,y1,w,a,b,m):
    dx,dy = x1-x0,y1-y0
    length = sqrt(dx*dx+dy*dy)
    px,py = -dy*w/length,dx*w/length
    p = []
    for t,s in [(0,0),(.23,-.71),(.49,-1),(.76,-.69),
                (1,0),(.76,.69),(.49,1),(.23,.71)]:
        p.append((x0+dx*t+px*s,y0+dy*t+py*s))
    if area(p)<0:
        p.reverse()
    k = len(verts)
    verts.extend(point(f,x,y,a) for x,y in p)
    verts.extend(point(f,x,y,a+(b-a)*.31) for x,y in p)
    verts.append(point(f,(x0+x1)*.5,(y0+y1)*.5,b))
    face([k+i for i in reversed(range(8))],m)
    for i in range(8):
        j=(i+1)%8
        face((k+i,k+j,k+8+j,k+8+i),m)
        face((k+8+i,k+8+j,k+16),m)

def bolt(f,x,y,r,d,mat=brasslight):
    disc(f,x,y,r,d-.001,d+.0038,mat,12,.0015)

def diamond(f,x,y,w,h,a,b,m):
    slab(f,[(x-w,y),(x,y-h),(x+w,y),(x,y+h)],a,b,m)

def arch(r,rise,z,n=32):
    return [(r*cos(pi*i/n),z+rise*sin(pi*i/n)) for i in range(n+1)]

def archband(f,r0,r1,h0,h1,z,a,b,m):
    ribbon(f,arch(r1,h1,z),arch(r0,h0,z),a,b,m)

def flower(f,x,y,r,d,petals,center,n=8):
    for i in range(n):
        t = 2*pi*i/n
        leaf(f,x+.15*r*cos(t),y+.15*r*sin(t),
             x+r*cos(t),y+r*sin(t),r*.195,d,d+.006,petals)
    disc(f,x,y,r*.335,d+.001,d+.010,center,24,.002)
    disc(f,x,y,r*.188,d+.009,d+.012,brasslight,16,.001)

def woodmark(f,x,y,length,d,m):
    p = [(x-length*.5,y),(x-length*.22,y+.0017),
         (x+length*.12,y+.0011),(x+length*.5,y-.0005),
         (x+length*.10,y-.0007),(x-length*.18,y-.0002)]
    slab(f,p,d,d+.00065,m)

def roofline(x):
    x=abs(x)
    return 1.342-.87*x+.34*x*x

def roofbase(x):
    t = abs(x)/.07
    i = int(t)
    return roofline(.07*i)*(1-(t-i))+roofline(.07*(i+1))*(t-i)

# Raised plank floor and six mortised supports
box(-.56,.56,0,D,H-.058,H-.004,oak)
for i in range(14):
    x = -.56+.08*i
    box(x+.00035,x+.07965,0,D,H-.005,H,pine[i%3])
finish("FLOOR_Thick_pine_platform")

for s in (-1,1):
    for j,y in enumerate((.084,.600,1.116)):
        x=s*.465
        p0=quad(x-.052,x+.052,y-.052,y+.052)
        p1=quad(x-.063,x+.063,y-.063,y+.063)
        loft(WORLD,[(p0,0),(p0,.036),(p1,.138),(p1,H-.058)],bark)
        finish("BASE_Tenoned_leg_"+str(s+2)+"_"+str(j))
        box(x-.071,x+.071,y-.070,y+.070,0,.033,stone,.005)
        box(x-.066,x+.066,y-.065,y+.065,.030,.044,stonetop,.004)
        box(x-.059,x+.059,y-.059,y+.059,.044,.058,oaklight,.003)
        box(x-.068,x+.068,y-.067,y+.067,.148,.176,oak,.004)
        finish("FIX_Footwear_"+str(s+2)+"_"+str(j))

for s in (-1,1):
    x=s*.465
    box(x-.047,x+.047,.028,1.172,.145,.187,walnut)
for y in (.075,1.125):
    box(-.485,.485,y-.038,y+.038,.148,.186,bark)
for f in (LEFT,RIGHT):
    rect(f,-.603,.603,.174,.241,-.006,.022,bark,.004)
    rect(f,-.586,.586,.225,.245,.018,.028,oaklight,.002)
    for y in (-.516,0,.516):
        bolt(f,y,.201,.008,.022,ironedge)
for f in (FRONT,BACK):
    spans = [(-.56,-.207),(.207,.56)] if f==FRONT else [(-.56,.56)]
    for x0,x1 in spans:
        rect(f,x0,x1,.175,.239,-.005,.023,bark,.004)
        rect(f,x0,x1,.221,.243,.019,.029,oaklight,.002)
    for x in (-.465,.465):
        bolt(f,x,.201,.008,.023,ironedge)
finish("FIX_Perimeter_beams")

# Flush-set traction strips, plank joints and pegged edge bindings.
# The continuous upper face follows exactly z = H * (1 + y).
def build_ramp():
    xs=[-.206,-.202,-.197,-.189,-.182,-.180,
        -.162,-.153,-.109,-.107,-.037,-.035,
        .035,.037,.107,.109,.153,.162,
        .180,.182,.189,.197,.202,.206]
    strips=[-.934+j*.092 for j in range(10)]
    ys=[-1.0,0.0]
    for v in strips:
        ys.extend([v,v+.003,v+.009,v+.018,v+.024,v+.027])
    ys.sort()
    nx=len(xs)
    ny=len(ys)
    n=nx*ny
    k=len(verts)
    for d in (-.031,0.0):
        for y in ys:
            for x in xs:
                verts.append(point(SLOPE,x,y,d))

    def ramp_color(x,y):
        ax=abs(x)
        strip=-1
        t=0.0
        for j,v in enumerate(strips):
            if v<y<v+.027:
                strip=j
                t=y-v
                break
        if ax>.202:
            return walnut
        if ax>.197:
            return edge
        if ax>.182:
            if strip in (0,4,9) and .009<t<.018 and .189<ax<.197:
                return brasslight
            return oak
        if ax>.180:
            return walnut
        if strip>=0:
            if t<.003:
                return oaklight
            if t>.024:
                return palegrain
            if .153<ax<.162 and .009<t<.018:
                return ironedge
            return edge if strip%2==0 else cedar[2]
        if .035<ax<.037 or .107<ax<.109:
            return oaklight
        if x<-.108:
            return pine[1]
        if x<-.036:
            return pine[2]
        if x<.036:
            return pine[0]
        if x<.108:
            return pine[1]
        return pine[2]

    for j in range(ny-1):
        for i in range(nx-1):
            a=k+j*nx+i
            b=a+1
            c=b+nx
            d=a+nx
            x=(xs[i]+xs[i+1])*.5
            y=(ys[j]+ys[j+1])*.5
            face((d,c,b,a),oak)
            face((a+n,b+n,c+n,d+n),ramp_color(x,y))
    for i in range(nx-1):
        a=k+i
        b=a+1
        face((a,b,b+n,a+n),oaklight)
        a=k+(ny-1)*nx+i
        b=a+1
        face((b,a,a+n,b+n),oak)
    for j in range(ny-1):
        a=k+j*nx
        b=a+nx
        face((b,a,a+n,b+n),bark)
        a=k+j*nx+nx-1
        b=a+nx
        face((a,b,b+n,a+n),bark)

build_ramp()
finish("RAMP_Flush_pegged_pine_walk")

# Structural enclosure
for s in (-1,1):
    x0,x1 = (.510,.560) if s==1 else (-.560,-.510)
    box(x0,x1,0,D,H,roofline(.56),oaklight)
    finish("WALL_Long_wall_"+str(s+2))

spring = H+.443
for x0,x1 in [(-.56,-.206),(.206,.56)]:
    rect(FRONT,x0,x1,H,.90,-.054,0,oak)
curve = list(reversed(arch(.206,.108,spring,32)))
ribbon(FRONT,curve,[(x,.90) for x,z in curve],-.054,0,oak)
finish("WALL_Portal_and_lintel")
rect(BACK,-.56,.56,H,.90,-.054,0,oaklight)
finish("WALL_Rear_enclosure")
xs = [.07*i for i in range(-8,9)]
for label,f in (("Entry",FRONT),("Garden",BACK)):
    ribbon(f,[(x,.90) for x in xs],[(x,roofline(x)) for x in xs],
           -.054,0,oaklight)
    finish("WALL_"+label+"_gable")

for f,tag in [(LEFT,"West"),(RIGHT,"East")]:
    for j in range(8):
        z=.245+.079*j
        rect(f,-.581,.581,z,z+.0775,-.001,.013,cedar[(j*3+1)%5],.0025)
        for k in range(2):
            x=rng.uniform(-.485,.485)
            woodmark(f,x,z+rng.uniform(.015,.061),rng.uniform(.046,.124),
                     .01305,grain if k==0 else palegrain)
    rect(f,-.590,.590,.870,.946,-.002,.021,bark,.003)
    rect(f,-.588,.588,.869,.883,.018,.026,edge,.002)
    rect(f,-.595,.595,.244,.273,.009,.029,oak,.003)
    finish("FIX_"+tag+"_clapboards")

for f,tag in [(FRONT,"Porch"),(BACK,"Orchard")]:
    for j in range(8):
        z=.245+.079*j
        spans=[(-.552,-.253),(.253,.552)] if f==FRONT else [(-.552,.552)]
        for x0,x1 in spans:
            rect(f,x0,x1,z,z+.0775,-.001,.013,cedar[(j*3+2)%5],.0025)
            if f==FRONT:
                x=.395 if x0>0 else -.395
                woodmark(f,x+rng.uniform(-.02,.02),z+.025,
                         rng.uniform(.040,.102),.0131,grain)
                if j%3==0:
                    woodmark(f,x,z+.047,.071,.0131,palegrain)
            else:
                woodmark(f,rng.uniform(-.40,.40),z+.042,.121,.0131,grain)
    for i in range(16):
        x0=-.56+.07*i+.0008
        x1=x0+.0684
        slab(f,[(x0,.892),(x1,.892),(x1,roofbase(x1)-.008),
                (x0,roofbase(x0)-.008)],-.001,.012,cedar[(i+2)%5])
    rect(f,-.558,.558,.879,.923,.008,.036,bark,.004)
    rect(f,-.555,.555,.916,.931,.030,.042,edge,.002)
    for s in (-1,1):
        x=s*.516
        rect(f,x-.041,x+.041,.239,.941,.010,.048,bark,.005)
        rect(f,x-.028,x+.028,.267,.894,.046,.054,oak,.003)
        rect(f,x-.048,x+.048,.244,.287,.012,.057,oaklight,.004)
        rect(f,x-.047,x+.047,.864,.912,.012,.056,oaklight,.004)
        for z in (.307,.838):
            bolt(f,x,z,.007,.054,brass)
    finish("FIX_"+tag+"_timbering")

for f,tag in [(LEFT,"West"),(RIGHT,"East")]:
    for s in (-1,1):
        u=s*.559
        rect(f,u-.041,u+.041,.240,.939,.008,.030,bark,.004)
        rect(f,u-.027,u+.027,.274,.875,.028,.036,oak,.003)
        rect(f,u-.043,u+.043,.241,.287,.010,.041,oaklight,.003)
        rect(f,u-.043,u+.043,.864,.912,.010,.041,oaklight,.003)
        for z in (.305,.839):
            bolt(f,u,z,.007,.036,brass)
    finish("FIX_"+tag+"_corner_posts")

# Painted arched entrance surround
for s in (-1,1):
    x0,x1=(.206,.260) if s==1 else (-.260,-.206)
    rect(FRONT,x0,x1,H,spring,-.006,.004,walnut)
    x0,x1=(.250,.323) if s==1 else (-.323,-.250)
    rect(FRONT,x0,x1,H,spring,.002,.046,cream,.003)
    x=s*.317
    rect(FRONT,x-.008,x+.008,H+.035,spring,.043,.052,oaklight,.002)
    x=s*.257
    rect(FRONT,x-.006,x+.006,H+.022,spring,.043,.051,ivory,.0015)
archband(FRONT,.206,.263,.108,.163,spring,-.005,.004,walnut)
archband(FRONT,.250,.323,.151,.208,spring,.002,.046,cream)
archband(FRONT,.309,.325,.197,.211,spring,.042,.053,oaklight)
archband(FRONT,.250,.263,.151,.161,spring,.044,.052,ivory)
for s in (-1,1):
    x=s*.286
    rect(FRONT,x-.041,x+.041,H+.002,H+.048,.010,.054,oaklight,.003)
    rect(FRONT,x-.041,x+.041,spring-.014,spring+.011,.041,.056,ivory,.003)
    for z in (H+.069,spring-.035):
        bolt(FRONT,x,z,.005,.046,brass)
finish("WALL_Carved_entry_jambs")

# Leaf, individual tongue-and-groove boards and applied moulding
ds = H+.448
db = H+.006
outline=[(-.231,db),(.231,db)]+arch(.231,.128,ds,40)
slab(FRONT,outline,.012,.048,tealdark)
finish("DOOR_Arched_oak_core")

def doorheight(x):
    return ds+.125*sqrt(max(0,1-(x/.2295)**2))

for i in range(9):
    x0=-.2295+i*.051+.0008
    x1=x0+.0494
    p=[(x0,db+.002),(x1,db+.002)]
    for j in range(5):
        x=x1+(x0-x1)*j/4
        p.append((x,doorheight(x)))
    slab(FRONT,p,.047,.0565,teal[(i*3+1)%4])
for s in (-1,1):
    x=.216*s
    rect(FRONT,x-.012,x+.012,db+.004,ds,.055,.067,tealedge,.002)
archband(FRONT,.203,.229,.101,.125,ds,.055,.067,tealedge)
archband(FRONT,.202,.209,.100,.107,ds,.065,.069,cream)
rect(FRONT,-.228,.228,db+.003,db+.043,.055,.067,tealedge,.003)
for z in (H+.109,H+.399):
    rect(FRONT,-.229,.229,z-.027,z+.027,.055,.069,tealedge,.003)
    rect(FRONT,-.207,.207,z+.018,z+.023,.068,.071,teal[3],.001)
finish("DOOR_Sea_green_joinery")

# Interior board faces and bracing on the reverse of the moving leaf
inside=((0,-.012,0),(-1,0,0),(0,0,1),(0,1,0))
for i in range(9):
    x0=-.198+i*.044+.0007
    x1=x0+.0426
    p=[(x0,db+.014),(x1,db+.014)]
    for j in range(5):
        x=x1+(x0-x1)*j/4
        p.append((x,ds+.100*sqrt(max(0,1-(x/.201)**2))))
    slab(inside,p,-.0005,.0022,teal[(i+2)%4])
for z in (H+.096,H+.398):
    rect(inside,-.191,.191,z-.018,z+.018,.002,.005,tealedge,.0008)
    for x in (-.167,.167):
        disc(inside,x,z,.005,.0048,.006,brass,12)
bar(inside,.170,H+.114,-.170,H+.380,.024,.002,.0048,teal[3])
finish("DOOR_Interior_board_and_brace")

# Brass-pinned working hinge barrels
hx,hy=-.246,-.078
for j,z in enumerate((H+.109,H+.399)):
    rect(FRONT,-.315,-.268,z-.049,z+.049,.043,.080,iron,.003)
    rect(FRONT,-.309,-.277,z-.039,z+.039,.079,.084,ironedge,.002)
    for dz in (-.034,.034):
        bolt(FRONT,-.294,z+dz,.005,.084,brasslight)
    for sign in (-1,1):
        a,b=(z+.025,z+.046) if sign==1 else (z-.046,z-.025)
        box(-.298,-.255,-.085,-.071,a,b,iron)
        disc(WORLD,hx,hy,.014,a,b,ironedge,28,.001)
    disc(WORLD,hx,hy,.0053,z-.049,z+.049,brass,24)
    disc(WORLD,hx,hy,.010,z+.046,z+.053,brasslight,20,.002)
    disc(WORLD,hx,hy,.009,z-.052,z-.046,brass,20,.0015)
    finish("FIX_Pintle_"+str(j))
    ring(WORLD,hx,hy,.009,.016,z-.021,z+.021,iron,32)
    ring(WORLD,hx,hy,.009,.0166,z-.019,z-.015,brass,32)
    ring(WORLD,hx,hy,.009,.0166,z+.015,z+.019,brass,32)
    p=[(-.234,z-.015),(-.183,z-.015),(-.160,z-.010),
       (-.097,z-.008),(-.073,z-.015),(-.051,z),
       (-.073,z+.015),(-.097,z+.008),(-.160,z+.010),
       (-.183,z+.015),(-.234,z+.015)]
    slab(FRONT,p,.067,.083,iron)
    for x in (-.207,-.164,-.078):
        bolt(FRONT,x,z,.005,.083,brasslight)
    finish("DOOR_Forged_strap_"+str(j))

# Folk-carved sunflower and handle
flower(FRONT,-.018,H+.263,.082,.0566,ochre,copperdark,11)
for i in range(11):
    t=2*pi*i/11
    leaf(FRONT,-.018+.032*cos(t),H+.263+.032*sin(t),
         -.018+.066*cos(t),H+.263+.066*sin(t),
         .0048,.060,.064,gold)
disc(FRONT,-.018,H+.263,.024,.065,.070,copperdark,24,.002)
for i in range(8):
    t=i*pi/4
    disc(FRONT,-.018+.014*cos(t),H+.263+.014*sin(t),.0028,
         .069,.072,brasslight,10)
disc(FRONT,-.018,H+.263,.006,.069,.073,gold,16,.001)
for s in (-1,1):
    x=-.018
    bar(FRONT,x+s*.010,H+.172,x+s*.093,H+.208,.006,.057,.060,mint)
    leaf(FRONT,x+s*.035,H+.183,x+s*.057,H+.152,.011,.057,.065,leaflight)
    leaf(FRONT,x+s*.058,H+.194,x+s*.077,H+.221,.010,.057,.065,mint)
    leaf(FRONT,x+s*.078,H+.201,x+s*.124,H+.194,.012,.057,.065,leaflight)
    disc(FRONT,x+s*.102,H+.219,.007,.057,.064,red,16,.002)
    disc(FRONT,x+s*.091,H+.232,.005,.057,.063,red,16,.001)
for i in range(7):
    t=pi*(i+1)/8
    diamond(FRONT,.160*cos(t),ds+.074*sin(t),.006,.011,.057,.061,cream)
finish("DOOR_Sunflower_inlay")
disc(FRONT,.157,H+.272,.028,.056,.064,iron,28,.002)
disc(FRONT,.157,H+.272,.020,.063,.071,brass,24,.002)
disc(FRONT,.157,H+.272,.008,.069,.092,ironedge,20,.001)
disc(FRONT,.157,H+.272,.014,.089,.099,brasslight,24,.003)
ring(FRONT,.157,H+.242,.019,.026,.084,.093,brass,32)
for y in (H+.238,H+.284):
    bolt(FRONT,.192,y,.0037,.057,brass)
finish("DOOR_Burnished_drop_pull")

# A pair of independently bottomed nesting stalls
for role,c in (("A",-.242),("B",.242)):
    box(c-.231,c+.231,.631,1.138,H-.002,H+.005,straw,.001)
    for i in range(5):
        x0=c-.208+i*.0832
        box(x0+.0004,x0+.0828,.635,1.115,H+.004,H+.006,
            [straw,pine[1],straw,pine[0],straw][i])
    finish(role+"_Maple_bottom")
    for s in (-1,1):
        x0,x1=(c+.210,c+.231) if s==1 else (c-.231,c-.210)
        frame=((x0,0,0),(0,1,0),(0,0,1),(1,0,0))
        yy=[.631,.645,.669,.705,.750,.797,.846,.895,.951,1.015,1.138]
        zz=[.160,.176,.186,.190,.192,.197,.212,.244,.273,.288,.293]
        upper=[(y,H+z) for y,z in zip(yy,zz)]
        ribbon(frame,[(y,H+.001) for y in yy],upper,0,x1-x0,oaklight)
        ribbon(frame,[(y,z-.009) for y,z in upper],
               [(y,z+.005) for y,z in upper],-.002,x1-x0+.002,cream)
        rect(FRONT,x0-.001,x1+.001,H+.009,H+.160,-.641,-.628,oak,.002)
        for z in (H+.046,H+.132):
            bolt(FRONT,(x0+x1)*.5,z,.004,-.628,brass)
    box(c-.231,c+.231,1.111,1.138,H+.002,H+.293,oaklight)
    box(c-.232,c+.232,1.108,1.140,H+.283,H+.301,cream,.003)
    for i in range(5):
        x=c-.200+i*.080
        rect(FRONT,x,x+.078,H+.012,H+.277,-1.114,-1.107,
             pine[(i+1)%3],.001)
    finish(role+"_Swooping_sidewalls_and_back")

# Twin cottage casements with glazed reflections and shutters
for f,tag in ((LEFT,"West"),(RIGHT,"East")):
    rect(f,-.278,.278,.383,.821,.010,.032,walnut,.005)
    rect(f,-.257,.257,.400,.804,.030,.044,cream,.004)
    rect(f,-.231,.231,.425,.779,.042,.049,tealdark,.003)
    for i in range(3):
        for j in range(2):
            x0=-.222+i*.150
            x1=x0+.144
            z0=.434+j*.172
            z1=z0+.164
            rect(f,x0,x1,z0,z1,.048,.052,glass if j else glassdeep)
            slab(f,[(x0+.006,z1-.052),(x0+.006,z1-.008),
                    (x1-.013,z1-.008),(x1-.047,z1-.040)],
                 .052,.0528,glasslight if j else glass)
            slab(f,[(x0+.012,z0+.033),(x0+.018,z0+.026),
                    (x1-.018,z1-.045),(x1-.018,z1-.033)],
                 .0529,.0535,glasslight)
    for x in (-.228,-.075,.075,.228):
        rect(f,x-.007,x+.007,.423,.780,.050,.064,ivory,.0015)
    for z in (.428,.602,.776):
        rect(f,-.235,.235,z-.007,z+.007,.051,.065,ivory,.0015)
    rect(f,-.293,.293,.795,.824,.027,.077,oak,.004)
    rect(f,-.305,.305,.819,.837,.025,.089,edge,.003)
    rect(f,-.291,.291,.376,.403,.025,.084,oak,.004)
    rect(f,-.304,.304,.397,.416,.024,.092,cream,.003)
    for s in (-1,1):
        u=s*.196
        rect(f,u-.019,u+.019,.326,.383,.014,.064,bark,.003)
        bar(f,u-.012,.337,u+.012,.379,.014,.052,.072,oaklight)
        bolt(f,u,.351,.005,.064,brass)
    finish("FIX_"+tag+"_six_light_casement")
    for s in (-1,1):
        mid=s*.382
        rect(f,mid-.086,mid+.086,.410,.794,.015,.037,tealdark,.003)
        for i in range(3):
            u=mid-.081+i*.054
            rect(f,u+.0008,u+.0532,.416,.788,.035,.045,
                 teal[(i+1)%4],.0018)
        for z in (.456,.748):
            rect(f,mid-.081,mid+.081,z-.016,z+.016,.044,.056,tealedge,.002)
            x=mid-s*.064
            rect(f,min(x,x+s*.086),max(x,x+s*.086),z-.007,z+.007,
                 .055,.063,iron,.001)
            for u in (x,x+s*.070):
                bolt(f,u,z,.004,.063,brass)
        diamond(f,mid,.603,.054,.076,.044,.054,tealdark)
        diamond(f,mid,.603,.043,.062,.053,.058,cream)
        diamond(f,mid,.603,.031,.047,.057,.062,teal[2])
        flower(f,mid,.603,.027,.062,ochre,copperdark,6)
    finish("FIX_"+tag+"_embroidered_shutters")

# Rear nest service doors
for s in (-1,1):
    c=s*.237
    rect(BACK,c-.226,c+.226,.301,.844,.012,.030,walnut,.004)
    rect(BACK,c-.213,c+.213,.315,.831,.028,.040,tealdark,.003)
    for i in range(7):
        x=c-.205+i*.0586
        rect(BACK,x+.0007,x+.0579,.322,.825,.039,.049,
             teal[(i+2)%4],.002)
    for u in (c-.191,c+.191):
        rect(BACK,u-.016,u+.016,.324,.825,.048,.061,tealedge,.0025)
    for z in (.348,.797):
        rect(BACK,c-.207,c+.207,z-.020,z+.020,.048,.063,tealedge,.003)
    bar(BACK,c+s*.169,.370,c-s*.169,.774,.035,.049,.061,tealedge)
    for z in (.350,.797):
        x=c+s*.211
        bar(BACK,x,z,x-s*.133,z,.021,.063,.073,iron)
        for dx in (.017,.110):
            bolt(BACK,x-s*dx,z,.005,.073,brasslight)
    x=c-s*.161
    disc(BACK,x,.571,.022,.051,.071,iron,24,.002)
    disc(BACK,x,.571,.009,.070,.087,brass,18,.002)
    disc(BACK,x,.571,.014,.084,.093,brasslight,20,.003)
    finish("FIX_Rear_nest_hatch_"+str(s+2))
rect(BACK,-.477,.477,.837,.861,.020,.077,oak,.003)
rect(BACK,-.484,.484,.858,.870,.019,.082,edge,.002)
rect(BACK,-.477,.477,.288,.309,.018,.068,oaklight,.003)
finish("FIX_Rear_weatherboards")

# Gable vents and painted rowan branches
for f,tag in ((FRONT,"Dawn"),(BACK,"Dusk")):
    z=1.063
    disc(f,0,z,.117,.010,.033,walnut,48,.003)
    disc(f,0,z,.101,.030,.039,tealdark,48)
    ring(f,0,z,.090,.112,.032,.052,cream,48)
    ring(f,0,z,.107,.116,.048,.057,oaklight,48)
    ring(f,0,z,.087,.094,.048,.056,ivory,48)
    for j in range(-3,4):
        v=j*.022
        w=sqrt(.086**2-(abs(v)+.007)**2)
        rect(f,-w,w,z+v-.006,z+v+.006,.038,.053,teal[(j+4)%4],.002)
        rect(f,-w+.002,w-.002,z+v+.003,z+v+.006,.052,.055,tealedge,.0008)
    for i in range(8):
        t=2*pi*i/8
        bolt(f,.101*cos(t),z+.101*sin(t),.0035,.052,brasslight)
    for s in (-1,1):
        path=[(.139,1.010),(.180,1.005),(.230,.991),(.277,.976),(.343,.970)]
        for i in range(len(path)-1):
            x0,y0=path[i]
            x1,y1=path[i+1]
            bar(f,s*x0,y0,s*x1,y1,.006,.013,.020,tealdark)
        for x0,y0,x1,y1,w in [
            (.157,1.008,.182,1.056,.012),
            (.178,1.005,.211,.967,.012),
            (.203,.998,.244,1.037,.013),
            (.245,.986,.282,1.011,.010),
            (.265,.980,.305,.955,.010),
            (.305,.973,.347,.993,.009)]:
            leaf(f,s*x0,y0,s*x1,y1,w,.015,.026,
                 teal[1] if x1<.27 else teal[2])
        for x,y,r in [(.156,1.046,.009),(.174,1.067,.008),
                      (.232,1.051,.008),(.322,1.001,.007)]:
            disc(f,s*x,y,r,.016,.027,red,16,.002)
            disc(f,s*x-.001,y+.002,r*.32,.026,.028,copperlight,10)
    finish("FIX_"+tag+"_vent_and_rowan")

# Curved lift-off roof deck riding directly on the gable and side walls
roofxs=[i*.07 for i in range(-10,11)]
low=[(x,roofline(x)) for x in roofxs]
high=[(x,roofline(x)+.035) for x in roofxs]
ribbon(FRONT,low,high,-1.331,.131,roofshadow)
finish("ROOF_Curved_timber_deck")

for s in (-1,1):
    for j in range(7):
        y=-.092+j*.2307
        if s==1:
            xa=.594
            xb=.697
        else:
            xa=-.697
            xb=-.594
        tail=[(xa,roofbase(xa)-.051),(xb,roofbase(xb)-.051),
              (xb,roofbase(xb)+.004),(xa,roofbase(xa)+.004)]
        slab(FRONT,tail,-y-.019,-y+.019,oaklight)
    x0,x1=(.675,.705) if s==1 else (-.705,-.675)
    box(x0,x1,-.136,1.336,.870,.915,bark,.003)
    x0,x1=(.697,.710) if s==1 else (-.710,-.697)
    box(x0,x1,-.135,1.335,.872,.891,edge,.002)
finish("ROOF_Exposed_rafter_ends")

# Staggered courses of hand-cut, round-butt cedar shingles
pitch=.0875
width=.132
for s in (-1,1):
    for row in range(8):
        start=row*pitch
        end=start+.130
        f0=roofbase(start)+.030
        slope=(roofbase(end)-roofbase(start)+.029)/.130
        tf=((0,.6,f0-slope*start),(s,0,slope),(0,s,0),(0,0,1))
        count=11 if row%2==0 else 12
        for j in range(count):
            if row%2==0:
                l=-.726+j*width
                r=l+width
            else:
                l=max(-.726,-.792+j*width)
                r=min(.726,-.792+(j+1)*width)
            l+=.00135
            r-=.00135
            mid=(l+r)*.5
            rad=(r-l)*.5
            curve=.044 if rad>.045 else .029
            p=[(start,l),(end-curve,l)]
            for k in range(1,10):
                t=-pi/2+pi*k/10
                p.append((end-curve+curve*cos(t),mid+rad*sin(t)))
            p.extend([(end-curve,r),(start,r)])
            m=roofcolors[rng.randrange(len(roofcolors))]
            slab(tf,p,0,.017,m,roofshadow)
        finish("ROOF_Scallops_"+str(s+2)+"_"+str(row))

# Curved verge boards with narrow contrasting fillets
for f,tag in ((FRONT,"Front"),(BACK,"Rear")):
    for s in (-1,1):
        xx=[s*.07*i for i in range(11)]+[s*.743]
        def band(z0,z1,a,b,m):
            ribbon(f,[(x,roofbase(x)+z0) for x in xx],
                   [(x,roofbase(x)+z1) for x in xx],a,b,m)
        band(-.061,.066,.128,.169,bark)
        band(-.047,.048,.166,.178,oak)
        band(-.034,.032,.176,.185,cream)
        band(-.035,-.022,.183,.190,ochre)
        band(.034,.051,.176,.185,edge)
        for x in (.12,.28,.44,.60,.708):
            bolt(f,s*x,roofbase(x)+.006,.005,.185,brass)
        x=s*.714
        z=roofbase(.714)-.005
        disc(f,x,z,.026,.181,.192,bark,24,.002)
        disc(f,x,z,.019,.190,.198,ochre,24,.002)
        diamond(f,x,z,.009,.012,.197,.201,cream)
    finish("ROOF_"+tag+"_painted_bargeboards")

# Copper ridge with a pitched underside clearing the gable apex
def ridge_profile(radius,cz):
    return [(-radius,1.352-.78*radius),
            (0,1.352),
            (radius,1.352-.78*radius)]+[
        (radius*cos(pi*i/24),cz+radius*sin(pi*i/24)) for i in range(25)]

slab(FRONT,ridge_profile(.074,1.368),-1.383,.183,copper)
for i in range(8):
    y=-.161+i*(1.522/7)
    slab(FRONT,ridge_profile(.080,1.368),-y-.012,-y+.012,copperdark)
    slab(FRONT,ridge_profile(.082,1.368),-y-.006,-y+.006,copperlight)
finish("ROOF_Copper_ridge_and_seams")

for f,tag in ((FRONT,"Sunrise"),(BACK,"Sunset")):
    disc(f,0,1.361,.065,.178,.192,copperdark,36,.002)
    disc(f,0,1.361,.057,.190,.202,copper,36,.003)
    ring(f,0,1.361,.041,.049,.201,.207,copperlight,36)
    flower(f,0,1.361,.036,.202,cream,ochre,8)
    finish("ROOF_"+tag+"_ridge_rosette")