"""IMAGE 06: THE ALIEN MARKETPLACE. Night bazaar in a deep shaft: a small crew tries to barter a boot. Provisional designs only."""
from _start import *
N="06_alien_marketplace";opt=options(N,38);s=Scene();rg=np.random.default_rng(6)
C=crew(s,suit=(.20,.19,.17))
s.mat('wood',(.16,.09,.06),(.34,.20,.12),rough=.5,scale=3,strat=.6,bump=.04);s.mat('stone',(.10,.09,.13),(.20,.17,.23),rough=.6,scale=1.2,bump=.08)
s.mat('brass',(.75,.48,.20),rough=.32,metal=1,scale=5,bump=.04);s.mat('dark',(.04,.04,.05),rough=.6);s.mat('eye',(.01,.01,.01),rough=.12)
s.mat('sk1',(.30,.42,.38),(.42,.55,.46),rough=.5,scale=9);s.mat('sk2',(.52,.24,.20),(.66,.36,.26),rough=.5,scale=9);s.mat('sk3',(.42,.36,.60),(.55,.48,.72),rough=.5,scale=9);s.mat('sk4',(.62,.52,.25),(.75,.62,.34),rough=.6,scale=9)
s.mat('c1',(.36,.07,.12),(.50,.14,.14),rough=.8,scale=12,trans=.15);s.mat('c2',(.08,.20,.28),(.12,.30,.36),rough=.8,scale=12,trans=.15);s.mat('c3',(.55,.34,.08),(.7,.46,.12),rough=.8,scale=12,trans=.15);s.mat('sil',(.03,.03,.045),rough=.8)
s.mat('lan',(0,0,0),e=(60,27,8));s.mat('lan2',(0,0,0),e=(9,20,19));s.mat('lan3',(0,0,0),e=(30,8,14));s.mat('gem',(0,0,0),e=(4,22,17))
for i,c in enumerate(((.55,.12,.10),(.15,.45,.40),(.70,.52,.18),(.40,.20,.50),(.75,.70,.60))): s.mat(f'g{i}',c,rough=.35,scale=6)
# floor and counter
for i in range(-5,6):
    for j in range(-3,3): s.box((i*1.0,-.04+rg.uniform(-.006,.006),j*1.0),(.49,.04,.49),'stone',bev=.012)
s.box((0,.48,1.45),(3.5,.46,.34),'wood',bev=.03);s.box((0,.97,1.42),(3.6,.035,.46),'wood',bev=.02)
for x in np.linspace(-3.3,3.3,9): s.box((x,.5,1.09),(.05,.42,.03),'brass',bev=.01)
# shaft of balconies behind
for lev,y in enumerate(np.arange(-7,16,3.1)):
    for a in np.linspace(-62,62,26):
        r=17+1.2*np.sin(lev*2.1+a*.05);q=np.radians(a);c=np.array([np.sin(q)*r,y,4+np.cos(q)*r])
        s.box(c,(.98,.16,1.0),'stone',R=rot('y',a),bev=.04)
        if rg.random()<.7:s.box(c+[0,.62,0]-np.array([np.sin(q),0,np.cos(q)])*.95,(.95,.03,.03),'brass',R=rot('y',a))
        if rg.random()<.55:s.box(c+[0,1.6,0]+np.array([np.sin(q),0,np.cos(q)])*.7,(.8,rg.uniform(.7,1.3),.2),'wood',R=rot('y',a))
        if rg.random()<.24:ball(s,c+[rg.uniform(-.5,.5),1.7+rg.uniform(-.2,.4),0]-np.array([np.sin(q),0,np.cos(q)])*.6,.13,rg.choice(['lan','lan','lan2','lan3']),8)
        if rg.random()<.45:alien(s,rg.choice(['tall','wide','stalk']),'sil','sil',c+[0,.16,0]-np.array([np.sin(q),0,np.cos(q)])*.4,a+180+rg.uniform(-50,50),res=.05)
# lantern strings across
for k in range(5):
    a=np.array([rg.uniform(5,9),rg.uniform(4,8),rg.uniform(5,14)]);b=np.array([-rg.uniform(5,9),rg.uniform(3.5,8),rg.uniform(5,14)]);t=np.linspace(0,1,24)[:,None];P=a*(1-t)+b*t;P[:,1]-=1.3*np.sin(np.pi*t[:,0]);s.tube(P,.015,'dark',5)
    for q in P[2:-2:3]: ball(s,q-[0,.2,0],.13,rg.choice(['lan','lan3','lan2']),8)
# stall frame, awning, near lanterns
for x in(-3.5,3.5): s.tube([(x,0,1.8),(x*.98,3.3,1.7)],.05,'wood',10)
awning(s,'c1',((-3.8,3.35,2.6),(3.8,3.35,2.6)),((-3.8,3.05,.35),(3.8,3.05,.35)),sag=.12)
for x,y,z,m,r in((1.55,2.35,1.0,'lan',.11),(-1.0,2.45,1.05,'lan',.12),(-2.7,2.25,1.2,'lan3',.09),(3.0,2.2,1.3,'lan2',.09)): ball(s,(x,y,z),r,m,14);s.cyl((x,y+r,z),(x,3.05,z),.008,'dark',6);s.lathe([(r*.5,r*.9),(r*1.25,r*.75)],(x,y,z),'brass',20)
# hanging goods
for i in range(17):
    x=-3.3+i*.41;L=rg.uniform(.25,.7);y=3.0-L;z=1.75+rg.uniform(-.1,.3);s.cyl((x,3.2,z),(x,y,z),.006,'dark',5);m=f'g{rg.integers(5)}'
    [lambda:ball(s,(x,y,z),np.array([.07,.13,.07]),m,12),lambda:s.lathe([(0,.14),(.03,.13),(.05,.02),(.12,-.12),(.11,-.12),(0,.05)],(x,y-.02,z),m,20),lambda:s.lathe([(.05,0),(.09,.03),(.09,-.03),(.05,0)],(x,y,z),'brass',20,(0,0,1))][rg.integers(3)]()
