"""SET 2 / 5. Busy open-air alien market in warm afternoon light, with some comedy in the crowd. A new place, not the shaft bazaar of 06."""
from _start import *
N="s2_05_marketplace";opt=options(N,26);s=Scene();rg=np.random.default_rng(55)
C=crew(s,suit=(.40,.46,.50),legs=(.22,.20,.18),pack=(.20,.36,.40))
s.mat('plas',(.80,.56,.38),(.93,.74,.54),rough=.9,scale=.6,bump=.06,contrast=2);s.mat('pave',(.46,.32,.26),(.70,.52,.42),rough=.8,scale=1.2,bump=.06);s.mat('wood',(.30,.16,.09),(.50,.30,.17),rough=.6,scale=3,strat=.6,bump=.05);s.mat('brass',(.80,.52,.22),rough=.3,metal=1,scale=4);s.mat('dark',(.07,.05,.05),rough=.7);s.mat('eye',(.01,.01,.01),rough=.1)
SK=[s.mat(f'k{i}',c,tuple(min(1,1.25*v) for v in c),rough=.55,scale=8) for i,c in enumerate(((.24,.44,.40),(.66,.30,.22),(.46,.38,.62),(.74,.60,.28),(.30,.38,.58),(.70,.44,.46),(.38,.50,.26)))]
CL=[s.mat(f'c{i}',c,tuple(min(1,1.2*v) for v in c),rough=.85,scale=11,trans=.25) for i,c in enumerate(((.78,.18,.10),(.90,.58,.12),(.10,.40,.44),(.52,.14,.34),(.92,.82,.66),(.18,.28,.52),(.36,.50,.18)))]
G=[s.mat(f'g{i}',c,rough=.35,scale=5) for i,c in enumerate(((.85,.22,.12),(.95,.70,.15),(.20,.55,.45),(.50,.22,.60),(.90,.45,.50),(.88,.86,.76),(.30,.62,.20)))]
for i in range(-9,10):
    for j in range(-3,34):s.box((i*.92+.46*(j%2),-.05+rg.uniform(-.012,.012),j*.82),(.45,.05,.40),'pave',bev=.03)
s.quad((-60,-.09,-10),(-60,-.09,90),(60,-.09,90),(60,-.09,-10),'pave')
# rounded clay buildings with ovals cut for doors and windows
def house(x,z,r,h,seed):
    q=np.random.default_rng(seed);ho=[(q.uniform(0,360),q.uniform(.25,.85)*h,q.uniform(.35,.6)) for _ in range(9)]
    def fn(X,Y,Z):
        f=lambda v,g:(v*g).astype(np.float32);rr=r*(1-.10*Y/h+.05*np.sin(Y*1.3+seed));d=np.maximum(np.hypot(X,Z)-rr,Y-h);d=smin(d,np.sqrt(X**2+((Y-h)/.75)**2+Z**2)-r*.86,.4)
        for a,y,w in ho:a=np.radians(a);d=np.maximum(d,-(np.sqrt(((X-np.sin(a)*r)/w)**2+((Y-y)/(w*1.5))**2+((Z-np.cos(a)*r)/w)**2)-1)*w)
        return d+(fbA(f(X,1.4),f(Y,1.4),f(Z,1.4),3)-.5)*.16
    s.sdf(fn,(-r-1,-.5,-r-1),(r+1,h+r+.6,r+1),.11,'plas',c=(x,0,z))
