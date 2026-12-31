"""GAME SET / 8. CONCEPTUAL GAMEPLAY MOCKUP, NOT ACTUAL GAMEPLAY. A contained side-on level: ship at one end, beacon site at the other."""
from _start import *
from kloudray.hud import *
N="g08_planet_gameplay";opt=options(N,30);s=Scene();rg=np.random.default_rng(108)
metals(s);lights(s,engine=(1,1.4,1.8),amber=(40,19,5.5));C=crew(s,suit=(.88,.46,.12),legs=(.16,.18,.22),pack=(.70,.68,.62));C2=crew(s,prefix='b_',suit=(.20,.56,.56),legs=(.16,.18,.22),pack=(.70,.68,.62))
s.mat('rock',(.085,.070,.105),(.24,.19,.25),rough=.85,scale=.55,bump=.13,contrast=2.2,strat=.7);s.mat('turf',(.12,.30,.26),(.32,.52,.38),rough=.95,scale=1.4,bump=.12);s.mat('far1',(.085,.10,.17),(.17,.17,.27),rough=.95,scale=.12,strat=.6);s.mat('far2',(.13,.15,.24),(.24,.23,.33),rough=.95,scale=.08,strat=.6)
s.mat('cry',(.95,.34,.30),(1.0,.62,.40),rough=.12,f0=.07,scale=.6,trans=.5);s.mat('cryg',(0,0,0),e=(9,2.4,1.5));s.mat('stem',(.10,.22,.22),rough=.7);s.mat('bulb',(0,0,0),e=(1.2,7.5,6.0));s.mat('leafc',(.10,.42,.38),(.26,.62,.46),rough=.5,scale=2,trans=.45);s.mat('leafp',(.52,.22,.50),(.72,.38,.60),rough=.5,scale=2,trans=.45);s.mat('steam',(.8,.85,.85),rough=1)
P=lambda X,y,z=0:np.array([-X,y,z],float)
# ground line of the level: (x from, x to, top height)
SEG=[(-26,-8.3,0.),(-5.9,-.6,0.),(1.9,6.2,1.55),(6.2,9.4,3.1),(11.7,26,2.35)]
PIT=[(-8.6,-5.6,-4.0),(-.9,2.2,-4.0),(9.1,12.0,-4.0)]
def ground(x,Y,Z):
    X=-x;f=lambda v,g,a=0:(v*g+a).astype(np.float32);d=np.full(X.shape,9e9,np.float32)
    for a,b,t in SEG+PIT:
        dep=5.5+2*np.sin((a+b)*.7);w=(fbA(f(Y,.32,a),f(Z,.3),f(X,0),4)-.5)*2.0;top=Y-t-.10*(fbA(f(X,.8),f(Y,0),f(Z,.8),3)-.5)*np.clip(1,0,1)-.55*np.clip(Z-2.4,0,9)*(fbA(f(X,.25,3),f(Y,0),f(Z,.25),3))*1.5;und=-(Y-t+dep-1.6*np.abs(np.sin(X*.55+a))-.9*np.sin(X*1.7));q=np.maximum(np.maximum(a-X+w*(Y<t-.5)+np.clip(t-Y,0,5)*.12,X-b+w*(Y<t-.5)+np.clip(t-Y,0,5)*.12),np.maximum(top,und if (b<20 and a>-20 and t>-1) else -(Y+9)));d=np.minimum(d,np.maximum(q,np.abs(Z-2.2)-3.9))
    return d*.8+(fbA(f(X,.9),f(Y,1.3),f(Z,.9),4)-.5)*.62*np.clip((np.min([np.abs(Y-t)+9*((X<a)|(X>b)) for a,b,t in SEG],0)-.05)*3,0,1)
s.sdf(ground,(-22,-9.5,-2.4),(22,4.2,7),.085 if opt.scale>.5 else .14,'rock')
topy=lambda X:next((t for a,b,t in SEG if a<=X<=b),None)
# turf lips and plants
TF=[]
for k in range(4):o=s.sub();[leaf(o,'turf' if k<3 else 'leafp',rg.uniform(.10,.26),.018,.5,rg.uniform(.7,1.5),n=4,yaw=rg.uniform(0,360),base=(rg.uniform(-.2,.2),0,rg.uniform(-.2,.2))) for _ in range(26)];TF.append(o.merge())
for i in range(1500):
    X=rg.uniform(-20,20);t=topy(X);z=rg.uniform(-1.5,4.5)
    if t is not None and fb(X*.35,1.,z*.4,3)>.44:s.add(TF[rg.integers(4)],P(X,t-.06,z),rg.uniform(0,360),rg.uniform(.7,1.5))
