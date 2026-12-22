import bpy, math, mathutils, bmesh, random
from math import sin,cos,pi,sqrt
from mathutils import Vector as V
random.seed(46)
PLAN=dict(x=0,h=.25,run=1.02,turn=.374,hinge=[-.236,-.078],swing=-96,
          A=[[-.246,.39,0],[-.246,.862,0]],B=[[.246,.39,0],[.246,.862,0]])
X=V((1,0,0))
Y=V((0,1,0))
Z=V((0,0,1))
def mat(n,h):
    m=bpy.data.materials.new(n)
    m.diffuse_color=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    return m
def swatch(n,cs):
    return [mat(n+str(i),c) for i,c in enumerate(cs.split())]
sea=swatch('Kingfisher fir ','277579 2d7d80 337f7d 267074 307979')
dark,deep,blue,foam=swatch('Paint ','174554 15303c 529f99 91c9ac')
ivory,butter,shade=swatch('Vanilla ','fff0c1 f4d595 c2935f')
oak=swatch('Cedar ','b26436 98502e c37b42 d08b50 a45a31')
bark,inside=swatch('Heartwood ','613830 80442c')
gold=swatch('Maple ','ed9f35 f9b449 e89933 f6a338')
tiles=swatch('Madder ','b53930 c84230 ce5035 b73630 d45639 c23c2e')
edge,ember,red,peach=swatch('Lacquer ','75252a 96282a e45538 ff9460')
metal,steel,brass,sun=swatch('Forge ','1b2c36 354750 e89629 ffcc54')
glass=swatch('Pool ','174458 20556a 266177 286a79')
leaf,lightleaf=swatch('Meadow ','88b947 c4d650')
pick=random.choice
parts={}
def shape(n,m,vs,fs,b=0):
    if b:
        bm=bmesh.new()
        vv=[bm.verts.new(p) for p in vs]
        for face in fs:
            bm.faces.new([vv[k] for k in face])
        bm.normal_update()
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=b,segments=1,profile=.5,affect='EDGES',clamp_overlap=True)
        bm.verts.index_update()
        vs=[tuple(v.co) for v in bm.verts]
        fs=[[v.index for v in f.verts] for f in bm.faces]
        bm.free()
    verts,faces,cols,ids=parts.setdefault(n,([],[],[],[]))
    j=len(verts)
    verts.extend(vs)
    faces.extend([j+k for k in f] for f in fs)
    if m not in cols: cols.append(m)
    ids.extend([cols.index(m)]*len(fs))
def prism(n,m,p,u,v,w,poly,b=0):
    p=V(p)
    N=len(poly)
    area=sum(poly[i-1][0]*a[1]-poly[i-1][1]*a[0] for i,a in enumerate(poly))
    if area*u.cross(v).dot(w)<0: poly=poly[::-1]
    vs=[p+x*u+y*v+d*w for d in (0,1) for x,y in poly]
    fs=[list(reversed(range(N))),list(range(N,2*N))]
    fs.extend((i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N))
    shape(n,m,vs,fs,b)
def rect(a,b,c,d):
    return [(a,c),(b,c),(b,d),(a,d)]
def box(n,m,a,b,c,d,e,f,r=0):
    prism(n,m,(0,0,e),X,Y,(f-e)*Z,rect(a,b,c,d),r)
def face(n,m,poly,y1,y2,b=0):
    prism(n,m,(0,y1,0),X,Z,(y2-y1)*Y,poly,b)
def disk(n,m,p,axis,r,l,b=0,N=16):
    w=axis.normalized()
    u=(Z if abs(w.z)<.8 else X).cross(w).normalized()
    prism(n,m,V(p)-.5*l*w,u,w.cross(u),w*l,[(r*cos(2*pi*i/N),r*sin(2*pi*i/N)) for i in range(N)],b)
