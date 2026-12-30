"""SET 2 / 8. An odd illness: the patient keeps shedding bubbles and has begun to flower. The remedies are questionable, the worry is real."""
from _start import *
N="s2_08_medical_mishap";opt=options(N,50);s=Scene();rg=np.random.default_rng(88)
C=crew(s,suit=(.30,.40,.42),legs=(.16,.18,.20));C2=crew(s,prefix='m_',suit=(.74,.72,.64),legs=(.20,.24,.26));PT=crew(s,prefix='p_',suit=(.62,.60,.52),legs=(.50,.50,.46))
s.mat('wall',(.42,.46,.42),(.58,.60,.53),rough=.5,scale=1.6,bump=.04,contrast=2);s.mat('wall2',(.18,.25,.25),(.28,.36,.34),rough=.5,scale=2,bump=.04);s.mat('floor',(.12,.14,.14),(.26,.28,.26),rough=.30,scale=2.4,bump=.04,contrast=2.4);s.mat('metal',(.52,.52,.50),rough=.32,metal=1,scale=7,bump=.04);s.mat('dark',(.05,.055,.06),rough=.6);s.mat('sheet',(.78,.76,.68),(.88,.86,.80),rough=.95,scale=6,bump=.08);s.mat('blan',(.70,.32,.16),(.82,.44,.24),rough=.95,scale=10,bump=.1);s.mat('brass',(.80,.52,.22),rough=.28,metal=1,scale=4);s.mat('paper',(.82,.72,.50),(.90,.82,.62),rough=.9,scale=5,trans=.35)
s.mat('bub',(.92,.97,1.),(1.,.88,.97),rough=.08,f0=.08,scale=6,trans=.8);s.mat('lamp',(0,0,0),e=(330,220,118));s.mat('strip',(0,0,0),e=(9,10,8.5));s.mat('scr',(0,0,0),e=(1.4,5,3.4));s.mat('red',(0,0,0),e=(24,4,2))
J=[]
for i,(c,e) in enumerate((((.5,.1,.4),(4.2,.7,3.0)),((.1,.5,.4),(.5,3.6,2.4)),((.8,.5,.1),(5.2,2.6,.4)),((.3,.3,.8),(.9,1.3,4.6)))):s.mat(f'j{i}',(0,0,0),e=e);s.mat(f'k{i}',c,rough=.12,trans=.5,scale=3)
s.mat('lid',(.30,.18,.10),(.45,.28,.16),rough=.6,scale=6);s.mat('st',(.34,.56,.26),rough=.6);s.mat('core',(.98,.78,.2))
for n,c in dict(f1=(.98,.50,.62),f2=(.98,.80,.26),f3=(.62,.46,.95)).items():s.mat(n,c,rough=.5,trans=.45)
s.mat('ask',(.56,.42,.72),(.68,.54,.82),rough=.5,scale=9);s.mat('acl',(.88,.54,.16),(.95,.66,.26),rough=.85,scale=10,trans=.2);s.mat('eye',(.01,.01,.01),rough=.08);s.mat('slug',(.40,.66,.22),(.56,.78,.32),rough=.2,scale=8)
X,Hh,Z0,Z1=3.0,2.7,-2.9,3.4
for i in range(6):
    for j in range(7):s.box((-X+.5+i*1.0,-.03,Z0+.45+j*.92),(.49,.03,.45),'floor',bev=.008)
s.box((0,-.09,.2),(3.2,.03,3.4),'dark');s.box((0,Hh/2,Z1+.1),(X+.2,Hh/2+.1,.1),'wall');s.box((0,Hh/2,Z0-.1),(X+.2,Hh/2+.1,.1),'wall2');s.box((0,Hh+.1,.2),(X+.2,.1,3.4),'wall')
for sg in(-1,1):
    s.box((sg*(X+.1),Hh/2,.2),(.1,Hh/2+.1,3.4),'wall')
    for z in np.arange(-2.4,3.4,1.15):s.box((sg*(X-.04),Hh/2,z),(.06,Hh/2,.05),'wall2',bev=.015)
for x in(-2.4,-1.0,1.0,2.4):s.box((x,Hh/2,Z1-.04),(.05,Hh/2,.06),'wall2',bev=.015)
for y,r in((2.45,.045),(2.30,.025)):s.tube([(x,y,Z1-.12) for x in np.linspace(-3,3,6)],r,'metal',12)
s.box((-1.2,Hh-.03,1.0),(.09,.03,.8),'strip');s.box((1.9,Hh-.03,-.6),(.09,.03,.8),'strip')
# bunk, propped patient, blanket
bx,bz=0.05,1.45;s.box((bx,.52,bz),(1.15,.06,.44),'metal',bev=.02);s.box((bx,.64,bz),(1.12,.07,.41),'sheet',bev=.05)
for dx in(-1,1):
    for dz in(-.36,.36):s.cyl((bx+dx,0,bz+dz),(bx+dx,.5,bz+dz),.028,'metal',12)
