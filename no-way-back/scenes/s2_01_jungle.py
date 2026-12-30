"""SET 2 / 1. Flourishing alien jungle in daylight; a small crew moves through it with curiosity."""
from _start import *
N="s2_01_jungle";opt=options(N,26);s=Scene();rg=np.random.default_rng(31)
C=crew(s,suit=(.62,.52,.36),legs=(.24,.22,.20),pack=(.72,.26,.08))
L=[('lf1',(.05,.34,.22),(.12,.52,.26)),('lf2',(.22,.46,.05),(.42,.62,.10)),('lf3',(.02,.24,.30),(.06,.40,.42)),('lf4',(.36,.10,.30),(.52,.20,.40))]
for n,a,b in L:s.mat(n,a,b,rough=.42,f0=.045,scale=2.5,trans=.42)
s.mat('stem',(.16,.20,.08),(.28,.30,.12),rough=.7,scale=5,bump=.06);s.mat('bark',(.20,.12,.14),(.38,.25,.24),rough=.8,scale=2.2,bump=.14,strat=.5);s.mat('moss',(.07,.17,.05),(.20,.28,.07),rough=.95,scale=3,bump=.16);s.mat('soil',(.12,.08,.06),(.26,.18,.12),rough=.95,scale=2,bump=.14)
for n,c in dict(p1=(.92,.36,.06),p2=(.90,.14,.32),p3=(.96,.78,.22),p4=(.56,.40,.90)).items():s.mat(n,c,tuple(min(1,1.1*v) for v in c),rough=.5,scale=4,trans=.45)
s.mat('core',(.95,.85,.45),rough=.5);s.mat('cap',(.80,.30,.16),(.95,.55,.25),rough=.4,scale=3,trans=.3)
path=lambda z:.9*np.sin(z*.22+.3)
def H(X,Z):
    o=np.zeros_like(X);d=np.abs(X-path(Z));return (fbA(X*.25,o,Z*.25,4)-.5)*.9+np.clip(d-1.0,0,6)*.22+(fbA(X*1.4,o,Z*1.4,3)-.5)*.16
terrain(s,H,-22,22,-3,46,440,480,'moss',pick=lambda x,y,z,n:((np.abs(x-path(z))+.5*np.sin(z*3)<.95).astype(int),['moss','soil']))
# prototypes
fr=[frond(s,m,'stem',rg,L=q,pairs=16,lw=.055*q/2,ll=.32*q,lift=1.25,droop=.62) for m,q in(('lf1',2.4),('lf3',3.0),('lf2',2.0))]
def fern(k,n):
    o=s.sub()
    for i in range(n):o.add(fr[k],yaw=i*137.5,scale=rg.uniform(.75,1.1))
    return o.merge()
ferns=[fern(0,7),fern(1,7),fern(2,8)]
big=[rosette(s,'lf1',rg,9,1.9,.36,lift=1.15,droop=.75,shape=.8),rosette(s,'lf3',rg,10,1.6,.24,lift=1.2,droop=.7,wave=.10),rosette(s,'lf4',rg,8,1.5,.40,lift=.95,droop=.6,shape=.9)]
low=[rosette(s,'lf2',rg,12,.55,.07,lift=1.2),rosette(s,'lf1',rg,9,.45,.11,lift=.8),rosette(s,'lf4',rg,9,.40,.10,lift=.7)]
fl=[bloom_plant(s,'stem',p,'core',rg,h=h,R=r,petals=k,layers=2,cup=q) for p,h,r,k,q in(('p1',1.1,.26,7,.5),('p2',.8,.20,6,.6),('p3',.6,.15,8,.4),('p4',1.5,.30,5,.8),('p1',.45,.13,6,.5))]
def shelf():                                                   # stacked spiral cups climbing trunks
    o=s.sub()
    for i in range(9):
        a=i*50;q=np.radians(a);r=.34-.02*i;o.lathe([(0,-.05),(r*.35,-.05),(r,.06),(r*.97,.075),(r*.3,-.02),(0,-.02)],(np.cos(q)*.50,i*.30,np.sin(q)*.50),'cap',20)
    return o.merge()
sh=shelf()
# trunks: twisting, multi-strand
def trunk(x,z,h,r,ln):
    y=at(H,x,z);p=rg.uniform(0,6)
    for k in range(4):
        t=np.linspace(0,1,26);a=k*np.pi/2+t*3.2+p;P=np.stack([x+ln*t**1.6+np.cos(a)*r*.62*(1.5-t),y-.3+t*h,z+np.sin(a)*r*.62*(1.5-t)],1);s.tube(P,r*(.72-.36*t)+.35*r*np.exp(-t*14),'bark',14)
    return x,y,z