for x,z,r,h,k in((9.2,8,3.4,6.2,1),(-9.4,7,3.3,7.4,2),(9.6,17,3.9,9.0,3),(-10.2,16.5,4.0,5.6,4),(8.2,27,3.6,7,5),(-8.5,27,3.8,10,6),(2.5,38,4.6,8.5,7),(-15,33,5,14,8),(15,36,5.5,13,9),(-4.5,44,4,12,10)):house(x,z,r,h,k)
# stalls either side with cloth, goods in heaps
def stall(x,z,sg,m,k):
    w=1.55
    for a in(-w,w):
        for b in(0,1.5):s.tube([(x+sg*b,0,z+a),(x+sg*b*1.04,2.45+.25*(b>0),z+a)],.035,'wood',8)
    awning(s,m,((x-sg*.75,2.25,z-w-.15),(x-sg*.75,2.25,z+w+.15)),((x+sg*1.7,2.85,z-w-.15),(x+sg*1.7,2.85,z+w+.15)),sag=.16,ripple=.025,seed=k)
    s.box((x+sg*.15,.42,z),(.42,.40,w),'wood',bev=.03);s.box((x+sg*.12,.85,z),(.52,.03,w+.08),'wood',bev=.012)
    for j in range(5):
        zz=z-w+.35+j*.62;t=rg.integers(4);g=rg.choice(G)
        if t==0:
            for l in range(3):
                for u in range(4-l):
                    for v in range(3-l):ball(s,(x+sg*(.12)+(v-(2-l)/2)*.15,.96+.13*l,zz+(u-(3-l)/2)*.15),.078,g,10)
        elif t==1:r=.17;s.lathe([(0,0),(r*.6,0),(r,.14),(r*.75,.34),(r*.35,.42),(r*.5,.50),(r*.42,.50),(0,.42)],(x+sg*.1,.88,zz),g,24)
        elif t==2:
            for u in range(7):s.lathe([(0,0),(.035,.05),(.045,.22),(.01,.42),(0,.42)],(x+sg*.1+rg.uniform(-.12,.12),.88,zz+rg.uniform(-.18,.18)),rg.choice(G),10,(rg.uniform(-.3,.3),1,rg.uniform(-.3,.3)))
        else:jar(s,(x+sg*.1,.88,zz-.1),.10,.30,g,'brass');jar(s,(x+sg*.05,.88,zz+.14),.08,.22,rg.choice(G),'brass')
    for j in range(5):
        zz=z-w+.3+j*.68;L=rg.uniform(.2,.55);s.cyl((x-sg*.55,2.3,zz),(x-sg*.55,2.3-L,zz),.006,'dark',5);ball(s,(x-sg*.55,2.22-L,zz),np.array([.07,rg.uniform(.07,.16),.07]),rg.choice(G),12)
for i,(x,z,m) in enumerate(((3.0,3.4,'c0'),(-3.2,4.2,'c1'),(3.3,7.4,'c2'),(-3.4,8.4,'c3'),(3.1,11.4,'c1'),(-3.2,12.6,'c0'),(3.4,15.6,'c5'),(-3.5,17,'c6'),(3.2,20,'c0'),(-3.3,21.4,'c1'))):stall(x,z,1 if x>0 else -1,m,i)
# cloth lines overhead
for k in range(5):
    z=6+k*4.4;t=np.linspace(0,1,20);y=5.2+.4*np.sin(k*2);P=np.stack([-6.2+12.4*t,y-.9*np.sin(np.pi*t),z+.8*np.sin(k+t*2)],1);s.tube(P,.014,'dark',5)
    for q in P[2:-2:2]:awning(s,rg.choice(CL),(q+[-.22,0,0],q+[.22,0,0]),(q+[-.16,-.50,.08],q+[.16,-.50,.08]),sag=-.02,n=6,ripple=.01,seed=k)
