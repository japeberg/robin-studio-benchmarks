import bpy, bmesh, math, random
from mathutils import Vector
random.seed(11)
#Z--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
H=0.28; RUN=1.25; M=H/RUN
PLAN={"x":0.0,"h":H,"run":RUN,"turn":0.42,"hinge":[-0.214,-0.040],"swing":-110.0,
"A":[[-0.10,0.43,10.0],[-0.215,0.47,0.0],[-0.215,1.02,0.0]],
"B":[[0.10,0.43,-10.0],[0.215,0.47,0.0],[0.215,1.02,0.0]]}
COL={
'honey1':(.60,.285,.082),'honey2':(.68,.345,.108),'honey3':(.51,.225,.060),'honey4':(.63,.31,.092),
'cream':(.93,.77,.49),'cream2':(.82,.64,.36),'cream3':(.97,.85,.60),
'teal1':(.016,.092,.108),'teal2':(.026,.128,.145),'teal3':(.046,.200,.210),'teal4':(.011,.066,.080),
'russet1':(.36,.078,.022),'russet2':(.30,.062,.018),'russet3':(.41,.095,.027),
'red':(.60,.030,.026),'red2':(.46,.020,.020),'brass':(.72,.40,.065),'iron':(.028,.030,.036),
'stone':(.33,.31,.275),'dark':(.022,.015,.012),'straw1':(.76,.54,.17),'straw2':(.62,.40,.10),
'walnut':(.17,.075,.030),'walnut2':(.22,.10,.040),'floor1':(.42,.23,.095),'floor2':(.37,.195,.078)}
MATS={}
def mat(n):
    if n not in MATS:
        m=bpy.data.materials.new('coop_'+n); m.diffuse_color=(*COL[n],1.0)
        m.roughness=.35 if n in('brass','iron') else .7
        m.metallic=0.0
        MATS[n]=m
    return MATS[n]

class Part:
    """collects closed solids into one mesh object"""
    def __init__(s,name): s.n=name; s.v=[]; s.f=[]; s.m=[]; s.sm=[]; s.ml=[]
    def add(s,v,f,m,smooth=False):
        b=len(s.v); s.v+= [tuple(p) for p in v]
        if m not in s.ml: s.ml.append(m)
        i=s.ml.index(m)
        for q in f: s.f.append([b+k for k in q]); s.m.append(i); s.sm.append(smooth)
    def loft(s,secs,m,closed=False,smooth=False):
        k=len(secs[0]); n=len(secs); v=[p for q in secs for p in q]; f=[]
        for i in range(n if closed else n-1):
            j=(i+1)%n
            for a in range(k):
                b=(a+1)%k; f.append([i*k+a,i*k+b,j*k+b,j*k+a])
        if not closed: f.append(list(range(k))[::-1]); f.append([(n-1)*k+a for a in range(k)])
        s.add(v,f,m,smooth)
    def box(s,x0,x1,y0,y1,z0,z1,m,c=.003):
        def r(x,d): return [(x,y0+d,z0),(x,y1-d,z0),(x,y1,z0+d),(x,y1,z1-d),(x,y1-d,z1),(x,y0+d,z1),(x,y0,z1-d),(x,y0,z0+d)]
        def r2(x,d): return [(x,y0+2*d,z0+d),(x,y1-2*d,z0+d),(x,y1-d,z0+2*d),(x,y1-d,z1-2*d),(x,y1-2*d,z1-d),(x,y0+2*d,z1-d),(x,y0+d,z1-2*d),(x,y0+d,z0+2*d)]
        s.loft([r2(x0,c),r(x0+c,c),r(x1-c,c),r2(x1,c)],m)
    def tube(s,pts,r,m,n=8,closed=False):
        P=[Vector(p) for p in pts]; R=r if isinstance(r,(list,tuple)) else [r]*len(P); secs=[]
        ref=None
        for i,p in enumerate(P):
            a=P[max(i-1,0)]; b=P[min(i+1,len(P)-1)]; t=(b-a).normalized()
            if ref is None:
                ref=Vector((0,0,1)) if abs(t.z)<.9 else Vector((1,0,0))
            u=(ref-t*ref.dot(t)).normalized(); w=t.cross(u); ref=u
            secs.append([p+(u*math.cos(2*math.pi*k/n)+w*math.sin(2*math.pi*k/n))*R[i] for k in range(n)])
        s.loft(secs,m,smooth=True)
    def done(s):
        me=bpy.data.meshes.new(s.n); me.from_pydata(s.v,[],s.f)
        for m in s.ml: me.materials.append(mat(m))
        for p,i,q in zip(me.polygons,s.m,s.sm): p.material_index=i; p.use_smooth=q and len(p.vertices)==4
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        bm.to_mesh(me); bm.free(); me.update()
        o=bpy.data.objects.new(s.n,me); bpy.context.scene.collection.objects.link(o); return o

