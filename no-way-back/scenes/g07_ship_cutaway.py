"""GAME SET / 7. CONCEPTUAL GAMEPLAY MOCKUP, NOT ACTUAL GAMEPLAY. Side cutaway of the ship with an icon-only management overlay.
Also writes the clean plate used by the labelled diagram (g11)."""
from _start import *
from kloudray.hud import *
N="g07_ship_cutaway";opt=options(N,44);s=Scene();rg=np.random.default_rng(107)
metals(s,hull=(.36,.36,.34),hull2=(.55,.54,.49));lights(s,amber=(14,6.6,2),cyan=(2,8.5,9),engine=(26,44,62));C=crew(s,suit=(.52,.34,.16),legs=(.13,.16,.20),pack=(.2,.3,.34))
s.mat('strip',(0,0,0),e=(112,74,40));s.mat('cool',(0,0,0),e=(60,88,96));s.mat('hot',(0,0,0),e=(50,84,106));s.mat('cut',(.030,.036,.042),(.055,.062,.068),rough=.6,scale=2);s.mat('wood',(.30,.18,.10),(.44,.28,.16),rough=.6,scale=4,strat=.6);s.mat('cloth',(.22,.36,.38),(.32,.48,.48),rough=.9,scale=8);s.mat('cloth2',(.60,.30,.12),(.74,.42,.20),rough=.9,scale=8);s.mat('pale',(.62,.60,.54),(.78,.76,.68),rough=.6,scale=3)
for n,c in dict(j0=(.6,.12,.45),j1=(.10,.55,.45),j2=(.9,.55,.12)).items():s.mat(n,c,rough=.15,trans=.4);s.mat(n+'g',(0,0,0),e=tuple(5*v for v in c))
D_=3.0;P=lambda X,y,z=0:np.array([-X,y,z],float)              # picture right is -x
ROOMS=dict(engine=(-15,-9.2,0,5.8),hold=(-8.7,-1.1,0,2.6),brig=(-.7,3.3,0,2.6),bay=(3.7,9.6,0,2.6),tanks=(10.1,14.7,.15,2.45),quarters=(-8.7,-2.5,3.05,5.75),galley=(-2.1,3.3,3.05,5.75),med=(3.7,7.6,3.05,5.75),bridge=(8.0,14.9,3.05,5.75))
HULL=np.array([(17.6,2.7),(16.9,1.1),(14.2,-.7),(10.4,-1.25),(-9,-1.3),(-14.6,-1.05),(-16.4,.1),(-16.6,5.5),(-15.3,6.85),(-5.2,7.0),(-4.0,7.75),(1.6,7.75),(2.9,7.0),(10.2,6.75),(14.4,5.7),(17.0,3.7)])
def polyd(X,Y,Q):
    d=np.full(X.shape,9e9,np.float32);ins=np.zeros(X.shape,bool)
    for i in range(len(Q)):
        a,b=Q[i],Q[(i+1)%len(Q)];ex,ey=b-a;wx,wy=X-a[0],Y-a[1];t=np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey),0,1);d=np.minimum(d,np.hypot(wx-t*ex,wy-t*ey));c=((a[1]>Y)!=(b[1]>Y))&(X<(b[0]-a[0])*(Y-a[1])/(b[1]-a[1]+1e-12)+a[0]);ins^=c
    return np.where(ins,-d,d)
def rr(X,Y,b,r=.22):x0,x1,y0,y1=b;qx,qy=np.abs(X-(x0+x1)/2)-(x1-x0)/2+r,np.abs(Y-(y0+y1)/2)-(y1-y0)/2+r;return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
def front(x,Y,Z):
    X=-x;d=polyd(X,Y,HULL)
    for k,b in ROOMS.items():
        q=rr(X,Y,b)
        if k=='bridge':q=np.maximum(q,(X-13.0)*.80+(Y-4.0)*.60-1.02)
        d=np.maximum(d,-q)
    for a,b_ in(((-2.45,-1.55),(2.5,3.2)),((9.0,9.55),(2.4,3.2))):d=np.maximum(d,-rr(X,Y,(*a,*b_),.05))   # ladder hatches
    return np.maximum(d,np.abs(Z+.45)-.45)
