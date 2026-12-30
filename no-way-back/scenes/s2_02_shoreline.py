"""SET 2 / 2. Bright, strange shallow sea with flowering growth; explorers small in frame."""
from _start import *
N="s2_02_shoreline";opt=options(N,22);s=Scene();rg=np.random.default_rng(12)
C=crew(s,suit=(.80,.76,.66),legs=(.30,.34,.40),pack=(.85,.35,.12))
s.mat('sand',(.80,.42,.36),(.90,.60,.50),rough=.9,scale=.8,bump=.05);s.mat('wet',(.60,.34,.36),(.76,.50,.48),rough=.45,scale=.8,bump=.04);s.mat('bed',(.80,.70,.62),(.95,.88,.74),rough=.9,scale=.35,bump=.06);s.mat('reef',(.50,.20,.52),(.85,.42,.55),rough=.8,scale=.7,bump=.14,contrast=2.4)
s.mat('water',(.16,.74,.70),f0=.02,trans=-.62,scale=1.1,bump=.030);s.mat('stone',(.80,.74,.70),(.95,.90,.84),rough=.8,scale=.5,bump=.10,strat=.5)
s.mat('pad',(.90,.62,.16),(.98,.80,.34),rough=.45,scale=.8,trans=.42);s.mat('pad2',(.86,.26,.42),(.96,.46,.50),rough=.45,scale=.8,trans=.42);s.mat('stalk',(.62,.70,.50),(.80,.84,.62),rough=.6,scale=2)
for n,c in dict(q1=(.95,.88,.95),q2=(.96,.50,.62),q3=(.55,.42,.92),q4=(.98,.82,.36)).items():s.mat(n,c,rough=.5,trans=.45)
s.mat('core',(.98,.60,.10));s.mat('grass',(.42,.62,.48),(.62,.76,.50),rough=.6,scale=1,trans=.4)
def H(X,Z):
    o=np.zeros_like(X);sh=X*.62-Z*.30+9.5+6*(fbA(X*.035,o,Z*.035,3)-.5)*2   # + = land (image left foreground)
    y=np.where(sh>0,.9*np.tanh(sh*.10)*1.6,np.maximum(-2.6,sh*.085))
    bar=np.exp(-((Z-46-6*np.sin(X*.07))/5.5)**2)*2.0+np.exp(-((Z-88-9*np.sin(X*.04+1))/8)**2)*2.7
    pools=np.clip(fbA(X*.13,o,Z*.13,3)-.55,0,1)*3.4
    return (y+bar*(sh<=0)-pools*(sh<2)+(fbA(X*.5,o,Z*.5,4)-.5)*.35).astype(np.float32)
def pk(x,y,z,n):
    l=np.where(y>.30,0,np.where(y>-.10,1,2));f=fbA((x*.22).astype(np.float32),(z*0).astype(np.float32),(z*.22).astype(np.float32),4);return np.where((y<-.35)&(f>.56),3,l),['sand','wet','bed','reef']
terrain(s,H,-150,120,-6,260,900,880,'bed',pick=pk)
s.quad((-900,0,-60),(-900,0,1600),(900,0,1600),(900,0,-60),'water');s.quad((-900,-2.6,255),(-900,-2.6,1600),(900,-2.6,1600),(900,-2.6,255),'bed')
# parasol growths: broad cupped discs on slim stalks, standing in the sea
def parasol(m,h,R,lob):
    o=s.sub();t=np.linspace(0,1,14);o.tube(np.stack([.10*h*np.sin(t*2.4),h*t,.05*h*t**2],1),np.linspace(.075,.032,14)*h**.7,'stalk',12);c=np.array([.10*h*np.sin(2.4),h,.05*h])
    a=np.linspace(0,2*np.pi,72,endpoint=False);rr=np.linspace(0,1,14);V=np.concatenate([np.stack([np.cos(a)*R*q*(1+.10*q*np.sin(lob*a)),R*(.34*q**2.2-.10*np.sin(np.pi*q))+.035*R*q*np.sin(a*lob*3),np.sin(a)*R*q*(1+.10*q*np.sin(lob*a))],1) for q in rr]);i=np.arange(len(V)).reshape(14,72);j=np.roll(i,-1,1);q=lambda a,b,c:np.stack([a,b,c],-1).reshape(-1,3);F=np.concatenate([q(i[:-1],i[1:],j[:-1]),q(j[:-1],i[1:],j[1:])]);e=V[F];fn=np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]);Nn=np.zeros_like(V)
    for k in range(3):np.add.at(Nn,F[:,k],fn)
    o.mesh(V+c,F,m,Nn/(np.linalg.norm(Nn,axis=1,keepdims=True)+1e-9))
    for k in range(9):
        a0=k*40;q=np.radians(a0);b=c+[np.cos(q)*R*.97,R*.26,np.sin(q)*R*.97];o.tube([b,b-[0,.3*R,0],b-[.02,.62*R,.02]],.012*R,m,5)
    return o.merge()