# ---------- roof surface: storybook bell-cast slope with a swayback ridge ----------
RX=.70; RY0,RY1=-.15,1.49; YM=.67; YH=.82; ZR=1.46
XK=[i*.05 for i in range(15)]; YK=[RY0+(RY1-RY0)*i/20 for i in range(21)]
def P0(x): x=abs(x); return ZR-1.35*x+.75*x*x
def S0(y): return .052*((y-YM)/YH)**2
def lin(K,F,t):
    if t<=K[0]: i=0
    else: i=min(int((t-K[0])/(K[1]-K[0])+1e-9),len(K)-2)
    a,b=K[i],K[i+1]; u=(t-a)/(b-a); return F(a)*(1-u)+F(b)*u
def R(x,y): return lin(XK,P0,abs(x))+lin(YK,S0,y)
def span(a,b,extra=()):
    k=[a,b]+[s*x for x in XK for s in(1,-1) if a+.004<s*x<b-.004]+[e for e in extra if a+.001<e<b-.001]
    return sorted(set(round(q,6) for q in k))

def xplank(p,x0,x1,yin,yout,bot,top,m,c=.0025,extra=()):
    """vertical board in an XZ wall, outer face eased so joints read as V grooves"""
    xs=span(x0,x1,extra); secs=[]
    for i,x in enumerate(xs):
        xo=x+(c if i==0 else -c if i==len(xs)-1 else 0)
        secs.append([(x,yin,bot(x)),(xo,yout,bot(xo)),(xo,yout,top(xo,yout)),(x,yin,top(x,yin))])
    p.loft(secs,m)
def yplank(p,y0,y1,xin,xout,z0,top,m,c=.0025):
    ys=[y0]+[k for k in YK if y0+.004<k<y1-.004]+[y1]; secs=[]
    for i,y in enumerate(ys):
        yo=y+(c if i==0 else -c if i==len(ys)-1 else 0)
        secs.append([(xin,y,z0),(xout,yo,z0),(xout,yo,top(xout,yo)),(xin,y,top(xin,y))])
    p.loft(secs,m)
def egg(cx,cz,a,b,n=28):
    r=[]
    for i in range(n):
        t=2*math.pi*i/n; r.append((cx+a*math.sin(t)*(1-.17*math.cos(t)),cz+b*math.cos(t)))
    return r
def flat(p,pts,ya,yb,m):  # XZ outline extruded in y
    p.loft([[(x,ya,z) for x,z in pts],[(x,yb,z) for x,z in pts]],m)
def ring(p,inn,out,ya,yb,m,closed=True,e=.003):
    s=1 if yb>ya else -1; secs=[]
    for (a,b),(c,d) in zip(inn,out):
        L=math.hypot(c-a,d-b); ux,uz=(c-a)/L*e,(d-b)/L*e
        secs.append([(a,ya,b),(c,ya,d),(c,yb-s*e,d),(c-ux,yb,d-uz),(a+ux,yb,b+uz),(a,yb-s*e,b)])
    p.loft(secs,m,closed=closed)
def arch(cx,r,zs,zb,n=20):
    return [(cx-r,zb)]+[(cx-r*math.cos(math.pi*i/n),zs+r*math.sin(math.pi*i/n)) for i in range(n+1)]+[(cx+r,zb)]
def nail(p,x,y,z,ny,m='iron',r=.0042):
    p.tube([(x,y,z),(x,y+ny*.0025,z),(x,y+ny*.004,z)],[r,r,r*.55],m,8)
def nailx(p,x,y,z,nx,m='iron',r=.0042):
    p.tube([(x,y,z),(x+nx*.0025,y,z),(x+nx*.004,y,z)],[r,r,r*.55],m,8)

# ---------- shell ----------
WX=.47; TH=.03; D=1.34; ZB=.215; G=.001; OW=.18; ZS=H+.34
wood=['honey1','honey2','honey3','honey4']
def pick(l,last=[None]):
    c=random.choice([q for q in l if q!=last[0]]); last[0]=c; return c
wt=lambda x,y:R(x,y)-G
edges=[-WX+i*(WX-OW)/4 for i in range(4)]+[-OW+i*2*OW/5 for i in range(5)]+[OW+i*(WX-OW)/4 for i in range(5)]
f=Part('WALL_front')
for a,b in zip(edges,edges[1:]):
    if a>-OW-.001 and b<OW+.001:
        bt=lambda x:ZS+math.sqrt(max(0,OW*OW-x*x))
        ex=[OW*math.cos(math.pi*i/28) for i in range(29)]
    else: bt=lambda x:ZB; ex=()
    xplank(f,a,b,TH,0,bt,wt,pick(wood),extra=ex)
f.done()
f=Part('WALL_rear')
for i in range(13):
    w=2*WX/13; xplank(f,-WX+i*w,-WX+(i+1)*w,D-TH,D,lambda x:ZB,wt,pick(wood))
f.done()
WY0,WY1,WZ0,WZ1=.56,.78,.610,.826
ye=[.03+i*(.53/7) for i in range(7)]+[.56+i*(.22/3) for i in range(3)]+[.78+i*(.53/7) for i in range(8)]
for s,n in((-1,'left'),(1,'right')):
    f=Part('WALL_'+n)
    for a,b in zip(ye,ye[1:]):
        m=pick(wood)
        if a>WY0-.001 and b<WY1+.001:
            yplank(f,a,b,s*(WX-TH),s*WX,ZB,lambda x,y:WZ0,m); yplank(f,a,b,s*(WX-TH),s*WX,WZ1,wt,m)
        else: yplank(f,a,b,s*(WX-TH),s*WX,ZB,wt,m)
    f.done()

