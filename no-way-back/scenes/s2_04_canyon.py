"""SET 2 / 4. Dry canyon in strong colour, hardy blooms in the rock, crew crossing a natural bridge."""
from _start import *
N="s2_04_canyon";opt=options(N,22);s=Scene();rg=np.random.default_rng(9)
C=crew(s,suit=(.82,.74,.58),legs=(.20,.26,.32),pack=(.10,.36,.44))
s.mat('ra',(.62,.13,.05),(.80,.30,.10),rough=.85,scale=.5,bump=.10,contrast=2,strat=2);s.mat('rb',(.80,.44,.18),(.90,.62,.32),rough=.85,scale=.18,bump=.08,strat=.75);s.mat('rc',(.42,.10,.20),(.60,.20,.26),rough=.85,scale=.16,bump=.10,strat=.75);s.mat('rd',(.86,.80,.70),(.70,.52,.44),rough=.85,scale=.2,bump=.08,strat=.8)
s.mat('st',(.34,.42,.28),(.50,.55,.36),rough=.6,scale=4);s.mat('ag',(.22,.46,.44),(.42,.62,.52),rough=.5,scale=3,trans=.25);s.mat('core',(.98,.85,.3))
for n,c in dict(p1=(.52,.22,.86),p2=(.98,.82,.18),p3=(.95,.30,.55),p4=(.90,.92,.98)).items():s.mat(n,c,rough=.5,trans=.4)
cx=lambda z:5.5*np.sin(z*.055)+2.5*np.sin(z*.13+1)
def land(X,Y,Z):
    f=lambda v,g,a=0:(v*g+a).astype(np.float32);w=(fbA(f(X,.05),f(Y,.03),f(Z,.05),4)-.5)*13;led=1.6*np.sin(Y*.55+2.5*fbA(f(X,.04),f(Y,0),f(Z,.04),2))+.8*np.sin(Y*1.45)
    half=6.0+.30*np.clip(Y,0,60)+.045*np.clip(Z-20,0,200);wall=half-np.abs(X-cx(Z)-w*.6)+led*.8                              # >0 in open air
    top=Y-(40+9*(fbA(f(X,.02),f(Y,0),f(Z,.02),3)-.5)*2+.12*np.clip(Z-60,0,200));fl=Y-(-1+2.2*(fbA(f(X,.12),f(Y,0),f(Z,.12),4)-.3))
    d=np.maximum(np.minimum(wall,fl),top)
    a=17.5+1.6*np.sin(X*.16+.7)-.016*(X-1)**2*0;th=2.1+.022*(X-1)**2;br=np.maximum(np.abs(Y-(a-th*.5))-th*.5,np.abs(Z-37-.12*X)-(2.0+.012*(X-1)**2))          # the bridge
    d=np.minimum(d,br+(fbA(f(X,.35),f(Y,.6),f(Z,.35),4)-.5)*1.5);return d+(fbA(f(X,.30),f(Y,.75),f(Z,.30),4)-.5)*1.5
res=.42 if opt.scale>.5 else .62
o=s.sub();lo,hi=(-44,-3,4),(44,58,150);o.sdf(land,lo,hi,res,'ra')
T=np.concatenate(o.t);Nn=np.concatenate(o.n);yc=T.reshape(-1,3,3).mean(1);s.add(o)
s.quad((-400,-3,-60),(-400,-3,600),(400,-3,600),(400,-3,-60),'ra')
# distant mesas through the slot
for x,z,w,h in((-30,230,26,62),(38,300,34,78),(4,380,30,70),(-70,330,40,88)):s.add(rock(s,'ra',x,1.,.09,.35,0,(1,1.3,1)),(x,h*.30,z),scale=(w,h*.55,w))
fl=[bloom_plant(s,'st',p,'core',rg,h=h,R=r,petals=n,layers=2,cup=q,bend=.35) for p,h,r,n,q in(('p1',.8,.28,6,.7),('p2',.5,.20,8,.4),('p3',.65,.24,7,.6),('p4',1.0,.26,5,.8),('p1',.45,.18,6,.5))];ag=[rosette(s,'ag',rg,18,.75,.08,lift=1.15,droop=.18,tip=1.2) for _ in range(3)]
# seat plants on ledges by sampling mesh faces that point up or outward
nrm=Nn.reshape(-1,3,3).mean(1);cand=np.where((yc[:,2]>6)&(yc[:,2]<75)&(yc[:,1]>-1)&(yc[:,1]<34)&(nrm[:,1]>.45))[0];rg.shuffle(cand);cl=fbA((yc[cand,0]*.16).astype(np.float32),(yc[cand,1]*.16).astype(np.float32),(yc[cand,2]*.16).astype(np.float32),3);cand=cand[cl>.47][:3200]
for i in cand:
    p=yc[i]-[0,.05,0];z=p[2];c=rg.random()
    for _ in range(1 if c<.4 else 2):s.add(ag[rg.integers(3)] if c<.32 else fl[rg.integers(5)],p+[rg.uniform(-.3,.3),0,rg.uniform(-.3,.3)],scale=rg.uniform(.9,2.0)*(1+z*.007),R=rot('y',rg.uniform(0,360))@rot('x',rg.uniform(-14,14)))
Ys=np.arange(27,9,-.03,dtype=np.float32)
def top(x,z):d=land(np.full_like(Ys,x),Ys,np.full_like(Ys,z));return float(Ys[np.argmax(d<0)])
def walker(x,yaw,**k):z=36.2+.12*x;human(s,'top',(x,top(x,z)-.05,z),yaw,outfit=C,pack=True,res=.022,scale=1.0,**k)
walker(3.6,-96,lf=(.12,0,.27),rf=(-.12,.02,-.25),lh=(.25,.95,-.15),rh=(-.25,.95,.2));walker(1.3,-92,lf=(.12,0,-.22),rf=(-.12,0,.26),rh=(-.45,1.62,.30),re=(-1,-.3,0),look=(-.4,.2,1));walker(-1.4,-98,lf=(.12,0,.24),rf=(-.12,0,-.24),look=(0,.3,1));walker(7.4,-95,lf=(.12,0,.2),rf=(-.12,0,-.22),lh=(.3,1.0,.1))
sn=(-.52,.80,.22);E,D=sky((.62,.88,.80),(.03,.30,.46),sn,(1.1,1.0,.8),.2,fall=2.6,cloud=.75,cloud_col=(1.1,1.02,.92),cover=.50,seed=7,stretch=1.2)
shoot(s,opt,N,ex=.56,bl=.12,vig=.20,con=1.13,sat=1.16,cam=(1.2,9.6,14.0),tgt=(.6,15.9,37),fov=47,env=E,sun=sn,sunc=(16,13.6,10),sunr=.006,fog=.0012,fogc=(.97,.95,.92),fogg=.3,fogbox=[-300,-4,-20,300,80,500],clamp=5)
