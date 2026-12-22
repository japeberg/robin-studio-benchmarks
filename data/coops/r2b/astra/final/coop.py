import bpy, bmesh, math, mathutils
from math import sin, cos, pi, sqrt
from mathutils import Vector

PLAN = dict(x=0.0,h=.245,run=1.08,turn=.355,hinge=[-.248,-.083],swing=-105,
            A=[[0,.355,56],[-.177,.47,53],[-.25,.542,21],[-.264,.603,0],[-.264,.864,0]],
            B=[[0,.355,-56],[.177,.47,-53],[.25,.542,-21],[.264,.603,0],[.264,.864,0]])
h=PLAN['h']
run=PLAN['run']
L=1.244
X=Vector((1,0,0))
Y=Vector((0,1,0))
Z=Vector((0,0,1))
tau=2*pi
def paint(name,rgb):
    m=bpy.data.materials.new(name)
    m.diffuse_color=tuple((((int(rgb[i:i+2],16)/255)+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
    return m
red=[paint('Madder '+str(i),c) for i,c in enumerate(('bd372e','cb4335','c4362c','d74c37','b7342c'))]
wine=paint('Oxide','732829')
cedar=paint('Heartwood','904725')
oak=paint('Oak','bd6c35')
wood=paint('Cypress','d88c43')
light=paint('Maple','edb967')
cream=paint('Buttermilk','ffe1a0')
ivory=paint('Vanilla','fff0c8')
teal=paint('Peacock','167576')
aqua=paint('Verdigris','28928c')
jade=paint('Jade','3cad9e')
dark=paint('Inkwell','142e38')
blue=paint('Blue spruce','164354')
tile=[paint('Slate '+str(i),c) for i,c in enumerate(('24657c','246f84','2e7b87','205e75','33858c'))]
iron=paint('Wrought','253646')
brass=paint('Antique gold','cc7724')
gold=paint('Saffron','ffb624')
sun=paint('Marigold','ffda55')
leaf=paint('Laurel','548650')
mint=paint('Lime','a2bd50')
shadow=paint('Recess','482125')

V=[]
F=[]
M=[]
serial=0
def finish(role,name):
    global serial
    serial+=1
    key=role+'_'+name+'_%03d'%serial
    me=bpy.data.meshes.new(key)
    me.from_pydata(V,[],F)
    slots=[]
    for p,m in zip(me.polygons,M):
        if m not in slots:
            slots.append(m)
            me.materials.append(m)
        p.material_index=slots.index(m)
    me.update()
    ob=bpy.data.objects.new(key,me)
    bpy.context.collection.objects.link(ob)
    V.clear()
    F.clear()
    M.clear()
def add(v,f,m,b=0):
    base=len(V)
    if b:
        bm=bmesh.new()
        bv=[bm.verts.new(p) for p in v]
        for face in f:
            bm.faces.new([bv[i] for i in face])
        bm.normal_update()
        edges=[e for e in bm.edges if e.calc_face_angle(0)>.40]
        bmesh.ops.bevel(bm,geom=edges,offset=b,segments=1,affect='EDGES',clamp_overlap=True)
        bm.verts.index_update()
        V.extend([tuple(w.co) for w in bm.verts])
        F.extend([tuple(base+w.index for w in face.verts) for face in bm.faces])
        M.extend([m]*len(bm.faces))
        bm.free()
    else:
        V.extend([tuple(p) for p in v])
        F.extend([tuple(base+i for i in face) for face in f])
        M.extend([m]*len(f))
def extr(points,d,m,b=0):
    a=[Vector(p) for p in points]
    d=Vector(d)
    n=len(a)
    if sum((a[i]-a[0]).cross(a[(i+1)%n]-a[0]).dot(d) for i in range(n))<0:
        a.reverse()
    add(a+[p+d for p in a],[list(reversed(range(n))),list(range(n,n*2))]+
        [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,b)
def board(o,u,v,w,m,b=0):
    o=Vector(o)
    extr([o,o+u,o+u+v,o+v],w,m,b)
def box(x1,x2,y1,y2,z1,z2,m,b=0):
    board((x1,y1,z1),X*(x2-x1),Y*(y2-y1),Z*(z2-z1),m,b)
def front(poly,y,t,m,b=0):
    extr([(x,y,z) for x,z in poly],Y*t,m,b)
def side(poly,x,t,m,b=0):
    extr([(x,y,z) for y,z in poly],X*t,m,b)
def beam(a,b,w,t,m,c=0):
    a=Vector(a)
    d=Vector(b)-a
    u=d.cross(Vector(t)).normalized()*w
    board(a-u/2-Vector(t)/2,d,u,Vector(t),m,c)
def axes(d):
    u=d.cross(X if abs(d.x)<.8 else Y).normalized()
    return u,d.cross(u)
def lathe(o,d,profile,m,n=24,loop=False):
    d=Vector(d).normalized()
    u,v=axes(d)
    a=[]
    f=[]
    rings=[]
    for z,r in profile:
        p=Vector(o)+d*z
        if r==0:
            rings.append([len(a)]*n)
            a.append(p)
        else:
            rings.append(list(range(len(a),len(a)+n)))
            a.extend([p+r*(u*cos(tau*i/n)+v*sin(tau*i/n)) for i in range(n)])
    if loop:
        rings.append(rings[0])
    for low,high in zip(rings,rings[1:]):
        for i in range(n):
            f.append(tuple(dict.fromkeys((low[i-1],low[i],high[i],high[i-1]))))
    if not loop:
        if profile[0][1]: f.append(list(reversed(rings[0])))
        if profile[-1][1]: f.append(rings[-1])
    add(a,f,m)
def rod(a,b,r,m,n=16,c=0):
    d=Vector(b)-Vector(a)
    l=d.length
    lathe(a,d,[(0,r-c),(c,r),(l-c,r),(l,r-c)] if c else [(0,r),(l,r)],m,n)
def band(o,d,r,R,t,m,n=40):
    lathe(o,d,[(0,R),(t,R),(t,r),(0,r)],m,n,True)
def bead(o,d,r,m,n=12):
    lathe(o,d,[(-r,0)]+[(r*sin(i*pi/8),r*cos(i*pi/8)) for i in range(-3,4)]+[(r,0)],m,n)
def stud(p,d,r=.009,m=brass):
    lathe(p,d,[(-.002,r),(.002,r),(.006,r*.65),(.007,0)],m,10)
def arch(cx,z,r,R,start,end,n=32):
    return [(cx+rad*cos(start+(end-start)*i/n),z+rad*sin(start+(end-start)*i/n))
            for rad,seq in ((R,range(n+1)),(r,range(n,-1,-1))) for i in seq]
def curve(cx,z,r,a,b,n):
    return [(cx+r*cos(a+(b-a)*i/n),z+r*sin(a+(b-a)*i/n)) for i in range(n+1)]
def almond(o,u,v,d,m):
    o=Vector(o)
    extr([o+u*t+v*s for t,s in ((-1,0),(-.58,-.69),(0,-1),(.58,-.69),(1,0),(.58,.69),(0,1),(-.58,.69))],d,m,.001)
def flower(p,u,v,d,r,petals,mat,center):
    p=Vector(p)
    for i in range(petals):
        a=tau*i/petals
        f=u*cos(a)+v*sin(a)
        g=v*cos(a)-u*sin(a)
        almond(p+f*.59*r,f*.41*r,g*.20*r,d*.012,mat)
    rod(p,p+d*.019,.30*r,center,24,.003)

# sill frame and trestles
for x in (-.533,.533):
    for y in (.101,1.143):
        def post(w,z,Z1,m,b=.004):
            box(x-w,x+w,y-w,y+w,z,Z1,m,b)
        post(.059,0,.202,cedar)
        post(.071,.006,.047,iron)
        post(.067,.045,.059,oak,.002)
        post(.070,.153,.178,wood)
        post(.078,.178,.204,oak)
        finish('BASE','Foot')
        sx=1 if x<0 else -1
        sy=1 if y<.6 else -1
        beam((x,y,.076),(x+sx*.167,y,.188),.043,Y*.057,oak,.004)
        beam((x,y,.076),(x,y+sy*.167,.188),.043,X*.057,oak,.004)
        stud((x,y-sy*.059,.109),-sy*Y,.012)
        stud((x-sx*.059,y,.109),-sx*X,.012)
finish('FIX','Knees')
box(-.638,.638,0,L,.204,.237,oak,.001)
w=1.276/11
for i in range(11):
    x=w*(i-5)
    box(x-w/2,x+w/2,0,L,.237,.245,[wood,light,wood,wood][i%4],.001)
    for y in (.075,1.10):
        rod((x,y,.242),(x,y,.2455),.004,cedar,10)
finish('FLOOR','Deck')
for s in (-1,1):
    box(s*.593,s*.649,.004,L-.004,.149,.224,cedar,.004)
    box(s*.641,s*.66,.002,L-.002,.205,.251,oak,.003)
    for y in (.068,.359,.885,1.176):
        stud((s*.649,y,.177),s*X)
for y in (0,L-.06):
    box(-.593,.593,y,y+.06,.149,.204,cedar,.004)
finish('FIX','Joists')
# Full-width pitched bed beneath the treads, with vertical end cuts
def tread(outline,lo,hi,m):
    extr([(x,y,h*(1+y/run)+lo) for x,y in outline],Z*(hi-lo),m)
def plank(a,b,y0,y1,lo,hi,m):
    tread([(a,y0),(b,y0),(b,y1),(a,y1)],lo,hi,m)
toe=-run-.005
plank(-.208,.208,toe,.004,-.031,-.002,cedar)
pitch=run/12
for i in range(12):
    a=-run+pitch*i
    y=a+pitch*.5
    plank(-.206,.206,a+.001 if i else toe, a+pitch-.001 if i<11 else 0,
          -.014,0,(wood,light,wood,oak)[i%4])
    tread([(-.187,y-.008),(-.183,y-.012),(.183,y-.012),(.187,y-.008),
           (.187,y+.008),(.183,y+.012),(-.183,y+.012),(-.187,y+.008)],-.003,.0045,light)
    for s in (-1,1):
        tread([(s*.17+.005*cos(j*tau/12),y+.005*sin(j*tau/12)) for j in range(12)],0,.0055,iron)
for s in (-1,1):
    plank(s*.204,s*.232,toe,0,-.032,.006,oak)
finish('RAMP','Boardwalk')
# board siding
def ridge(x):
    return 1.36-.63*abs(x)
cz=1.116
def cutgrid(a,b,r):
    return [a]+[r*sin(pi*k/48) for k in range(1,24) if a+.001<r*sin(pi*k/48)<b-.001]+[b]
def circ(r,x):
    return sqrt(max(0,r*r-x*x))
for end in (0,1):
    y=.004 if not end else L-.052
    for s in (-1,1):
        widths=[0,.112,.209,.312,.411,.514,.625]
        for i,(a,b) in enumerate(zip(widths,widths[1:])):
            m=red[(2*i+end+s)%5]
            if not end and a<.209:
                low=[(s*x,.706+circ(.209,x)) for x in cutgrid(a,b,.209)]
            else:
                low=[(s*a,h),(s*b,h)]
            top=[(s*b,ridge(b)),(s*a,ridge(a))]
            if i==0:
                xx=cutgrid(a,b,.112)
                front(low+[(s*x,cz-circ(.112,x)) for x in reversed(xx)],y,.048,m)
                front([(s*x,cz+circ(.112,x)) for x in xx]+top,y,.048,m)
            else:
                front(low+top,y,.048,m,.0016 if i>=2 else 0)
        for x in (.312,.411,.514):
            front([(s*(x-.011),h),(s*(x+.011),h),(s*(x+.011),ridge(x+.011)-.008),(s*(x-.011),ridge(x-.011)-.008)],y+(.042 if end else -.009),.015,red[1],.0015)
    finish('WALL','Gable')
for s in (-1,1):
    for i in range(10):
        a=.052+.114*i
        b=a+.114
        m=red[(i+s*2)%5]
        if i in (3,4,5,6):
            side([(a,h),(b,h),(b,.496),(a,.496)],s*.577,s*.048,m,.002)
            aa=max(a,.444)
            bb=min(b,.800)
            grid=[aa]+[.622+.178*sin(pi*k/48) for k in range(-23,24) if aa+.001<.622+.178*sin(pi*k/48)<bb-.001]+[bb]
            side([(q,.662+circ(.178,q-.622)) for q in grid]+[(bb,ridge(.625)),(aa,ridge(.625))],s*.577,s*.048,m)
            if i==3 or i==6:
                q,p=(a,aa) if i==3 else (bb,b)
                box(s*.577,s*.625,q,p,.496,ridge(.625),m,.001)
        else:
            side([(a,h),(b,h),(b,ridge(.625)),(a,ridge(.625))],s*.577,s*.048,m,.002)
    finish('WALL','Longhouse')
    for y in (.004,L-.084):
        box(s*.558,s*.646,y-.011,y+.091,h,.944,cream,.004)
        box(s*.547,s*.655,y-.018,y+.098,.23,.302,wood,.004)
        box(s*.548,s*.654,y-.018,y+.098,.84,.906,light,.004)
        for z in (.274,.867):
            stud((s*.654,y+.04,z),s*X,.01,brass)
    box(s*.616,s*.642,.075,L-.075,h,.302,cream,.003)
    box(s*.619,s*.648,.074,L-.074,.884,.937,wood,.003)
    box(s*.247,s*.583,-.007,.014,h,.30,cream,.002)
box(-.581,.581,L-.009,L+.012,h,.30,cream,.002)
finish('FIX','CornerPosts')
# framed opening
for s in (-1,1):
    box(s*.209,s*.296,-.012,.059,h,.706,cream,.003)
front(arch(0,.706,.209,.296,0,pi),-.012,.067,cream,.002)
finish('WALL','Portal')
# pierced sunflower gable lights
for y,d in ((.004,-1),(L,1)):
    p=Vector((0,y,cz))
    band(p-Y*d*.006,Y*d,.108,.142,.029,cream,48)
    band(p+Y*d*.021,Y*d,.113,.124,.009,wood,48)
    for i in range(10):
        a=tau*i/10
        f=X*cos(a)+Z*sin(a)
        g=Z*cos(a)-X*sin(a)
        almond(p+f*.067,f*.049,g*.020,Y*d*.018,sun if i%2 else gold)
    rod(p-Y*d*.004,p+Y*d*.026,.042,cedar,32,.004)
    stud(p+Y*d*.026,Y*d,.024,brass)
    finish('FIX','Sunburst')
# window joinery
for s in (-1,1):
    side(arch(.622,.662,.178,.218,0,pi),s*.615,s*.046,cream,.002)
    for d in (-1,1):
        box(s*.615,s*.661,.622+d*.178,.622+d*.218,.48,.662,cream,.002)
        y=.622+d*.316
        for k in (-1,0,1):
            box(s*.625,s*.653,y+k*.054-.027,y+k*.054+.027,.496,.824,teal if k else aqua,.002)
        for z in (.539,.781):
            box(s*.65,s*.667,y-.084,y+.084,z-.017,z+.017,aqua,.002)
            for k in (-1,1):
                stud((s*.667,y+.064*k,z),s*X,.006)
        flower((s*.653,y,.661),Y,Z,s*X,.059,8,gold,cedar)
        box(s*.622,s*.691,.622+d*.17-.019,.622+d*.17+.019,.41,.483,wood,.005)
    box(s*.61,s*.718,.376,.868,.463,.501,light,.004)
    box(s*.604,s*.63,.444,.800,.643,.668,light,.002)
    box(s*.605,s*.63,.61,.634,.496,.842,light,.002)
    for d in (-1,1):
        beam((s*.616,.622,.655),(s*.616,.622+d*.13,.792),.016,X*.021,light,.0015)
    finish('FIX','Shutters')
# interior casing and stool
for s in (-1,1):
    side(arch(.622,.662,.178,.204,0,pi),s*.581,-s*.024,light,.0015)
    for k in (-1,1):
        box(s*.557,s*.581,.622+k*.178,.622+k*.204,.485,.662,light,.002)
        box(s*.546,s*.585,.622+k*.153-.013,.622+k*.153+.013,.43,.48,oak,.002)
    box(s*.529,s*.58,.394,.85,.474,.497,light,.003)
    box(s*.552,s*.58,.08,1.164,.245,.309,wood,.002)
    box(s*.549,s*.58,.08,1.164,.30,.318,light,.002)
for y,d in ((.052,1),(L-.052,-1)):
    band((0,y,cz),Y*d,.109,.133,.014,light,48)
finish('FIX','Casings')
# door
def leafpoly(a,b):
    return [(a,.255),(b,.255)]+[(x,.706+circ(.234,x)) for x in [b]+[.234*cos(pi*k/48) for k in range(1,48) if a+.0003<.234*cos(pi*k/48)<b-.0003]+[a]]
front(leafpoly(-.234,.234),-.048,.030,teal,.002)
for i in range(7):
    a=-.234+.468*i/7
    front(leafpoly(a,a+.468/7),-.059,.015,[teal,aqua,aqua,teal,aqua,aqua,teal][i],.002)
for s in (-1,1):
    box(s*.197,s*.234,-.07,-.054,.256,.706,jade,.002)
front(arch(0,.706,.197,.234,0,pi),-.070,.016,jade,.002)
box(-.20,.20,-.07,-.054,.256,.297,jade,.002)
for z in (.35,.632):
    box(-.202,.202,-.070,-.054,z-.028,z+.028,teal,.003)
beam((-.174,-.063,.378),(.174,-.063,.604),.046,Y*.013,teal,.002)
# shallow moulding on the reverse
for s in (-1,1):
    box(s*.191,s*.166,-.020,-.014,.282,.70,aqua,.001)
front(arch(0,.70,.166,.191,0,pi),-.020,.006,aqua,.001)
for z in (.30,.672):
    box(-.17,.17,-.021,-.014,z-.014,z+.014,aqua,.001)
    for s in (-1,1):
        rod((s*.144,-.016,z),(s*.144,-.010,z),.008,brass,12,.001)
finish('DOOR','Staves')
# heart plaque
def heart(x,y,z,r,d,m):
    front([(x+r*sin(tau*i/48)**3,z+r*(.8125*cos(tau*i/48)-.3125*cos(2*tau*i/48)-.125*cos(3*tau*i/48)-.0625*cos(4*tau*i/48))) for i in range(48)],y,d,m)
# The field on the inside of the leaf is inset from the arch rebate
for j in range(-2,3):
    left=.0664*j-.0326
    right=left+.0652
    pts=[(left,.30),(right,.30)]
    for i in range(13):
        a=right-.0652*i/12
        pts.append((a,.70+circ(.166,a)))
    front(pts,-.019,.003,[aqua,teal,aqua,teal,aqua][j+2],.0006)
beam((.152,-.015,.314),(-.152,-.015,.658),.036,Y*.006,aqua,.001)
heart(0,-.017,.771,.065,.005,blue)
heart(0,-.013,.771,.05,.005,sun)
for s in (-1,1):
    almond((s*.099,-.017,.742),X*.022+Z*s*.02,X*(-s)*.009+Z*.01,Y*.006,light)
    for z in (.30,.672):
        stud((s*.096,-.014,z),Y,.005,brass)
finish('DOOR','Panel')
heart(0,-.071,.797,.096,.014,blue)
heart(0,-.077,.797,.077,.009,gold)
for s in (-1,1):
    almond((s*.128,-.057,.762),X*.029+Z*s*.029,X*(-s)*.013+Z*.013,-Y*.012,light)
rod((.163,-.059,.502),(.163,-.087,.502),.035,iron,24,.003)
rod((.163,-.086,.507),(.163,-.112,.507),.013,brass,16,.003)
band((.163,-.106,.478),-Y,.03,.042,.011,gold,32)
finish('DOOR','Knocker')
# split gudgeons and pintles
for z in (.35,.632):
    x,y=PLAN['hinge']
    for k in (-1,1):
        q=z+k*.042
        rod((x,y,q-.012),(x,y,q+.012),.016,iron,20,.0015)
        box(x-.011,x+.011,y,-.021,q-.011,q+.011,iron,.002)
        box(x-.043,x+.009,-.03,-.01,q-.019,q+.019,iron,.003)
        for i in (-1,1):
            stud((x-.017+.016*i,-.03,q),-Y,.005,gold)
    rod((x,y,z-.061),(x,y,z+.061),.006,brass,16)
    for k in (-1,1):
        bead((x,y,z+k*.058),Z,.010,brass)
    finish('FIX','Pintle')
    band((x,y,z-.025),Z,.0095,.017,.05,iron,24)
    front([(x+.012,z-.02),(-.13,z-.012),(-.104,z-.021),(-.073,z),(-.104,z+.021),(-.13,z+.012),(x+.012,z+.02)],-.086,.017,iron,.0015)
    for xx in (-.205,-.155,-.106):
        stud((xx,-.086,z),-Y,.008,gold)
    finish('DOOR','Strap')
# folk carving on the front panels
for s in (-1,1):
    x=s*.425
    box(x-.022,x+.022,-.012,.003,.316,.869,red[1],.002)
    front([(x-.009,.365),(x+.009,.365),(x+.006,.754),(x-.006,.754)],-.019,.012,mint,.001)
    for j in range(3):
        for k in (-1,1):
            t=.431+.091*j
            a=Vector((x,-.018,t))
            u=X*k*(.045-.003*j)+Z*(.035+.003*j)
            v=X*(-k)*.016+Z*.022
            almond(a+u,u,v,-Y*.010,leaf if j%2==0 else mint)
            almond(a+u*.88,u*.74,v*.17,-Y*.012,cream)
        stud((x,-.02,t+.04),-Y,.008,ivory)
    heart(x,-.032,.389,.038,.016,gold)
    flower((x,-.015,.767),X,Z,-Y,.104,10,sun,cedar)
    rod((x,-.032,.767),(x,-.042,.767),.021,brass,20,.003)
    stud((x,-.042,.767),-Y,.01,gold)
    for k in (-1,1):
        for i in range(3):
            rod((x+k*(.103-.006*i),.006,.681+i*.016),(x+k*(.103-.006*i),-.012,.681+i*.016),.005,cream,12,.001)
    finish('FIX','Harvest')
# framed panels behind the nest pair
for s in (-1,1):
    x=s*.253
    box(x-.25,x+.25,L-.001,L+.023,.328,.87,wine,.003)
    for j in range(-2,3):
        a=x+.094*j
        box(a-.047,a+.047,L+.02,L+.038,.352,.851,red[(j+3)%5],.002)
    for k in (-1,1):
        a=x+k*.222
        box(a-.024,a+.024,L+.03,L+.064,.337,.86,cream,.003)
    for z in (.363,.834):
        box(x-.2,x+.2,L+.03,L+.064,z-.025,z+.025,cream,.002)
        front([(s*.52,z-.021),(s*.52,z+.021),(s*.347,z+.010),(s*.318,z),(s*.347,z-.010)],L+.063,.014,iron,.002)
        for q in (.355,.413,.48):
            stud((s*q,L+.077,z),Y,.007,gold)
        rod((s*.514,L+.066,z-.041),(s*.514,L+.066,z+.041),.014,iron,16,.002)
    for k in (-1,1):
        beam((x-.202,L+.047,.599-.209*k),(x+.202,L+.047,.599+.209*k),.042,Y*.023,light,.002)
    heart(x,L+.057,.603,.067,.017,teal)
    heart(x,L+.072,.603,.044,.009,gold)
    box(s*.505,s*.548,L+.004,L+.06,.325,.875,wood,.004)
    finish('FIX','BarnPanel')
box(-.556,.556,L-.004,L+.092,.865,.904,light,.005)
box(-.537,.537,L-.003,L+.073,.30,.329,wood,.003)
box(-.089,.089,L+.063,L+.081,.584,.615,iron,.004)
for x in (-.063,.063):
    stud((x,L+.081,.6),Y,.01,brass)
finish('FIX','HatchTrim')
# paired cradles
straw=[paint('Oat','f6cc79'),paint('Rye','f3bf60')]
for s,role in ((-1,'A'),(1,'B')):
    x=s*.264
    box(x-.235,x+.235,.657,1.183,h,h+.006,light,.001)
    for k in (-1,1):
        a=x+.206*k
        side([(.657,h),(.657,.395),(.672,.419),(.715,.423),(.76,.44),(.84,.503),(.909,.522),(1.18,.522),(1.18,h)],a,.029*k,wood,.003)
        for z in (.28,.38):
            stud((a+k*.014,.657,z),-Y,.007)
    box(x-.235,x+.235,1.153,1.184,h,.543,oak,.004)
    box(x-.239,x+.239,1.144,1.188,.532,.56,light,.004)
    for k in (-1,1):
        box(x+.206*k,x+.235*k,.90,1.15,.505,.53,light,.003)
    flower((x,1.153,.465),X,Z,-Y,.052,8,gold,cedar)
    # Basket weave between the plaits
    for j in range(20):
        y=.667+j*.020
        for i in range(6):
            a=x-.144+.048*i
            box(a+.0006,a+.0474,y-.0096,y+.0096,h+.005,h+.0075,
                straw[(j+i)%2],.00045)
    # plaited edges of the straw mat
    for k in (-1,1):
        for j in range(18):
            y=.681+.025*j
            for i in (-1,1):
                a=x+k*.164
                u=Vector((.017*i,.018,0))
                almond((a+.018*i,y,h+.005),u,Vector((-.006,.006*i,0)),Z*.005,gold if (j+i)%3 else sun)
    for j in range(-6,7):
        a=x+j*.023
        for i in (-1,1):
            u=Vector((.017,.017*i,0))
            almond((a,1.098+.018*i,h+.005),u,Vector((-.006*i,.006,0)),Z*.005,sun if j%3 else gold)
    finish(role,'Cradle')

# removable cap
for s in (-1,1):
    front([(0,1.36),(s*.793,ridge(.793)),(s*.793,ridge(.793)+.052),(0,1.412)],-.142,L+.284,blue,.001)
    for j in range(7):
        y=-.095+j*(L+.19)/6
        beam((s*.688,y,.908),(s*.777,y,.852),.053,Y*.053,wood,.003)
    finish('ROOF','Soffit')
    unit=Vector((s,0,-.63)).normalized()
    norm=Vector((s*.63,0,1)).normalized()
    for i in range(6):
        w=(L+.284)/9
        for j in range(9+i%2):
            a=max(-.142,-.142+(j-.5*(i%2))*w)
            b=min(L+.142,-.142+(j+1-.5*(i%2))*w)
            width=b-a-.002
            o=Vector((0,(a+b)*.5,1.41))+unit*(.004+i*.154)
            start=.002 if not i else -.048
            coords=[(-width/2,start),(width/2,start)]+[(width/2*cos(k*pi/10),.121+.054*sin(k*pi/10)) for k in range(11)]
            extr([o+Y*q+unit*t+norm*(.0055+.134*t) for q,t in coords],norm*.022,tile[(i*3+j*3+j//3+(s+1))%5],.0016)
        finish('ROOF','Fishscale')
    for y,d in ((-.139,-1),(L+.139,1)):
        front([(0,1.333),(s*.816,ridge(.816)-.027),(s*.816,ridge(.816)+.082),(0,1.442)],y,.036*d,cream,.002)
        beam((0,y+d*.037,1.415),(s*.822,y+d*.037,ridge(.822)+.055),.030,Y*.018,oak,.002)
        for i in range(4):
            q=.173+.195*i
            stud((s*q,y+d*.036,ridge(q)+.004),Y*d,.011,brass)
    finish('ROOF','Verge')
rod((0,-.197,1.434),(0,L+.197,1.434),.061,teal,32,.005)
for i in range(8):
    y=-.18+(L+.36)*i/7
    rod((0,y-.012,1.434),(0,y+.012,1.434),.066,blue,32,.002)
for y,d in ((-.197,-1),(L+.197,1)):
    rod((0,y,1.434),(0,y+d*.017,1.434),.05,brass,32,.004)
    stud((0,y+d*.017,1.434),d*Y,.031,gold)
finish('ROOF','Ridge')