# ---------- floor and feet ----------
def deck(p,x0,x1,y0,y1,m):
    c=.0025; q=lambda y,d:[(x0,y,H-.03),(x1,y,H-.03),(x1,y,H-d),(x0,y,H-d)]
    p.loft([q(y0,c),q(y0+c,0),q(y1-c,0),q(y1,c)],m)
f=Part('FLOOR_boards'); n=14
for i in range(n):
    y0=.031; w=(1.309-y0)/n; deck(f,-.439,.439,y0+i*w,y0+(i+1)*w,['floor1','floor2'][i%2])
f.done()
f=Part('FLOOR_sill'); f.loft([[(x,-.03,.257),(x,.031,H-.03),(x,.031,H),(x,0,H),(x,-.03,H-.03*M-.002)] for x in(-.179,.179)],'walnut2'); f.done()
PX=.395; PYS=(.078,.67,1.262)
for s in(-1,1):
    for j,y in enumerate(PYS):
        f=Part('BASE_post_%s%d'%('L' if s<0 else 'R',j)); x=s*PX
        f.box(x-.062,x+.062,y-.062,y+.062,-.002,.04,'stone',.009)
        f.box(x-.036,x+.036,y-.036,y+.036,.034,H-.028,'walnut2',.006); f.done()
f=Part('FIX_aprons')
def bow(t): return .095+.115*(1-(2*t-1)**4)**.8
for s in(-1,1):
    for a,b in((PYS[0],PYS[1]),(PYS[1],PYS[2])):
        a+=.034;b-=.034; N=14
        f.loft([[(s*PX-.012,a+(b-a)*i/N,bow(i/N)),(s*PX+.012,a+(b-a)*i/N,bow(i/N)),(s*PX+.012,a+(b-a)*i/N,H-.031),(s*PX-.012,a+(b-a)*i/N,H-.031)] for i in range(N+1)],'walnut')
for y in(PYS[0],PYS[2]):
    a,b=-PX+.034,PX-.034; N=20
    f.loft([[(a+(b-a)*i/N,y-.012,bow(i/N)),(a+(b-a)*i/N,y+.012,bow(i/N)),(a+(b-a)*i/N,y+.012,H-.031),(a+(b-a)*i/N,y-.012,H-.031)] for i in range(N+1)],'walnut')
f.box(-.179,.179,.002,.03,.195,.2495,'walnut')
f.done()

# ---------- ramp ----------
L=lambda y:H+M*y
f=Part('RAMP_deck'); RW=.20; e=.003
xs=[-RW+i*2*RW/5 for i in range(6)]
for i in range(5):
    q=lambda x,d:[(x,-RUN,-.002),(x,-RUN+.022/M,-.002),(x,e,L(e)-.024),(x,e,L(e)-.002-d)]
    f.loft([q(xs[i],.001),q(xs[i]+.005,0),q(xs[i+1]-.005,0),q(xs[i+1],.001)],['floor1','honey3','floor1','honey1','honey3'][i])
f.done()
f=Part('RAMP_cleats'); y=-.085; k=0
while y>-1.20:
    prof=[(-.018,-.007),(.018,-.007),(.018,-.0025),(.012,.0004),(-.018,-.0022)]
    f.loft([[(x,y+a*sc,L(y+a*sc)+b) for a,b in prof] for x,sc in((-.183,.8),(-.180,1),(.180,1),(.183,.8))],'cream2')
    y-=.1015
f.done()
f=Part('RAMP_frame')
for s in(-1,1):
    def rail(x0,x1,lo,hi,ya,yb,m):
        f.loft([[(x,ya,max(L(ya)+lo,-.002)),(x,yb,L(yb)+lo),(x,yb,L(yb)+hi),(x,ya,L(ya)+hi)] for x in(x0,x1)],m)
    a,b=sorted((s*.1875,s*.2)); rail(a,b,-.012,.009,-1.19,-.10,'walnut2')
    a,b=sorted((s*.168,s*.194))
    ys=[-RUN+.024/M,-RUN+.075/M,-.002]
    f.loft([[(x,ys[0],.0),(x,ys[1],0),(x,ys[2],L(e)-.075),(x,ys[2],L(e)-.022)] for x in(a,b)],'walnut')
    f.box(a-.002,b+.002,-.40,-.365,0,L(-.40)-.03,'walnut2',.004)
f.box(-.17,.17,-.394,-.372,.07,.105,'walnut2',.004)
f.done()

