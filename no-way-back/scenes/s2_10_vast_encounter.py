"""SET 2 / 10. The small ship meets something vast above a sea of cloud. Unnamed and unexplained."""
from _start import *
N="s2_10_vast_encounter";opt=options(N,32);s=Scene();rg=np.random.default_rng(100)
s.mat('hull',(.30,.29,.27),(.46,.44,.40),rough=.5,scale=.9,bump=.02);s.mat('dark',(.04,.04,.05),rough=.5);s.mat('metal',(.5,.48,.45),rough=.35,metal=1);s.mat('trim',(.60,.22,.07),rough=.5)
s.mat('glow',(0,0,0),e=(60,42,20));s.mat('win',(0,0,0),e=(60,42,18));s.mat('hide',(.045,.065,.075),(.11,.14,.145),rough=.42,f0=.06,scale=.018,bump=.05,contrast=2.4,strat=.4);s.mat('rim',(.10,.13,.13),(.20,.22,.20),rough=.4,f0=.06,scale=.03,bump=.05)
s.mat('lit',(0,0,0),e=(26,30,25));s.mat('core',(0,0,0),e=(3.2,5.2,4.8));s.mat('cloud',(.80,.82,.82),(.95,.95,.93),rough=1.,scale=.008,trans=.35)
C0=np.array([-95.,150.,900.])
# a wheel of colossal overlapping plates around an open centre, each plate curved like a blade
def plate(n=56,m=18):
    U,V=np.meshgrid(np.linspace(-1,1,m),np.linspace(0,1,n));R=150+390*V**.92;w=(.235+.05*np.sin(V*3.1))*(1-.62*V**3.2)*R;a=.62*V**1.5
    x=U*w;y=R;z=-90*np.sin(V*2.6)+46*V**2+26*U**2-20*U+5*np.sin(V*46)*(1-U**2)*.55;X=x*np.cos(a)-y*np.sin(a);Y=x*np.sin(a)+y*np.cos(a);P=np.stack([X,Y,z],-1);Q=np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0));Q/=np.linalg.norm(Q,axis=-1,keepdims=True)+1e-9;i=np.arange(n*m).reshape(n,m);q=lambda a,b,c:np.stack([a,b,c],-1).reshape(-1,3);F=np.concatenate([q(i[:-1,:-1],i[1:,:-1],i[:-1,1:]),q(i[1:,:-1],i[1:,1:],i[:-1,1:])])
    o=s.sub();o.mesh(P.reshape(-1,3),F,'hide',Q.reshape(-1,3));o.tube(P[::2,m//2]-[0,0,3],np.linspace(9,2.5,n//2),'rim',10)
    for sgn in(0,-1):o.tube(P[::2,sgn],np.linspace(5,1.5,n//2),'rim',8)
    for k in range(4,n-4,3):
        if rg.random()<.8:ball(o,P[k,m//2+rg.integers(-5,6)]-[0,0,6],rg.uniform(1.0,2.1),'lit',6)
    return o.merge()
PL=[plate() for _ in range(3)];tilt=rot('y',-14)@rot('x',9)
for k in range(13):s.add(PL[k%3],C0,R=tilt@rot('z',k*360/13+6)@rot('y',7),scale=(1 if k%4 else 1.10))
for r,w,m,z in((150,15,'rim',-30),(118,8,'hide',10),(92,5,'rim',45),(60,1.6,'core',95)):
    a=np.linspace(0,2*np.pi,140);s.tube((np.stack([np.cos(a)*r,np.sin(a)*r,0*a+z],1)@tilt.T)+C0,w,m,14,cap=False)
for k in range(40):a=k*2*np.pi/40;s.tube((np.array([[np.cos(a)*150,np.sin(a)*150,-34],[np.cos(a+.12)*118,np.sin(a+.12)*118,8],[np.cos(a+.3)*92,np.sin(a+.3)*92,44],[np.cos(a+.6)*62,np.sin(a+.6)*62,92]])@tilt.T)+C0,[4,2.6,1.8,.8],'rim',7)
# hanging filaments trailing into the cloud
for k in range(34):
    x=rg.uniform(-420,420);y0=-np.sqrt(max(0,1-(x/560)**2))*rg.uniform(330,470);p=C0+tilt@np.array([x,y0*.75,20]);t=np.linspace(0,1,16);s.tube(np.stack([p[0]+30*np.sin(t*3+k)*t,p[1]-t*rg.uniform(90,240),p[2]+rg.uniform(-30,30)*t],1),np.linspace(3.4,.8,16),'hide',7)
# cloud sea
def H(X,Z):o=np.zeros_like(X);w=fbA(X*.0035,o,Z*.0035,3)*2.2;q=fbA(X*.0075+w,o+2,Z*.0095+w,6);r=1-np.abs(2*fbA(X*.012+w,o+6,Z*.012,4)-1);return (-135+150*(q-.42)+34*r-26*np.exp(-((X-10)/60)**2)*(Z<260)).astype(np.float32)
terrain(s,H,-1500,1500,-60,3200,900,1000,'cloud')
# the ship, seen from behind, nose toward it
sp=np.array([13.,-5.5,78.]);v=nz(C0-sp);sd=nz(np.cross([0,1,0],v));R=np.stack([sd,np.cross(v,sd),v],1)@rot('z',-9);ship(s,'hull','dark','glow','win','metal',sp,R,1.0,trim='trim',res=.08)
sn=nz((-.30,.26,1));E,D=sky((.86,.84,.62),(.03,.27,.40),sn,(1.4,1.1,.7),.45,tight=9,fall=3.0,cloud=.45,cloud_col=(.85,.86,.76),cover=.5,seed=11,stretch=2.4)
shoot(s,opt,N,ex=.60,bl=.2,vig=.32,con=1.24,sat=1.35,cam=(6,3.5,0),tgt=(-14,34,300),fov=44,env=E,sun=sn,sunc=(6.6,6.3,5.4),sunr=.03,fog=.00075,fogh=190,fogy=-90,fogbox=[-1800,-260,-80,1800,900,3400],fogc=(.96,.97,.97),fogg=.5,clamp=5)