def ring(n,m,p,u,v,R,r,N=28,K=8):
    w=u.cross(v)
    vs=[]
    fs=[]
    for i in range(N):
        a=2*pi*i/N
        for j in range(K):
            t=2*pi*j/K
            vs.append(V(p)+(R+r*cos(t))*(cos(a)*u+sin(a)*v)+r*sin(t)*w)
            k=i*K+j
            l=i*K+(j+1)%K
            fs.append([k,(k+K)%(N*K),(l+K)%(N*K),l])
    shape(n,m,vs,fs)
def strap(a,b,r):
    x,z=a
    dx,dz=b[0]-x,b[1]-z
    l=math.hypot(dx,dz)
    return [(x+dx*t-dz*r*i/l,z+dz*t+dx*r*i/l) for t,i in ((0,-1),(1,-1),(1,1),(0,1))]
H=.25
D=1.244
eave=1.34-.68*.58
for s in (-1,1):
    for y in (.075,D-.075):
        x=s*.502
        box('BASE_pier'+str(s)+str(y),oak[1],x-.064,x+.064,y-.064,y+.064,0,.184,.006)
        box('FIX_boots',bark,x-.069,x+.069,y-.069,y+.069,.001,.038,.004)
        box('FIX_shoes',oak[2],x-.067,x+.067,y-.067,y+.067,.038,.054,.003)
        box('FIX_capitals',oak[2],x-.073,x+.073,y-.073,y+.073,.15,.185,.004)
        q=[(0,.068),(.055,.068),(.163,.182),(0,.182)]
        prism('FIX_knees',oak[1],(x,y-.041,0),-s*X,Z,.082*Y,q,.003)
        prism('FIX_knees',oak[1],(x-.039,y,0),(1 if y<.5 else -1)*Y,Z,.078*X,q,.003)
box('FLOOR_deck',oak[1],-.58,.58,0,D,.184,.243)
box('FLOOR_sill',oak[3],-.58,.58,0,.053,.241,.25)
for j in range(11):
    x=-.58+j*1.16/11
    box('FLOOR_floorboards',oak[[2,3,2,2,3][j%5]],x,x+1.16/11,.053,D,.241,.25,.0008)

for y in (0,D):
    t=-1 if y==0 else 1
    a,b=sorted([y-t*.006,y+t*.032])
    if y==0:
        face('FIX_aprons',inside,[(-.592,.177),(.592,.177),(.592,.231),(.216,.231),(.216,.215),(-.216,.215),(-.216,.231),(-.592,.231)],a,b,.003)
    else:
        box('FIX_aprons',inside,-.592,.592,a,b,.177,.231,.004)
    for s in (-1,1):
        box('FIX_waterTable',butter,*sorted([s*(.216 if y==0 else .0),s*.597]),a-.004,b+.004,.224,.247,.003)
    for x in (-.503,.503):
        disk('FIX_sills',brass,(x,y+.033*t,.202),Y,.009,.009,.001,8)
for s in (-1,1):
    def sides(n,m,a,b,y,Y1,z,Z1,r=0):
        box(n,m,*sorted([s*a,s*b]),y,Y1,z,Z1,r)
    sides('FIX_aprons',inside,.567,.596,0,D,.177,.23,.004)
    sides('FIX_waterTable',butter,.568,.601,-.01,D+.01,.224,.249,.003)
    sides('WALL_side'+str(s),dark,.536,.58,0,D,H,eave)
    for i in range(11):
        y=.053+i*.1035
        sides('WALL_clapboards',pick(sea),.577,.59,y,y+.1032,H,eave-.01,.0025)
    for y in (0,D-.064):
        sides('FIX_pilasters',ivory,.521,.604,y-.012,y+.076,.248,.924,.004)
    sides('FIX_frieze',dark,.58,.609,-.039,D+.039,.843,.919,.004)
    sides('FIX_stringCourse',butter,.586,.615,-.043,D+.043,.842,.864,.003)
    sides('FIX_baseboard',deep,.577,.597,.05,D-.05,.25,.297,.003)
    sides('FIX_baseboardLip',blue,.586,.6,.05,D-.05,.289,.302,.002)
    sides('WALL_front'+str(s),dark,.192,.54,0,.048,H,eave)
    for i in range(4):
        x=.192+i*.087
        sides('WALL_wainscot',pick(sea),x,x+.0868,-.012,.003,H,.879,.002)