# ---------- facades, front and rear share the same joinery ----------
def facade(name,yw,s):
    y=lambda d:yw+s*d
    f=Part('FIX_%s_trim'%name)
    tt=lambda x,yy:R(x,yy)-.004
    for a,b in((-.486,-.424),(.424,.486)): xplank(f,a,b,yw,y(.016),lambda x:.205,tt,'cream',.003)
    for a,b in(((-.426,-.264),(.264,.426)) if name=='front' else ((-.426,.426),)):
        f.box(a,b,min(yw,y(.013)),max(yw,y(.013)),.205,.262,'teal2')
        ne=3 if name=='front' else 13; pad=.032
        for i in range(ne): flat(f,egg(a+pad+(b-a-2*pad)*i/(ne-1),.2335,.0125,.0175,14),y(.011),y(.019),'cream3')
    f.box(-.43,.43,min(yw,y(.020)),max(yw,y(.020)),.925,.955,'cream')
    f.box(-.43,.43,min(yw,y(.028)),max(yw,y(.028)),.952,.962,'cream3',.002)
    for sg in(-1,1):   # raking boards beneath the roof line
        xs=[k for k in XK if k<.425]+[.426]; secs=[]
        for x in xs: secs.append([(sg*x,yw,R(x,yw)-.052),(sg*x,y(.018),R(x,yw)-.052),(sg*x,y(.018),R(x,y(.018))-.004),(sg*x,yw,R(x,yw)-.004)])
        f.loft(secs,'cream')
    f.done()
    f=Part('FIX_%s_scales'%name); r=0; w=.077; z=.9553
    while z<1.42:
        off=(r%2)*w/2; k=-9
        for k in range(-9,10):
            c=k*w+off+random.uniform(-.0009,.0009)+.0004; st=[]; dz=random.uniform(-.0011,.0011); bk=yw-s*random.uniform(.002,.007); th=random.uniform(.0105,.0135)
            for i in range(9):
                u=-1+2*i/8; x=c+u*(w/2-.0014); lo=z+dz+.031*(1-math.sqrt(max(0,1-(u*.97)**2))); hi=min(z+dz+.073,R(x,yw)-.03)
                if hi-lo>.004 and abs(x)<.424: st.append((x,lo,hi))
            if len(st)>2:
                f.loft([[(x,bk,lo),(x,y(th),lo),(x,y(.0035),hi),(x,bk,hi)] for x,lo,hi in st],random.choice(['cream','cream2','cream3','cream']))
        z+=.0487; r+=1
    f.done()
    f=Part('FIX_%s_eggvent'%name); cz=1.135
    flat(f,egg(0,cz,.076,.098),yw,y(.014),'dark')
    ring(f,egg(0,cz,.070,.092),egg(0,cz,.094,.116),yw,y(.030),'teal2')
    for i in range(6):
        z=cz-.070+i*.027; t=(z-cz)/.095; hw=.074*math.sqrt(1-t*t)*(1-.17*t)
        f.loft([[(x,y(.012),z+.010),(x,y(.015),z+.014),(x,y(.026),z-.004),(x,y(.023),z-.008)] for x in(-hw,hw)],'cream3')
    f.done()
facade('front',0,-1); facade('rear',D,1)

# front door casing
f=Part('FIX_door_casing')
ring(f,arch(0,.206,ZS,H-.03),arch(0,.262,ZS,H-.03),0,-.028,'cream',closed=False)
f.loft([[(-.020,yy,ZS+.200+.008),(.020,yy,ZS+.208),(.030,yy,ZS+.283),(-.030,yy,ZS+.283)] for yy in(0,-.034)],'red')
for s in(-1,1):
    for z in(.30,.487,.665): nail(f,s*.234,-.028,z,-1)
f.done()

# ---------- door ----------
DB=H+.008; HX,HY=PLAN['hinge']
f=Part('DOOR_leaf')
de=[-.2+i*.08 for i in range(6)]
for i in range(5):
    ex=[.2*math.cos(math.pi*k/28) for k in range(29)]
    xplank(f,de[i],de[i+1],-.005,-.028,lambda x:DB,lambda x,y:ZS+math.sqrt(max(0,.04-x*x)),['russet1','russet3','russet2','russet3','russet1'][i],extra=ex)
f.done()
HZ=(.385,.590)
f=Part('DOOR_ledges')
for z in HZ: f.box(-.188,.188,-.034,-.027,z-.024,z+.024,'russet2',.002)
f.done()
f=Part('DOOR_fittings')
for z in HZ:
    f.tube([(HX,HY,z-.018),(HX,HY,z+.018)],.009,'iron',14)
    pts=[(HX,.007),(-.02,.011),(.02,.0115),(.035,.020),(.052,.020),(.078,.0015)]
    f.loft([[(x,-.0395,z-w),(x,-.033,z-w),(x,-.033,z+w),(x,-.0395,z+w)] for x,w in pts],'iron')
    for x in(-.16,-.09,-.03,.045): nail(f,x,-.039,z,-1,'brass',.005)
