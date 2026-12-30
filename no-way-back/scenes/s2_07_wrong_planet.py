"""SET 2 / 7. The crew packed for a beach. The ramp opens on a blizzard."""
from _start import *
N="s2_07_wrong_planet";opt=options(N,46);s=Scene();rg=np.random.default_rng(70)
s.mat('skin',(.22,.13,.09),(.28,.17,.12),rough=.7)
def outfit(i,top,legs):
    C=crew(s,prefix=f'o{i}_',suit=top,legs=legs);k=C['skins'][(i*3+1)%4];C.update(head=k,hair=C['hairs'][i%4],shins=k,gloves=k,boots=s.mat(f'o{i}_sh',(.55,.40,.22),rough=.8));return C
O=[outfit(0,(.90,.42,.16),(.16,.40,.46)),outfit(1,(.20,.55,.52),(.78,.66,.40)),outfit(2,(.88,.76,.40),(.52,.18,.18)),outfit(3,(.70,.24,.34),(.30,.34,.44)),outfit(4,(.42,.46,.60),(.80,.74,.62))]
s.mat('wall',(.24,.24,.22),(.40,.39,.35),rough=.55,scale=1.6,bump=.05,contrast=2);s.mat('wall2',(.15,.18,.19),(.25,.28,.28),rough=.5,scale=2,bump=.04);s.mat('floor',(.10,.10,.10),(.23,.22,.20),rough=.36,scale=2.6,bump=.05,contrast=2.4);s.mat('metal',(.44,.42,.39),rough=.38,metal=1,scale=7,bump=.05);s.mat('dark',(.05,.05,.055),(.09,.09,.09),rough=.6,scale=4);s.mat('haz',(.72,.44,.08),(.85,.56,.14),rough=.55,scale=4)
s.mat('straw',(.78,.62,.34),(.90,.76,.46),rough=.9,scale=16,bump=.1);s.mat('band',(.72,.16,.12),rough=.8);s.mat('u1',(.90,.22,.14),rough=.8,trans=.35);s.mat('u2',(.96,.90,.78),rough=.8,trans=.35);s.mat('ring1',(.95,.62,.10),rough=.25);s.mat('ring2',(.95,.93,.88),rough=.25);s.mat('blue',(.12,.42,.66),rough=.35);s.mat('wood',(.52,.34,.18),(.66,.46,.26),rough=.6,scale=4,strat=.6);s.mat('towel',(.20,.62,.62),(.30,.72,.70),rough=.95,scale=14,bump=.1)
s.mat('snow',(.86,.90,.96),(.95,.96,.98),rough=.8,scale=2,bump=.05,trans=.1);s.mat('lamp',(0,0,0),e=(62,39,19));s.mat('strip',(0,0,0),e=(24,15,7));s.mat('red',(0,0,0),e=(40,5,1.5));s.mat('scr',(0,0,0),e=(1.2,3.8,3.2))
X,Hh,z0,z1=3.7,3.75,-6.2,5.0
for i in range(7):
    for j in range(11):s.box((-X+.53+i*1.057,-.03+rg.uniform(-.004,.004),z0+.5+j*1.02),(.52,.03,.50),'floor',bev=.01)
s.box((0,-.1,-.6),(4,.03,6),'dark')
for sg in(-1,1):
    s.box((sg*(X+.1),1.4,-.6),(.1,1.5,5.7),'wall');s.box((sg*(X-.42),3.25,-.6),(.09,.78,5.7),'wall',R=rot('z',sg*43))
    for z in np.arange(-5.4,5,1.5):
        s.box((sg*(X-.06),1.4,z),(.09,1.42,.08),'wall2',bev=.02);s.box((sg*(X-.47),3.2,z),(.09,.78,.08),'wall2',R=rot('z',sg*43),bev=.02)
        for k in range(2):s.box((sg*(X-.10),rg.uniform(.5,2.2),z+.75),(.09,rg.uniform(.15,.35),rg.uniform(.2,.5)),rg.choice(['wall2','dark','haz']),bev=.02)
    for y,r,m in((2.62,.06,'metal'),(2.42,.035,'dark')):s.tube([(sg*(X-.2),y,z) for z in np.linspace(-6,4.8,6)],r,m,12)
