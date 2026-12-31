"""GAME SET / 6. A green valley landing: ship down by the river, a world worth staying on. World design is provisional."""
from _start import *
N="g06_valley";opt=options(N,24);s=Scene();rg=np.random.default_rng(106)
metals(s);lights(s,engine=(1.2,1.6,2));C=crew(s,suit=(.50,.42,.28),legs=(.16,.17,.17),pack=(.62,.24,.08))
s.mat('grass',(.13,.24,.05),(.30,.40,.10),rough=.95,scale=.45,bump=.10,contrast=1.8);s.mat('cliff',(.36,.23,.15),(.62,.46,.32),rough=.88,scale=.28,bump=.13,strat=.75,contrast=2);s.mat('bed',(.42,.38,.28),(.66,.60,.46),rough=.9,scale=.6);s.mat('water',(.20,.72,.70),f0=.02,trans=-.45,scale=1.3,bump=.035);s.mat('hill',(.18,.28,.15),(.38,.44,.26),rough=.95,scale=.04,bump=.06)
s.mat('bark',(.17,.11,.08),(.36,.25,.17),rough=.85,scale=1.4,bump=.14,strat=.5);s.mat('cap',(.06,.38,.34),(.22,.62,.44),rough=.4,scale=.35,trans=.45);s.mat('wis',(.46,.28,.66),(.68,.48,.84),rough=.7,scale=1.2,trans=.4);s.mat('cor',(.82,.28,.16),(.94,.48,.26),rough=.7,scale=1.2,trans=.4)
for n,a,b in(('l1',(.08,.30,.10),(.24,.48,.12)),('l2',(.05,.28,.24),(.14,.46,.34)),('l3',(.36,.46,.10),(.55,.62,.18))):s.mat(n,a,b,rough=.5,scale=2,trans=.42)
s.mat('st',(.20,.24,.10));s.mat('core',(.95,.8,.3))
for n,c in dict(p1=(.98,.96,.90),p2=(.95,.45,.20),p3=(.60,.42,.90)).items():s.mat(n,c,rough=.5,trans=.45)
rv=lambda Z:-13-.05*Z+15*np.sin(Z*.026+.4)
def H(X,Z):
    o=np.zeros_like(X);d=np.abs(X-rv(Z))-(5.5+.03*Z);bank=np.clip(d,0,None);n=fbA(X*.03,o,Z*.03,4)-.5;st=np.clip((fbA(X*.025+4,o,Z*.025,3)-.47)*18,0,1)*5.5*np.clip((np.hypot(X-9,Z-26)-17)/10,0,1)*np.clip(bank*.2,0,1)
    y=np.where(d<0,np.maximum(-2.4,d*.55),1.35*np.tanh(bank*.55)+bank*.035)+n*4*np.clip(bank*.10,0,1)*np.clip((np.hypot(X-9,Z-26)-9)/14,0,1)+st+(fbA(X*.5,o,Z*.5,3)-.5)*.22
    return (y+np.clip(Z-170,0,None)*.30*np.clip(fbA(X*.008+2,o,Z*.008,5)-.34,0,1)*2.6).astype(np.float32)