flat(f,egg(0,.705,.040,.052),-.027,-.031,'dark')
ring(f,egg(0,.705,.036,.048),egg(0,.705,.054,.067),-.027,-.042,'cream3')
f.box(-.003,.003,-.036,-.028,.655,.755,'cream3',.001); f.box(-.038,.038,-.036,-.028,.697,.703,'cream3',.001)
f.tube([(.150,-.027,.487),(.150,-.033,.487)],.021,'brass',18)
f.tube([(.150,-.031,.487),(.150,-.045,.487),(.150,-.049,.487),(.150,-.057,.487),(.150,-.064,.487),(.150,-.067,.487)],[.007,.007,.013,.017,.013,.005],'brass',18)
f.done()
f=Part('FIX_hinge_pintles')
for z in HZ:
    for q in(-1,1):
        a,b=z+q*.0205,z+q*.037
        f.tube([(HX,HY,a),(HX,HY,b),(HX,HY,b+q*.005)],[.009,.009,.004],'iron',14)
        lo,hi=min(a,b),max(a,b)
        f.box(-.250,HX-.002,-.0375,-.0275,lo+.001,hi-.001,'iron',.001)
        nail(f,-.238,-.0375,(lo+hi)/2,-1,'brass',.004)
    f.box(-.252,-.229,-.033,-.0275,z-.036,z+.036,'iron',.001)
f.done()

# brass Nestbell on its scroll bracket
f=Part('FIX_bell_bracket'); bx=.343; bz=.80
f.box(bx-.013,bx+.013,-.006,0,bz-.075,bz+.028,'iron',.002)
f.tube([(bx,-.003,bz),(bx,-.05,bz+.004),(bx,-.085,bz+.002),(bx,-.105,bz-.002),(bx,-.114,bz+.010),(bx,-.106,bz+.020),(bx,-.097,bz+.014)],.0045,'iron',10)
f.tube([(bx,-.003,bz-.062),(bx,-.028,bz-.052),(bx,-.050,bz-.028),(bx,-.060,bz+.002)],.0038,'iron',10)
for z in(bz-.066,bz+.018): nail(f,bx,-.006,z,-1,'brass')
f.done()
f=Part('FIX_bell'); by=-.088
prof=[(.0,.004),(-.012,.004),(-.013,.013),(-.020,.021),(-.034,.025),(-.050,.029),(-.060,.037),(-.066,.040),(-.069,.038),(-.066,.031),(-.058,.024)]
f.tube([(bx,by,bz+z) for z,r in prof[:9]],[r for z,r in prof[:9]],'brass',24)
f.tube([(bx,by,bz-.064),(bx,by,bz-.076),(bx,by,bz-.083),(bx,by,bz-.090)],[.004,.007,.008,.004],'iron',12)
f.tube([(bx,by,bz-.088),(bx,by,bz-.150)],.002,'cream2',6)
f.tube([(bx,by,bz-.146),(bx,by,bz-.153),(bx,by,bz-.163),(bx,by,bz-.172)],[.004,.010,.011,.004],'red',14)
f.done()

# rear egg-gathering hatches, one behind each nest
for s,n in((-1,'A'),(1,'B')):
    f=Part('FIX_hatch_'+n); cx=s*.215; zb=.345; zs=.500; yy=D
    ins=arch(cx,.108,zs,zb,16); out=arch(cx,.140,zs,zb,16)
    ring(f,ins,out,yy,yy+.024,'cream',closed=False)
    xs=[cx-.107+i*.214/4 for i in range(5)]
    for i in range(4):
        ex=[cx+.107*math.cos(math.pi*k/24) for k in range(25)]
        xplank(f,xs[i],xs[i+1],yy,yy+.014,lambda x:zb,lambda x,y:zs+math.sqrt(max(0,.107**2-(x-cx)**2)),['russet1','russet3','russet2','russet3'][i],extra=ex)
    f.box(cx-.150,cx+.150,yy,yy+.036,zb-.020,zb+.002,'cream3')
    f.loft([[(cx-.013,q,zs+.104),(cx+.013,q,zs+.104),(cx+.019,q,zs+.152),(cx-.019,q,zs+.152)] for q in(yy,yy+.030)],'red')
    for z in(.40,.50):
        x0=cx+s*.150; x1=cx-s*.02
        a,b=min(x0,x1),max(x0,x1)
        f.box(a,b,yy+.012,yy+.0275,z-.009,z+.009,'iron',.002)
        f.tube([(cx+s*.112,yy+.028,z-.016),(cx+s*.112,yy+.028,z+.016)],.007,'iron',12)
        for t in(.137,.075,.0): nail(f,cx+s*t,yy+.0275,z,1,'brass')
    kx=cx-s*.075
    f.tube([(kx,yy+.013,.45),(kx,yy+.030,.45),(kx,yy+.034,.45),(kx,yy+.044,.45),(kx,yy+.049,.45)],[.006,.006,.013,.013,.005],'brass',16)
    f.done()

