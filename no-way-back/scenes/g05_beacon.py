"""GAME SET / 5. The navigation beacon, planted and running, storm coming in. Provisional beacon design."""
from _start import *
N="g05_beacon";opt=options(N,36);s=Scene();rg=np.random.default_rng(105)
metals(s,hull=(.26,.27,.27),hull2=(.42,.42,.40));lights(s,amber=(150,70,20),cyan=(4,18,20),engine=(1.2,1.6,2));s.mat('lampw',(0,0,0),e=(30,22,12))
s.mat('rk',(.050,.050,.054),(.16,.150,.140),rough=.55,f0=.05,scale=.7,bump=.15,contrast=2.4,strat=.5);s.mat('mos',(.055,.060,.035),(.16,.15,.07),rough=.95,scale=1.6,bump=.12);s.mat('hill',(.045,.052,.058),(.11,.12,.125),rough=.9,scale=.03,bump=.10,strat=.4)
def H(X,Z):
    o=np.zeros_like(X);q_=fbA(X*.10,o,Z*.10+3,4)*9;e_=np.clip((q_-np.floor(q_)-.45)/.55,0,1);t=(np.floor(q_)+e_*e_*(3-2*e_))/9*3.2;n=fbA(X*.22,o,Z*.22,5);near=np.clip(1-np.hypot(X+1.5,Z-9)/11,0,1);v=-np.clip(Z-15,0,70)*.30*np.exp(-((X-6)/40)**2);r=np.clip(np.abs(X-8)-34,0,200)*.42*np.clip((Z-10)/50,0,1)*(.4+1.2*fbA(X*.02,o,Z*.02,5));far=np.clip(Z-230,0,None)*.42*np.clip(fbA(X*.006+3,o,Z*.006,5)-.36,0,1)*2.6
    return (t*(1-.75*near)+n*1.1*(1-.5*near)+v+r+far-1.4+(fbA(X*1.6,o,Z*1.6,3)-.5)*.14).astype(np.float32)
terrain(s,H,-60,60,-3,90,900,820,'rk',pick=lambda x,y,z,n:(((n>.90)&(fbA((x*.5).astype(np.float32),z*0,(z*.5).astype(np.float32),3)>.52)).astype(int),['rk','mos']));terrain(s,H,-500,500,89,900,500,440,'hill')
for i in range(260):
    x,z=rg.uniform(-26,26),rg.uniform(1.5,42);h=rg.uniform(.10,.8)*(1+rg.random()**6*3)
    if np.hypot(x+1.6,z-9)<2.4:continue
    a=rg.normal(0,1,(9,3))*[1,.55,.8];o=s.sub();o.hull(a,'rk');s.add(o,(x,at(H,x,z)+h*.05,z),rg.uniform(0,360),h*.55)
bx,bz=-1.55,9.0;by=at(H,bx,bz);beacon(s,(bx,by,bz),3.9,ground=lambda x,z:at(H,x,z),glow='amber',rg=rg)
t=np.linspace(0,1,60);cx=bx+.1+t*3.0+.5*np.sin(t*9);cz=bz-.2-1.5*np.sin(t*3.0)-t*1.2;s.tube([(x,at(H,x,z)+.03,z) for x,z in zip(cx,cz)],.022,'dark',8);kx,kz=cx[-1],cz[-1];crate(s,(kx+.35,at(H,kx,kz)+.24,kz),(.36,.23,.26),25);s.box((kx+.35,at(H,kx,kz)+.50,kz),(.20,.03,.15),'accent',R=rot('y',25),bev=.01)
crate(s,(bx-1.75,at(H,bx-1.75,8.2)+.17,8.2),(.27,.16,.20),-30,'accent');s.cyl((bx-1.2,at(H,bx-1.2,8.0)+.05,8.0),(bx-.6,at(H,bx-.6,8.35)+.07,8.35),.028,'chrome',8)
sx,sz=11.5,33.;sy=max(at(H,sx+a,sz+b) for a in(-3,0,3) for b in(-4,0,4));hauler(s,(sx,sy+2.82,sz),rot('y',-148),1.0,gear=True,ramp=True)
sn=(.25,.20,1);D=directions();el=D[...,1];P=D/np.maximum(.09,el[...,None]+.07);w=fbA(P[...,0]*.35,P[...,2]*.5,P[...,0]*0+2,4)*1.6;q=fbA(P[...,0]*.42+w,P[...,2]*.75+w*.6,P[...,0]*0+7,7);q2=fbA(P[...,0]*1.6+w,P[...,2]*2.6,P[...,0]*0+1,5);v=np.clip((q*.72+q2*.28-.33)*2.7,0,1);hz=np.exp(-np.clip(el,0,1)*7)
E=(np.array([.020,.027,.033])+np.array([.155,.205,.225])*(v**1.8)[...,None]*(.45+.9*hz)[...,None]+np.array([.20,.25,.26])*(hz*(.35+.65*np.exp(-(D[...,0]/.5)**2)))[...,None]).astype(np.float32)
shoot(s,opt,N,ex=1.9,bl=.18,vig=.32,con=1.14,sat=1.10,paintv=.42,cam=(.9,by+1.15,.6),tgt=(.35,by+1.95,9.5),fov=47,env=E,sun=nz((.35,.55,.9)),sunc=(.55,.68,.74),sunr=.12,fog=.022,fogh=3.2,fogy=-2,fogc=(.95,.96,.97),fogg=.35,fogbox=[-300,-40,-3,300,60,600],clamp=4,depth=5)
