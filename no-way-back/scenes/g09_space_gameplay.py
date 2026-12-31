"""GAME SET / 9. CONCEPTUAL GAMEPLAY MOCKUP, NOT ACTUAL GAMEPLAY. Top-down flying: steer through the gap, grab the salvage."""
from _start import *
from kloudray.hud import *
N="g09_space_gameplay";opt=options(N,28);s=Scene();rg=np.random.default_rng(109)
metals(s);lights(s,engine=(34,62,92))
s.mat('rk',(.15,.12,.10),(.38,.31,.25),rough=.9,scale=.30,bump=.16,contrast=2);s.mat('rk2',(.10,.11,.13),(.27,.28,.30),rough=.85,scale=.42,bump=.16,contrast=2);s.mat('ice',(.30,.58,.66),(.66,.86,.88),rough=.2,f0=.06,scale=.4,trans=.4,bump=.05);s.mat('spark',(0,0,0),e=(80,38,12))
K=[rock(s,m,k,1.0,.035,.5,.6,sq).merge() for k,(m,sq) in enumerate((('rk',(1,.8,1)),('rk2',(1.2,.8,.9)),('rk',(.85,.9,1.2)),('rk2',(1,.9,.85)),('rk',(1.2,.8,1))))]
RR=lambda:rot('x',rg.uniform(0,360))@rot('y',rg.uniform(0,360))@rot('z',rg.uniform(0,360))
# play field: x right = -world x, y up = world z, camera overhead
P=lambda X,Y,h=0:np.array([-X,h,Y],float)
sp=P(-9.5,-7.5);hd=38;R=rot('y',-hd)@rot('z',14)@rot('x',0);hauler(s,sp,R,1.0);vf=R@np.array([0,0,1.])
BIG=[(-7.0,12.5,4.6,(.50,-.86)),(15.5,-9.5,5.2,(-.80,.60)),(24.5,11.5,4.8,(-.96,-.28))]
for X,Y,r,_ in BIG:s.add(K[rg.integers(5)],P(X,Y,-1),scale=r,R=RR())
for X,Y,r in((-33,16,5.5),(-27,-15.5,7),(35,-15,6),(6,-19.5,3.6),(-20,8,2.2),(8,17.5,2.4),(33,19,3),(-35,-1,2.6),(3.5,5.6,1.1),(17,2.2,.95),(-14.5,17.5,1.7),(29,-3,2.0),(24,-18.5,1.8)):s.add(K[rg.integers(5)],P(X,Y,-1.5),scale=r,R=RR())
for i in range(150):
    X,Y=rg.uniform(-46,46),rg.uniform(-27,27);h=rg.uniform(-70,-14);s.add(K[rg.integers(5)],P(X*(1-h/70),Y*(1-h/70),h),scale=rg.uniform(.6,4.2),R=RR())
tiny=rock(s,'rk2',9,1.0,.28,.6).merge()
for i in range(520):s.add(tiny,P(rg.uniform(-40,40),rg.uniform(-23,23),rg.uniform(-12,2)),scale=rg.uniform(.05,.32),R=RR())
for X,Y,r,d in BIG:                                             # dust shed behind each mover
    for i in range(110):a=rg.exponential(6)+r*.8;q=np.array([X,Y])-np.array(d)*a+rg.normal(0,r*.33,2);s.add(tiny,P(q[0],q[1],rg.uniform(-3,0)),scale=rg.uniform(.05,.36),R=RR())
# salvage: a drifting crate with a blinking light, and an ice lump
o=s.sub();crate(o,(0,0,0),(.95,.7,.8),0,'accent');s.add(o,P(12.2,3.4),R=RR());ball(s,P(12.2,3.4,1.2),.2,'green',12);s.add(rock(s,'ice',21,1.,.06,.5),P(-1.2,-15.5),scale=1.3,R=RR())
hit=sp+R@np.array([4.4,.2,-3.2])
for i in range(40):d=nz(rg.normal(0,1,3)+[1.2*-1,1.,.2]);a=rg.uniform(.1,2.6);s.cyl(hit+d*a,hit+d*(a+rg.uniform(.08,.5)),.035,'spark',5)
D=directions();q=fbA(D[...,0]*3+fbA(D[...,0]*3,D[...,1]*3,D[...,2]*3,4)*1.4,D[...,1]*3,D[...,2]*3,6);E=(np.array([.006,.012,.020])+np.array([.035,.10,.13])*(np.clip(q-.38,0,1)*2.5)[...,None]+np.array([.16,.06,.07])*(np.clip(q-.58,0,1)*3)[...,None]).astype(np.float32)
cam,tgt,up,fov=(0,120,0),(0,0,.001),(0,0,1),20.6
def fx(c,d,k):
    c=stars(c,d,k,900,5,.9);pr=projector(cam,tgt,up,fov,c.shape[1],c.shape[0])
    def pj(p):
        a=pr(p);return a
    items=[(sp+R@np.array([x,y,z-.1]),sp+R@np.array([x,y,z-.1])-vf*(9.5 if r>.6 else 4.5),r) for x,y,z,r in ENGINES];mpp=pr(P(1,0))[0]-pr(P(0,0))[0]
    f=lambda p:(lambda a:(a[0],a[1],a[2]))(pr(p));f2=lambda p:f(np.asarray(p)*[1,0,1]+[0,0,np.asarray(p)[1]*0])
    return plumes(c,d,k,lambda p:(pr(np.array([p[0],0,p[2]]))[0],pr(np.array([p[0],0,p[2]]))[1]-mpp*max(0,(p[1]-.5)) if False else pr(np.array([p[0],0,p[2]]))[1],120.) if not getattr(p,'_r',0) else 0,items,col=(.32,.62,1.),gain=.8) if False else _pl(c,d,k,pr,items,mpp)
