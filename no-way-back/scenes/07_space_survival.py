"""IMAGE 07: SPACE SURVIVAL. A small provisional ship threading a dusty asteroid field. Atmospheric illustration, not gameplay."""
from _start import *
N="07_space_survival";opt=options(N,26);s=Scene();rg=np.random.default_rng(17)
s.mat('rk',(.12,.085,.06),(.34,.24,.16),rough=.85,scale=.22,bump=.14,contrast=2);s.mat('rk2',(.10,.10,.10),(.28,.25,.20),rough=.8,scale=.35,bump=.14,contrast=2)
s.mat('hull',(.36,.35,.32),(.58,.55,.48),rough=.5,scale=.9,bump=.03,contrast=2);s.mat('dark',(.05,.05,.055),rough=.5);s.mat('metal',(.5,.48,.45),rough=.35,metal=1);s.mat('trim',(.62,.20,.06),rough=.55,scale=2)
s.mat('glow',(0,0,0),e=(26,75,95));s.mat('win',(0,0,0),e=(30,21,10));s.mat('spark',(0,0,0),e=(90,42,14))
P=[rock(s,m,k,1.0,.045,.62,.5,sq).merge() for k,(m,sq) in enumerate((('rk',(1,.8,1)),('rk2',(1.2,.7,.9)),('rk',(.8,1,1.3)),('rk2',(1,1,.8)),('rk',(1.3,.75,1))))]
RR=lambda:rot('x',rg.uniform(0,360))@rot('y',rg.uniform(0,360))@rot('z',rg.uniform(0,360))
sp=np.array([-1.,.6,37.]);R=rot('y',118)@rot('x',-9)@rot('z',38);v=R@np.array([0,0,1])
ship(s,'hull','dark','glow','win','metal',sp,R,1.0,trim='trim',res=.07)
def near(p,r):  # keep the flight path open
    w=np.asarray(p)-sp;t=np.clip(w@v,-60,45);return np.linalg.norm(w-v*t)<r+4.5
for p,r in(((25,-15,33),12.5),((-27,17,58),13),((14,20,75),9),((-12,-17,50),7.5),((-34,-6,82),12),((38,8,95),16),((3,-30,105),17),((10.5,8.5,41),2.6),((-15,5,40),2.9),((-11.5,-8,36),2.0),((8,-6,52),2.4)):
    s.add(P[rg.integers(5)],p,scale=r,R=RR())
for i in range(300):
    z=rg.uniform(20,240);p=np.array([rg.uniform(-1,1)*z*.75,rg.uniform(-1,1)*z*.42,z]);r=min(9,.35+rg.exponential(1.1)*(.5+z*.012))
    if not near(p,r) and np.linalg.norm(p-[0,0,0])>r+16:s.add(P[rg.integers(5)],p,scale=r,R=RR())
for i in range(900):                                          # grit
    z=rg.uniform(9,90);s.add(P[rg.integers(5)] if 0 else TINY,(rg.uniform(-.8,.8)*z,rg.uniform(-.45,.45)*z,z),scale=rg.uniform(.03,.16),R=RR()) if i else globals().__setitem__('TINY',rock(s,'rk2',9,1.0,.4,.6).merge())
# one glancing hit throwing sparks
for i in range(46):
    q=sp+R@np.array([1.6,-.9,-1.5]);d=nz(rg.normal(0,1,3)-v*1.6+R@np.array([1.3,-1.2,0]));a=rg.uniform(.3,4.5);s.cyl(q+d*a,q+d*(a+rg.uniform(.1,.6)),.018,'spark',5)
sun=nz((.86,.34,.42));D=directions();mu=np.clip(D@sun.astype(np.float32),0,1)
q=fbA(D[...,0]*2.2+fbA(D[...,0]*2,D[...,1]*3,D[...,2]*2,4)*1.3,D[...,1]*5,D[...,2]*2.2,6)
E=(np.array([.010,.045,.062])+np.array([.15,.12,.08])*(np.clip(q-.35,0,1)**1.5*2.6)[...,None]*(.25+1.7*mu**3)[...,None]+np.array([1.6,.95,.42])*(mu**14*.40+mu**700*5)[...,None]).astype(np.float32)
def fx(c,d,k):                                                # speed: zoom blur away from the ship plus engine wash
    h,w=c.shape[:2];cx,cy=.53*w,.47*h;Y,X=np.mgrid[0:h,0:w].astype(np.float32);a=np.zeros_like(c);n=12
    for i in range(n):f=1-.030*i/n;a+=cv2.remap(c,(X-cx)*f+cx,(Y-cy)*f+cy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    m=np.clip(np.hypot((X-cx)/w*1.25,(Y-cy)/h)*2.6-.55,0,1)[...,None];return c*(1-m)+a/n*m
shoot(s,opt,N,ex=1.2,bl=.17,vig=.34,con=1.1,sat=1.25,fx=fx,cam=(0,0,0),tgt=(0,.5,37),up=(.20,1,0),fov=38,env=E,sun=sun,sunc=(21,12.5,6),sunr=.02,fog=.0005,fogc=(.93,.92,.90),fogg=.55,fogbox=[-250,-150,-5,250,150,260],clamp=5)