s.box((0,Hh+.1,-.6),(X,.1,5.7),'wall');s.box((0,Hh/2,z0-.1),(X+.2,Hh/2+.1,.1),'wall')
for z in(-3.4,-.6,2.2):s.box((0,Hh-.05,z),(.9,.05,.12),'dark',bev=.02);s.box((0,Hh-.11,z),(.8,.015,.07),'lamp')
# ramp doorway with chamfered frame, ramp going down, struts
W0,HT=2.75,3.05
for sg in(-1,1):s.box((sg*(W0+.6),Hh/2,z1),(.62,Hh/2+.1,.14),'wall2',bev=.03);s.box((sg*(W0-.12),HT-.10,z1),(.13,.62,.15),'wall2',R=rot('z',sg*45),bev=.02);s.box((sg*(W0-.02),1.45,z1-.16),(.05,1.3,.03),'haz')
s.box((0,HT+.42,z1),(X,.42,.14),'wall2',bev=.03);s.box((0,HT+.05,z1-.16),(2.3,.05,.03),'haz')
for sg in(-1,1):ball(s,(sg*(W0+.45),2.75,z1-.2),.09,'red',12)
Rr=rot('x',14);s.box((0,-.52,z1+2.1),(2.6,.07,2.2),'floor',R=Rr,bev=.02)
for k in range(8):s.box((0,-.03-.128*k,z1+.35+.52*k),(2.45,.02,.05),'metal',R=Rr)
for sg in(-1,1):s.cyl((sg*2.62,2.5,z1+.1),(sg*2.55,-.5,z1+2.8),.05,'metal',14)
# snowfield, drifts creeping in
H=lambda XX,ZZ:(-1.12+.9*(fbA(XX*.06,XX*0,ZZ*.06,5)-.5)*np.clip((ZZ-8)/12,0,1)*4+.10*np.clip(ZZ-24,0,None)+(fbA(XX*.4,XX*0+2,ZZ*.4,3)-.5)*.25).astype(np.float32)
terrain(s,H,-60,60,5.3,120,360,360,'snow')
HD=lambda XX,ZZ:(-.05+np.clip((ZZ-1.7)*.095,0,None)*(1+.9*(fbA(XX*.9,XX*0,ZZ*.9,4)-.3))*(.55+.55*np.clip(np.abs(XX)/2.4,0,1.2))*np.clip((5.6-ZZ)*2,0,1)+(fbA(XX*3,XX*0,ZZ*3,3)-.5)*.02).astype(np.float32)
terrain(s,HD,-2.9,2.9,1.2,5.6,240,200,'snow')
for i in range(8):x=rg.uniform(-26,26);z=rg.uniform(20,70);h=rg.uniform(3,9)*(1+z*.012);s.add(rock(s,'snow',i,1.,.10,.5,0,(.5,1.6,.5)),(x+(9 if x>0 else -9),at(H,x,z)+h*.2,z),scale=h*.6)
# the holiday party
Y=lambda x,z:max(0,at(HD,x,z)) if z>1.3 else 0.
def P(i,x,z,yaw,**k):return human(s,O[i]['top'],(x,Y(x,z)-.01,z),yaw,outfit=O[i],res=.0095,**k)
def brim(r,yaw,look=(0,0,1),rr=.29):hat(s,r['head']+[0,.055,0],'straw',rr,.12,'band',up=rot('y',yaw)@nz(np.array([0,1,0])-np.array(look)*look[1]*1.0+[0,0,-.12]))
# 0: centre, umbrella blown inside out
r=P(0,.55,2.75,-4,lh=(.10,1.32,.30),rh=(-.06,1.12,.30),le=(1,-.5,0),re=(-1,-.5,0),pelvis=(0,.93,-.06),chest=(0,1.33,-.16),lf=(.15,0,.12),rf=(-.15,0,-.16),look=(0,.2,1));brim(r,-4)
b=r['r'];tp=r['l']+(r['l']-r['r'])*5.2;s.cyl(b-(tp-b)*.12,tp,.016,'wood',10);ax=nz(tp-b);u=nz(np.cross(ax,[0,0,1]));v=np.cross(ax,u)
for k in range(10):
    a0,a1=np.radians(36*k),np.radians(36*k+36);n=9;A=[]
    for a in(a0,(a0+a1)/2,a1):
        t=np.linspace(.02,1,n);R=1.12*np.sin(t*1.35)*(1-.05*(a==(a0+a1)/2));Q=tp[None]+ax*((.62*t**2.0-.05)[:,None])+(np.cos(a)*u+np.sin(a)*v)*R[:,None];Q[:,2]-=.12*t**2;A.append(Q)
    V=np.concatenate(A);F=[[j*n+i,j*n+i+1,j*n+i+n] for j in range(2) for i in range(n-1)]+[[j*n+i+1,j*n+i+n+1,j*n+i+n] for j in range(2) for i in range(n-1)];s.mesh(V,F,'u1' if k%2 else 'u2');s.tube(A[0],.007,'metal',5)
# 1: swim ring at the waist, arms out
r=P(1,1.75,1.65,-14,lh=(.60,1.12,.12),rh=(-.60,1.05,.12),le=(0,-.6,-1),re=(0,-.6,-1),lf=(.15,0,.04),rf=(-.15,0,-.02),look=(-.15,.1,1));brim(r,-14,rr=.27);c=np.array([1.75,Y(1.75,1.65)+1.02,1.65])
for k in range(12):
    a=np.radians(np.linspace(30*k,30*k+30,7));s.tube(np.stack([np.cos(a)*.37,0*a,np.sin(a)*.37],1)@rot('x',7).T+c,.135,'ring1' if k%2 else 'ring2',18,cap=False)