def pick(c):e=-polyd(-c[:,0].astype(np.float32),c[:,1].astype(np.float32),HULL);return np.where(e<.50,0,1),['hull','cut']
res=.055 if opt.scale>.5 else .09;s.sdf(front,(-18.2,-1.7,-1.1),(17.2,8.2,.2),res,'hull',pick=pick)
s.sdf(lambda x,Y,Z:np.maximum(polyd(-x,Y,HULL),np.abs(Z-D_-.55)-.45),(-18.2,-1.7,D_-.1),(17.2,8.2,D_+1.2),.12,'hullb')
# riveted hull rim
ctr=HULL.mean(0);nn=len(HULL)
def inset(i,t):
    a,b,c=HULL[i-1],HULL[i],HULL[(i+1)%nn];u,v=nz(b-a),nz(c-b);n1,n2=np.array([u[1],-u[0]]),np.array([v[1],-v[0]]);m=nz(n1+n2);m=m if m@(ctr-b)>0 else -m;return b+m*t/max(.5,abs(m@n1))
for i in range(nn):
    a,b,c,d=HULL[i],HULL[(i+1)%nn],inset((i+1)%nn,.46),inset(i,.46);panels(s,[P(*a,-.9),P(*b,-.9),P(*c,-.9),P(*d,-.9)][::-1],rg,base=None,mats=('hull','hull','hullb','hull'),mn=.75,th=.05,gap=.012,detail=.45)
    panels(s,[P(*a,-.9),P(*b,-.9),P(*b,0),P(*a,0)],rg,base=None,mats=('hull','hullb'),mn=1.1,th=.05,gap=.012,detail=.4)
# exterior fittings
for y,r in((4.2,1.15),(1.4,.95)):nozzle(s,P(-16.9,y,1.0),r,1.5,'engine',(1,0,0))
for a,b,m in(((-12.6,7.0),(-9.6,7.6),'hullb'),((-8.9,7.0),(-6.6,7.45),'steel'),((4.0,6.95),(7.4,7.45),'hullb')):s.box(P((a[0]+b[0])/2,(a[1]+b[1])/2,.6),((b[0]-a[0])/2,(b[1]-a[1])/2,1.0),m,bev=.10)
for a,b,m in(((-7.5,-1.95),(-2.6,-1.2),'steel'),((-1.4,-1.75),(2.6,-1.2),'hullb'),((-13.4,-1.7),(-10.4,-1.0),'hullb')):s.box(P((a[0]+b[0])/2,(a[1]+b[1])/2,.6),((b[0]-a[0])/2,(b[1]-a[1])/2,.9),m,bev=.12)
s.tube([P(-1.2,7.7,.5),P(-1.6,9.0,.5),P(-1.7,10.2,.5)],[.07,.05,.03],'chrome',8);ball(s,P(-1.7,10.25,.5),.09,'red',10);s.lathe([(0,.5),(.35,.45),(.62,.2),(.62,0),(.8,0),(.8,-.2)],P(.4,7.75,.5),'hullb',30);s.lathe([(.63,.05),(.65,.12),(.63,.19)],P(.4,7.75,.5),'cyan',30)
s.tube([P(13.2,-1.0,.4),P(14.6,-1.7,.4),P(16.6,-1.7,.4)],.09,'steel',10);s.lathe([(0,0),(.2,.03),(.45,.16),(.62,.36),(.60,.37),(.4,.18),(0,.05)],P(16.6,-1.7,.4),'pale',30,(-1,.1,-.2))
for k in range(9):s.box(P(-14.6+k*.55,7.0,-.3),(.18,.05,.25),'dark')
# room shells: back walls, floors, lamps
TONE=dict(engine=('steel','hullb','steel'),hold=('hullb','steel','hullb'),brig=('steel','steel','hullb'),bay=('hullb','hull','steel'),quarters=('hull','hullb','pale'),galley=('hull','pale','hullb'),tanks=('steel','steel','hullb'),med=('pale','pale','hull'),bridge=('hullb','steel','hull'))
for k,(a,b,y0,y1) in ROOMS.items():
    e=.02;panels(s,[P(a,y0,D_),P(b,y0,D_),P(b,y1,D_),P(a,y1,D_)],rg,flip=True,mats=TONE[k],mn=.55,th=.05,gap=.012,detail=.7)
    s.box(P((a+b)/2,y0-.02,D_/2),((b-a)/2+.05,.06,D_/2),'steel');panels(s,[P(a,y0+.045,0),P(b,y0+.045,0),P(b,y0+.045,D_),P(a,y0+.045,D_)],rg,base=None,mats=('steel','hullb'),mn=.7,th=.01,gap=.01,detail=.1,flip=False)
    s.box(P((a+b)/2,y1+.02,D_/2),((b-a)/2+.05,.06,D_/2),'cut')
    for X in(a,b):s.box(P(X,(y0+y1)/2,D_/2),(.06,(y1-y0)/2,D_/2),'hullb')
    n=max(1,int((b-a)/3));m={'med':'cool','engine':'hot','brig':'cool'}.get(k,'strip')
    for i in range(n):X=a+(i+.5)*(b-a)/n;s.box(P(X,y1-.07,1.3),(.55,.05,.22),'dark',bev=.02);s.box(P(X,y1-.125,1.3),(.48,.010,.15),m)
    for q in range(3):s.tube([P(a,y1-.24-.11*q,D_-.14),P(b,y1-.24-.11*q,D_-.14)],.035+.015*(q==1),['copper','steel','chrome'][q],10)