for x,z,h,r,ln in((-4.4,7,15,.55,1.5),(4.9,9.5,17,.70,-1.8),(-8,15,18,.8,1.),(8.5,17,19,.9,-2),(-3.6,19,17,.5,2.0),(3.4,24,18,.6,-1),(-12,24,20,1.,2),(12.5,27,20,1.,0),(-6,31,20,.8,1),(6.5,34,20,.9,0),(0,40,22,1.1,1)):
    trunk(x,z,h,r,ln)
    if rg.random()<.7:s.add(sh,(x,at(H,x,z)+rg.uniform(.5,2),z),rg.uniform(0,360),r*1.9)
    for i in range(16):                                        # canopy tufts and hanging fronds, leaving gaps for sun
        q=rg.uniform(.45,1.05);s.add(big[rg.integers(3)] if rg.random()<.5 else ferns[rg.integers(3)],(x+ln*q**1.6+rg.uniform(-2.6,2.6),h*q,z+rg.uniform(-2.4,2.4)),rg.uniform(0,360),rg.uniform(1.0,2.1),R=rot('x',rg.uniform(-60,60))@rot('y',rg.uniform(0,360)))
for i in range(15):                                            # vines
    x=rg.uniform(-8,8);z=rg.uniform(8,30);a=np.array([x,rg.uniform(7,11),z]);b=a+[rg.uniform(3,7)*rg.choice([-1,1]),rg.uniform(-1,1),rg.uniform(-2,2)];t=np.linspace(0,1,24)[:,None];P=a*(1-t)+b*t;P[:,1]-=rg.uniform(1.5,3.6)*np.sin(np.pi*t[:,0]);s.tube(P,rg.uniform(.02,.05),'stem',7)
    for q in P[3:-3:4]:s.add(fl[4],q,rg.uniform(0,360),rg.uniform(.6,1.2),R=rot('x',180))
def pts(n,x0,z0,z1,keep):
    o=[]
    while len(o)<n:
        z=rg.uniform(z0,z1);x=rg.uniform(-x0,x0)
        if abs(x-path(z))>keep and not(z<4.5 and abs(x)<1.6+z*.35):o.append((x,z))
    return o
scatter(s,ferns,H,pts(120,16,2.2,40,1.7),rg,(.5,1.25));scatter(s,big,H,pts(95,16,2.5,40,1.9),rg,(.5,1.3));scatter(s,low,H,pts(2600,14,.8,30,.80),rg,(.6,1.5));scatter(s,fl,H,pts(330,13,1.8,32,1.0),rg,(.7,1.6))
# foreground frame
for p,y,k,R in(((2.35,.3,.5),20,1.2,None),((-2.5,.2,.4),-30,1.3,None)):s.add(ferns[1],p,y,k)
s.add(fl[3],(1.75,at(H,1.75,1.6),1.6),40,1.15);s.add(fl[0],(-1.75,at(H,-1.75,1.9),1.9),0,1.2);s.add(fl[1],(-2.1,at(H,-2.1,2.3),2.3),0,1.3)
# little gliders
for i in range(26):
    c=np.array([rg.uniform(-4,4),rg.uniform(1.6,5),rg.uniform(4,18)]);y=rg.uniform(0,360)
    for g in(-1,1):leaf(s,rg.choice(['p3','p4','p2']),.17,.07,-.2,rg.uniform(.2,1.),n=4,base=c,yaw=y+g*80)
W=lambda z,dx,yaw,**k:human(s,'top',(path(z)+dx,at(H,path(z)+dx,z)-.02,z),yaw,outfit=C,pack=True,res=.010,**k)
W(6.6,-.05,4,lf=(.12,0,.26),rf=(-.12,.03,-.26),lh=(.26,.95,-.12),rh=(-.30,1.30,.42),re=(-1,-.4,0),look=(-.5,.35,1));W(8.3,.35,18,lf=(.12,0,-.2),rf=(-.12,0,.24),lh=(.40,1.62,.30),le=(1,-.2,0),look=(.4,.5,1));W(10.2,-.1,-6,lf=(.12,0,.2),rf=(-.12,0,-.22),look=(0,.7,1))
W(5.4,-.95,62,pelvis=(0,.50,-.14),chest=(0,.86,.08),head=(0,1.13,.16),look=(0,-.3,1),lf=(.14,0,.24),rf=(-.13,0,-.36),rkp=(0,-1,.7),lh=(.10,.72,.52),rh=(-.12,.62,.46))
E,D=sky((.95,1.05,.85),(.42,.72,.78),(-.32,.95,.55),(1.2,1.1,.8),.3)
shoot(s,opt,N,ex=1.0,bl=.15,vig=.22,con=1.13,sat=1.12,cam=(.10,1.62,.2),tgt=(.15,1.75,8),fov=52,env=E,sun=(-.34,.95,.52),sunc=(24,20.5,14),sunr=.012,fog=.013,fogh=14,fogbox=[-30,-2,-3,30,24,48],fogc=(.93,.97,.90),fogg=.45,clamp=5,depth=6,lens=.010,focus=6.6)
