"""SET 2 / 9. Arcade-style run: one small ship, one bright trail, clear gaps between big readable hazards. No HUD."""
from _start import *
N="s2_09_arcade_run";opt=options(N,24);s=Scene();rg=np.random.default_rng(90)
s.mat('hull',(.78,.76,.70),(.92,.90,.84),rough=.45,scale=.9,bump=.02,contrast=2);s.mat('dark',(.07,.07,.09),rough=.5);s.mat('metal',(.6,.58,.54),rough=.3,metal=1);s.mat('trim',(.95,.34,.06),rough=.45,scale=2)
s.mat('glow',(0,0,0),e=(70,110,120));s.mat('win',(0,0,0),e=(24,18,9));s.mat('tr',(0,0,0),e=(15,6.2,1.2));s.mat('tr2',(0,0,0),e=(5,14,17))
s.mat('ra',(.16,.12,.34),(.34,.26,.56),rough=.8,scale=.35,bump=.12,contrast=2);s.mat('rb',(.44,.16,.30),(.70,.32,.40),rough=.8,scale=.35,bump=.12,contrast=2);s.mat('rc',(.08,.26,.38),(.18,.46,.54),rough=.8,scale=.35,bump=.12,contrast=2)
s.mat('cry',(.20,.92,.80),(.60,.98,.88),rough=.12,f0=.06,scale=.5,trans=.55);s.mat('cry2',(.98,.62,.20),(.99,.82,.40),rough=.12,f0=.06,scale=.5,trans=.55);s.mat('ember',(0,0,0),e=(1.6,4.2,5.2));s.mat('ice',(.86,.95,.98),rough=.4,trans=.4)
def cluster(rm,cm,seed,n=14):                                 # rock with a crown of crystals
    q=np.random.default_rng(seed);o=rock(s,rm,seed,1.,.045,.45,.4)
    for i in range(n):
        d=nz(q.normal(0,1,3)+[0,.5,-.4]);h=q.uniform(.35,.95);w=h*q.uniform(.12,.2);u=nz(np.cross(d,[.2,.3,1]));v=np.cross(d,u);b=[];a0=q.uniform(0,6)
        for k in range(6):a=a0+k*np.pi/3;e=u*np.cos(a)+v*np.sin(a);b+=[d*.55+e*w*.8,d*(.75+h*.6)+e*w]
        b.append(d*(.9+h));o.hull(np.array(b),cm)
    return o.merge()
K=[cluster('ra','cry',1),cluster('rb','cry2',2),cluster('rc','cry',3,9),cluster('ra','cry2',4,8),cluster('rb','cry',5,6)]
RR=lambda:rot('x',rg.uniform(0,360))@rot('y',rg.uniform(0,360))@rot('z',rg.uniform(0,360))
# flight path in the picture plane, left to right (picture right is -x)
pth=lambda u:np.stack([46-92*u,7.2*np.sin(u*8.6+.55)*(1-.12*u),60+5*np.sin(u*6)],-1)
U=np.linspace(.02,.60,170);Pp=pth(U);tail=np.linspace(0,1,170)
s.tube(Pp[:-5],.04+.30*tail[:-5]**1.6,'tr',12);s.tube(Pp[:-5]+[0,.0,-.35],.03+.20*tail[:-5]**2,'tr2',10)
for g in(-1,1):s.tube(Pp[60:-5]+np.stack([0*tail[60:-5],g*1.15+0*tail[60:-5],0*tail[60:-5]],1),.02+.09*tail[60:-5]**2,'tr',8)
c=pth(np.array(.635));t=nz(pth(np.array(.645))-pth(np.array(.625)));sd=nz(np.cross([0,1,0],t));up=np.cross(t,sd);B=np.stack([sd,up,t],1)@rot('z',34);ship(s,'hull','dark','glow','win','metal',c,B,.92,trim='trim',res=.07)
# hazards placed to make the path read
for (u,off,r,k) in((.10,-8.0,3.4,2),(.21,8.4,3.8,1),(.315,-8.2,4.2,0),(.45,9.2,4.0,3),(.555,-8.6,3.7,4),(.74,8.6,4.6,0),(.865,-7.6,4.4,1),(.98,8.0,4.6,2)):
    p=pth(np.array(u));s.add(K[k],(p[0],p[1]+off,60+rg.uniform(-2,2)),scale=r,R=RR())
