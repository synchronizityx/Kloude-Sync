"""GAME SET / 3. The bridge, empty, screens running. Provisional interior."""
from _start import *
N="g03_bridge";opt=options(N,52);s=Scene();rg=np.random.default_rng(103)
metals(s,hull=(.20,.20,.19),hull2=(.33,.32,.29));lights(s,amber=(13,6.0,1.7),cyan=(1.7,7.5,8.2));s.mat('strip',(0,0,0),e=(62,36,15));s.mat('cool',(0,0,0),e=(26,50,64));s.mat('grate',(.10,.10,.10),(.17,.17,.16),rough=.4,metal=.0,scale=5)
X,H,Z0,Z1=2.55,2.75,-3.4,4.2;pk=dict(mats=('hull','hullb','steel','hull'),mn=.42,th=.028,gap=.007,detail=.7)
sec=[(X,.55),(X,1.75),(1.75,H),(-1.75,H),(-X,1.75),(-X,.55),(-2.1,0),(2.1,0)]
zs=np.linspace(Z0,Z1,5)
for a,b in zip(zs[:-1],zs[1:]):
    for j in range(8):
        p,q=sec[j],sec[(j+1)%8];P=np.array([[*p,a],[*q,a],[*q,b],[*p,b]]);c=P.mean(0);n=np.cross(P[1]-P[0],P[3]-P[0])
        if n@(np.array([0,1.3,c[2]])-c)<0:P=P[[1,0,3,2]]
        panels(s,P,rg,**({**pk,'mats':('steel','hullb','steel'),'mn':.6,'th':.012,'detail':.35} if j==6 else pk))
for z in zs:                                                 # frame ribs
    R_=[np.array([x*.97,y*.975+.03,z]) for x,y in sec]
    for j in range(8):
        a,b=R_[j],R_[(j+1)%8];v=b-a;s.box((a+b)/2,(np.linalg.norm(v)/2+.03,.07,.10),'steel',R=rot('z',np.degrees(np.arctan2(v[1],v[0]))),bev=.02);t=a*.965+[0,.04,0];s.cyl(t-[0,0,.12],t+[0,0,.12],.028,'chrome',8)
# floor grating strip, edge lights
for z in np.arange(Z0+.1,Z1,.10):s.box((0,.035,z),(.52,.010,.032),'grate')
for g in(-1,1):s.box((g*.58,.035,.4),(.035,.022,3.7),'steel',bev=.008);[s.box((g*1.95,.10,z),(.012,.022,.20),'amber') for z in(-2.4,-.5,1.4,3.2)]
# pipes, trunking, sagging cables
for x,y,r,m in((1.35,2.60,.075,'steel'),(1.12,2.64,.045,'copper'),(.95,2.66,.030,'chrome'),(-1.30,2.60,.06,'copper'),(-1.08,2.64,.035,'steel'),(2.38,1.95,.05,'steel'),(-2.38,1.95,.05,'chrome')):
    s.tube([(x,y,z) for z in np.linspace(Z0,Z1,6)],r,m,14)
    for z in np.arange(Z0+.4,Z1,.95):s.cyl((x,y,z),(x,y,z+.09),r*1.45,'steel',14)
for k in range(9):
    a=np.array([rg.uniform(-1.4,1.4),2.62,rg.uniform(-2.4,2.6)]);b=a+[rg.uniform(-.8,.8),0,rg.uniform(.5,1.3)];t=np.linspace(0,1,16)[:,None];P=a*(1-t)+b*t;P[:,1]-=rg.uniform(.14,.42)*np.sin(np.pi*t[:,0]);s.tube(P,rg.uniform(.009,.017),'dark',8)
# light bars
for x,z,m in((1.98,-1.4,'strip'),(1.98,1.5,'strip'),(-1.98,-1.4,'cool'),(-1.98,1.5,'strip')):
    g=np.sign(x);s.box((x,2.36,z),(.10,.045,.42),'steel',R=rot('z',-g*51),bev=.012);s.box((x-g*.035,2.33,z),(.05,.010,.36),m,R=rot('z',-g*51))
# forward windows: raked frame with five panes
F=[(-2.35,1.15,3.7),(-1.25,1.05,4.55),(1.25,1.05,4.55),(2.35,1.15,3.7)];G=[(-1.95,2.22,3.2),(-1.05,2.42,3.75),(1.05,2.42,3.75),(1.95,2.22,3.2)]
for i in range(4):s.cyl(F[i],G[i],.075,'steel',10)
for A in(F,G):
    for i in range(3):s.cyl(A[i],A[i+1],.085,'steel',10)