# counter goods
for i in range(9):
    x=-3.3+rg.uniform(0,1.2) if i<5 else 2.0+rg.uniform(0,1.2);r=rg.uniform(.05,.10);s.lathe([(0,0),(r*.6,0),(r,.08),(r*.7,.2),(r*.3,.26),(r*.42,.30),(0,.30)],(x,1.005,1.4+rg.uniform(-.25,.25)),f'g{rg.integers(5)}',22)
# balance: a glowing stone against one boot
bx=.32;s.lathe([(0,0),(.16,0),(.14,.03),(.02,.05),(.018,.62),(0,.64)],(bx,1.005,1.38),'brass',24);s.tube([(bx-.42,1.52,1.38),(bx,1.63,1.38),(bx+.42,1.74,1.38)],.013,'brass',8)
for x,y in((bx-.42,1.52),(bx+.42,1.74)):
    s.lathe([(0,-.36),(.10,-.35),(.17,-.31),(.165,-.305),(.10,-.335),(0,-.345)],(x,y,1.38),'brass',28)
    for a in(0,120,240):q=np.radians(a);s.cyl((x,y,1.38),(x+.16*np.cos(q),y-.31,1.38+.16*np.sin(q)),.004,'brass',5)
limbs(s,[((0,.05,-.05),(0,.05,.14),.045,.04,.02),((0,.05,-.05),(0,.26,-.06),.05,.056,.02)],'boot2' if 'boot2' in s.names else s.mat('boot2',(.10,.06,.04),(.18,.11,.07),rough=.6,scale=9),(bx-.42,1.17,1.36),70,res=.008)
r=rock(s,'gem',3,.085,.12,.5);s.add(r,(bx+.42,1.49,1.38))
# merchants (facing us)
alien(s,'wide','sk2','c3',(-.10,.42,2.15),182,1.22,reach=(.62,1.0,.55),reach2=(-.42,.90,.62),eyes='eye')
alien(s,'tall','sk1','c2',(-1.45,.30,2.30),172,1.05,reach=(.40,1.18,.75),reach2=(-.30,1.25,.55),nod=1.0,trim='c3',eyes='eye',seed=2)
alien(s,'stalk','sk3','c1',(1.25,.30,2.25),196,1.12,reach=(.42,1.2,.42),eyes='eye',nod=1)
alien(s,'small','sk4','c1',(-.72,1.005,1.50),190,.72,eyes='eye',res=.012)
# absurd instrument-weapon thing on the counter's right, many horns
hx=np.array([-1.9,1.30,.95]);O=s.sub()
O.tube([(1.0,0,0),(.4,.05,0),(-.3,0,0),(-1.0,.10,0)],[.05,.075,.06,.05],'brass',14)
for i,(x,a,l) in enumerate(((.95,20,.5),(.5,75,.55),(.05,120,.42),(-.45,60,.6),(-.95,160,.55))):
    d=np.array([np.cos(np.radians(a)),np.sin(np.radians(a)),-.25]);O.lathe([(.02,0),(.03,l*.6),(.07,l*.88),(.15,l),(.14,l),(.05,l*.85),(.0,l*.6)],(x,.04,0),['brass','g1','g0'][i%3],22,d)
s.add(O,(-2.45,2.18,1.35),-8,.72);s.cyl((-2.2,2.18,1.35),(-2.2,3.1,1.35),.008,'dark',6);s.cyl((-2.8,2.2,1.35),(-2.8,3.1,1.35),.008,'dark',6)
# crew from behind
human(s,'top',(1.42,0,-.10),-24,outfit=C,rh=(-.18,1.28,.46),lh=(.26,.86,.05),re=(-1,-.6,0),lf=(.12,0,.06),rf=(-.12,0,-.04),res=.009)
human(s,'top',(2.02,0,.12),-40,outfit=C,pack=True,lh=(.10,1.62,-.02),le=(1,.3,.2),rh=(-.27,.86,.02),look=(-.2,.08,1),res=.009)
human(s,'top',(-1.95,0,-.15),4,outfit=C,pelvis=(0,.93,-.08),chest=(0,1.30,.12),lh=(.25,.93,.06),rh=(-.12,1.52,.30),look=(-.1,.42,1),lf=(.12,0,.14),rf=(-.12,0,-.16),res=.009)
s.box((.75,.17,-.60),(.24,.17,.18),'dark',R=rot('y',14),bev=.03)
Dn=directions(256);E=(np.array([.03,.055,.085])*np.clip(1-abs(Dn[...,1]-.1)*1.2,0,1)[...,None]).astype(np.float32)
shoot(s,opt,N,ex=2.0,bl=.17,vig=.32,con=1.08,sat=1.15,cam=(-.15,1.95,-3.5),tgt=(-.08,1.62,3),fov=44,env=E,fog=.014,fogbox=[-22,-9,-4,22,20,24],fogc=(.93,.95,.97),fogg=.2,clamp=4,lens=.012,focus=4.6)