# 2: deck chair under one arm, bucket and spade in hand
r=P(2,-.75,1.55,9,lh=(.27,.90,.10),rh=(-.32,.84,.04),lf=(.12,0,.10),rf=(-.13,0,-.10),look=(.2,.05,1));brim(r,9)
q=np.array([-1.18,Y(-.9,1.5)+.86,1.55]);R=rot('y',4)@rot('x',-12)
for dx in(-.05,.05):
    for dy in(-.26,.26):s.box(q+R@np.array([dx,dy,0]),(.02,.025,.62),'wood',R=R,bev=.005)
s.box(q,(.012,.24,.48),'u1',R=R);s.box(q+[.03,0,0],(.012,.24,.40),'u2',R=R)
s.lathe([(0,-.30),(.09,-.30),(.13,-.04),(.125,-.04),(.085,-.29)],r['l']-[0,.03,0],'blue',22);s.cyl(r['l']-[0,.24,0],r['l']+[.05,.20,.03],.012,'wood',8);s.box(r['l']+[.055,.24,.03],(.05,.07,.008),'ring1',R=rot('z',-10),bev=.004)
# 3: at the wall panel, urgently pulling the ramp lever
r=P(3,-2.75,2.55,-62,lh=(-.02,1.42,.50),rh=(-.16,1.36,.48),pelvis=(0,.90,-.16),chest=(0,1.26,-.30),lf=(.14,0,.22),rf=(-.13,0,-.28),look=(.7,.1,1));brim(r,-62,rr=.25)
c=(r['l']+r['r'])/2;s.box((-3.5,1.42,2.95),(.14,.34,.28),'haz',bev=.03);s.cyl((-3.40,1.30,2.92),c,.018,'metal',10);ball(s,c,.045,'band',12);s.box((-3.35,1.60,2.95),(.01,.05,.12),'red')
# 4: already wrapped in a beach towel, retreating
P(4,2.45,.35,-24,lh=(.05,1.22,.20),rh=(-.05,1.20,.20),le=(1,-.6,0),re=(-1,-.6,0),lf=(.09,0,.14),rf=(-.09,0,-.10),pelvis=(0,.90,-.05),chest=(0,1.27,.05),look=(0,-.25,1))
robe(s,'towel',(2.45,.52,.33),1.02,.36,.15,7,.10,3);limbs(s,[((0,1.50,0),(0,1.68,.0),.155,.140,.05)],'towel',(2.44,0,.36),res=.012)
# beach kit left on deck
s.box((-2.5,.24,.1),(.42,.24,.28),'blue',R=rot('y',16),bev=.04);s.box((-2.5,.50,.1),(.44,.04,.30),'ring2',R=rot('y',16),bev=.03);ball(s,(-1.65,.26,-.35),.26,'ring1',26)
for k in range(3):a=k*120;s.tube([(-1.65+.263*np.sin(t)*np.cos(np.radians(a)),.26+.263*np.cos(t),-.35+.263*np.sin(t)*np.sin(np.radians(a))) for t in np.linspace(0,np.pi,16)],.022,'ring2' if k else 'band',8)
s.box((2.9,.35,-2.3),(.5,.35,.5),'wall2',R=rot('y',-8),bev=.04);s.box((-2.9,.45,-2.6),(.45,.45,.6),'haz',R=rot('y',5),bev=.04);s.box((-3.62,1.8,-1.2),(.03,.25,.4),'scr')
for i in range(1500):                                          # snow on the wind
    z=rg.uniform(.6,16);x=rg.uniform(-2.6,2.6)*(1 if z<5 else 2.5);y=rg.uniform(.1,3)
    if z<1.5 and rg.random()<.6:continue
    ball(s,(x,y,z),np.array([.007,.007,.016])*rg.uniform(.6,1.5),'snow',5)
sn=(.22,.80,.62);E,D=sky((.86,.92,1.0),(.52,.66,.84),sn,(1.,.95,.9),.35,tight=5,fall=1.6);E*=1.5
shoot(s,opt,N,ex=1.05,bl=.18,vig=.28,con=1.10,sat=1.14,cam=(.25,1.75,-4.6),tgt=(.05,1.55,4),fov=52,env=E,portal=[(-W0,0,z1+.2),(2*W0,0,0),(0,HT,0)],fog=.022,fogbox=[-60,-3,1.0,60,30,120],fogc=(.97,.98,.99),fogg=.35,clamp=5,depth=6,envcam=.62,sun=(.22,.80,.62),sunc=(4.6,5.2,6.2),sunr=.33)