door=lambda X,y:(s.box(P(X,y+1.05,D_-.10),(.50,1.05,.08),'cut',bev=.06),s.box(P(X,y+1.02,D_-.19),(.42,.98,.03),'hullb',bev=.05),s.box(P(X-.62,y+1.15,D_-.16),(.05,.09,.02),'cyan'))
door(-9.75+.0,3.05) if 0 else None;door(-3.1,3.05);door(2.6,3.05);door(4.4,3.05);door(-5.0,.0) if 0 else None;door(9.0-.2,0.) if 0 else None
def ladder(X,y0,y1,z=1.5):
    for g_ in(-.22,.22):s.cyl(P(X+g_,y0,z),P(X+g_,y1,z),.035,'accent',8)
    for y in np.arange(y0+.2,y1,.28):s.cyl(P(X-.22,y,z),P(X+.22,y,z),.025,'chrome',6)
ladder(-1.98,.05,3.9);ladder(9.28,.05,3.9)
# engine room: reactor column, coils, pipework
c=P(-12.1,0,1.7);s.lathe([(0,.05),(1.35,.05),(1.35,.35),(1.0,.55),(.85,1.2),(1.05,1.5),(1.05,1.75),(.62,1.95),(.62,2.05)],c,'steel',40);s.lathe([(0,2.0),(.50,2.0),(.50,3.35),(0,3.35)],c,'engine',36);s.lathe([(.62,3.3),(.62,3.4),(1.05,3.6),(1.05,3.9),(.8,4.2),(.95,4.8),(1.2,5.1),(1.2,5.8)],c,'steel',40)
for y in(2.15,2.45,2.75,3.05,3.25):s.lathe([(.52,y-.05),(.70,y),(.52,y+.05)],c,'copper',36)
for a in range(0,360,45):q=np.radians(a);s.cyl(c+[.66*np.cos(q),1.9,.66*np.sin(q)],c+[.66*np.cos(q),3.45,.66*np.sin(q)],.045,'chrome',8)
for X,r in((-14.4,.17),(-14.0,.12),(-10.2,.15),(-9.8,.10)):s.tube([P(X,.05,2.3),P(X,3.6,2.3),P(X+(.6 if X<-12 else -.6),4.3,2.3),P(-12.1,4.4,2.0)],r,rg.choice(['copper','steel','chrome']),14);[s.cyl(P(X,y,2.3),P(X,y+.12,2.3),r*1.4,'steel',14) for y in(.6,1.7,2.8)]
console(s,P(-9.95,.05,1.75),-90,1.2,rg,'wave','cyan',.8);s.box(P(-14.45,.55,1.0),(.42,.5,.4),'accent',bev=.05)
# hold: supplies, some of them
for X,y,h,m,yw in((-8.0,.42,(.48,.36,.42),'accent',5),(-6.9,.42,(.46,.36,.42),'hullb',-4),(-7.5,1.12,(.42,.32,.38),'hullb',8),(-5.75,.34,(.36,.28,.36),'pale',10)):crate(s,P(X,y+.02,1.5),h,yw,m)
def rack(X0,X1,y0,h,n,items):
    for X in(X0,X1):[s.box(P(X,y0+h/2,z),(.035,h/2,.035),'steel') for z in(1.7,2.5)]
    for i in range(n):
        y=y0+.12+i*(h-.15)/n;s.box(P((X0+X1)/2,y,2.1),((X1-X0)/2,.025,.42),'steel')
        for X in np.arange(X0+.28,X1-.2,.46):
            if rg.random()<items:t=rg.integers(3);[lambda:crate(s,P(X,y+.19,2.05),(.18,.15,.2),rg.uniform(-12,12),rg.choice(['hullb','pale','cloth2'])),lambda:s.cyl(P(X,y+.03,2.0),P(X,y+.36,2.0),.13,rg.choice(['cloth2','cloth','chrome']),18),lambda:jar(s,P(X,y+.03,2.0),.11,.34,f'j{rg.integers(3)}','steel')][t]()