def _pl(c,d,k,pr,items,mpp):
    H,W=c.shape[:2];Y,X=np.mgrid[0:H,0:W].astype(np.float32);out=np.zeros_like(c)
    for a,b,r in items:
        x0,y0,_=pr(a);x1,y1,_=pr(b);w0=r*abs(mpp);dx,dy=x1-x0,y1-y0;L=np.hypot(dx,dy);t=((X-x0)*dx+(Y-y0)*dy)/L;q_=np.abs((X-x0)*-dy+(Y-y0)*dx)/L;u=np.clip(t/L,0,1);w=w0*(.95-.5*u);on=np.clip(t/(w0*.35)+1,0,1);out+=(np.exp(-(q_/w)**2*2.2)*on*(1-u)**1.7)[...,None]*np.array([.5,1.,1.6])+(np.exp(-(q_/(w*.42))**2*2.5)*on*(1-u)**3)[...,None]*2.6
    return c+cv2.GaussianBlur(out.astype(np.float32),(0,0),.8*k+.2)
clean=work(N+'_clean.png');o_=opt.out;opt.out=clean
shoot(s,opt,N,ex=1.05,bl=.14,vig=.26,con=1.16,sat=1.14,paintv=.40,fx=fx,cam=cam,tgt=tgt,up=up,fov=fov,env=E,sun=(.55,.62,.45),sunc=(6.8,6.2,5.4),sunr=.015,clamp=5)
opt.out=o_
# ------------------------------------------------------- icon-only overlay (placeholder UI)
pr=projector(cam,tgt,up,fov,2560,1440);px=lambda X,Y:np.array(pr(P(X,Y))[:2]);m=px(1,0)[0]-px(0,0)[0]
def cone(X,Y,r,d):
    c=px(X,Y);a=np.degrees(np.arctan2(-d[1],d[0]));R0,R1=r*m*1.12,r*m*1.12+150;p=lambda R_,t:(c[0]+R_*np.cos(np.radians(t)),c[1]+R_*np.sin(np.radians(t)));A,B,C_,D_=p(R0,a-26),p(R1,a-26),p(R1,a+26),p(R0,a+26);t=p(R1+34,a);n=np.radians(a);w=(np.cos(n),np.sin(n))
    return f'<path d="M{A[0]:.0f},{A[1]:.0f} L{B[0]:.0f},{B[1]:.0f} A{R1:.0f},{R1:.0f} 0 0 1 {C_[0]:.0f},{C_[1]:.0f} L{D_[0]:.0f},{D_[1]:.0f} A{R0:.0f},{R0:.0f} 0 0 0 {A[0]:.0f},{A[1]:.0f} Z" fill="{RED}" fill-opacity=".20" stroke="{RED}" stroke-opacity=".8" stroke-width="4"/><path d="M{t[0]+w[0]*22:.0f},{t[1]+w[1]*22:.0f} L{t[0]-w[1]*20:.0f},{t[1]+w[0]*20:.0f} L{t[0]+w[1]*20:.0f},{t[1]-w[0]*20:.0f} Z" fill="{RED}"/>'
v=''.join(cone(*b) for b in BIG)
n0=px(-9.5+np.sin(np.radians(hd))*9.8,-7.5+np.cos(np.radians(hd))*9.8);c1=px(.2,4.0);c2=px(5,.6);e=px(9.9,2.7)
v+=f'<path d="M{n0[0]:.0f},{n0[1]:.0f} C{c1[0]:.0f},{c1[1]:.0f} {c2[0]:.0f},{c2[1]:.0f} {e[0]:.0f},{e[1]:.0f}" fill="none" stroke="{TEAL}" stroke-width="9" stroke-linecap="round" stroke-dasharray="4 24"/>'
q=px(12.2,3.4);b=72;v+=''.join(f'<path d="M{q[0]+i*b:.0f},{q[1]+j*(b-34):.0f} V{q[1]+j*b:.0f} H{q[0]+i*(b-34):.0f}" fill="none" stroke="{AMBER}" stroke-width="7" stroke-linecap="round"/>' for i in(-1,1) for j in(-1,1))+g(q[0],q[1]-124,.72,icon('crate',AMBER,8))
v+=plate(52,48,600,206)+g(122,102,.62,icon('hull',TEAL,9))+bar(178,80,440,42,.68,TEAL,14)+g(122,196,.62,icon('crate',AMBER,9))+bar(178,176,440,42,.36,AMBER,14)
# small scope, bottom right
cx,cy=2346,1226;v+=f'<circle cx="{cx}" cy="{cy}" r="152" fill="{INK}" fill-opacity=".78" stroke="{BONE}" stroke-opacity=".6" stroke-width="3"/>'+''.join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{BONE}" stroke-opacity=".22" stroke-width="2.5"/>' for r in(52,102))+f'<path d="M{cx},{cy-22} l14,34 l-14,-9 l-14,9 z" fill="{BONE}" transform="rotate({hd} {cx} {cy})"/>'
for X,Y,r,_ in BIG:v+=f'<circle cx="{cx+(X+9.5)*3.3:.0f}" cy="{cy-(Y+7.5)*3.3:.0f}" r="12" fill="{RED}"/>'
v+=f'<rect x="{cx+21.7*3.3-9:.0f}" y="{cy-10.9*3.3-9:.0f}" width="18" height="18" fill="{AMBER}"/>'
overlay(clean,v,N,opt.out);print('wrote',opt.out)