s.box((bx+.82,.92,bz),(.05,.36,.38),'sheet',R=rot('z',-32),bev=.04)
RP=rot('y',-90)                                              # patient's forward points toward -x (picture right)
pp=human(s,'p_top',(bx+.42,.66,bz),-90,outfit=PT,pelvis=(0,.13,-.05),chest=(0,.45,-.32),head=(0,.70,-.36),look=(0,.18,1),lf=(.12,-.02,.86),rf=(-.12,-.02,.84),kp=(0,1,.1),toe=(0,.9,.35),lh=(.36,.18,.12),rh=(-.44,.24,.14),le=(1,-.3,-.2),re=(-1,-.3,-.2),res=.008)
def blanket(XX,YY,ZZ):
    f=lambda v,g:(v*g).astype(np.float32);d=np.sqrt(np.maximum(np.abs(XX+.42)-.50,0)**2+((YY-.70)/.75)**2+(ZZ/1.55)**2)-.27;return np.maximum(d,.66-YY)-.045*(fbA(f(XX,7),f(YY,5),f(ZZ,7),3)-.5)
s.sdf(blanket,(-1.25,.6,-.55),(.5,1.1,.55),.014,'blan',c=(bx,0,bz))
# flowers sprouting from the patient's head, shoulder and arm
FL=[bloom_plant(s,'st',p,'core',rg,h=h,R=r,petals=n,layers=2,cup=.5) for p,h,r,n in(('f1',.20,.060,6),('f2',.14,.045,7),('f3',.26,.065,5),('f1',.12,.05,6))]
hd=pp['head']
for i in range(17):
    a=rg.uniform(0,2*np.pi);t=rg.uniform(0,.95);d=nz(np.array([np.cos(a)*t+.15,1,np.sin(a)*t]));u=nz(np.cross(d,[.3,0,1]));s.add(FL[rg.integers(4)],hd+d*.085,R=np.stack([u,d,np.cross(u,d)],1),scale=rg.uniform(1.0,1.6))
for i in range(12):s.add(FL[rg.integers(4)],pp['chest']+[rg.uniform(-.16,.10),.10+rg.uniform(0,.05),rg.uniform(-.24,.24)],rg.uniform(0,360),rg.uniform(.8,1.3))
# bubbles rising and pooling on the ceiling
for i in range(120):
    t=rg.uniform(0,1)**.75;r=rg.uniform(.015,.05)+.085*rg.random()**3*(.4+t);p=hd+[rg.normal(0,.05+.62*t**1.6)-.25*t,.16+t*(Hh-hd[1]-.22-r),rg.normal(0,.05+.40*t**1.6)-.15*t];p[1]=min(p[1],Hh-r);ball(s,p,r,'bub',18)
for i in range(85):r=rg.uniform(.03,.13);q=rg.normal(0,1,2);ball(s,(hd[0]-.35+q[0]*.75,Hh-r*.85,hd[2]-.25+q[1]*.55),r,'bub',18)
# one crew member kneels and holds the patient's hand
h=pp['r'];kx,kz=h[0]-.25,h[2]-.72;human(s,'top',(kx,0,kz),14,outfit=C,pelvis=(0,.46,-.12),chest=(0,.86,.02),head=(0,1.13,.08),look=(.35,.05,1),lf=(.14,0,.24),rf=(-.13,0,-.36),rkp=(0,-1,.7),lh=(.16,h[1]+.02,.60),rh=(.02,h[1]-.02,.60),res=.008)
# the medic, doubtful, holding an enormous brass funnel contraption
r=human(s,'m_top',(1.95,0,1.15),-62,outfit=C2,lh=(.22,1.28,.44),rh=(-.18,1.20,.46),le=(1,-.5,0),re=(-1,-.5,0),lf=(.13,0,.10),rf=(-.13,0,-.10),look=(0,.02,1),res=.008);c=(r['l']+r['r'])/2;d=nz(hd+[0,.10,0]-c)
s.lathe([(.02,-.40),(.03,-.10),(.045,.10),(.09,.26),(.20,.42),(.31,.50),(.30,.50),(.19,.43),(.08,.28),(.0,.16)],c,'brass',36,d);ball(s,c-d*.44,np.array([.10,.10,.10]),'k2',18);s.tube([c-d*.2,c-d*.25+[0,.22,0],c+[0,.30,.0],c+d*.22+[0,.20,0]],.016,'brass',8)
# alien healer presenting a jar with something in it
alien(s,'stalk','ask','acl',(-1.62,0,2.35),128,1.12,reach=(.30,1.12,.42),reach2=(-.20,1.12,.44),nod=1.2,eyes='eye',res=.012);R=rot('y',128);c=np.array([-1.62,0,2.35])+1.12*(R@np.array([.05,1.06,.50]));s.lathe([(0,0),(.12,0),(.125,.02),(.125,.03),(0,.03)],c,'lid',24)
limbs(s,[((-.05,.05,0),(.05,.06,0),.065,.05,.04),((.05,.06,0),(.09,.17,0),.045,.035,.04)]+[((.09,.18,.02*g),(.12,.26,.05*g),.012,.018,.01) for g in(-1,1)],'slug',c+[0,.03,0],70,res=.006,wob=0);s.lathe([(.13,.36),(.115,.40),(0,.41)],c+[0,.18,0],'lid',24)
for a in range(0,360,45):q=np.radians(a);s.cyl(c+[.12*np.cos(q),.03,.12*np.sin(q)],c+[.13*np.cos(q),.55,.13*np.sin(q)],.004,'brass',5)
# a reader losing an argument with a very long instruction scroll (blank)
r=human(s,'top',(-2.05,0,.10),58,outfit=C,lh=(.24,1.40,.36),rh=(-.24,1.12,.36),lf=(.12,0,.05),rf=(-.12,0,-.05),look=(0,-.25,1),res=.008);a,b=r['l'],r['r'];w=nz(np.cross([0,1,0],rot('y',58)@np.array([0,0,1])));t=np.linspace(0,1,60);A=[(a+b)/2+[0,.17,0]]
P=[(a+b)/2+[0,.20,0]]
for k in range(1,60):
    u=k/59;y=P[0][1]-1.45*min(1,u/.42);f=rot('y',58)@np.array([0,0,1]);s0=max(0,u-.42);P.append(np.array([(a+b)[0]/2,max(.012,y),(a+b)[2]/2])+f*(.05*np.sin(u*9)+1.9*s0)+w*.35*np.sin(s0*5)+[0,.055*abs(np.sin(s0*26))*(s0>0),0])