rack(-5.1,-2.6,.05,2.1,3,.52)
# brig: bars, bunk, bucket, warm little lamp
for X in np.arange(.15,3.25,.20):s.cyl(P(X,.05,.45),P(X,2.52,.45),.026,'chrome',8)
for y in(.35,1.35,2.3):s.box(P(1.7,y,.45),(1.58,.03,.035),'steel')
s.box(P(2.35,.50,2.3),(.80,.05,.40),'steel',bev=.02);s.box(P(2.35,.60,2.3),(.78,.06,.38),'cloth',bev=.04);s.lathe([(0,0),(.13,0),(.17,.30),(.16,.30),(.12,.02),(0,.02)],P(.7,.06,1.9),'chrome',20);s.box(P(-.38,1.4,.9),(.12,.22,.10),'accent',bev=.03);ball(s,P(-.38,1.72,.9),.06,'red',10)
# beacon bay: one ready, two racked, ramp winch
beacon(s,P(6.2,.05,1.5),2.25,glow='amber',rg=rg)
for X in(4.35,7.75):s.box(P(X,.95,2.55),(.34,.9,.25),'steel',bev=.05);s.lathe([(0,.0),(.13,.02),(.15,.5),(.10,.62),(.10,1.1),(.04,1.2),(0,1.2)],P(X,.30,2.2),'pale',22);s.lathe([(.152,.22),(.158,.28),(.152,.34)],P(X,.30,2.2),'cyan',22)
crate(s,P(8.45,.30,1.2),(.32,.24,.3),6,'accent')
# forward tanks and pump
for X,m in((11.1,'pale'),(12.7,'accent')):s.lathe([(0,-.95),(.42,-.9),(.62,-.7),(.62,.7),(.42,.9),(0,.95)],P(X,1.25,1.7),m,34);[s.lathe([(.63,y-.05),(.68,y),(.63,y+.05)],P(X,1.25,1.7),'steel',34) for y in(-.45,.45)]
s.tube([P(11.1,2.2,1.7),P(11.1,2.32,1.7),P(12.7,2.32,1.7),P(12.7,2.2,1.7)],.07,'copper',12);s.tube([P(13.3,.5,1.4),P(14.1,.5,1.4),P(14.1,1.7,1.4)],.09,'chrome',12);s.cyl(P(14.1,.45,1.4),P(14.1,.95,1.4),.26,'steel',24)
# quarters: bunks, locker, curtain, lamp
for i,X in enumerate((-7.75,-5.55)):
    for y in(3.45,4.55):s.box(P(X,y,2.35),(.98,.05,.50),'steel',bev=.02);s.box(P(X,y+.12,2.35),(.94,.08,.46),['cloth','cloth2','pale','cloth'][int(i*2+(y>4))],bev=.05);s.box(P(X-.72,y+.24,2.35),(.18,.07,.34),'pale',bev=.05)
    for X2 in(X-1.0,X+1.0):s.cyl(P(X2,3.1,1.85),P(X2,5.7,1.85),.03,'chrome',8)
