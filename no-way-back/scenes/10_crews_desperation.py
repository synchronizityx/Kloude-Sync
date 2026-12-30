"""IMAGE 10: THE CREW'S DESPERATION. A nearly empty storeroom seen from the ceiling corner."""
from _start import *
N="10_crews_desperation";opt=options(N,60);s=Scene();rg=np.random.default_rng(10)
C=crew(s,suit=(.17,.18,.17),legs=(.09,.10,.12),pack=(.30,.15,.07));s.mat('bl',(.26,.15,.10),(.38,.24,.16),rough=.9,scale=12,bump=.1);s.mat('bl2',(.12,.17,.20),(.18,.25,.28),rough=.9,scale=12,bump=.1)
s.mat('wall',(.15,.18,.17),(.28,.31,.28),rough=.6,scale=1.8,bump=.06,contrast=2.4);s.mat('floor',(.08,.085,.085),(.20,.20,.18),rough=.38,scale=2.4,bump=.05,contrast=2.4);s.mat('metal',(.34,.34,.33),rough=.42,metal=1,scale=7,bump=.07);s.mat('dark',(.035,.037,.04),(.07,.07,.075),rough=.6,scale=5)
s.mat('rust',(.26,.11,.05),(.36,.20,.10),rough=.7,scale=5,bump=.08);s.mat('tin',(.55,.52,.46),rough=.4,metal=1,scale=6);s.mat('lab',(.50,.20,.10),rough=.7);s.mat('tube',(0,0,0),e=(42,66,56));s.mat('dead',(.22,.24,.23),rough=.3);s.mat('heat',(0,0,0),e=(75,21,4.2));s.mat('fl',(0,0,0),e=(900,820,640));s.mat('red',(0,0,0),e=(30,2,.8));s.mat('spk',(0,0,0),e=(500,420,260));s.mat('paper',(.6,.55,.42),rough=.9)
X,Z,Hh=3.3,4.2,3.3
for i in range(6):
    for j in range(8): s.box((-X+.55+i*1.1,-.03+rg.uniform(-.004,.004),-Z+.525+j*1.05),(.54,.03,.515),'floor',bev=.01)
s.box((0,-.1,0),(4,.03,5),'dark')
for sg in(-1,1):s.box((sg*(X+.1),Hh/2,0),(.1,Hh/2,Z+.2),'wall')
s.box((0,Hh/2,Z+.1),(X+.2,Hh/2,.1),'wall');s.box((0,Hh/2,-Z-.1),(X+.2,Hh/2,.1),'wall');s.box((0,Hh+.1,0),(X+.2,.1,Z+.2),'wall')
for z in np.arange(-3.6,4.2,1.2):
    for sg in(-1,1):s.box((sg*(X-.05),Hh/2,z),(.07,Hh/2,.06),'dark',bev=.015)
# racks: almost everything gone
def rack(c,L,yaw,items):
    o=s.sub()
    for x in(-L/2,0,L/2):
        for z in(-.25,.25):o.box((x,1.15,z),(.022,1.15,.022),'metal')
    for y in(.18,.74,1.30,1.86,2.28):o.box((0,y,0),(L/2,.014,.27),'metal',bev=.005)
    for x,y,k in items:
        if k=='can':o.cyl((x,y+.014,.02),(x,y+.13,.02),.045,'tin',18);o.cyl((x,y+.035,.02),(x,y+.11,.02),.0465,'lab',18)
        elif k=='fall':o.cyl((x,y+.062,-.05),(x+.12,y+.062,.05),.045,'tin',18)
        else:o.box((x,y+.10,0),(.16,.09,.14),'rust',R=rot('y',rg.uniform(-25,25)),bev=.01)
    s.add(o,c,yaw)
rack((1.9,0,Z-.35),2.6,0,[(.8,1.30,'can'),(.68,1.30,'can'),(-.6,.74,'fall')]);rack((-1.4,0,Z-.35),2.6,0,[(-.5,1.86,'box'),(.7,.74,'fall')]);rack((X-.35,0,1.0),3.2,90,[(.6,1.30,'can'),(-1.0,.18,'box')])
# heater the crew has gathered round
hc=np.array([-.25,0,.55]);s.lathe([(0,.05),(.24,.05),(.24,.12),(.18,.14)],hc,'dark',28);s.lathe([(.18,.48),(.22,.50),(.06,.60),(0,.60)],hc,'dark',28)
for a in range(0,360,30):q=np.radians(a);s.box(hc+[.205*np.cos(q),.32,.205*np.sin(q)],(.012,.17,.012),'metal',R=rot('y',-a))
s.lathe([(.175,.17),(.175,.47)],hc,'heat',28)
W=lambda p,**k:human(s,'top',outfit=C,pos=(p[0],0,p[1]),yaw=np.degrees(np.arctan2(hc[0]-p[0],hc[2]-p[1]))+k.pop('dy',0),res=.010,**k)
sit=dict(pelvis=(0,.16,-.12),chest=(0,.54,-.02),head=(0,.80,.10),look=(0,-.5,1),lf=(.14,0,.42),rf=(-.13,0,.38),kp=(0,1,.3),lh=(.06,.42,.42),rh=(-.06,.40,.42),le=(1,-.2,0),re=(-1,-.2,0))
W((.95,.95),**sit);W((-1.35,1.15),dy=8,**{**sit,'lh':(.10,.50,.50),'rh':(-.10,.46,.52)});W((-.75,-.75),dy=-10,pelvis=(0,.42,-.12),chest=(0,.82,.02),head=(0,1.09,.12),look=(0,-.3,1),lf=(.14,0,.24),rf=(-.13,0,-.38),rkp=(0,-1,.7),lh=(.12,.72,.50),rh=(-.10,.70,.50))
def shroud(X,Y,Z):                                              # blanket over the seated figure on the left
    f=lambda v,g:(v*g).astype(np.float32);d=np.sqrt((X/1.15)**2+((Y-.30)/1.25)**2+((Z+.10)/1.0)**2)-.33;d=smin(d,np.sqrt(X**2+(Y-.66)**2+(Z+.02)**2)-.155,.14);d=np.maximum(d,-(np.sqrt(X**2+((Y-.45)/1.4)**2+((Z-.30)/1.1)**2)-.24));return d-.05*(fbA(f(X,8),f(Y,3),f(Z,8),3)-.5)
