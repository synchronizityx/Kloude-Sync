"""GAME SET / 2. A bent-light black hole and one small ship. Light paths are integrated around the mass; the disc is procedural."""
from _start import *
from numba import njit, prange
from kloudray.noise import fb
from kloudray.engine import grade
N="g02_black_hole";opt=options(N,24);W,Hh=int(2560*opt.scale),int(1440*opt.scale)
@njit(parallel=True,fastmath=True)
def hole(W,H,cam,w,u,v,th,sx,sy,nd,e1,e2):
    out=np.zeros((H,W,3),np.float32)
    for y in prange(H):
        for x in range(W):
            px=(2*(x+.5)/W-1)*th*W/H+sx;py=(1-2*(y+.5)/H)*th+sy;d=w+u*px+v*py;d=d/np.sqrt((d*d).sum());p=cam.copy();hx=p[1]*d[2]-p[2]*d[1];hy=p[2]*d[0]-p[0]*d[2];hz=p[0]*d[1]-p[1]*d[0];h2=hx*hx+hy*hy+hz*hz
            T=1.;cr=0.;cg=0.;cb=0.;side=(p*nd).sum();fell=False
            for i in range(1500):
                r2=(p*p).sum();r=np.sqrt(r2)
                if r<1.01:
                    fell=True;break
                if r>62 and (p*d).sum()>0:break
                dt=.028*r if r>2.2 else .03;dn=abs((d*nd).sum())
                if r<15 and dn>1e-6:dt=min(dt,.45*abs(side)/dn+.004)
                d=d-p*(1.5*h2/(r2*r2*r))*dt;p2=p+d*dt;s2=(p2*nd).sum()
                if s2*side<0:                                              # crossed the disc plane
                    f=side/(side-s2);q=p+(p2-p)*f;R=np.sqrt((q*q).sum())
                    if 2.35<R<13.5:
                        a=np.arctan2((q*e2).sum(),(q*e1).sum());sw=a+9.5/np.sqrt(R)+R*.10
                        cx_=np.cos(sw);sy_=np.sin(sw);wr=R+.55*(fb(cx_*3+2,sy_*3+R*.4,R*.9+4,3)-.5);n=fb(cx_*2.1+5+wr*.83,sy_*2.1-wr*.61,wr*1.9+cx_*.7,3);m=.5*fb(cx_*5.2+wr*2.9,sy_*5.2+wr*2.1+7,wr*4.6-sy_*1.3,2)+.5*fb(sy_*4.1-wr*3.7+11,cx_*4.4+wr*3.1,wr*5.3+cx_*1.9,2);k=min(1.,max(0.,(n*.62+m*.38-.36)*3.1));edge=min(1.,(R-2.35)*1.6)*min(1.,max(0.,(13.5-R)/6.5))**1.3
                        # approaching side a little brighter
                        tx=-np.sin(a);ty=np.cos(a);vel=(tx*(e1*d).sum()+ty*(e2*d).sum())/np.sqrt((d*d).sum());bo=(1-.42*vel/np.sqrt(R*.6))**3
                        g=edge*(.10+1.5*k)*bo;hot=min(1.,max(0.,(6.5-R)/4.));I=g*(.25+3.6/(1+(R-2.2)**1.35))
                        cr+=T*I*(1.0*hot+.42*(1-hot));cg+=T*I*(.62*hot+.40*(1-hot));cb+=T*I*(.34*hot+.52*(1-hot));T*=1-min(.93,edge*(.22+.9*k))
                side=s2;p=p2
                if T<.02:break
            if not fell and T>.02:
                d=d/np.sqrt((d*d).sum());n=fb(d[0]*2.6+7+1.4*fb(d[0]*3,d[1]*3,d[2]*3,3),d[1]*2.6,d[2]*2.6,6);n2=fb(d[0]*6+1,d[1]*6+9,d[2]*6,5);z=max(0.,n-.44)*2.4*(.4+n2)
                c0=.004+z*.026;c1=.007+z*.045;c2=.013+z*.070;q=max(0.,fb(d[0]*3+20,d[1]*3,d[2]*3,5)-.54)*.55;c0+=q*.20;c1+=q*.09;c2+=q*.13
                g=260.;i0=np.floor(d[0]*g);i1=np.floor(d[1]*g);i2=np.floor(d[2]*g);hs=np.abs(np.sin(i0*12.9898+i1*78.233+i2*37.719)*43758.5453)%1.
                if hs>.9972:
                    f0=d[0]*g-i0-.5;f1=d[1]*g-i1-.5;f2=d[2]*g-i2-.5;b=np.exp(-(f0*f0+f1*f1+f2*f2)*26)*((hs-.9972)/.0028)**2*3.4;c0+=b*.9;c1+=b*.95;c2+=b*1.1
                cr+=T*c0;cg+=T*c1;cb+=T*c2
            out[y,x,0]=cr;out[y,x,1]=cg;out[y,x,2]=cb
    return out
cam=np.array([0.,0.,-25.]);w=nz(np.array([.0,0,1.]));u=np.array([-1.,0,0]);v=np.array([0,1.,0]);tilt=rot('z',-21)@rot('x',-13);nd=tilt@np.array([0,1.,0]);e1=tilt@np.array([1.,0,0]);e2=tilt@np.array([0,0,1.])
if not opt.regrade:np.save(work(N+'.npy'),hole(W,Hh,cam,w,u,v,np.tan(np.radians(21)),-.20,-.035,nd,e1,e2))
bg=np.load(work(N+'.npy'))
s=Scene();metals(s);lights(s,engine=(30,54,80));sp=np.array([15.5,-9.0,64.]);R=rot('y',-118)@rot('x',-7)@rot('z',10);hauler(s,sp,R,1.0,lod=1.2)
cm,tg,uu,fv=(0,0,0),(0,0,50),(0,1,0),42
def fx(c,d,k):
    b=cv2.GaussianBlur(bg,(0,0),.5*k+.1);m=cv2.GaussianBlur((d>0).astype(np.float32),(0,0),.45*k+.05)[...,None];c=b*(1-m)+c;pr=projector(cm,tg,uu,fv,c.shape[1],c.shape[0]);v_=R@np.array([0,0,1.])
    return plumes(c,d,k,pr,[(sp+R@np.array([x,y,z-.1]),sp+R@np.array([x,y,z-.1])-v_*(11 if r>.6 else 5),r) for x,y,z,r in ENGINES],col=(.35,.62,1.),gain=.8)
shoot(s,opt,N,ex=1.25,bl=.18,vig=.22,con=1.15,sat=1.12,paintv=.40,fx=fx,cam=cm,tgt=tg,up=uu,fov=fv,sun=(-.78,.40,.30),sunc=(11,7.2,4.4),sunr=.05,env=np.full((8,16,3),.035,np.float32)*np.array([.7,.9,1.3],np.float32),envcam=0,clamp=5)
