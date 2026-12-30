"""IMAGE 08: THE EMERGING THREAT. Anonymous figures around an abstract display of one very small ship. No species design implied."""
from _start import *
N="08_emerging_threat";opt=options(N,34);s=Scene();rg=np.random.default_rng(3)
s.mat('st',(.11,.095,.10),(.22,.18,.18),rough=.38,f0=.06,scale=.8,bump=.04,contrast=2);s.mat('rib',(.09,.05,.05),(.16,.09,.08),rough=.4,f0=.06,scale=1,bump=.05);s.mat('sil',(.016,.013,.016),rough=.65)
s.mat('ln',(0,0,0),e=(9,13,14));s.mat('hot',(0,0,0),e=(34,5,1.6));s.mat('seed',(0,0,0),e=(900,860,720));s.mat('dim',(0,0,0),e=(.9,.07,.04));s.mat('slot',(0,0,0),e=(1.6,.2,.1))
# stepped amphitheatre
for k in range(6):
    r=3.6+k*2.1;y=k*.75;s.lathe([(r,y-1.2),(r,y),(r+2.12,y)],(0,0,0),'st',96)
    if k%2==0:s.lathe([(r-.015,y-.12),(r-.015,y-.06)],(0,0,0),'dim',96)
s.lathe([(0,-1.1),(3.65,-1.1)],(0,0,0),'st',64);s.lathe([(16.2,3.7),(16.4,16),(9,22),(3,23)],(0,0,0),'st',64)
for a in np.arange(0,360,22.5):
    q=np.radians(a);d=np.array([np.cos(q),0,np.sin(q)]);s.tube([d*15.9+[0,3.6,0],d*15.2+[0,10,0],d*12+[0,17.5,0],d*6+[0,22,0]],[.55,.42,.40,.25],'rib',10)
    if int(a/22.5)%2:s.box(d*16.1+[0,8.5,0],(.10,3.0,.14),'slot',R=rot('y',-a))
# watchers
def watcher(r,a,h,lean=.0,arm=False):
    k=int((r-3.6)//2.1);q=np.radians(a);p=np.array([np.cos(q)*r,k*.75,np.sin(q)*r]);yaw=np.degrees(np.arctan2(-p[0],-p[2]));o=s.sub()
    robe(o,'sil',(0,0,0),1.75,.46,.26,7,.07,a);b=[((-.16,1.70,0),(.16,1.70,0),.13,.13,.08),((0,1.75,0),(0,1.98,.10),.075,.06,.06),((0,2.02,.10),(0,2.20,.04),.085,.115,.05)]
    if arm:b+=[((.30,1.70,0),(.42,1.55,.35),.07,.05,.04),((.42,1.55,.35),(.30,1.72,.80),.05,.03,.03)]
    limbs(o,b,'sil',res=.025);s.add(o,p,yaw,h)
for r,a,h,arm in((4.9,205,1.05,1),(4.7,160,1.0,0),(4.8,78,1.02,1),(4.7,20,1.0,0),(7.0,120,1.08,0),(7.1,136,1.0,0),(6.9,190,1.04,0),(7.0,45,1.05,0),(6.9,62,.98,0),(9.0,100,1.1,0),(9.1,150,1.0,0),(9.0,170,1.05,0),(9.1,30,1.05,0),(9.2,4,1.0,0),(11.3,85,1.1,0),(11.3,112,1.0,0),(11.4,140,1.04,0),(11.3,58,1.05,0),(13.4,95,1.1,0),(13.5,125,1.05,0),(13.4,70,1.0,0),(4.9,300,1.12,0),(7.1,318,1.08,0),(7.0,248,1.05,0)): watcher(r,a,h,arm=arm)
# display: a tiny ship caught in branching inference lines, a much larger shape implied around it
c=np.array([0,2.6,0]);limbs(s,[((0,0,-.10),(0,0,.14),.045,.025,.02),((-.08,-.01,-.06),(.08,-.01,-.06),.02,.02,.02)],'seed',c,40,scale=2.0,res=.01,wob=0)
def grow(p,d,L,g,m):
    n=9;P=[p]
    for i in range(n):d=nz(d+rg.normal(0,.16,3)+nz(p-c+1e-6)*.10);P.append(P[-1]+d*L/n)
    s.tube(P,.009*.72**g+.002,m,5,cap=False)
    if g<3:
        for j in range(2):grow(P[-1],nz(d+rg.normal(0,.55,3)),L*.72,g+1,m if g else ('hot' if rg.random()<.35 else 'ln'))
for i in range(13):
    y=1-2*(i+.5)/13;a=i*2.399;grow(c+np.array([np.cos(a)*np.sqrt(1-y*y),y*.8,np.sin(a)*np.sqrt(1-y*y)])*.80,np.array([np.cos(a)*np.sqrt(1-y*y),y*.8,np.sin(a)*np.sqrt(1-y*y)]),.80,0,'ln')
for r,t,z in((.55,0,10),(1.35,25,-14),(2.35,-12,8),(2.95,8,-20)):
    a=np.linspace(0,2*np.pi*(.62 if r>1 else .9),70)+r*2;P=np.stack([np.cos(a)*r,a*0,np.sin(a)*r],1)@rot('x',t).T@rot('z',z).T+c;s.tube(P,.009,'hot' if r in(1.35,2.95) else 'ln',5)
shoot(s,opt,N,ex=1.35,bl=.2,vig=.48,con=1.1,sat=1.3,cam=(1.2,6.3,-10.6),tgt=(-.1,2.35,1.0),fov=50,sun=(.12,1,.10),sunc=(0,0,0),fog=.010,fogc=(.95,.92,.92),fogg=.15,clamp=4)