PP=[parasol('pad',5.5,2.6,5),parasol('pad2',4.2,2.0,6),parasol('pad',7.5,3.3,7),parasol('pad2',6.4,2.7,4)]
for x,z,k,c in((-9,24,1.,0),(-13.5,27,1.05,3),(-6.2,29,.8,1),(-22,38,1.5,2),(-17,43,1.2,1),(-31,50,1.7,0),(5,55,1.3,3),(-2,62,1.6,2),(14,72,1.7,0),(-46,75,2.2,2),(-34,82,1.9,3),(-12,92,2.2,0),(24,104,2.3,2),(-60,120,3.0,3),(2,130,2.8,2),(45,140,3.0,0),(-28,150,3.2,1)):s.add(PP[c],(x,at(H,x,z)-.1,z),rg.uniform(0,360),k)
# shore flowers and reeds
fl=[bloom_plant(s,'stalk',p,'core',rg,h=h,R=r,petals=n,layers=2,cup=q) for p,h,r,n,q in(('q1',.8,.22,7,.5),('q2',.55,.17,6,.6),('q3',1.0,.24,5,.8),('q4',.4,.13,8,.4))];gr=[rosette(s,'grass',rg,16,.75,.035,lift=1.35,droop=.35) for _ in range(3)]
Q=[];G=[]
while len(Q)<620:
    x=rg.uniform(-60,34);z=rg.uniform(3,100);y=at(H,x,z)
    if .02<y<1.25 and fb(x*.16,2.,z*.16,3)>.50 and not(abs(x-3.2)<2.6 and z<18):Q.append((x,z))
while len(G)<520:
    x=rg.uniform(-60,34);z=rg.uniform(3,100);y=at(H,x,z)
    if -.12<y<.9 and fb(x*.2+9,2.,z*.2,3)>.52:G.append((x,z))
scatter(s,fl,H,Q,rg,(.8,1.9));scatter(s,gr,H,G,rg,(.7,1.5))
# pierced sea stacks far out
def stack(X,Y,Z):
    f=lambda v,g:(v*g).astype(np.float32);d=np.minimum(np.hypot(X+9,Z)-(6.5-.10*Y),np.hypot(X-10,Z)-(5-.05*Y));d=np.minimum(d,np.maximum(np.abs(Y-19+.03*X**2*.5)-3.2,np.hypot(X/3.4,Z)-4.4));d=np.maximum(d,Y-25);return d+(fbA(f(X,.18),f(Y,.35),f(Z,.18),4)-.5)*5
o=s.sub();o.sdf(stack,(-22,-4,-12),(22,30,12),.45,'stone')
for x,z,k,y in((-66,205,1.5,10),(38,238,1.15,-30),(-14,250,.8,60)):s.add(o,(x,-1,z),y,k)
W=lambda x,z,yaw,**k:human(s,'top',(x,at(H,x,z)-.03,z),yaw,outfit=C,pack=True,res=.014,**k)
W(2.6,14.6,-18,lh=(.45,1.55,.28),le=(1,-.3,0),lf=(.12,0,.10),look=(-.1,.35,1));W(3.7,14.0,-26,lf=(.13,0,.22),rf=(-.12,0,-.2),look=(0,.25,1));W(-.6,17.2,30,pelvis=(0,.62,-.2),chest=(0,.92,.10),head=(0,1.14,.26),look=(0,-.7,1),lf=(.15,0,.16),rf=(-.14,0,-.05),lh=(.12,.42,.48),rh=(-.12,.55,.42))
sn=(-.50,.62,.55);E,D=sky((.98,.86,.72),(.10,.50,.70),sn,(1.2,1.0,.7),.22,fall=3.2,cloud=.55,cloud_col=(1.05,.92,.92),cover=.52,seed=2)
E=disc(E,D,(-.18,.33,1),.115,(.75,.62,.80),light=(-.8,.35,-.35),haze=.80,seed=4);E=disc(E,D,(.20,.245,1),.034,(.95,.80,.62),light=(-.8,.35,-.35),haze=.72,seed=8)
shoot(s,opt,N,ex=.50,bl=.13,vig=.15,con=1.16,sat=1.25,cam=(3.0,4.8,1.2),tgt=(-3.0,3.9,24),fov=46,env=E,sun=sn,sunc=(11,9.8,8),sunr=.01,fog=.0004,fogc=(.95,.97,.98),fogg=.4,fogh=60,fogbox=[-600,-1,-10,600,200,900],clamp=5,depth=8)
