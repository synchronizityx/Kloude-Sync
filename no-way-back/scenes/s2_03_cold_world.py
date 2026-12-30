"""SET 2 / 3. A frozen valley with life in it. Quiet and striking."""
from _start import *
N="s2_03_cold_world";opt=options(N,26);s=Scene();rg=np.random.default_rng(44)
C=crew(s,suit=(.46,.20,.12),legs=(.16,.16,.20),pack=(.16,.20,.26))
s.mat('snow',(.80,.84,.92),(.92,.94,.97),rough=.75,scale=1.6,bump=.05);s.mat('ice',(.42,.74,.84),(.72,.90,.94),rough=.22,f0=.045,scale=.35,bump=.06,trans=.5,strat=.4);s.mat('lake',(.05,.13,.19),(.14,.28,.34),rough=.12,f0=.05,scale=.35,bump=.012,contrast=3)
s.mat('rk',(.16,.16,.22),(.34,.32,.40),rough=.8,scale=.12,bump=.10,strat=.5)
s.mat('em',(.88,.12,.05),(.98,.34,.08),rough=.5,scale=4,trans=.45);s.mat('pl',(.46,.10,.34),(.66,.22,.42),rough=.5,scale=4,trans=.45);s.mat('st',(.22,.08,.08),(.36,.16,.12),rough=.6,scale=5);s.mat('bell',(.80,.92,.96),(.95,.80,.88),rough=.3,scale=5,trans=.6);s.mat('gl',(0,0,0),e=(16,10,3));s.mat('frost',(.88,.92,.96),rough=.8)
def H(X,Z):
    o=np.zeros_like(X);d=np.abs(X+2-.10*(Z-20)+7*np.sin(Z*.045));v=np.clip(d-9,0,None);w=(fbA(X*.03,o,Z*.03,5)-.5)
    return (v*.10+v**2*.0075+w*np.clip(v*.6,0,16)+(fbA(X*.25,o+3,Z*.25,4)-.5)*.7*np.clip(v*.4+.25,0,1)-.30+.14*np.sin(X*1.1+Z*.35+3*fbA(X*.2,o,Z*.2,3))*np.clip(v*.3,0,1)).astype(np.float32)
terrain(s,H,-75,75,-6,190,760,860,'snow',pick=lambda x,y,z,n:((n<.62).astype(int),['snow','rk']))
s.quad((-90,-.12,-10),(-90,-.12,200),(90,-.12,200),(90,-.12,-10),'lake')
# wind-grown ice fins, thin and curved like sails
def fin(h,w,cur,tw):
    n,m=26,14;U,V=np.meshgrid(np.linspace(-1,1,m),np.linspace(0,1,n));ww=w*(1-V)**.55*(1+.25*np.sin(V*9))+.02;X=U*ww+cur*h*V**2;Y=V*h*(1-.16*U**2)-.4;Z=.30*w*U**2+tw*V*U*w;P=np.stack([X,Y,Z],-1);Nn=np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0));Nn/=np.linalg.norm(Nn,axis=-1,keepdims=True)+1e-9;i=np.arange(n*m).reshape(n,m);q=lambda a,b,c:np.stack([a,b,c],-1).reshape(-1,3);F=np.concatenate([q(i[:-1,:-1],i[1:,:-1],i[:-1,1:]),q(i[1:,:-1],i[1:,1:],i[:-1,1:])]);o=s.sub();o.mesh(P.reshape(-1,3),F,'ice',Nn.reshape(-1,3));return o
FI=[fin(1,.28,.30,.3),fin(1,.20,.42,-.4),fin(1,.34,.22,.2)]
for x,z,h,y in((-9.5,20,8.5,18),(-11.8,22,6,30),(-8.2,23.5,4.5,-5),(12.5,30,11,160),(15.5,33,8,150),(10.5,34,5.5,170),(-17,44,15,20),(-22,48,11,35),(17,58,17,165),(23,63,13,150),(-20,80,20,10),(12,92,20,170),(-9,108,16,25),(24,120,26,160),(-34,118,26,15)):
    for k in range(3):s.add(FI[rg.integers(3)],(x+rg.uniform(-1.2,1.2)*k,at(H,x,z),z+k*.8),y+rg.uniform(-14,14),h*(1-.22*k))