# ---------- side windows, shutters, eave knees ----------
for s,n in((-1,'left'),(1,'right')):
    X=lambda d:s*(WX+d)
    def bx(p,d0,d1,y0,y1,z0,z1,m,c=.0025): p.box(min(X(d0),X(d1)),max(X(d0),X(d1)),y0,y1,z0,z1,m,c)
    f=Part('FIX_%s_window'%n)
    for a,b in((WY0-.028,WY0+.004),(WY1-.004,WY1+.028)): bx(f,0,.020,a,b,WZ0-.01,WZ1+.02,'cream')
    bx(f,0,.026,WY0-.036,WY1+.036,WZ1-.004,WZ1+.030,'cream')
    bx(f,0,.044,WY0-.044,WY1+.044,WZ0-.026,WZ0+.002,'cream3')
    for y in(WY0-.012,WY1+.012):
        f.loft([[(X(0),y+t,WZ0-.085),(X(.007),y+t,WZ0-.08),(X(.013),y+t,WZ0-.055),(X(.034),y+t,WZ0-.024),(X(0),y+t,WZ0-.024)] for t in(-.010,.010)],'cream2')
    bx(f,-.022,-.008,.665,.675,WZ0-.002,WZ1+.002,'cream'); bx(f,-.022,-.008,WY0-.002,WY1+.002,.735,.745,'cream')
    f.done()
    f=Part('FIX_%s_shutters'%n)
    for a,sg in((WY0-.156,1),(WY1+.034,-1)):
        for i in range(3):
            y0=a+i*.0407; bx(f,.002,.014,y0+.0006,y0+.0401,WZ0-.012,WZ1+.018,['teal2','teal3','teal2'][i])
        for z in(WZ0+.018,WZ1-.012): bx(f,.012,.021,a+.004,a+.118,z-.011,z+.011,'teal1')
        pts=egg(a+.061,(WZ0+WZ1)/2+.003,.024,.034,22)
        f.loft([[(X(d),y,z) for y,z in pts] for d in(.012,.019)],'cream3')
    f.done()
    f=Part('FIX_%s_feathers'%n)   # carved feather spray beneath the sill
    for ang,ln,wd,m,d0 in((-62,.165,.030,'teal2',0),(62,.165,.030,'teal2',0),(-32,.195,.034,'russet3',.003),(32,.195,.034,'russet3',.003),(0,.215,.037,'cream3',.006)):
        ca,sa=math.cos(math.radians(ang)),math.sin(math.radians(ang)); N=14
        W=lambda t:wd*math.sin(math.pi*t**1.35)**.8 if 0<t<1 else 0
        ol=[(W(i/N),ln*i/N) for i in range(N+1)]+[(-W(i/N),ln*i/N) for i in range(N-1,0,-1)]
        def pt(u,v,d): return (X(d),.67+u*ca+v*sa,.318+v*ca-u*sa)
        f.loft([[pt(u*q,ln*.5+(v-ln*.5)*q,d) for u,v in ol] for d,q in((0,1),(d0+.007,1),(d0+.011,.88))],m)
        f.loft([[pt(u,v,d) for u,d in((-w,d0+.004),(w,d0+.004),(w*.6,d0+.0145),(-w*.6,d0+.0145))] for v,w in((-.012,.0045),(ln*.5,.0032),(ln*.90,.0015))],'brass')
    pts=egg(.67,.318,.020,.026,20); f.loft([[(X(d),.67+(y-.67)*q,.318+(z-.318)*q) for y,z in pts] for d,q in((0,1),(.020,1),(.025,.8))],'red')
    f.done()
    f=Part('FIX_%s_trim'%n)
    for a,b in((-.016,.046),(D-.046,D+.016)): yplank(f,a,b,s*WX,s*(WX+.016),.205,lambda x,y:R(x,y)-.004,'cream',.003)
    bx(f,0,.013,.045,D-.045,.205,.262,'teal2')
    for i in range(19): 
        pts=egg(.085+(D-.17)*i/18,.2335,.0125,.0175,14); f.loft([[(X(d),y,z) for y,z in pts] for d in(.011,.019)],'cream3')
    for y in(.016,.335,1.005,D-.016):
        N=9; secs=[]
        for i in range(N+1):
            t=math.pi/2*i/N; w=.013
            for_x=.012+.118*(1-math.cos(t)); z=.772+S0(y)+.108*math.sin(t)
            nx,nz=-math.sin(t),math.cos(t)
            q=[(X(for_x-0*w),z)]
            tx,tz=.118*math.sin(t),.115*math.cos(t); l=math.hypot(tx,tz); px,pz=-tz/l,tx/l
            secs.append([(X(for_x+px*w),y-.012,z+pz*w),(X(for_x+px*w),y+.012,z+pz*w),(X(for_x-px*w),y+.012,z-pz*w),(X(for_x-px*w),y-.012,z-pz*w)])
        f.loft(secs,'walnut2')
        bx(f,.012,.026,y-.015,y+.015,.74,R(.496,y)-.012,'walnut2')
    f.done()