RO=[rosette(s,m,rg,11,.8,.10,lift=1.15,droop=.7) for m in('leafc','leafp','leafc')]
for i in range(46):X=rg.uniform(-20,20);t=topy(X);z=rg.choice([rg.uniform(1.4,4.6),rg.uniform(-1.5,-.8)]);t is not None and s.add(RO[rg.integers(3)],P(X,t-.05,z),rg.uniform(0,360),rg.uniform(.5,1.35) if z>0 else .45)
for i in range(34):
    X=rg.uniform(-20,20);t=topy(X);z=rg.uniform(.9,3.6)
    if t is None:continue
    h=rg.uniform(.35,1.3);b=P(X,t,z)+[rg.uniform(-.2,.2),h,0];s.tube([P(X,t-.05,z),P(X,t+h*.6,z),b],.018,'stem',6);ball(s,b,rg.uniform(.045,.10),'bulb',10)
# crystal hazards in the pits and one cluster on the path
def spikes(X,y,n,sc,z0=0.):
    for i in range(n):
        d=nz(rg.normal(0,.42,3)+[0,1,0]);h=rg.uniform(.6,1.5)*sc;w=h*.13;u=nz(np.cross(d,[.3,.1,1]));v=np.cross(d,u);b=P(X+rg.normal(0,.36*sc),y,z0+rg.normal(0,.5));q=[b+u*np.cos(a)*w+v*np.sin(a)*w-d*.2 for a in np.arange(0,6.28,1.047)]+[b+d*h*.75+u*np.cos(a)*w*.9+v*np.sin(a)*w*.9 for a in np.arange(0,6.28,1.047)]+[b+d*h];s.hull(np.array(q),'cry')
    ball(s,P(X,y+.15,z0),.16*sc,'cryg',10)
for X,y,n,k in((-7.1,-4.0,13,1.5),(.6,-3.8,14,1.5),(10.5,-4.0,14,1.7),(4.35,1.55,7,.62)):spikes(X,y,n,k)
# backdrop: leaning needles and arches in two depths
def needle(h,seed):
    q=np.random.default_rng(seed)
    def fn(X,Y,Z):f=lambda v,g:(v*g+seed).astype(np.float32);r=(.13+.05*np.sin(Y*7+seed))*(1-.55*np.clip(Y,0,1))+.05*np.exp(-Y*6);return np.maximum(np.hypot(X-.16*Y**2*np.sin(seed),Z)-r,Y-1)+(fbA(f(X,6),f(Y,9),f(Z,6),4)-.5)*.10
    o=s.sub();o.sdf(fn,(-.45,-.2,-.35),(.45,1.08,.35),.022,'far1');return o
