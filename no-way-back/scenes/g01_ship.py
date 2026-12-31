"""GAME SET / 1. The ship at work in an asteroid field. Provisional ship design."""
from _start import *
N="g01_ship";opt=options(N,28);s=Scene();rg=np.random.default_rng(101)
metals(s);lights(s,engine=(38,66,96));s.mat('rk',(.10,.095,.09),(.30,.285,.26),rough=.9,scale=.30,bump=.16,contrast=2);s.mat('rk2',(.075,.08,.085),(.22,.22,.21),rough=.85,scale=.45,bump=.16,contrast=2)
P=[rock(s,m,k,1.0,.035,.55,.55,sq).merge() for k,(m,sq) in enumerate((('rk',(1,.8,1)),('rk2',(1.2,.75,.9)),('rk',(.85,1,1.2)),('rk2',(1,1,.85)),('rk',(1.25,.8,1))))]
RR=lambda:rot('x',rg.uniform(0,360))@rot('y',rg.uniform(0,360))@rot('z',rg.uniform(0,360))
sp=np.array([3.2,-1.0,31.]);R=rot('y',-52)@rot('x',-13)@rot('z',-24);hauler(s,sp,R);v=R@np.array([0,0,1.])
for p,r in(((25,9,52),14),((-22,-15,40),10.5),((-20,7,62),8.2),((-9.5,12.5,58),4.4),((-31,-2,88),8),((13,-15,36),3.6),((-12,-6.5,74),4.2),((-45,16,110),11),((2,20,95),6)):s.add(P[rg.integers(5)],p,scale=r,R=RR())
tiny=rock(s,'rk2',9,1.0,.30,.6).merge()
for i in range(260):
    z=rg.uniform(26,230);p=np.array([-rg.uniform(-.25,1.0)*z*.72,rg.uniform(-1,1)*z*.40+(z-60)*.03,z]);r=min(7,.25+rg.exponential(.7)*(.4+z*.012));w=p-sp;t=np.clip(w@v,-60,40)
    if np.linalg.norm(w-v*t)>r+5:s.add(P[rg.integers(5)],p,scale=r,R=RR())
for i in range(900):z=rg.uniform(14,130);p=np.array([rg.uniform(-.75,.75)*z,rg.uniform(-.42,.42)*z,z]);s.add(tiny,p,scale=rg.uniform(.03,.20)*(1+z*.006),R=RR())
D=directions();q=fbA(D[...,0]*2.4+fbA(D[...,0]*2.5,D[...,1]*2.5,D[...,2]*2.5,4)*1.3,D[...,1]*4.5,D[...,2]*2.4,6);b=np.exp(-((D[...,1]-.35*-D[...,0]-.02)/.22)**2)
E=(np.array([.006,.010,.017])+np.array([.05,.10,.15])*(np.clip(q-.36,0,1)*2.8*(.25+b))[...,None]+np.array([.10,.06,.035])*(np.clip(q-.55,0,1)*3*b)[...,None]).astype(np.float32)
cam,tgt,up,fov=(0,0,0),(-.6,.2,31),(.05,1,0),42
def fx(c,d,k):
    c=stars(c,d,k,1100,4);pr=projector(cam,tgt,up,fov,c.shape[1],c.shape[0]);it=[]
    for x,y,z,r in ENGINES:a=sp+R@np.array([x,y,z-.1]);it.append((a,a-v*(8.5 if r>.6 else 4.2),r*.95))
    return plumes(c,d,k,pr,it,col=(.32,.62,1.0),gain=.8)
shoot(s,opt,N,ex=.92,bl=.12,vig=.30,con=1.18,sat=1.08,paintv=.38,fx=fx,cam=cam,tgt=tgt,up=up,fov=fov,env=E,sun=(-.60,.62,-.42),sunc=(7.5,7.1,6.5),sunr=.012,fog=.00025,fogc=(.94,.96,.98),fogg=.3,fogbox=[-250,-150,-5,250,150,240],clamp=5)
