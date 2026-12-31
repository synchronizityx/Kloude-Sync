"""ANIMATED 08: THE EMERGING THREAT. Seamless loop of the still in 08_emerging_threat.py, one path-traced image per frame.
python3 a08_emerging_threat.py [--frames 120] [--only 0,36] then --grade to filter, colour and encode."""
import os, sys, argparse, subprocess
K = os.environ.get("KLOUDRAY", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kloudray")); sys.path.insert(0, K)
from kloudray import *
from kloudray.engine import work, render, load
from kloudray.post import bloom, film, paint, usm, finish
ap = argparse.ArgumentParser(); ap.add_argument("--scale", type=float, default=.375); ap.add_argument("--spp", type=int, default=8); ap.add_argument("--frames", type=int, default=120); ap.add_argument("--fps", type=int, default=24)
ap.add_argument("--depth", type=int, default=3); ap.add_argument("--only"); ap.add_argument("--grade", action="store_true"); ap.add_argument("--out", default=None); a_ = ap.parse_args()
N = "a08_emerging_threat"; NF = a_.frames; TAU = 2*np.pi; D_ = work(f"{N}_{a_.scale}"); os.makedirs(D_, exist_ok=True)
c0 = np.array([0, 2.6, 0]); FOV = 50
def camera(u): return np.array([1.2+.75*np.sin(TAU*u), 6.3+.18*np.sin(TAU*u+1.1), -10.6+.35*np.cos(TAU*u)]), np.array([-.1, 2.35, 1.0])

def build():
    s = Scene(); rg = np.random.default_rng(3)
    s.mat('st',(.11,.095,.10),(.22,.18,.18),rough=.38,f0=.06,scale=.8,bump=.04,contrast=2);s.mat('rib',(.09,.05,.05),(.16,.09,.08),rough=.4,f0=.06,scale=1,bump=.05);s.mat('sil',(.016,.013,.016),rough=.65)
    s.mat('ln',(0,0,0),e=(9,13,14));s.mat('hot',(0,0,0),e=(34,5,1.6));s.mat('seed',(0,0,0),e=(900,860,720));s.mat('slot',(0,0,0),e=(1.6,.2,.1))
    for k in (0,2,4): s.mat(f'dim{k}',(0,0,0),e=(.9,.07,.04))
    for k in range(6):
        r=3.6+k*2.1;y=k*.75;s.lathe([(r,y-1.2),(r,y),(r+2.12,y)],(0,0,0),'st',96)
        if k%2==0:s.lathe([(r-.015,y-.12),(r-.015,y-.06)],(0,0,0),f'dim{k}',96)
    s.lathe([(0,-1.1),(3.65,-1.1)],(0,0,0),'st',64);s.lathe([(16.2,3.7),(16.4,16),(9,22),(3,23)],(0,0,0),'st',64)
    for a in np.arange(0,360,22.5):
        q=np.radians(a);d=np.array([np.cos(q),0,np.sin(q)]);s.tube([d*15.9+[0,3.6,0],d*15.2+[0,10,0],d*12+[0,17.5,0],d*6+[0,22,0]],[.55,.42,.40,.25],'rib',10)
        if int(a/22.5)%2:s.box(d*16.1+[0,8.5,0],(.10,3.0,.14),'slot',R=rot('y',-a))
    s.merge(); W = []   # watchers: body, head and arm kept apart so each can move
    for r,a,h,arm in((4.9,205,1.05,1),(4.7,160,1.0,0),(4.8,78,1.02,1),(4.7,20,1.0,0),(7.0,120,1.08,0),(7.1,136,1.0,0),(6.9,190,1.04,0),(7.0,45,1.05,0),(6.9,62,.98,0),(9.0,100,1.1,0),(9.1,150,1.0,0),(9.0,170,1.05,0),(9.1,30,1.05,0),(9.2,4,1.0,0),(11.3,85,1.1,0),(11.3,112,1.0,0),(11.4,140,1.04,0),(11.3,58,1.05,0),(13.4,95,1.1,0),(13.5,125,1.05,0),(13.4,70,1.0,0),(4.9,300,1.12,0),(7.1,318,1.08,0),(7.0,248,1.05,0)):
        k=int((r-3.6)//2.1);q=np.radians(a);p=np.array([np.cos(q)*r,k*.75,np.sin(q)*r]);yaw=np.degrees(np.arctan2(-p[0],-p[2]))
        b=s.sub();robe(b,'sil',(0,0,0),1.75,.46,.26,7,.07,a);limbs(b,[((-.16,1.70,0),(.16,1.70,0),.13,.13,.08),((0,1.75,0),(0,1.90,.05),.075,.065,.06)],'sil',res=.025);b.merge()
        hd=s.sub();limbs(hd,[((0,1.84,.02),(0,1.98,.10),.068,.06,.06),((0,2.02,.10),(0,2.20,.04),.085,.115,.05)],'sil',res=.025);hd.merge();ar=None
        if arm:ar=s.sub();limbs(ar,[((.22,1.69,0),(.30,1.70,0),.085,.07,.04),((.30,1.70,0),(.42,1.55,.35),.07,.05,.04),((.42,1.55,.35),(.30,1.72,.80),.05,.03,.03)],'sil',res=.025);ar.merge()
        W.append((p,yaw,h,b,hd,ar))
    ship=s.sub();limbs(ship,[((0,0,-.10),(0,0,.14),.045,.025,.02),((-.08,-.01,-.06),(.08,-.01,-.06),.02,.02,.02)],'seed',(0,0,0),0,scale=2.0,res=.01,wob=0);ship.merge()
    B=[]   # branches: same random growth as the still, stored as curves
    def grow(i,p,d,L,g,m,L0):
        P=[p]
        for _ in range(9):d=nz(d+rg.normal(0,.16,3)+nz(p-c0+1e-6)*.10);P.append(P[-1]+d*L/9)
        B.append((i,np.array(P),L0,L,g,m))
        if g<3:
            for j in range(2):grow(i,P[-1],nz(d+rg.normal(0,.55,3)),L*.72,g+1,m if g else ('hot' if rg.random()<.35 else 'ln'),L0+L)
    for i in range(13):
        y=1-2*(i+.5)/13;a=i*2.399;v=np.array([np.cos(a)*np.sqrt(1-y*y),y*.8,np.sin(a)*np.sqrt(1-y*y)]);grow(i,c0+v*.80,v,.80,0,'ln',0.)
    return s,W,ship,B

ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1)); LT=2.12
def pose(s,W,ship,B,u):
    """Everything that moves, at loop position u in 0..1. All motion is periodic in u."""
    for j,(p,yaw,h,b,hd,ar) in enumerate(W):
        f=j*2.399;R=rot('y',yaw+1.2*np.sin(TAU*u+f))@rot('z',.7*np.sin(TAU*u+f*1.7))@rot('x',1.0+1.0*np.sin(TAU*u+f));s.add(b,p,R=R,scale=h)
        Rh=rot('y',11*np.sin(TAU*u+f*1.3))@rot('x',5*np.sin(TAU*(1+j%2)*u+f));pv=np.array([0,1.84,.02]);s.add(hd,p+h*(R@(pv-Rh@pv)),R=R@Rh,scale=h)
        if ar:
            k=ss(.5-.5*np.cos(TAU*(u+(.0 if j==0 else .5))));Ra=rot('x',34*(1-k)-7*k)@rot('y',6*np.sin(TAU*u+f));pv=np.array([.25,1.70,0]);s.add(ar,p+h*(R@(pv-Ra@pv)),R=R@Ra,scale=h)
    s.add(ship,c0+[.05*np.sin(TAU*u),.045*np.sin(TAU*2*u),.04*np.cos(TAU*u)],R=rot('y',40+14*np.sin(TAU*u))@rot('z',12*np.sin(TAU*u+.8)))
    for i,P,L0,L,g,m in B:   # each tree reaches out, holds while a pulse runs along it, then drains away
        q=(u+i*.618034)%1;head=LT*ss(q/.34);tail=LT*ss((q-.74)/.26);a,b=max(0,(tail-L0)/L),min(1,(head-L0)/L)
        if b-a<.02:continue
        t=np.linspace(a,b,max(3,int(np.ceil((b-a)*12))+1));x=np.linspace(0,1,10);C=np.stack([np.interp(t,x,P[:,k]) for k in range(3)],1)
        C=C+(np.sin(TAU*u+i+P[0]*3)*.028*((L0+t*L)/LT)[:,None]);r=.009*.72**g+.0028;S=L0+t*L;pl=LT*1.15*(q-.30)/.44;rr=r*(1+1.7*np.exp(-((S-pl)/.10)**2)*(.28<q<.78))
        s.tube(C,rr,m,5,cap=False)
    for r,t,z,n in((.55,0,10,2),(1.35,25,-14,1),(2.35,-12,8,-1),(2.95,8,-20,1)):
        a=np.linspace(0,TAU*(.62 if r>1 else .9),70)+r*2+TAU*n*u;w=1.6*np.sin(TAU*u+r);s.tube(np.stack([np.cos(a)*r,a*0,np.sin(a)*r],1)@rot('x',t+w).T@rot('z',z-w).T+c0,.0095,'hot' if r in(1.35,2.95) else 'ln',5)
    for k in (0,2,4):v=1+.45*np.sin(TAU*(2*u-k*.16));s.m[s.names[f'dim{k}']][6:9]=[.9*v,.07*v,.04*v]
    v=1+.35*np.sin(TAU*u+2);s.m[s.names['slot']][6:9]=[1.6*v,.2*v,.1*v]