box('WALL_lintel',dark,-.192,.192,0,.048,.783,eave)
box('WALL_back',dark,-.54,.54,D-.048,D,H,eave)
for i in range(12):
    x=-.54+i*.09
    box('WALL_rearPlanks',pick(sea),x,x+.0897,D-.003,D+.012,H,.88,.002)
for y,t in ((0,-1),(D,1)):
    a,b=sorted([y,y-.048*t])
    face('WALL_gable'+str(t),sea[0],[(-.58,eave),(.58,eave),(0,1.34)],a,b)
    for i in range(6):
        w=.58-i*.095
        z=eave+i*.0646
        face('WALL_gableSlats',sea[(i+2)%5],[(-w,z),(w,z),(w-.095,z+.0646),(-w+.095,z+.0646)],y,y+t*.012,.001)
    for x in (-.563,.563):
        box('FIX_cornerBoards',ivory,x-.041,x+.041,y-.033,y+.033,.247,.921,.004)
        for z in (.307,.799):
            disk('FIX_pegs',shade,(x,y+t*.033,z),Y,.008,.006,.001,8)
    box('FIX_transom',dark,-.582,.582,y-.028,y+.028,.837,.94,.003)
    box('FIX_belt',butter,-.599,.599,y-.036,y+.036,.827,.854,.003)
    box('FIX_beltCap',ivory,-.56,.56,y-.037,y+.037,.921,.953,.003)
    for i in range(19):
        x=(i-9)*.059
        face('FIX_inlay',blue if i%2 else foam,[(x-.016,.888),(x,.871),(x+.016,.888),(x,.905)],y+.027*t,y+.031*t)
# Pair of removable cedar trays
for n,x in (('A',-.246),('B',.246)):
    box(n+'_bottom',butter,x-.229,x+.229,.676,1.151,H,.256,.001)
    box(n+'_back',oak[1],x-.228,x+.228,1.12,1.151,.255,.518,.003)
    for s in (-1,1):
        a=x+.21*s
        q=[(.682,.255),(1.138,.255),(1.138,.511),(.985,.511)]+[(.985-.303*i/12,.466+.045*cos(pi*i/12)) for i in range(1,13)]
        prism(n+'_cheeks',oak[2],(a-.016,0,0),Y,Z,.032*X,q,.003)
        for z in (.304,.382):
            disk(n+'_pins',bark,(a,.682,z),Y,.005,.004,0,10)
    box(n+'_rail',gold[1],x-.222,x+.222,1.116,1.154,.51,.531,.004)
    for s in (-1,1):
        for z in (.304,.466):
            disk(n+'_rivets',brass,(x+s*.168,1.12,z),Y,.007,.006,.001,10)
    face(n+'_inlay',gold[1],[(x+.061*cos(i*pi/16),.267+.061*sin(i*pi/16)) for i in range(17)],1.116,1.122,.001)
    for i in range(5):
        a=(i+.5)*pi/5
        face(n+'_rays',butter,[(x+r*cos(a)-w*sin(a),.267+r*sin(a)+w*cos(a)) for r,w in [(.073,0),(.092,-.014),(.13,0),(.092,.014)]],1.115,1.122,.001)
# Approach
k=H/PLAN['run']
def road(y):
    return H+k*y