P=np.array(P);V=np.concatenate([P-w*.17,P+w*.17]);s.mesh(V,[[i,i+1,i+60] for i in range(59)]+[[i+1,i+61,i+60] for i in range(59)],'paper');s.cyl(P[0]-w*.21,P[0]+w*.21,.022,'lid',12);s.cyl(P[-1]-w*.20+[0,.03,0],P[-1]+w*.20+[0,.03,0],.035,'paper',14)
# shelves of remedies
for y in(1.05,1.50,1.95):
    s.box((-.9,y,Z1-.24),(1.55,.018,.17),'metal',bev=.006)
    x=-2.35
    while x<.5:
        q=rg.uniform(.05,.10);i=rg.integers(4);jh=rg.uniform(.18,.34);jar(s,(x,y+.018,Z1-.24+rg.uniform(-.04,.04)),q,jh,f'k{i}','lid');ball(s,(x,y+.02+jh*.42,Z1-.24-q*.9),q*.42,f'j{i}',10) if rg.random()<.55 else None;x+=q*2+rg.uniform(.05,.14)
# monitor, lamp, trolley with a mortar, spoons, a horn, a sock
s.box((1.62,1.55,Z1-.16),(.34,.24,.04),'dark',bev=.02);s.box((1.62,1.55,Z1-.205),(.30,.20,.004),'scr');s.box((2.1,1.62,Z1-.16),(.03,.03,.03),'red')
s.tube([(.95,Hh,2.3),(.95,2.35,2.1),(.75,2.10,1.66)],.018,'metal',8);s.lathe([(.03,.10),(.06,.08),(.17,0),(.165,0),(.05,.07),(0,.08)],(.72,2.02,1.62),'metal',28,(.25,1,.35));ball(s,(.71,2.03,1.60),.045,'lamp',14)
tx,tz=.98,-.30;s.box((tx,.78,tz),(.42,.015,.28),'metal',bev=.005);s.box((tx,.36,tz),(.42,.015,.28),'metal',bev=.005)
for dx in(-.4,.4):
    for dz in(-.26,.26):s.cyl((tx+dx,.03,tz+dz),(tx+dx,.80,tz+dz),.012,'metal',8);ball(s,(tx+dx,.03,tz+dz),.03,'dark',8)
s.lathe([(0,0),(.06,0),(.11,.12),(.10,.12),(.055,.015),(0,.015)],(tx-.18,.795,tz),'lid',24);s.cyl((tx-.20,.84,tz),(tx-.08,1.04,tz+.03),.014,'brass',8);jar(s,(tx+.12,.795,tz+.08),.07,.26,'k0','lid',None);ball(s,(tx+.12,.90,tz-.0),.03,'j0',10);jar(s,(tx+.30,.795,tz-.06),.05,.18,'k1','lid')
shoot(s,opt,N,ex=2.15,bl=.17,vig=.30,con=1.10,sat=1.14,cam=(-.95,1.62,-2.70),tgt=(.03,1.32,1.5),fov=50,fog=.012,fogc=(.96,.97,.97),fogg=.2,clamp=4,depth=7,lens=.006,focus=4.2)