# ---------- nests ----------
for s,n in((-1,'A'),(1,'B')):
    cx=s*.215; cy=1.02; IW=.185; OWN=.203; yb=cy+.265; yf=.736
    f=Part(n+'_bottom'); 
    f.box(cx-OWN,cx+OWN,yf,yb+.016,H-.014,H+.004,'straw2',.002); f.done()
    f=Part(n+'_walls')
    top=lambda y:H+.175+.115*max(0,(y-.90)/.385)**2+.09*max(0,(.90-y)/.16)**2
    for q in(-1,1):
        a,b=sorted((cx+q*IW,cx+q*OWN)); ys=[yf+.012+i*(yb-yf-.008)/14 for i in range(15)]
        f.loft([[(a,y,H-.01),(b,y,H-.01),(b,y,top(y)),(a,y,top(y))] for y in ys],'honey2')
        a,b=sorted((cx+q*.168,cx+q*OWN)); f.box(a,b,yf,yf+.016,H-.01,H+.29,'cream2',.002)
    xs=[cx-OWN+i*2*OWN/12 for i in range(13)]
    f.loft([[(x,yb,H-.01),(x,yb+.016,H-.01),(x,yb+.016,H+.29+.05*math.cos((x-cx)/OWN*1.5)),(x,yb,H+.29+.05*math.cos((x-cx)/OWN*1.5))] for x in xs],'honey4')
    xs=[cx-OWN]+[cx-.168*math.cos(math.pi*i/18) for i in range(19)]+[cx+OWN]
    f.loft([[(x,yy,z) for yy,z in((yf,zl),(yf+.016,zl),(yf+.016,zh),(yf,zh))] for x in xs for zl,zh in[(H+.272+math.sqrt(max(0,.168**2-(x-cx)**2)),H+.445+.055*math.cos((x-cx)/OWN*1.5))]],'cream')
    e_=egg(cx,H+.471,.0125,.016,16); flat(f,e_,yf+.002,yf-.006,'red')
    f.done()
    f=Part(n+'_straw')
    for i in range(110):
        if i%3: 
            q=random.choice((-1,1)); x=q*random.uniform(.130,.178); y=random.uniform(.80,1.25); an=random.gauss(math.pi/2,.35)
        else: x=random.uniform(-.16,.16); y=random.uniform(1.20,1.27); an=random.gauss(0,.3)
        l=random.uniform(.025,.06); z=H+random.uniform(.004,.030); pts=[]
        for t in(-1,1):
            X_=x+t*l*math.cos(an); Y_=y+t*l*math.sin(an)
            if i%3: X_=math.copysign(min(max(abs(X_),.130),.182),x)
            else: X_=min(max(X_,-.182),.182); Y_=max(Y_,1.188)
            pts.append((cx+X_,min(max(Y_,.77),1.282),z+t*random.uniform(-.006,.008)))
        f.tube(pts,.0022,random.choice(['straw1','straw1','straw2','cream2']),4)
    f.done()

# ---------- roof: one lift-off assembly ----------
def nrm(x):
    p=-1.35+1.5*x; l=math.hypot(1,p); return -p/l,1/l
DT=.020
f=Part('ROOF_deck')
if True:   # one continuous gable solid, eave to eave
    XS=[-x for x in XK[:0:-1]]+XK; v=[];K=len(XS);N=len(YK)
    for lay in(0,1):
        for y in YK:
            for x in XS:
                nx,nz=nrm(abs(x))
                if lay==0: v.append((x,y,P0(x)+S0(y)))
                elif x==0: v.append((0,y,P0(0)+S0(y)+DT*1.6))
                else: v.append((x+math.copysign(nx*DT,x),y,P0(x)+nz*DT+S0(y)))
    q=[];o=K*N; I=lambda l,j,i:l*o+j*K+i
    for j in range(N-1):
        for i in range(K-1):
            for l in(0,1): q.append([I(l,j,i),I(l,j,i+1),I(l,j+1,i+1),I(l,j+1,i)])
        for i in(0,K-1): q.append([I(0,j,i),I(0,j+1,i),I(1,j+1,i),I(1,j,i)])
    for i in range(K-1):
        for j in(0,N-1): q.append([I(0,j,i),I(0,j,i+1),I(1,j,i+1),I(1,j,i)])
    f.add(v,q,'honey3')
f.done()
# arc-length table for shingling
TB=[(0,0)]
for i in range(1,281):
    x=i*.0025; px=x-.0025; TB.append((TB[-1][0]+math.hypot(.0025,P0(x)-P0(px)),x))
AL=TB[-1][0]
def onroof(s,a,y,w):
    if a>=AL: x=RX+(a-AL)*.95
    else:
        i=min(int(a/AL*280),279)
        while TB[i][0]>a: i-=1
        while TB[i+1][0]<a: i+=1
        u=(a-TB[i][0])/(TB[i+1][0]-TB[i][0]); x=TB[i][1]+u*.0025
    nx,nz=nrm(x); return (s*(x+nx*(DT+w)),y,P0(x)+nz*(DT+w)+S0(y))