# Continuous boarded surface with flush, contrasting traction strips
run=PLAN['run']
def tread():
    vs=[]
    fs=[]
    cms=[]
    cuts=[(0,bark)]
    for i in range(9):
        c=i*run/9
        wood=oak[[2,3,2,0,2,3][i%6]]
        if i: cuts.append((c+.0018,inside))
        cuts.extend([(c+.047,wood),(c+.067,butter),((i+1)*run/9,wood)])
    for i,(l,m) in enumerate(cuts):
        y=l-run
        z=road(y)
        vs.extend([(-.212,y,z-.029),(-.212,y,z),(.212,y,z),(.212,y,z-.029)])
        a=i*4
        if not i:
            fs.append([3,2,1,0])
            cms.append(inside)
        else:
            for j in range(4):
                t=a+(j+1)%4
                fs.append([a+j-4,t-4,t,a+j])
                cms.append(m if j==1 else inside if j!=3 else bark)
    fs.append([a,a+1,a+2,a+3])
    cms.append(inside)
    n='RAMP_cedar'
    shape(n,bark,vs,fs)
    verts,faces,cols,ids=parts[n]
    for i,m in enumerate(cms):
        if m not in cols: cols.append(m)
        ids[i]=cols.index(m)
tread()
for i in range(9):
    y=-run+(i+.25)*run/9
    for s in (-1,1):
        prism('RAMP_pins',metal,(s*.165,y,road(y)-.005),X,Y+k*Z,Z*.0053,[(.006*cos(a*pi/5),.006*sin(a*pi/5)) for a in range(10)])
for x in (-.189,.189):
    prism('RAMP_stringers',inside,(x-.026,0,0),Y,Z,.052*X,[(-.915,.001),(-.703,.001),(-.008,.17),(-.008,.221)])
    prism('RAMP_edging',gold[0],(x-.011,0,H),Y+k*Z,Z,.022*X,[(-1,-.002),(-.07,-.002),(-.07,0),(-.15,.01),(-.84,.01),(-1,0)])
# Entry
for s in (-1,1):
    a,b=sorted([.235*s,.305*s])
    box('WALL_casing'+str(s),ivory,a,b,-.042,.016,H,.835,.003)
    box('FIX_casingBead',butter,*sorted([.3*s,.317*s]),-.049,-.009,.25,.831,.002)
    box('FIX_plinth',butter,*sorted([.233*s,.32*s]),-.05,0,.25,.305,.003)
    box('FIX_cap',butter,*sorted([.233*s,.32*s]),-.05,0,.791,.826,.003)
box('FIX_doorHead',ivory,-.306,.306,-.043,.005,.822,.849,.003)
box('DOOR_core',oak[1],-.224,.224,-.038,-.018,.259,.812,.002)
for i in range(7):
    x=-.224+.064*i
    box('DOOR_boards',gold[[0,1,0,3,1,3,0][i]],x,x+.0638,-.049,-.037,.259,.812,.002)
for z in (.351,.734):
    box('DOOR_battens',oak[2],-.217,.217,-.068,-.048,z-.036,z+.036,.003)
    box('DOOR_lipping',gold[1],-.215,.215,-.07,-.066,z+.023,z+.032,.001)
    for x in (-.193,.19):
        disk('DOOR_pegs',inside,(x,-.069,z-.016),Y,.006,.005,.001,8)
    # knuckles and pintle straps
    box('FIX_hardware',metal,-.312,-.26,-.061,-.041,z-.054,z+.054,.003)
    for t in (-1,1):
        disk('FIX_bolts',brass,(-.296,-.062,z+t*.037),Y,.007,.006,.001,8)
        m=z+t*.035
        box('FIX_tabs',steel,-.283,-.236,-.09,-.066,m-.009,m+.009,.002)
        box('FIX_tabs',steel,-.289,-.269,-.084,-.057,m-.009,m+.009,.002)
        disk('FIX_bearings',metal,(-.236,-.078,m),Z,.018,.021,.0015)
        disk('FIX_pinHeads',brass,(-.236,-.078,z+t*.048),Z,.013,.007,.0015)
    disk('FIX_spindles',brass,(-.236,-.078,z),Z,.0065,.09,0,20)
    profile=[(.016,-.02),(.018,-.018),(.018,.018),(.016,.02),(.011,.02),(.011,-.02)]
    vv=[]
    ff=[]
    for j in range(24):
        a=j*pi/12
        for i,(r,h) in enumerate(profile):
            vv.append((-.236+r*cos(a),-.078+r*sin(a),z+h))
            k0=j*6+i
            k1=j*6+(i+1)%6
            ff.append((k0,(k0+6)%144,(k1+6)%144,k1))
    shape('DOOR_barrels',steel,vv,ff)
    face('DOOR_iron',metal,[(x,z+t) for x,t in [(-.222,-.016),(-.1,-.01),(-.078,-.019),(-.048,0),(-.078,.019),(-.1,.01),(-.222,.016)]],-.078,-.066,.0015)
    for x in (-.184,-.126,-.079):
        disk('DOOR_studs',sun,(x,-.079,z),Y,.005,.005,.001,10)