if not a_.grade:
    s,W,ship,B=build();T,Nn,I=s.t[:],s.n[:],s.i[:];todo=[int(x) for x in a_.only.split(',')] if a_.only else range(NF)
    for f in todo:
        o=f"{D_}/f{f:04d}.npz"
        if os.path.exists(o):continue
        s.t,s.n,s.i=T[:],Nn[:],I[:];u=f/NF;pose(s,W,ship,B,u);cam,tgt=camera(u)
        s.write(work(N+".scn"),2560,1440,a_.spp,a_.depth,cam=tuple(cam),tgt=tuple(tgt),fov=FOV,sun=(.12,1,.10),sunc=(0,0,0),fog=.010,fogc=(.95,.92,.92),fogg=.15,clamp=4,seed=1+f*104729)
        render(work(N+".scn"),work(N+".raw"),a_.scale);c,d,n=load(work(N+".raw"));np.savez(o+".tmp.npz",c=c.astype(np.float16),d=d.astype(np.float16));os.replace(o+".tmp.npz",o);print("frame",f,flush=True)
    sys.exit()

# ---- second pass: motion-compensated averaging over neighbouring frames (removes flicker), then the NWB grade
R=4; cache={}
def get(f):
    f%=NF
    if f not in cache:
        z=np.load(f"{D_}/f{f:04d}.npz");cache[f]=(z['c'].astype(np.float32),z['d'].astype(np.float32))
    return cache[f]