NE=[needle(1,k) for k in range(5)]
for i,(X,z,h) in enumerate(((-13,17,15),(-4.5,20,11),(3.4,18,17),(13.5,16,13),(19,22,18),(-21,24,19),(8.5,30,16),(-9,34,20),(-1,40,22),(17,40,25),(-26,42,26),(28,38,24))):i%4!=3 and s.add(NE[i%5],P(X,-6,z),rg.uniform(0,360),(h*.72,h*1.3,h*.72),remap={'far1':'far2'} if z>28 else None)
def ring(X,Y,Z):f=lambda v,g:(v*g).astype(np.float32);return np.hypot(np.hypot(X/1.15,Y)-7,Z)-1.35-.4*np.sin(np.arctan2(Y,X)*3)+(fbA(f(X,.35),f(Y,.5),f(Z,.35),4)-.5)*1.7
o=s.sub();o.sdf(ring,(-11,-10,-3),(11,10,3),.28,'far2');s.add(o,P(4.5,2.8,46),18,1.5)
# start and goal
hauler(s,P(-17.6,2.86,4.2),rot('y',-90),.92,gear=True,lod=1.1);beacon(s,P(13.9,2.40,.6),2.7,glow='amber',rg=rg);crate(s,P(12.45,2.62,.8),(.30,.22,.24),8,'accent')
crate(s,P(8.35,3.32,.2),(.28,.21,.22),-8,'accent')
# two crew only
human(s,'top',P(-3.6,.02,0),-92,outfit=C,suit=True,pack=True,lf=(.12,.0,.30),rf=(-.12,.10,-.30),lh=(.22,1.05,-.26),rh=(-.20,1.12,.34),pelvis=(0,.90,0),chest=(0,1.30,.10),res=.011)
human(s,'top',P(-9.4,.02,.2),-88,outfit=C2,suit=True,pack=True,lf=(.12,0,.18),rf=(-.12,0,-.20),rh=(-.12,1.22,.42),lh=(.24,.95,-.1),res=.011)
cam,tgt,fov=(0.2,2.3,-41.),(0.2,2.05,0),25.5
sn=(.42,.34,.78);E,D=sky((.92,.50,.36),(.07,.18,.32),sn,(1.4,.8,.5),.35,tight=9,fall=2.9,cloud=.8,cloud_col=(.62,.42,.48),cover=.46,seed=12,stretch=2.0);E=disc(E,D,(-.12,.205,1),.062,(.80,.62,.60),light=(-.6,.5,-.2),haze=.62,seed=2)
clean=work(N+'_clean.png');o_=opt.out;opt.out=clean
shoot(s,opt,N,ex=.80,bl=.17,vig=.24,con=1.18,sat=1.16,paintv=.45,cam=cam,tgt=tgt,fov=fov,env=E,sun=(.30,.62,-.62),sunc=(4.6,3.9,3.3),sunr=.03,fog=.016,fogh=7,fogy=-3,fogc=(.95,.95,.97),fogg=.2,fogbox=[-80,-12,-3,80,40,70],clamp=4)
opt.out=o_
# ------------------------------------------------------- icon-only overlay (placeholder UI)
pr=projector(cam,tgt,(0,1,0),fov,2560,1440);px=lambda X,y:pr(P(X,y,0))[:2]
v=plate(52,48,560,150)+g(130,123,.86,icon('crate',AMBER,8))+bar(196,78,384,38,.42,AMBER,12)+bar(196,130,250,28,.75,TEAL,8)
# level strip: ship to beacon
v+=f'<path d="M960,96 H1600" stroke="{BONE}" stroke-opacity=".4" stroke-width="6" stroke-linecap="round" stroke-dasharray="2 18"/><path d="M960,96 H1155" stroke="{AMBER}" stroke-width="7" stroke-linecap="round"/><circle cx="1155" cy="96" r="13" fill="{AMBER}"/><path d="M930,96 l-34,-15 v30 z" fill="{BONE}" transform="rotate(180 913 96)"/>'+g(1650,96,.70,icon('beacon',TEAL,8))
# jump arcs
def arc(X0,y0,X1,y1,h,c=BONE):
    a,b=px(X0,y0),px(X1,y1);m=px((X0+X1)/2,max(y0,y1)+h*2);return f'<path d="M{a[0]:.0f},{a[1]:.0f} Q{m[0]:.0f},{m[1]:.0f} {b[0]:.0f},{b[1]:.0f}" fill="none" stroke="{c}" stroke-width="6" stroke-dasharray="3 19" stroke-linecap="round"/><circle cx="{b[0]:.0f}" cy="{b[1]:.0f}" r="13" fill="none" stroke="{c}" stroke-width="5"/>'
v+=arc(-1.1,.25,2.5,1.75,1.2)+arc(9.0,3.3,12.3,2.6,1.0)
def ringo(X,y,r,c,ic=None,dy=0):
    a=px(X,y);w=f'<circle cx="{a[0]:.0f}" cy="{a[1]:.0f}" r="{r}" fill="none" stroke="{c}" stroke-width="5" stroke-dasharray="{r*.95:.0f} {r*.62:.0f}"/>';return w+(g(a[0],a[1]-dy,.62,icon(ic,c,8)) if ic else '')
v+=ringo(8.35,3.4,54,AMBER,'crate',104)+ringo(13.9,3.7,140,TEAL)+ringo(4.35,1.9,62,RED,'warn',112)
a=px(-3.6,2.45);v+=f'<path d="M{a[0]-17:.0f},{a[1]:.0f} h34 l-17,22 z" fill="{AMBER}"/>'
overlay(clean,v,N,opt.out);print('wrote',opt.out)