pk=lambda x,y,z,n:(np.where(y<.12,2,np.where(n<.80,1,0)),['grass','cliff','bed']);terrain(s,H,-110,95,-5,175,1050,920,'grass',pick=pk);terrain(s,H,-420,420,174,760,420,320,'hill');s.quad((-200,0,-20),(-200,0,420),(200,0,420),(200,0,-20),'water')
# broad-canopied giants with ribbed translucent fans
def fan(R,lob):
    a=np.linspace(0,2*np.pi,64,endpoint=False);rr=np.linspace(0,1,12);V=np.concatenate([np.stack([np.cos(a)*R*q*(1+.13*q*np.sin(lob*a)),R*(.24*q**1.5-.16*q**4)+.03*R*q*np.sin(a*lob*4),np.sin(a)*R*q*(1+.13*q*np.sin(lob*a))],1) for q in rr]);i=np.arange(len(V)).reshape(12,64);j=np.roll(i,-1,1);q=lambda a,b,c:np.stack([a,b,c],-1).reshape(-1,3);F=np.concatenate([q(i[:-1],i[1:],j[:-1]),q(j[:-1],i[1:],j[1:])]);e=V[F];fn=np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]);M=np.zeros_like(V);[np.add.at(M,F[:,k],fn) for k in range(3)];o=s.sub();o.mesh(V,F,'cap',M/(np.linalg.norm(M,axis=1,keepdims=True)+1e-9));[o.tube([(0,-.02*R,0),(np.cos(t)*R*.5,.07*R,np.sin(t)*R*.5),(np.cos(t)*R*.95,.075*R,np.sin(t)*R*.95)],[.022*R,.013*R,.004*R],'bark',6) for t in np.arange(0,6.28,.52)];return o.merge()
FN=[fan(1,5),fan(1,7)]
def giant(x,z,h):
    y=at(H,x,z)-.4;p=rg.uniform(0,6)
    for k in range(5):a=p+k*1.257;t=np.linspace(0,1,20);s.tube(np.stack([x+np.cos(a+t*2)*h*(.055+.13*np.exp(-t*9)),y+t*h*.82,z+np.sin(a+t*2)*h*(.055+.13*np.exp(-t*9))],1),h*(.052-.022*t),'bark',10)
    for k in range(6):
        a=p+k*1.05;r=h*(.16+.26*(k>0));q=np.array([x+np.cos(a)*r*(k>0),y+h*(1.0-.05*k),z+np.sin(a)*r*(k>0)]);s.tube([(x,y+h*.72,z),(x+(q[0]-x)*.5,y+h*.86,z+(q[2]-z)*.5),q],[h*.034,h*.022,h*.014],'bark',8);s.add(FN[k%2],q,scale=h*(.44 if k==0 else rg.uniform(.24,.36)),R=rot('y',rg.uniform(0,360))@rot('x',rg.uniform(-9,9)))
for x,z,h in((27,58,27),(41,82,21),(-52,88,24),(14,108,25),(58,118,30),(-78,132,30),(-30,150,26)):giant(x,z,h)
def weeper(m,n=230):                                          # hanging blossom trees
    o=s.sub();q=np.random.default_rng(len(m)*7+n)
    for k in range(6):a=k*1.05;t=np.linspace(0,1,9);o.tube(np.stack([np.cos(a)*.42*t**1.4,.62*t+.10*np.sin(t*3),np.sin(a)*.42*t**1.4],1),.045*(1-.75*t),'bark',7)
    for k in range(n):
        a=q.uniform(0,6.28);r=.50*np.sqrt(q.random());y=.80-.35*r*r/.25*.5+q.normal(0,.03);L=q.uniform(.16,.44);t=np.linspace(0,1,5);P=np.stack([np.cos(a)*(r+.05*t),y-L*t**1.3+.03*np.sin(t*3),np.sin(a)*(r+.05*t)],1);o.tube(P,[.018,.030,.027,.018,.004],m,5,cap=False)
    return o.merge()
WP=[weeper('wis'),weeper('cor',200)]
for x,z,h,k in((33,34,10,0),(39,41,13,0),(25,47,8,1),(-39,44,11,0),(-46,55,12,1),(8,72,10,0),(-20,86,11,0),(20,88,9,1),(47,60,11,0),(-60,75,12,0),(-6,118,11,0),(36,110,12,1),(3.5,52,6,1)):s.add(WP[k],(x,at(H,x,z)-.2,z),rg.uniform(0,360),h)
# round shrubs, ferns, grass, flowers
def bush(m):
    o=s.sub()
    for i in range(150):d=nz(rg.normal(0,1,3)+[0,.5,0]);leaf(o,m,.34,.10,.4,.5,n=4,base=d*[.6,.45,.6],yaw=np.degrees(np.arctan2(d[0],d[2])))
    return o.merge()