face('DOOR_brace',oak[2],[(-.211,.386),(-.132,.386),(.211,.699),(.132,.699)],-.064,-.048,.002)
for i in (-1,1):
    disk('DOOR_treenail',inside,(i*.13,-.065,.5425+i*.118),Y,.007,.005,.0008,10)
for j in range(7):
    x=-.224+.064*j
    box('DOOR_back',oak[2+(j%2)],x,x+.0638,-.022,-.016,.26,.81,.0016)
for z in (.351,.734):
    box('DOOR_insideRails',oak[0],-.167,.167,-.018,.001,z-.026,z+.026,.002)
    for x in (-.143,0,.143):
        disk('DOOR_insideBolts',brass,(x,.001,z),Y,.006,.005,.0008,10)
# boss
disk('DOOR_escutcheon',metal,(.168,-.057,.502),Y,.034,.021,.002)
disk('DOOR_pull',brass,(.168,-.076,.502),Y,.014,.026,.001)
ring('DOOR_drop',brass,(.168,-.085,.471),X,Z,.032,.006)
# sunrise tympanum
for y,t in ((0,-1),(D,1)):
    U=.995
    q=[(.119*cos(pi*i/24),U+.119*sin(pi*i/24)) for i in range(25)]
    face('FIX_solarArch',ember,q,y+t*.01,y+t*.026,.002)
    q=[(.101*cos(pi*i/24),U+.101*sin(pi*i/24)) for i in range(25)]
    face('FIX_sun',sun,q,y+t*.024,y+t*.033,.002)
    for j in range(9):
        a=(j+.5)*pi/9
        L=.197 if j%2==0 else .17
        q=[(r*cos(a)-w*sin(a),U+r*sin(a)+w*cos(a)) for r,w in [(.126,0),(.143,-.016),(L,0),(.143,.016)]]
        face('FIX_ray',gold[1] if j%2 else sun,q,y+t*.011,y+t*.024,.001)
    for s in (-1,1):
        for j in range(3):
            disk('FIX_seeds',butter,(s*(.225+j*.052),y+t*.015,1.016),Y,.015-j*.002,.014,.001)
    box('FIX_horizon',gold[0],-.392,.392,y-.024,y+.024,.968,.988,.002)
# painted folk flowers
def sprig(x,y,t,z,L):
    def petal(c,q,d=.01):
        face('FIX_tulips',c,[(x+a*L,z+b*L) for a,b in q],y+t*.011,y+t*(.011+d),.001)
    petal(foam,[(-.007,0),(.007,0),(.007,.231),(-.007,.231)])
    for s in (-1,1):
        petal(lightleaf if s<0 else leaf,[(0,.059),(.032*s,.126),(.087*s,.153),(.068*s,.096),(.034*s,.065)],.013)
    petal(ember,[(-.067,.29),(-.034,.261),(0,.31),(.034,.261),(.067,.29),(.061,.227),(.036,.202),(0,.19),(-.036,.202),(-.061,.227)],.014)
    petal(red,[(-.059,.275),(-.03,.256),(0,.3),(.03,.256),(.059,.275),(.049,.228),(0,.196),(-.049,.228)],.019)
    petal(peach,[(-.025,.259),(0,.298),(.025,.259),(0,.211)],.021)
    for h in (-.033,.344):
        disk('FIX_dew',sun,(x,y+.018*t,z+L*h),Y,.013*L,.018,.001)