for i in range(3):
    for t in((.5,) if i==1 else ()):s.cyl(np.array(F[i])*(1-t)+np.array(F[i+1])*t,np.array(G[i])*(1-t)+np.array(G[i+1])*t,.035,'steel',8)
panels(s,[(-2.4,0,3.62),(-1.27,0,4.5),(-1.25,1.05,4.55),(-2.35,1.15,3.7)],rg,flip=True,**pk);panels(s,[(-1.27,0,4.5),(1.27,0,4.5),(1.25,1.05,4.55),(-1.25,1.05,4.55)],rg,flip=True,**pk);panels(s,[(1.27,0,4.5),(2.4,0,3.62),(2.35,1.15,3.7),(1.25,1.05,4.55)],rg,flip=True,**pk)
# stations
console(s,(0,.03,3.35),0,1.75,rg,'radar','cyan',.80);console(s,(1.45,.03,2.75),32,1.05,rg,'map','amber',.80);console(s,(-1.45,.03,2.75),-32,1.05,rg,'wave','amber',.80)
seat(s,(.62,.03,2.10),4);seat(s,(-.62,.03,2.10),-4)
console(s,(2.02,.03,-.35),90,1.75,rg,'map','amber',.78);console(s,(-2.02,.03,.45),-90,1.35,rg,'bars','amber',.78);seat(s,(1.12,.03,-.55),78)
Rm=rot('y',-90);[screen(s,(2.44,1.62,z),.19,.14,Rm,k,rg,c) for z,k,c in((-1.1,'wave','cyan'),(-.5,'text','amber'),(.1,'radar','amber'))];Rm=rot('y',90);[screen(s,(-2.44,1.60,z),.22,.15,Rm,k,rg,c) for z,k,c in((-.9,'radar','cyan'),(.2,'text','amber'),(.75,'bars','amber'))]
o=s.sub();o.box((0,0,0),(.62,.17,.12),'hullb',bev=.03);[screen(o,(x,0,-.125),.12,.10,rot('y',180),k,rg,c) for x,k,c in((-.42,'bars','amber'),(0,'wave','cyan'),(.42,'text','amber'))];s.add(o,(0,2.30,2.7),R=rot('x',16))
# chart table
s.box((-.15,.40,-.45),(.52,.40,.36),'steel',bev=.05);s.box((-.15,.83,-.45),(.60,.035,.44),'hullb',bev=.015);screen(s,(-.15,.868,-.45),.50,.34,rot('x',-90),'map',rg,'amber')
crate(s,(-1.75,.24,-1.55),(.36,.22,.28),12);crate(s,(-1.72,.64,-1.60),(.28,.16,.22),-6,'accent');crate(s,(1.72,.22,1.25),(.24,.20,.30),4)
for g in(-1,1):s.tube([(g*2.30,.75,-2.35),(g*2.18,.85,-2.35),(g*2.18,1.75,-2.35),(g*2.30,1.85,-2.35)],.028,'accent',10)
s.lathe([(0,0),(.036,0),(.040,.09),(.034,.09),(.031,.012),(0,.012)],(-.52,.895,-.70),'accent',20)
D=directions();q=fbA(D[...,0]*3+fbA(D[...,0]*3,D[...,1]*3,D[...,2]*3,4)*1.5,D[...,1]*3.4,D[...,2]*3,6);E=(np.array([.010,.018,.034])+np.array([.10,.20,.32])*(np.clip(q-.42,0,1)*2.6)[...,None]+np.array([.34,.16,.20])*(np.clip(q-.56,0,1)*3)[...,None]).astype(np.float32)
E=disc(E,D,(-.17,-.10,1),.30,(.62,.52,.44),light=(.85,.45,.05),haze=.02,seed=5,soft=.003)
cam,tgt,fov=(.55,1.62,-3.05),(-.12,1.28,3),57
shoot(s,opt,N,ex=1.05,bl=.15,vig=.30,con=1.12,sat=1.05,paintv=.36,fx=lambda c,d,k:stars(c,d,k,500,2,.7),cam=cam,tgt=tgt,fov=fov,env=E,envcam=.55,portal=[(-2.2,1.1,4.6),(4.4,0,0),(0,1.3,-.7)],fog=.014,fogc=(.95,.95,.95),fogg=.2,fogbox=[-3,-1,-4,3,3,4.6],clamp=3.5,depth=6,lens=.004,focus=4.5)