EXPO=.083; SW=.0825; Y0,Y1=RY0-.028,RY1+.028
for s,n in((-1,'left'),(1,'right')):
    for r in range(12):
        end=AL+.020-r*EXPO; 
        if end<.05: break
        f=Part('ROOF_shingles_%s_%02d'%(n,r)); st=max(end-.150,.004)
        for k in range(-1,23):
            c=Y0+(k+(.5 if r%2 else 0))*SW+.01; w=SW/2-.0012; jit=random.uniform(-.003,.003); lft=random.uniform(0,.0025)
            secs=[]
            for i in range(9):
                u=-1+2*i/8; y=c+u*w
                if y<Y0-1e-6 or y>Y1+1e-6: continue
                b=end+jit-.036*(1-math.sqrt(max(0,1-(u*.985)**2)))
                mid=(st+b)/2
                secs.append([onroof(s,st,y,.001),onroof(s,mid,y,.007),onroof(s,b,y,.012+lft),onroof(s,b,y,.0225+lft),onroof(s,mid,y,.016),onroof(s,st,y,.008)])
            if len(secs)>2: f.loft(secs,random.choices(['teal1','teal2','teal3','teal4'],[4,4,1.6,2])[0])
        f.done()
# barge boards with curled eave ends
f=Part('ROOF_barges')
for ya,yb in((RY0-.020,RY0+.001),(RY1-.001,RY1+.020)):
    yo=RY0 if ya<0 else RY1
    for s in(-1,1):
        secs=[]
        for x in XK:
            d=(.066+.012*math.cos(x/RX*math.pi*6))*(1-.62*max(0,(x-.5)/.2)**2); z=P0(x)+S0(yo)
            secs.append([(s*x,ya,z-d),(s*x,yb,z-d),(s*x,yb,z+.014),(s*x,ya,z+.014)])
        f.loft(secs,'cream')
        ex,ez=s*.690,P0(.69)+S0(yo)-.026
        f.tube([(ex,ya-.005,ez),(ex,ya-.002,ez),(ex,yb+.002,ez),(ex,yb+.005,ez)],[.036,.041,.041,.036],'cream',24)
        f.tube([(ex,ya-.010,ez),(ex,yb+.010,ez)],.013,'red',16)
    z=ZR+S0(yo)-.045
    f.tube([(0,ya-.006,z),(0,ya-.002,z),(0,yb+.002,z),(0,yb+.006,z)],[.040,.046,.046,.040],'cream3',28)
    f.tube([(0,ya-.012,z),(0,yb+.012,z)],.017,'red',18)
f.done()
f=Part('ROOF_rafters')
for s in(-1,1):
    for y in(-.075,.10,.215,.45,.56,.78,.89,1.125,1.24,1.415):
        xs=[.512,.55,.60,.65,.685]
        f.loft([[(s*x,y-.012,P0(x)+S0(y)-h),(s*x,y+.012,P0(x)+S0(y)-h),(s*x,y+.012,P0(x)+S0(y)+.004),(s*x,y-.012,P0(x)+S0(y)+.004)] for x,h in zip(xs,(.036,.034,.031,.025,.012))],'walnut2')
    ys=[.05+i*(1.24/10) for i in range(11)]   # inner locating cleats
    f.loft([[(s*.405,y,R(.405,y)-.055),(s*.430,y,R(.430,y)-.055),(s*.430,y,R(.430,y)+.004),(s*.405,y,R(.405,y)+.004)] for y in ys],'walnut2')
ys=[.04+i*.126 for i in range(11)]
f.loft([[(-.014,y,ZR+S0(y)-.075),(.014,y,ZR+S0(y)-.075),(.014,y,ZR+S0(y)+.004),(-.014,y,ZR+S0(y)+.004)] for y in ys],'walnut2')
f.done()
# ridge cap and carved comb crest
f=Part('ROOF_ridge')
ys=[Y0-.006+(Y1-Y0+.012)*i/24 for i in range(25)]
f.loft([[(-.062,y,ZR-.036+S0(y)),(0,y,ZR+.030+S0(y)),(.062,y,ZR-.036+S0(y)),(.070,y,ZR-.022+S0(y)),(.012,y,ZR+.054+S0(y)),(-.012,y,ZR+.054+S0(y)),(-.070,y,ZR-.022+S0(y))] for y in ys],'teal4')
f.done()
f=Part('ROOF_comb')
ys=[.19+i*.048 for i in range(21)]
ht=lambda y:.066+.046*math.sin(math.pi*(y-.19)/.96)**.7 if .19<y<1.149 else .062
f.loft([[(-.0175,y,ZR+.045+S0(y)),(.0175,y,ZR+.045+S0(y)),(.0155,y,ZR+ht(y)+S0(y)),(-.0155,y,ZR+ht(y)+S0(y))] for y in ys],'red')
for i,(ht,wd) in enumerate(((.086,.066),(.118,.074),(.142,.080),(.150,.082),(.138,.080),(.112,.074),(.082,.066))):
    y=.27+i*.1335; zb=ZR+.056+S0(y); pts=[]
    for k in range(24):
        t=2*math.pi*k/24; vy=wd*math.sin(t)*(1-.10*math.cos(t)); vz=ht*.5*(1+math.cos(t))
        pts.append((vy+vz*.20,vz-.004))
    cy_=sum(p[0] for p in pts)/24; cz_=sum(p[1] for p in pts)/24
    f.loft([[(x,y+cy_+(a-cy_)*q,zb+cz_+(b-cz_)*q) for a,b in pts] for x,q in((-.021,.80),(-.018,.92),(-.012,1),(.012,1),(.018,.92),(.021,.80))],'red',smooth=True)
f.done()