for s in (-1,1):
    sprig(s*.417,0,-1,.378,1)
# windows
def window(p,u,w,f):
    p=V(p)
    def panel(c,q,a,b,r=.0015):
        prism('FIX_window',c,p+a*w,u*f,Z*f,w*(b-a),q,r)
    def arch(c,R,bottom,a,b):
        q=[(-R,bottom),(R,bottom)]+[(R*cos(i*pi/24),.036+R*sin(i*pi/24)) for i in range(25)]
        panel(c,q,a,b)
    arch(dark,.2,-.185,-.003,.022)
    arch(butter,.19,-.177,.018,.034)
    arch(ivory,.177,-.17,.032,.045)
    arch(deep,.151,-.15,.044,.049)
    arch(glass[1],.14,-.138,.048,.053)
    for s in (-1,1):
        a,b=sorted([.006*s,.135*s])
        panel(glass[0],rect(a,b,-.137,-.031),.052,.055,.0006)
        for k in range(2):
            h=.116-.032*k
            panel(glass[3],[(a+.013,h-.079),(a+.013,h-.067),(a+.065,h-.015),(a+.065,h-.027)],.053,.055,.0004)
    panel(butter,rect(-.011,.011,-.153,.191),.048,.066)
    panel(ivory,rect(-.157,.157,-.032,-.011),.048,.066)
    panel(inside,rect(-.223,.223,-.214,-.168),-.001,.087,.003)
    panel(gold[1],rect(-.235,.235,-.18,-.159),-.002,.092,.002)
    for s in (-1,1):
        prism('FIX_corbels',oak[2],p+(.15*s*f-.016)*u,w,Z*f,.032*u,[(-.002,-.282),(.022,-.282),(.077,-.211),(-.002,-.211)],.002)
for s in (-1,1):
    window((s*.59,D/2,.566),s*Y,s*X,1)
    for t in (-1,1):
        y=D/2+t*.305
        for j in range(3):
            a=y-.091+j*.061
            box('FIX_shutters',gold[[0,2,1][j]],*sorted([s*.588,s*.619]),a,a+.0608,.399,.727,.002)
        for z in (.433,.69):
            box('FIX_shutterRails',oak[0],*sorted([s*.618,s*.636]),y-.088,y+.088,z-.016,z+.016,.002)
            for d in (-1,1):
                disk('FIX_rivets',metal,(s*.637,y+.064*d,z),X,.006,.006,.001,10)
        # heart inlays
        q=[(0,-.045),(-.043,0),(-.04,.024),(-.023,.033),(-.011,.031),(0,.017),(.011,.031),(.023,.033),(.04,.024),(.043,0)]
        prism('FIX_hearts',inside,(s*.618,y,.565),Y,Z,s*.005*X,q,.001)
    window((s*.255,D+.012,.57),X,Y,.86)
sprig(0,D,1,.41,.8)
# interior lining and sash reveals
for s in (-1,1):
    for i in range(11):
        y=.047+i*.1045
        box('FIX_lining',sea[(i+2)%5],*sorted([s*.527,s*.537]),y,y+.1045,.251,.932,.0018)
    box('FIX_wainscot',butter,*sorted([s*.52,s*.537]),.047,D-.047,.26,.31,.002)
    box('FIX_plates',oak[2],*sorted([s*.502,s*.539]),.047,D-.047,.869,.949,.003)
for i in range(12):
    x=-.528+.088*i
    box('FIX_lining',sea[(i+1)%5],x,x+.088,1.191,1.2,.25,.932,.0016)