for x,y,z,r,k in((40,-17,48,5.5,3),(-34,19,46,6,4),(8,21,50,4,0),(-6,-20,45,5,1)):s.add(K[k],(x,y,z),scale=r,R=RR())
for i in range(130):
    z=rg.uniform(78,190);x=rg.uniform(-.62,.62)*z;y=rg.uniform(-.36,.36)*z;s.add(K[rg.integers(5)],(x,y,z),scale=rg.uniform(.6,3.6)*(1+z*.004),R=RR())
SH=[]
for i in range(6):o=s.sub();o.hull(rg.normal(0,1,(9,3))*[.5,1.,.4],['ra','rb','rc','cry','cry2','ra'][i]);SH.append(o.merge())
for i in range(260):
    u=rg.uniform(0,1);p=pth(np.array(u));o=rg.uniform(3.8,17)*rg.choice([-1,1]);s.add(SH[rg.integers(6)],(p[0]+rg.normal(0,2),p[1]+o,60+rg.uniform(-9,8)),scale=rg.uniform(.10,.5),R=RR())
# two burning streakers crossing behind
for a,b,r in(((-44,25,88),(6,9,80),1.5),((-10,-29,92),(38,-13,84),1.2)):
    a,b=np.array(a,float),np.array(b,float);s.add(rock(s,'rb',int(r*9),1.,.09,.4).merge(),b,scale=r*1.5);T=np.linspace(0,1,30)[:,None];s.tube(b*(1-T)+a*T,(r*.38*(1-T[:,0])**1.6+.02),'ember',12)
D=directions();q=fbA(D[...,0]*2.6+fbA(D[...,0]*3,D[...,1]*3,D[...,2]*3,4)*1.6,D[...,1]*4.2,D[...,2]*2.6,6);v=np.clip(.5+D[...,1]*2.0+.35*D[...,0],0,1)[...,None]
E=np.array([.03,.26,.42])*v+np.array([.46,.09,.24])*(1-v);E=E*(.45+1.5*np.clip(q-.28,0,1)[...,None]*1.9)+np.array([1.2,.82,.42])*(np.clip(q-.56,0,1)**1.2*3.0)[...,None]
E=disc(E.astype(np.float32),D,(.36,-.17,1),.25,(.95,.62,.42),light=(-.7,.55,-.35),haze=.18,seed=6,soft=.003)
c0=nz((.36,-.17,1));u0=nz(np.cross([0,1,0],c0));v0=np.cross(c0,u0);x,y=(D@u0.astype(np.float32)),(D@v0.astype(np.float32));xr=x*np.cos(.35)+y*np.sin(.35);yr=(-x*np.sin(.35)+y*np.cos(.35))*4.6;rr=np.hypot(xr,yr);ring=np.clip((rr-.32)*60,0,1)*np.clip((.52-rr)*60,0,1)*(.45+.55*np.sin(rr*150)**2)*((np.hypot(x,y)>.247)|(yr<0))*(D@c0.astype(np.float32)>0);E=(E*(1-.75*ring[...,None])+ring[...,None]*np.array([1.05,.80,.62])*.8).astype(np.float32)
def fx(c,d,k):                                                # sideways speed streaks on background and foreground, ship plane stays crisp
    n=max(3,int(26*k));ker=np.zeros((1,2*n+1),np.float32);ker[0]=1/(2*n+1);far=np.where((d==0)|(d>86),1,0).astype(np.float32);near=((d>0)&(d<52)).astype(np.float32);m=cv2.GaussianBlur(np.maximum(far*.75,near),(0,0),2.5*k+.3)[...,None];b=cv2.filter2D(c,-1,ker);w=cv2.filter2D(m[...,0],-1,ker)[...,None];return c*(1-m)+cv2.filter2D(c*m,-1,ker)/np.maximum(w,.05)*m
sn=(.55,.62,-.45)
shoot(s,opt,N,ex=.62,bl=.18,vig=.18,con=1.2,sat=1.18,fx=fx,cam=(0,0,0),tgt=(-1.5,0,60),up=(.03,1,0),fov=31,env=E,sun=sn,sunc=(9.5,8.4,7),sunr=.02,clamp=6,depth=5)