s.box(P(-4.0,4.0,2.6),(.36,.92,.32),'hullb',bev=.04);[s.box(P(-4.0,4.0+q*.25,2.27),(.22,.012,.01),'dark') for q in(2,2.4,2.8)]
# galley
s.box(P(.35,3.85,1.6),(.95,.045,.52),'wood',bev=.02);s.cyl(P(.35,3.1,1.6),P(.35,3.85,1.6),.08,'steel')
for X in(-.95,1.65):s.box(P(X,3.42,1.6),(.28,.30,.60),'cloth2',bev=.08);s.box(P(X+(-.26 if X<0 else .26),3.95,1.6),(.09,.48,.60),'cloth2',bev=.06)
for X in(.0,.55):s.lathe([(0,0),(.055,0),(.06,.13),(.05,.13),(.045,.02),(0,.02)],P(X,3.9,1.5),'pale',18)
s.box(P(-1.45,3.62,2.6),(.45,.52,.36),'hullb',bev=.04);s.lathe([(0,0),(.16,0),(.18,.22),(.17,.22),(.14,.02),(0,.02)],P(-1.45,4.16,2.5),'chrome',22);s.lathe([(.05,.18),(.24,0),(.235,0),(.04,.15)],P(.35,5.15,1.6),'accent',26);ball(s,P(.35,5.20,1.6),.07,'strip',12)
# med nook with odd remedies, plus the communications computer
s.box(P(6.2,3.62,1.9),(.92,.06,.40),'chrome',bev=.02);s.box(P(6.2,3.73,1.9),(.90,.07,.37),'pale',bev=.04);[s.cyl(P(X,3.1,1.9),P(X,3.6,1.9),.035,'chrome',8) for X in(5.45,6.95)]
for y in(4.55,5.0):
    s.box(P(6.2,y,2.72),(1.15,.02,.18),'chrome')
    for X in np.arange(5.2,7.3,.27):k=rg.integers(3);jar(s,P(X,y+.02,2.68),.085,rg.uniform(.2,.32),f'j{k}','steel');rg.random()<.5 and ball(s,P(X,y+.13,2.60),.035,f'j{k}g',8)