A=lambda k,x,z,yaw,i,j,sc=1.,**q:alien(s,k,SK[i],CL[j],(x,q.pop('y',0),z),yaw,sc,eyes='eye',trim=CL[(j+3)%7],seed=i+j,res=q.pop('res',.018),**q)
# merchants
A('wide',4.05,3.5,-92,1,4,1.05,reach=(.35,1.05,.55),y=.15);A('tall',-4.4,4.0,96,0,2,1.0,reach=(.34,1.30,.70),nod=.6);A('stalk',4.4,7.6,-100,3,3,1.1);A('wide',-4.6,8.6,85,5,1,1.0);A('tall',4.5,11.6,-84,4,0,1.0);A('stalk',-4.4,12.8,92,6,5,1.15)
# crew: one carries far too much, one is fitted with a pot as a hat, one bargains
r=human(s,'top',(.95,0,4.3),62,outfit=C,lh=(.20,1.05,.40),rh=(-.20,1.05,.40),lf=(.12,0,.12),rf=(-.12,0,-.14),look=(-.1,.15,1),res=.009)
b=(r['l']+r['r'])/2+[.02,.0,.06]
for k in range(6):s.box(b+[.05*np.sin(k*2.2),.10+.21*k,.05*np.cos(k*1.7)],(.21-.012*k,.10,.17-.01*k),['c4','g1','wood','g0','c2','g3'][k],R=rot('y',k*23)@rot('z',4*np.sin(k*1.9)),bev=.02)
r=human(s,'top',(-1.25,0,5.0),-70,outfit=C,pack=True,lh=(.42,1.05,.30),rh=(-.42,1.05,.30),le=(1,-.4,-.2),re=(-1,-.4,-.2),res=.009);h=r['head'];s.lathe([(.115,-.03),(.15,.02),(.17,.13),(.10,.22),(.06,.24),(.09,.29),(.075,.29),(0,.25)],h+[0,.03,0],'brass',30)
for g in(-1,1):s.tube([h+[g*.15,.08,0],h+[g*.27,.14,0],h+[g*.22,.24,0],h+[g*.13,.20,0]],.016,'brass',8)
A('small',-1.52,4.72,100,3,0,.80,y=r['chest'][1]+.02,res=.012)                 # a small one rides the backpack
A('stalk',-2.05,4.2,48,2,1,1.0,reach=(.36,1.45,.40),nod=1)
human(s,'top',(.35,0,8.6),22,outfit=C,pack=True,lh=(.45,1.15,.25),rh=(-.45,1.22,.28),res=.011);A('tall',1.15,10.1,205,5,6,1.05,nod=1.2,reach=(.45,1.25,.55))
# crowd
for k,x,z,y,i,j,q in(('wide',-.7,7.3,170,4,3,.9),('small',.25,5.6,200,1,1,1.),('small',.62,5.9,230,6,2,.85),('small',-.1,6.1,160,3,3,.9),('stalk',1.4,7.4,250,0,0,1.),('tall',-1.7,9.6,30,2,4,1.),('wide',.2,12.2,190,6,1,1.1),('tall',1.5,13.6,170,0,3,1.05),('stalk',-1.4,13,20,1,5,1.),('tall',-.4,15.5,185,3,0,1.),('wide',1.2,17.3,10,2,2,1.),('stalk',-1.6,17.2,160,4,6,1.),('tall',.3,19.5,0,1,1,1.05),('tall',-1.2,21.8,180,5,5,1.),('wide',.9,23,180,0,4,1.1),('tall',1.8,26,190,3,3,1.),('stalk',-.6,26.5,0,2,0,1.1),('tall',-2,30,170,4,1,1.)):A(k,x,z,y,i,j,q)
# one cheerful fugitive: a round thing rolling away with legs
limbs(s,[((0,.20,0),(0,.21,.02),.15,.15,.05)]+[((.08*g,.10,.02*f),(.17*g,.03,.12*f),.026,.02,.03) for g in(-1,1) for f in(-1,1,.2)],'g4',(-.35,0,3.55),130,res=.01);ball(s,(-.27,.26,3.44),.022,'eye',8);ball(s,(-.35,.27,3.40),.022,'eye',8)
sn=(.62,.52,.62);E,D=sky((1.0,.78,.50),(.12,.40,.62),sn,(1.4,.95,.5),.3,fall=3.4,cloud=.6,cloud_col=(1.1,.86,.68),cover=.5,seed=3)
shoot(s,opt,N,ex=.80,bl=.14,vig=.24,con=1.15,sat=1.14,cam=(-.15,2.05,-1.9),tgt=(.05,1.75,8),fov=50,env=E,sun=sn,sunc=(13,9.6,6),sunr=.012,fog=.0022,fogh=14,fogc=(.97,.94,.90),fogg=.55,fogbox=[-60,-1,-6,60,40,90],clamp=5,depth=6)
