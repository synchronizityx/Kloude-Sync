"""GAME SET / 4. Crystal badlands: ship parked on a mesa above misty chasms. World design is provisional."""
from _start import *
N="g04_crystal_world";opt=options(N,28);s=Scene();rg=np.random.default_rng(104)
metals(s);lights(s,engine=(1.2,1.6,2));C=crew(s,suit=(.34,.30,.24),legs=(.12,.13,.14),pack=(.45,.18,.06))
s.mat('rock',(.060,.070,.088),(.17,.18,.20),rough=.85,scale=.22,bump=.13,contrast=2.2,strat=.6);s.mat('top',(.13,.14,.155),(.28,.28,.28),rough=.9,scale=.5,bump=.10,contrast=2)
for i,(a,b) in enumerate((((.04,.30,.30),(.30,.72,.62)),((.24,.12,.40),(.62,.42,.82)),((.12,.34,.22),(.50,.78,.50)),((.05,.20,.44),(.30,.60,.88)))):s.mat(f'x{i}',a,b,rough=.13,f0=.08,scale=.09,bump=.03,contrast=2.6,trans=.30,strat=.5)
def H(X,Z):                                                   # flat mesas split by deep chasms
    o=np.zeros_like(X);w=fbA(X*.012+5,o,Z*.012,4)*2.6;n=fbA(X*.0125+w,o+1,Z*.0125+w*.6,3);c=np.abs(n-.5)*2;path=np.exp(-((X-4-.10*Z+9*np.sin(Z*.03))/15)**2)*np.clip((95-Z)/25,0,1);m=np.clip((c+path*.55-.17)*11,0,1);st=np.floor(fbA(X*.02+9,o,Z*.02,2)*5)*2.2*np.clip((np.hypot(X-3,Z-26)-24)/20,0,1)
    return (-46+m*46+st*m+(fbA(X*.35,o,Z*.35,4)-.5)*1.1*m+(fbA(X*.06,o,Z*.06,3)-.5)*3*m*np.clip((np.hypot(X-3,Z-26)-20)/20,0,1)).astype(np.float32)
terrain(s,H,-190,190,-14,400,1100,1150,'rock',pick=lambda x,y,z,n:((n>.86).astype(int),['rock','top']))
def crystal(h,w,seed):                                       # hexagonal column, uneven chisel tip, a few steps up the side
    q=np.random.default_rng(seed);o=s.sub()
    def col(h,w,off,m):
        a=np.radians(np.arange(0,360,60)+q.uniform(-9,9,6)+q.uniform(0,60));r=w*q.uniform(.82,1.12,6);b=np.stack([np.cos(a)*r+off[0],np.full(6,-h*.15),np.sin(a)*r+off[1]],1);t=np.stack([np.cos(a)*r*.93+off[0],h*q.uniform(.76,.92,6),np.sin(a)*r*.93+off[1]],1);p=np.array([[off[0]+q.uniform(-.35,.35)*w,h,off[1]+q.uniform(-.35,.35)*w]]);o.hull(np.vstack([b,t,p]),m)
    m=f'x{q.integers(4)}';col(h,w,(0,0),m)
    for k in range(q.integers(3,6)):a=q.uniform(0,6.28);d=w*q.uniform(.7,1.15);col(h*q.uniform(.30,.78),w*q.uniform(.28,.55),(np.cos(a)*d,np.sin(a)*d),m if q.random()<.6 else f'x{q.integers(4)}')
    return o.merge()
K=[crystal(1,.17,k) for k in range(8)]
def put(x,z,h,lean=14,k=None):s.add(K[rg.integers(8) if k is None else k],(x,at(H,x,z)-h*.03,z),scale=(h,h,h),R=rot('z',rg.uniform(-lean,lean))@rot('x',rg.uniform(-lean,lean))@rot('y',rg.uniform(0,360)))
for x,z,h in((56,92,86),(-62,120,118),(28,150,74),(92,165,120),(-22,190,82),(-112,185,96),(130,230,140),(0,265,96),(-62,270,130),(62,290,110),(-150,300,150),(38,62,24),(-40,66,30),(-52,52,15)):put(x,z,h,17)
for i in range(230):
    a=rg.uniform(0,6.28);c=[(40,64),(-42,68),(58,94),(-60,118),(28,140),(-20,120),(19,44),(-24,40)][rg.integers(8)];d=rg.exponential(9);x,z=c[0]+np.cos(a)*d,c[1]+np.sin(a)*d
    if at(H,x,z)>-6 and np.hypot(x-5,z-30)>13:put(x,z,rg.uniform(.8,7)*(1+rg.random()**5*2),30)
for x,z,h in((11.5,8,5.2),(13,10.5,3.2),(-12.5,11,4.6),(-14,13.5,7.5),(-10.6,9.6,1.8),(9.7,9.2,1.6)):put(x,z,h,20)
for i in range(420):x,z=rg.uniform(-30,34),rg.uniform(3,70);(at(H,x,z)>-3 and np.hypot(x-5,z-31)>9) and s.add(K[rg.integers(8)] if rg.random()<.5 else RK,(x,at(H,x,z)-.05,z),scale=rg.uniform(.10,.55),R=rot('y',rg.uniform(0,360))@rot('x',rg.uniform(-50,50))) if i else globals().__setitem__('RK',rock(s,'rock',4,1.,.16,.6).merge())
sx,sz=5.6,33.;sy=max(at(H,sx+a,sz+b) for a in(-3,0,3) for b in(-4,0,4));hauler(s,(sx,sy+2.82,sz),rot('y',142),1.0,gear=True,ramp=True)
W=lambda x,z,yaw,**k:human(s,'top',(x,at(H,x,z)-.02,z),yaw,outfit=C,suit=True,pack=True,res=.014,**k)
W(-3.3,21.5,-12,lf=(.12,0,.2),rf=(-.12,0,-.2),look=(0,.35,1));W(-4.6,22.6,-24,rh=(-.5,1.6,.4),re=(-1,-.3,0),look=(0,.3,1))
sn=(.62,.27,.74);E,D=sky((.74,.62,.44),(.05,.17,.24),sn,(1.3,.9,.5),.26,tight=8,fall=3.6,cloud=1.0,cloud_col=(.17,.19,.21),cover=.40,seed=4,stretch=2.2)
shoot(s,opt,N,ex=1.35,bl=.15,vig=.30,con=1.12,sat=1.2,paintv=.5,cam=(-2.4,11.5,-9),tgt=(1.6,10.0,34),fov=50,env=E,sun=sn,sunc=(16,11.6,7),sunr=.015,fog=.016,fogh=8,fogy=-22,fogc=(.95,.96,.97),fogg=.45,fogbox=[-400,-50,-14,400,90,600],clamp=5)