def reveal(p,u,w,f):
    p=V(p)
    for c,r,a,b in ((butter,.178,-.002,.01),(dark,.154,.009,.014),(glass[3],.139,.013,.017)):
        q=[(-r,-r),(r,-r)]+[(r*cos(i*pi/20),.036+r*sin(i*pi/20)) for i in range(21)]
        prism('FIX_reveals',c,p+w*a,u*f,Z*f,w*(b-a),q,.001)
    for q in (rect(-.01,.01,-.15,.188),rect(-.15,.15,-.027,-.007)):
        prism('FIX_sashes',ivory,p+w*.016,u*f,Z*f,w*.013,q,.001)
for s in (-1,1):
    reveal((s*.527,D/2,.566),Y,-s*X,1)
    reveal((s*.255,1.191,.57),X,-Y,.86)
# lift-off roof
S=math.hypot(1,.68)
P=V((0,0,1.34))
for s in (-1,1):
    u=(X*s-.68*Z)/S
    v=(.68*s*X+Z)/S
    def roofbeam(n,m,a,b,c,d,e,f,r=.002):
        prism('ROOF_'+n,m,P+v*e,u,Y,v*(f-e),rect(a,b,c,d),r)
    roofbeam('soffit',oak[1],0,.863,-.119,D+.119,0,.041,0)
    roofbeam('felt',ember,0,.894,-.145,D+.145,.04,.055)
    roofbeam('eaves',edge,.818,.896,-.144,D+.144,-.055,.046,.004)
    roofbeam('drip',gold[0],.892,.901,-.143,D+.143,-.037,-.021)
    for i in range(8):
        y=-.074+i*(D+.148)/7
        roofbeam('tails',oak[2],.801,.845,y-.028,y+.028,-.074,.003,.003)
    for y,t in ((-.139,-1),(D+.139,1)):
        a,b=sorted([y-.033*t,y+.014*t])
        roofbeam('verge',ivory,0,.894,a,b,-.064,.041,.003)
        roofbeam('lining',shade,0,.895,a,b,-.072,-.056)
        a,b=sorted([y+.013*t,y+.021*t])
        roofbeam('rake',red,0,.899,a,b,.012,.049)
        for i in range(6):
            h=.106+.139*i
            disk('ROOF_stars',oak[2],P+u*h+Y*(y+.017*t)-v*.023,Y,.009,.009,.001,8)
    width=(D+.296)/10
    for j in range(6):
        end=.917-.145*j
        for i in range(10+j%2):
            c=-.148+(i+.5-.5*(j%2))*width
            R=width*.497
            l,r=max(-.148-c,-R),min(D+.148-c,R)
            # rounded butt
            q=[(max(-.213,-end),l),(max(-.213,-end),r)]
            for k1 in range(13):
                a=r-(r-l)*k1/12
                q.append((.68*(sqrt(max(0,R*R-a*a))-R),a))
            prism('ROOF_scales'+str(s),pick(tiles),P+u*end+v*.078+Y*c,u+.146*v,Y,.026*v,q,.0014)
# folded ridge
face('ROOF_ridge',edge,[(-.102,1.405),(-.031,1.465),(.031,1.465),(.102,1.405),(.102,1.372),(0,1.363),(-.102,1.372)],-.165,D+.165,.003)
for i in range(10):
    a=-.164+i*(D+.328)/10
    face('ROOF_coping',tiles[(i+2)%5],[(-.111,1.398),(-.111,1.423),(-.036,1.482),(.036,1.482),(.111,1.423),(.111,1.398),(0,1.443)],a,a+.162,.002)
for y,t in ((-.167,-1),(D+.167,1)):
    disk('ROOF_medallion',edge,(0,y,1.345),Y,.069,.028,.002,24)
    disk('ROOF_boss',gold[0],(0,y+t*.015,1.345),Y,.052,.016,.002,24)
    disk('ROOF_center',sun,(0,y+t*.024,1.345),Y,.033,.014,.002,16)
for name,(vs,fs,ms,ids) in parts.items():
    me=bpy.data.meshes.new(name)
    me.from_pydata(vs,[],fs)
    for m in ms: me.materials.append(m)
    me.polygons.foreach_set('material_index',ids)
    me.update()
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
