"""SET 2 / 6. A curious, friendly civilization greets the crew on an open terrace of grass."""
from _start import *
N="s2_06_first_meeting";opt=options(N,24);s=Scene();rg=np.random.default_rng(66)
C=crew(s,suit=(.78,.72,.60),legs=(.26,.30,.36),pack=(.76,.32,.12))
s.mat('soil',(.42,.40,.20),(.62,.56,.30),rough=.95,scale=1.4,bump=.08);s.mat('gr1',(.70,.62,.26),(.86,.78,.40),rough=.7,scale=1,trans=.45);s.mat('gr2',(.46,.62,.46),(.62,.74,.52),rough=.7,scale=1,trans=.45);s.mat('st',(.40,.50,.28));s.mat('core',(.98,.80,.25))
for n,c in dict(p1=(.98,.98,.94),p2=(.95,.42,.30),p3=(.46,.50,.92)).items():s.mat(n,c,rough=.5,trans=.45)
s.mat('shell',(.90,.86,.80),(.98,.95,.90),rough=.35,scale=.3,bump=.02,strat=.4);s.mat('shell2',(.92,.70,.60),(.98,.84,.74),rough=.4,scale=.3,strat=.4,trans=.2);s.mat('hill',(.26,.42,.40),(.44,.58,.50),rough=.95,scale=.05,bump=.05);s.mat('eye',(.01,.01,.015),rough=.08)
SK=[s.mat(f'k{i}',c,tuple(min(1,1.2*v) for v in c),rough=.5,scale=8) for i,c in enumerate(((.20,.46,.52),(.26,.54,.50),(.18,.38,.52),(.34,.56,.56)))];CL=[s.mat(f'c{i}',c,tuple(min(1,1.12*v) for v in c),rough=.85,scale=10,trans=.25) for i,c in enumerate(((.92,.52,.16),(.94,.88,.76),(.84,.30,.24),(.95,.72,.32)))]
def H(X,Z):
    o=np.zeros_like(X);return ((fbA(X*.07,o,Z*.07,4)-.5)*1.4*np.clip((np.hypot(X,Z-7)-5)/8,0,1)+(fbA(X*.6,o,Z*.6,3)-.5)*.12-np.clip(Z-20,0,60)*.10+np.clip(Z-85,0,None)*.10*(1+1.6*fbA(X*.012,o,Z*.012,4))).astype(np.float32)
terrain(s,H,-110,110,-8,320,620,820,'soil',pick=lambda x,y,z,n:((z>70).astype(int),['soil','hill']))
def tuft(m):
    o=s.sub()
    for i in range(22):leaf(o,m,rg.uniform(.35,.70),.012,.35,rg.uniform(1.1,1.5),n=4,yaw=rg.uniform(0,360),base=(rg.uniform(-.16,.16),0,rg.uniform(-.16,.16)))
    return o.merge()
TU=[tuft('gr1'),tuft('gr1'),tuft('gr2')];P=[]
while len(P)<6800:
    z=rg.uniform(0,30)**1.0;x=rg.uniform(-9-z*.6,9+z*.6);d=np.hypot(x*.62,z-7.2)
    if d>1.5+.7*rg.random():P.append((x,z))
scatter(s,TU,H,P,rg,(.6,1.35))
fl=[bloom_plant(s,'st',p,'core',rg,h=h,R=r,petals=n,layers=2,cup=q) for p,h,r,n,q in(('p1',.62,.10,7,.4),('p2',.75,.11,6,.7),('p3',.55,.09,5,.6))];Q=[]
while len(Q)<700:
    z=rg.uniform(.8,24);x=rg.uniform(-9-z*.6,9+z*.6)
    if np.hypot(x*.62,z-7.2)>2.1 and fb(x*.25,3.,z*.25,3)>.5:Q.append((x,z))
scatter(s,fl,H,Q,rg,(.8,1.5))
# far settlement: nested spiral shells
def shell(m,n=5):
    o=s.sub()
    for i in range(n):
        k=.80**i;o.lathe([(0,0),(2.0,0),(2.35,.5),(2.25,1.4),(1.5,2.4),(.5,2.95),(0,3.05)],(0,0,0),m,48);p=o.t.pop();q=o.n.pop();ii=o.i.pop();R=rot('z',i*17);c=np.array([.9*np.sin(i*1.1)*i*.35,i*1.75*k**.4,0]);o.t.append(((p.reshape(-1,3)*k)@R.T+c).reshape(-1,9).astype(np.float32));o.n.append((q.reshape(-1,3)@R.T).reshape(-1,9).astype(np.float32));o.i.append(ii)
    return o.merge()
