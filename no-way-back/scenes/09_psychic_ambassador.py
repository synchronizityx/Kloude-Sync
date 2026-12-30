"""IMAGE 09: THE PSYCHIC AMBASSADOR. A plain human silhouette and thought drawn as light. No appearance or technology is established."""
from _start import *
N="09_psychic_ambassador";opt=options(N,32);s=Scene();rg=np.random.default_rng(21)
s.mat('sil',(.014,.012,.022),rough=.7);s.mat('wat',(.012,.012,.03),rough=.06,f0=.05,scale=.7,bump=.012);s.mat('st',(.05,.04,.08),(.10,.08,.14),rough=.6,scale=1.5,bump=.08)
for n,e in dict(gold=(11,5.6,1.7),rose=(8.5,1.9,3.6),teal=(1.2,5.6,6.4),pale=(6.5,5.6,8)).items():s.mat(n,(0,0,0),e=e)
s.quad((-60,0,-20),(-60,0,90),(60,0,90),(60,0,-20),'wat')
s.lathe([(0,.16),(1.15,.15),(1.3,.08),(1.5,-.1)],(3.0,0,4.2),'st',40);s.lathe([(0,.22),(3.2,.20),(3.5,.08),(3.9,-.1)],(-3.9,0,6.2),'st',48)
hp=human(s,'sil',(3.0,.15,4.2),-98,lh=(.36,1.02,.26),rh=(-.34,1.02,.28),le=(1,-.6,-.3),re=(-1,-.6,-.3),look=(0,.16,1),lf=(.10,0,.03),rf=(-.11,0,-.04),res=.008)
A=[]
for x,z,h,y in((-3.0,5.6,1.45,96),(-4.5,6.6,1.75,104),(-5.0,4.9,1.3,84)):
    alien(s,'tall','sil','sil',(x,.2,z),y,h,nod=.6,reach=(.42,1.35,.55),reach2=(-.36,1.38,.5),res=.02);q=np.radians(y);A.append(np.array([x+np.sin(q)*.22*h,.2+2.27*h,z+np.cos(q)*.22*h]))
H=hp['head']
def strand(a,b,lift,m,r,ph,w):                                  # spreads in the middle, gathers at both minds
    t=np.linspace(0,1,64)[:,None];P=a*(1-t)+b*t;env=np.sin(np.pi*t)**.8
    P=P+env*np.array([0,lift,0])+env*w*np.stack([np.sin(t[:,0]*9+ph)*.35,np.sin(t[:,0]*7+ph*1.7)+.55*np.sin(t[:,0]*17+ph*3.1),np.cos(t[:,0]*6+ph)*1.4],1);s.tube(P,r*(.45+.8*env[:,0]),m,5,cap=False)
for i in range(150):
    a=A[i%3];u=i/150;strand(a,H+rg.normal(0,.03,3),(-1.1+4.3*u)+rg.normal(0,.12),['gold','rose','teal','pale'][int((u*3.6+rg.normal(0,.25))%4)],rg.uniform(.0018,.0058),u*7+rg.normal(0,.15),rg.uniform(.10,.36))
# interference petals where the two sides meet
for k in range(9):
    a=np.linspace(0,2*np.pi,120);r=.32+.21*k;f=5;R=r*(1+.13*np.sin(f*a+k*.55));P=np.stack([-.55+R*np.cos(a),3.05+R*np.sin(a),5.0+.25*np.sin(a*3+k)],1);s.tube(P,.0042,['pale','gold','rose'][k%3],5,cap=False)
# soft halo rings on the water around the human
for k in range(2):
    a=np.linspace(0,2*np.pi,90);r=1.75+.55*k;s.tube(np.stack([3+r*np.cos(a),np.full(90,.004),4.2+r*np.sin(a)],1),.0025,'teal',4,cap=False)
D=directions();el=D[...,1];q=fbA(D[...,0]*2.2,D[...,1]*1.2+fbA(D[...,0]*3,D[...,1]*3,D[...,2]*3,3),D[...,2]*2.2+4,5)
E=(np.array([.055,.045,.16])*np.exp(-np.abs(el)*2.0)[...,None]+np.array([.42,.16,.36])*np.exp(-((el-.03)/.10)**2)[...,None]*.55+np.array([.05,.20,.26])*(np.clip(q-.45,0,1)*3*np.clip(el*3,0,1))[...,None]).astype(np.float32)
shoot(s,opt,N,ex=1.35,bl=.24,vig=.32,con=1.08,sat=1.15,cam=(.1,1.35,-3.6),tgt=(-.35,2.25,5),fov=50,env=E,fog=.020,fogc=(.94,.93,.97),fogg=.2,fogbox=[-30,-.1,-5,30,14,40],clamp=4)