def basis(u):
    o,t=camera(u);w=nz(t-o);r=nz(np.cross(w,[0,1,0]));return o,w,r,np.cross(r,w)
def smooth(f,rad=R):
    c,d=get(f);H,Wd=d.shape;th=np.tan(np.radians(FOV/2));yy,xx=np.mgrid[0:H,0:Wd].astype(np.float32);o,w,r,v=basis(f/NF)
    q=w+r*(((xx+.5)/Wd*2-1)*th*Wd/H)[...,None]+v*((1-(yy+.5)/H*2)*th)[...,None];q/=np.linalg.norm(q,axis=-1,keepdims=True);X=o+q*d[...,None]
    A=c.copy();Z=np.ones((H,Wd),np.float32);lim=c.max(-1)
    for k in range(-rad,rad+1):
        if not k:continue
        c2,d2=get(f+k);o2,w2,r2,v2=basis(((f+k)%NF)/NF);e=X-o2;zz=e@w2;mx=((e@r2)/zz/(th*Wd/H)+1)*Wd/2-.5;my=(1-(e@v2)/zz/th)*H/2-.5;mx,my=mx.astype(np.float32),my.astype(np.float32)
        cc=cv2.remap(c2,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(-1,-1,-1));dd=cv2.remap(d2,mx,my,cv2.INTER_LINEAR);dist=np.linalg.norm(e,axis=-1)
        g=np.exp(-.5*(k/(rad*.55))**2)*(np.abs(dd-dist)<.02*dist)*(cc.min(-1)>=0)*(np.maximum(lim,cc.max(-1))<2.5)*(np.abs(cc.max(-1)-lim)<.35*(cc.max(-1)+lim)+.02);A+=cc*g[...,None];Z+=g
    for k in [k for k in cache if min((k-f)%NF,(f-k)%NF)>rad+1]:del cache[k]
    return A/Z[...,None]
G=work(N+"_png");os.makedirs(G,exist_ok=True);todo=[int(x) for x in a_.only.split(',')] if a_.only else range(NF)
for f in todo:
    c=smooth(f,0 if a_.only else R);k=c.shape[1]/2560;im=paint(film(bloom(c,.2,k),1.35),max(2,5*k),.55);finish(usm(im,1.3*max(k,.5),.38),f"{G}/{f:04d}.png",vig=.48,con=1.1,sat=1.3,grain=.007,seed=f)
if not a_.only:
    out=a_.out or work(N+".mp4");subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(a_.fps),"-i",f"{G}/%04d.png","-c:v","libx264","-crf","16","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",out],check=True);print("wrote",out)