SH=[shell('shell',6),shell('shell2',4),shell('shell',3)]
for x,z,k,c,y in((-6,72,3.3,0,0),(6,80,2.4,1,40),(-19,78,2.3,1,90),(16,92,3.6,0,140),(-34,95,3.4,0,200),(-13,96,2.8,2,10),(28,86,2.0,2,60),(42,110,3.8,0,20),(-52,120,4.2,0,70),(1,112,4.4,0,250)):s.add(SH[c],(x,at(H,x,z)-1.0,z),y,k)
A=lambda k,x,z,yaw,i,j,sc=1.,**q:alien(s,k,SK[i],CL[j],(x,at(H,x,z),z),yaw,sc,eyes='eye',trim=CL[(j+1)%4],seed=i*3+j,res=q.pop('res',.015),**q)
# hosts on the left of the picture, crew on the right, a flower offered across the gap
F=np.array([.10,0,6.9]);fy=at(H,1.05,7.0)
A('tall',1.15,7.0,-90,0,0,1.0,nod=1.6,reach=(.10,1.22,.92),reach2=(-.12,1.20,.88),res=.011)
hp=np.array([1.15-.99,fy+1.24,7.0]);o=s.sub();o.tube([(0,-.22,0),(.01,0,0),(0,.20,0)],.007,'st',6);s.add(o,hp)
for l in range(2):
    for i in range(6):leaf(s,'p2',.13,.05,.35,.4+.45*l,fold=.35,n=6,base=hp+[0,.20,0],yaw=60*i+30*l,shape=.7,tip=2.4)
ball(s,hp+[0,.215,0],.024,'core',10)
A('tall',2.25,6.3,-78,1,1,.94,nod=.8);A('tall',2.45,7.9,-100,2,2,1.06,nod=.5);A('tall',3.4,7.1,-88,3,3,.98,nod=.9,reach=(.42,1.62,.35));A('tall',3.7,8.8,-105,0,1,1.03,nod=.3);A('tall',4.7,6.7,-84,1,0,.95);A('tall',4.9,8.2,-95,2,3,1.08);A('tall',6.0,7.6,-92,3,2,1.0)
A('tall',1.72,5.75,-70,3,3,.46,nod=1.4,res=.012);A('tall',.62,6.05,-62,1,0,.40,nod=1.7,reach=(.2,1.5,.7),res=.012);A('tall',2.9,5.6,-74,0,2,.50,nod=1.,res=.012)
W=lambda x,z,yaw,**k:human(s,'top',(x,at(H,x,z)-.01,z),yaw,outfit=C,res=.009,**k)
W(-.72,7.05,84,lh=(.12,1.12,.50),rh=(-.22,.98,.32),lf=(.12,0,.14),rf=(-.12,0,-.10),chest=(0,1.36,.06),look=(0,.14,1),pack=True)
W(-1.75,6.45,68,lh=(.30,.92,.10),rh=(-.34,1.58,.26),re=(-1,-.4,0),look=(0,.12,1),pack=True);W(-2.0,7.75,98,lh=(.10,1.28,.24),rh=(-.10,1.24,.26),le=(1,-.6,0),re=(-1,-.6,0),look=(0,.2,1));
W(-1.35,5.45,42,pelvis=(0,.50,-.12),chest=(0,.88,.06),head=(0,1.16,.12),lf=(.14,0,.24),rf=(-.13,0,-.36),rkp=(0,-1,.7),lh=(.16,.82,.52),rh=(-.14,.62,.40),look=(0,.05,1),pack=True)
sn=(-.44,.34,.80);E,D=sky((1.0,.84,.66),(.10,.42,.66),sn,(1.4,1.0,.6),.34,fall=3.0,cloud=.7,cloud_col=(1.1,.95,.85),cover=.49,seed=9)
shoot(s,opt,N,ex=.66,bl=.14,vig=.18,con=1.14,sat=1.14,cam=(-.35,1.50,-.9),tgt=(.45,1.82,7),fov=44,env=E,sun=sn,sunc=(12,9.4,6.4),sunr=.012,fog=.0006,fogh=40,fogc=(.96,.96,.95),fogg=.5,fogbox=[-160,-12,-8,160,70,340],clamp=5,depth=6)