# red frost-ferns and glass bells
fr=[frond(s,m,'st',rg,L=1.0,pairs=12,lw=.030,ll=.24,lift=1.25,droop=.7) for m in('em','pl','em')]
def fern(k):
    o=s.sub()
    for i in range(7):o.add(fr[k],yaw=i*137.5,scale=rg.uniform(.7,1.1))
    return o.merge()
FE=[fern(0),fern(1),fern(2)]
def bells(n,h):
    o=s.sub()
    for i in range(n):
        a=rg.uniform(0,360);q=np.radians(a);l=rg.uniform(.6,1)*h;t=np.linspace(0,1,12);P=np.stack([np.cos(q)*(.25*t+.35*np.clip(t-.7,0,1)*2)*l,l*(np.sin(t*2.15)/.9),np.sin(q)*(.25*t+.35*np.clip(t-.7,0,1)*2)*l],1);o.tube(P,np.linspace(.014,.006,12),'st',6)
        r=rg.uniform(.055,.10)*h**.5;o.lathe([(.01,0),(r*.5,-r*.25),(r*.85,-r*.9),(r,-r*1.7),(r*1.25,-r*2.1)],P[-1],'bell',18);ball(o,P[-1]-[0,r*1.2,0],r*.26,'gl',8)
    return o.merge()
BE=[bells(6,1.),bells(8,1.3),bells(5,.7)]
Q=[];B=[]
while len(Q)<520:
    x=rg.uniform(-26,26);z=rg.uniform(3,75);y=at(H,x,z)
    if -.02<y<2.6 and fb(x*.14+4,1.,z*.14,3)>.51:Q.append((x,z))
while len(B)<150:
    x=rg.uniform(-18,18);z=rg.uniform(3.2,48);y=at(H,x,z)
    if -.1<y<1.4 and fb(x*.2+14,1.,z*.2,3)>.52:B.append((x,z))
scatter(s,FE,H,Q,rg,(.45,1.25));scatter(s,BE,H,B,rg,(.7,1.4))
for x,z,p,k in((-2.7,3.9,BE[1],1.0),(-3.4,4.5,FE[0],1.1),(-2.2,4.6,FE[1],.8),(3.1,4.6,FE[2],1.2),(3.7,5.4,BE[0],1.0)):s.add(p,(x,at(H,x,z)-.02,z),rg.uniform(0,360),k)
for i in range(700):z=rg.uniform(3,40);ball(s,(rg.uniform(-.7,.7)*z,rg.uniform(0,9),z),rg.uniform(.004,.012)*(1+z*.05),'frost',6)
W=lambda x,z,yaw,**k:human(s,'top',(x,max(-.12,at(H,x,z))-.01,z),yaw,outfit=C,suit=True,pack=True,res=.012,**k)
W(1.0,12.6,8,lf=(.12,0,.06),rf=(-.12,0,-.04),look=(-.2,.35,1));W(.05,13.3,-20,pelvis=(0,.55,-.12),chest=(0,.92,.04),lf=(.14,0,.24),rf=(-.13,0,-.36),rkp=(0,-1,.7),lh=(.10,.35,.45),rh=(-.14,.66,.40),look=(0,-.35,1))
sn=(-.36,.13,1);E,D=sky((.98,.66,.58),(.16,.27,.46),sn,(1.5,.75,.42),.34,tight=18,fall=5.2,cloud=.5,cloud_col=(.9,.55,.60),cover=.50,seed=5,stretch=2.6);E=disc(E,D,(.26,.30,1),.055,(.85,.88,.95),light=(-.75,-.35,-.25),haze=.6,seed=2)
shoot(s,opt,N,ex=.95,bl=.17,vig=.22,con=1.12,sat=1.12,cam=(.7,1.75,.4),tgt=(-.2,2.75,14),fov=47,env=E,sun=sn,sunc=(8.5,4.9,3.1),sunr=.015,fog=.0045,fogh=16,fogc=(.94,.95,.97),fogg=.55,fogbox=[-200,-1,-8,200,90,400],clamp=5,depth=6)