# bridge: raked glass, desk, two seats, overhead panel
a,b=P(14.05,5.62,0),P(15.55,3.62,0)
for z in(.05,1.5,2.95):s.cyl(a+[0,0,z],b+[0,0,z],.07,'steel',10)
for q in(0,.5,1):s.cyl(a*(1-q)+b*q,a*(1-q)+b*q+[0,0,2.95],.06,'steel',10)
console(s,P(13.35,3.10,1.55),-90,2.1,rg,'radar','cyan',.72);seat(s,P(12.15,3.10,1.05),-90);seat(s,P(12.15,3.10,2.15),-90);o=s.sub();o.box((0,0,0),(.75,.16,.12),'hullb',bev=.03);[screen(o,(x,0,-.125),.15,.10,rot('y',180),k,rg,c_) for x,k,c_ in((-.5,'bars','amber'),(0,'wave','cyan'),(.5,'text','amber'))];s.add(o,P(10.9,5.05,2.75));s.box(P(10.9,3.62,2.5),(.55,.50,.36),'steel',bev=.05);screen(s,P(10.9,4.16,2.5),.42,.26,rot('x',-90),'map',rg,'amber')
Rs=rot('y',180);screen(s,P(9.0,4.35,D_-.12),.30,.22,Rs,'map',rg,'amber');screen(s,P(-13.9,3.9,D_-.12),.30,.22,Rs,'bars',rg,'cyan')
# only four crew, small and busy
def who(X,y,z,yaw,**k):human(s,'top',P(X,y,z),yaw,outfit=C,res=.020,**k)
who(12.15,3.10,1.05,-90,pelvis=(0,.60,0),chest=(0,1.0,.03),lf=(.13,.10,.40),rf=(-.13,.10,.36),lh=(.18,.86,.52),rh=(-.18,.88,.52));who(-10.75,.05,1.6,-90,lh=(.16,1.10,.45),rh=(-.16,1.02,.48),look=(0,-.2,1));who(-5.0,.05,1.15,96,pelvis=(0,.84,-.12),chest=(0,1.18,.14),lh=(.20,.72,.52),rh=(-.20,.72,.52),look=(0,-.5,1));who(2.35,3.10,1.0,84,rh=(-.12,1.22,.30),lh=(.26,.92,.04))
cam,tgt,fov=(.25,1.25,-104.),(.25,1.25,0),12.0
D=directions();q=fbA(D[...,0]*26,D[...,1]*26,D[...,2]*4,6);E=(np.array([.006,.011,.017])+np.array([.020,.042,.055])*(np.clip(q-.42,0,1)*3)[...,None]).astype(np.float32)
clean=work(N+'_clean.png');o_=opt.out;opt.out=clean
shoot(s,opt,N,ex=1.25,bl=.13,vig=.20,con=1.10,sat=1.12,paintv=.34,fx=lambda c,d,k:stars(c,d,k,420,7,.8),cam=cam,tgt=tgt,fov=fov,env=E,sun=(-.35,.55,-.9),sunc=(1.7,1.75,1.8),sunr=.10,clamp=3,depth=6)
opt.out=o_
# ------------------------------------------------------- icon-only overlay (placeholder UI)
pr=projector(cam,tgt,(0,1,0),fov,2560,1440);px=lambda X,y:pr(P(X,y,-.9))[:2]
def box(k,c,w=4):a,b,y0,y1=ROOMS[k];x0,yb=px(a,y0);x1,yt=px(b,y1);return f'<rect x="{x0-4:.0f}" y="{yt-4:.0f}" width="{x1-x0+8:.0f}" height="{yb-yt+8:.0f}" rx="14" fill="{c}" fill-opacity=".07" stroke="{c}" stroke-width="{w}"/>'
v=box('hold',AMBER,5);x,y=px(-4.9,2.6);v+=f'<path d="M{x-13:.0f},{y+16:.0f} h26 l-13,17 z" fill="{AMBER}"/>'
def tag(X,Y,ic,c):x,y=px(X,Y);return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="31" fill="{INK}" fill-opacity=".85" stroke="{c}" stroke-width="4"/>'+g(x,y,.36,icon(ic,c,8))
v+=tag(-12.1,6.45,'warn',RED)+tag(5.6,6.45,'med',TEAL)
v+=plate(56,1122,560,250)
for i,(a,b,c) in enumerate(((.9,.7,BONE),(.6,.8,BONE),(.35,.4,RED),(.8,.5,BONE))):
    x=122+i*132;v+=f'<circle cx="{x}" cy="1212" r="50" fill="{c}" fill-opacity=".10" stroke="{c}" stroke-width="4"/>'+g(x,1214,.78,icon('person',c))+bar(x-48,1284,96,17,a,TEAL if a>.4 else RED)+bar(x-48,1311,96,17,b,AMBER)
v+=plate(656,1122,870,250)+g(742,1247,1.35,icon('crate',AMBER,6))+bar(836,1206,640,82,.36,AMBER,18)
for i,(ic,c) in enumerate((('routes',BONE),('wrench',BONE),('talk',RED))):x=1566+i*316;v+=plate(x,1122,292,250,stroke=c,so=.85 if c==RED else .5,sw=4 if c==RED else 2.5)+g(x+146,1247,1.7,icon(ic,c,5))
if os.path.exists(clean):overlay(clean,v,N,opt.out);print('wrote',opt.out)