BS=[bush(m) for m in('l1','l2','l3')];FR=[rosette(s,m,rg,12,.9,.09,lift=1.2,droop=.6) for m in('l1','l2','cor')];GR=[]
for m in('l3','l1','l3'):
    o=s.sub();[leaf(o,m,rg.uniform(.16,.36),.012,.4,rg.uniform(1.1,1.5),n=4,yaw=rg.uniform(0,360),base=(rg.uniform(-.2,.2),0,rg.uniform(-.2,.2))) for _ in range(20)];GR.append(o.merge())
FL=[bloom_plant(s,'st',p,'core',rg,h=h,R=r,petals=n,cup=.5) for p,h,r,n in(('p1',.30,.07,6),('p2',.45,.10,6),('p3',.55,.11,5))]
def sc(n,x0,x1,z0,z1,lo,hi,clear=0):
    o=[]
    while len(o)<n:
        x=rg.uniform(x0,x1);z=z0+(z1-z0)*rg.random()**1.5
        if lo<at(H,x,z)<hi and np.hypot(x-8.5,z-25)>clear:o.append((x,z))
    return o
scatter(s,BS,H,sc(420,-85,80,14,160,.8,14,14),rg,(1.0,3.6));scatter(s,FR,H,sc(260,-30,34,3,70,.3,9,10),rg,(.6,1.6));scatter(s,GR,H,sc(5200,-24,30,1.5,42,.25,8,6),rg,(.7,1.5));scatter(s,FL,H,sc(700,-24,30,2,48,.3,8,7),rg,(.8,1.5))
# rock arches downstream
def arch(X,Y,Z):
    f=lambda v,g:(v*g).astype(np.float32);d=np.minimum(np.abs(np.sqrt((X/1.35)**2+(Y+2)**2)-13)-2.7,np.abs(np.sqrt(((X-17)/1.1)**2+(Y+3)**2)-8)-2.1);return np.maximum(d,np.abs(Z)-3.2-.8*np.sin(X*.3))+(fbA(f(X,.22),f(Y,.4),f(Z,.22),4)-.5)*3.4
o=s.sub();o.sdf(arch,(-24,-6,-7),(32,18,7),.5,'cliff');s.add(o,(-30,at(H,-30,128)-.5,128),-18,1.5);s.add(o,(26,at(H,26,170)-1,170),24,1.2)
sx,sz=11.6,24.5;sy=max(at(H,sx+a,sz+b) for a in(-3,0,3) for b in(-4,0,4));hauler(s,(sx,sy+2.80,sz),rot('y',-122),1.0,gear=True,ramp=True)
W=lambda x,z,yaw,**k:human(s,'top',(x,at(H,x,z)-.02,z),yaw,outfit=C,pack=True,res=.012,**k);W(4.4,13.6,-24,look=(0,.25,1),lf=(.12,0,.1));W(5.6,14.3,-34,lh=(.40,1.60,.30),le=(1,-.2,0),look=(0,.2,1))
sn=(-.52,.50,.60);E,D=sky((1.0,.90,.70),(.16,.42,.62),sn,(1.3,1.05,.7),.30,fall=3.0,cloud=.85,cloud_col=(1.1,1.0,.92),cover=.47,seed=6,stretch=1.4);E=disc(E,D,(-.16,.36,1),.052,(.75,.76,.78),light=(-.8,.3,-.3),haze=.80,seed=3);E=disc(E,D,(-.05,.44,1),.024,(.80,.74,.70),light=(-.8,.3,-.3),haze=.80,seed=9)
shoot(s,opt,N,ex=.60,bl=.13,vig=.20,con=1.14,sat=1.14,paintv=.52,cam=(1.4,5.2,-2.2),tgt=(-1.6,5.4,30),fov=52,env=E,sun=sn,sunc=(12,10,7),sunr=.01,fog=.0014,fogh=40,fogc=(.96,.97,.97),fogg=.45,fogbox=[-400,-5,-10,400,120,800],clamp=5,depth=7)