s.sdf(shroud,(-.6,0,-.6),(.6,1.0,.5),.016,'bl',R=rot('y',np.degrees(np.arctan2(hc[0]-.95,hc[2]-.95))),c=(.95,0,.95))
# one searches the bare shelf with a torch, one slumped by the wall
r=human(s,'top',(1.75,0,2.85),8,outfit=C,rh=(-.10,1.42,.42),re=(-1,-.4,0),lh=(.28,1.0,.10),look=(-.1,-.05,1),res=.010);s.cyl(r['r']+[0,.02,0],r['r']+[-.02,.02,.16],.022,'dark',12);ball(s,r['r']+[-.02,.02,.20],.016,'fl',8)
human(s,'top',(-2.75,0,2.05),95,outfit=C,pelvis=(0,.13,-.22),chest=(0,.52,-.30),head=(.03,.76,-.18),look=(.2,-.75,.7),lf=(.15,0,.62),rf=(-.14,0,.34),kp=(0,1,.2),lh=(.22,.14,.25),rh=(-.10,.46,.16),res=.010)
# last crate, open, a handful of packets on a cloth; empty crates stacked and tipped
def crate(c,yaw,h=.24,m='rust',R=None):
    R=rot('y',yaw) if R is None else R;o=s.sub()
    for sg in(-1,1):o.box((sg*.36,h,0),(.02,h,.26),m,bev=.008);o.box((0,h,sg*.26),(.36,h,.02),m,bev=.008)
    o.box((0,.02,0),(.36,.02,.26),m);s.add(o,c,R=R)
crate((.55,0,-.55),24);crate((-2.6,0,.55),8);crate((-2.55,.50,.60),-14);crate((2.5,.27,-1.6),0,R=rot('y',35)@rot('z',92));crate((2.2,0,-2.6),-20)
for k in range(5):s.box((.55+rg.uniform(-.22,.22),.05,-.55+rg.uniform(-.14,.14)),(.06,.02,.045),'paper',R=rot('y',rg.uniform(0,90)),bev=.006)
s.box((-.15,.008,-.25),(.24,.006,.18),'bl2',R=rot('y',-12))
for k in range(4):s.box((-.28+.09*k,.03,-.25),(.03,.014,.05),'paper',bev=.005)
# broken things: hanging conduit, live wire, one lit tube out of three, leaking pipe
for x,lit in((-1.5,0),(.5,1),(2.3,0)):s.box((x,Hh-.07,.6),(.10,.05,.75),'dark',bev=.01);s.cyl((x,Hh-.14,-.05),(x,Hh-.14,1.25),.025,'tube' if lit else 'dead',10)
s.tube([(-1.5,Hh-.05,1.7),(-1.55,2.6,1.8),(-1.35,2.1,1.72),(-1.42,1.85,1.60)],.013,'dark',8);ball(s,(-1.43,1.83,1.59),.012,'spk',6)
for x,y in((-3.05,2.75),(-3.05,2.95),(3.0,2.95)):s.tube([(x,y,z) for z in np.linspace(-4.1,4.1,8)],.05,'rust',12)
s.tube([(-3.05,2.75,-.4),(-2.9,2.35,-.2),(-2.7,2.15,-.25)],.05,'rust',12);ball(s,(-3.15,1.7,2.4),.03,'red',10)
for k in range(26):s.box((rg.uniform(-3,3),.006,rg.uniform(-3.4,3.4)),(rg.uniform(.02,.09),.004,rg.uniform(.02,.06)),rg.choice(['paper','dark','lab']),R=rot('y',rg.uniform(0,90)))
shoot(s,opt,N,ex=1.9,bl=.16,vig=.36,con=1.08,sat=1.08,cam=(-2.55,2.85,-3.55),tgt=(.28,.50,1.0),fov=50,fog=.028,fogc=(.93,.95,.94),fogg=.3,clamp=3.5,depth=6)
