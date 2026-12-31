"""SCUZZY SIMULATOR: the Algorithm's nest, no people. Rendered with the Kloude-Sync path tracer. Look: claymation toy diorama."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kloudray"))  # shared engine
from kloudray import *
from kloudray.cli import options
from kloudray.engine import work, render, load
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt
N = "sz02_algorithm_nest"; opt = options(N, 96); s = Scene(); rg = np.random.default_rng(7)
A = lambda *v: np.array(v, float)
# ---- clay materials: slight colour mottling and thumbprint bump, soft sheen
def clay(n, c, rough=.42, bump=.035, sc=5, **k): s.mat(n, tuple(.88*v for v in c), c, rough=rough, f0=.045, scale=sc, bump=bump, contrast=1.3, **k)
for n, c in dict(skA=(.86,.50,.33), skB=(.40,.21,.12), skC=(.93,.62,.45), zk=(.30,.42,.34), zk2=(.40,.36,.50), zk3=(.36,.46,.44), rage=(.80,.10,.06),
    yel=(.95,.62,.03), red=(.80,.05,.04), org=(.96,.28,.03), teal=(.03,.55,.52), blk=(.03,.03,.04), wht=(.90,.88,.82), pink=(.95,.25,.48), pur=(.24,.10,.42),
    navy=(.06,.09,.26), hood=(.20,.18,.34), brn=(.20,.08,.035), blond=(.85,.52,.12), grn=(.12,.52,.08), lime=(.42,.86,.04), grey=(.32,.31,.36), jean=(.08,.17,.42),
    peach=(.95,.55,.32), cream=(.95,.80,.55), mint=(.35,.80,.60), sky=(.25,.60,.90), dpur=(.13,.07,.24), asph=(.10,.07,.17), gum=(.90,.30,.42), tooth=(.93,.86,.62), mouth=(.16,.02,.03)).items(): clay(n, c)
s.mat("eye", (.93,.92,.87), rough=.12, f0=.05); s.mat("pup", (.01,.01,.012), rough=.08, f0=.06)
s.mat("slime", (.30,.78,.02), (.50,.92,.06), rough=.10, f0=.06, scale=2, bump=.01); s.mat("aqua", (.02,.58,.80), (.20,.86,.95), rough=.06, f0=.07, scale=2, bump=.008)
s.mat("wet", (.05,.045,.09), rough=.06, f0=.06); s.mat("lens", (.03,.35,.45), rough=.04, f0=.12); s.mat("steel", (.55,.55,.58), rough=.28, metal=1)
s.mat("scr", (0,0,0), e=(1.0,5.0,7.5)); s.mat("scrp", (0,0,0), e=(8,1.0,5.2)); s.mat("dimp", (.05,.01,.06), e=(.30,.02,.26), rough=.15); s.mat("dimb", (.01,.02,.06), e=(.02,.06,.22), rough=.15)
s.mat("neon", (0,0,0), e=(11,.9,6.5)); s.mat("neonc", (0,0,0), e=(.8,7,9)); s.mat("win", (0,0,0), e=(5,2.6,.8)); s.mat("winp", (0,0,0), e=(2.4,.35,2.6)); s.mat("led", (0,0,0), e=(9,.5,.3))
s.mat("softm", (0,0,0), e=(7,.9,6)); s.mat("softw", (0,0,0), e=(6,5.2,4.2)); s.mat("softc",(0,0,0),e=(1,4.5,6)); s.mat("gobo", (.02,.02,.03))

def blob(o, pr, mat, res=.022, wob=.012, split=None, k=None):
    """Smooth clay lump. pr = (a, b, r1, r2, blend). split(points)->bool picks second material."""
    pr = [(np.asarray(a,float), np.asarray(b,float), r1, r2, q) for a,b,r1,r2,q in pr]; m = max(max(p[2],p[3]) for p in pr)+.08
    lo = np.min([np.minimum(p[0],p[1]) for p in pr],0)-m; hi = np.max([np.maximum(p[0],p[1]) for p in pr],0)+m
    def fn(X,Y,Z):
        d = None
        for a,c,r1,r2,q in pr:
            v = c-a; t = np.clip(((X-a[0])*v[0]+(Y-a[1])*v[1]+(Z-a[2])*v[2])/max(1e-9,v@v),0,1)
            e = np.sqrt((X-a[0]-t*v[0])**2+(Y-a[1]-t*v[1])**2+(Z-a[2]-t*v[2])**2)-(r1+(r2-r1)*t); d = e if d is None else smin(d,e,q)
        f = lambda q,g:(q*g+m*9).astype(np.float32); return d-wob*2*(fbA(f(X,6),f(Y,6),f(Z,6),2)-.5)
    if split: o.sdf(fn, lo, hi, res, mat[0], pick=lambda c:(split(c).astype(int), list(mat)))
    else: o.sdf(fn, lo, hi, res, mat)
def egg(o, c, r, mat, seg=30): ball(o, c, np.asarray(r,float) if np.ndim(r) else r, mat, seg)

def head(kind, skin, hair=None, hc="brn", split=None, seed=0):
    """Head about 0.9 wide, centred on 0, looking +z."""
    o = s.sub(); q = np.random.default_rng(seed); z = kind in ("doom","rage","bot","para","back")
    blob(o, [((0,.05,0),(0,.05,0),.42,.42,.1),((-.12,-.16,.05),(.12,-.16,.05),.31,.31,.15)], skin, split=split)
    sk = skin if isinstance(skin,str) else skin[1]
    for g in (-1,1): egg(o, (g*.44,-.02,0), (.07,.12,.10), sk if g>0 or isinstance(skin,str) else skin[0], 18)
    egg(o, (0,-.06,.45), (.085,.075,.09), sk, 20)
    ex, er = .165, .135
    if kind != "bot":
        for g in (-1,1):
            r = er*(1.22 if z and g>0 else 1.0); c = A(g*ex,.09,.345); egg(o, c, r, "eye", 28)
            look = {"doom":A(-.05,-.35,1),"para":A(0,-.3,1),"rage":A(.25*-g,-.05,1),"back":A(g*.3,.3,1)}.get(kind, A(.1,.12,1)); d = nz(look)
            egg(o, c+d*r*.80, r*(.24 if z else .48), "pup", 20)
            if not z: egg(o, c+d*r*1.18+A(-.03,.035,0), r*.13, "eye", 10)
            if kind in ("doom","para","back"):   # baggy eyelids
                lid = [skin[0],skin[1]][g>0] if split else sk; egg(o, c+A(0,.055,-.015), (r*1.1,r*.86,r*1.0), lid, 26); egg(o, c+A(0,-.115,.02),(r*.95,r*.3,r*.7),"pur",20)
    br = {"rage":(-.12,.05),"doom":(.05,-.03),"para":(.05,-.05),"back":(0,0)}.get(kind,(.02,.05))
    if kind != "bot":
        for g in (-1,1): o.tube([(g*.06,.27+br[0],.40),(g*.17,.29+br[1]*.5,.385),(g*.28,.27+br[1],.32)], [.035,.045,.03], hc, 12)
    if kind == "rage" or kind == "hero":
        h = .16 if kind=="rage" else .115; egg(o,(0,-.255,.30),(.20,h,.13),"mouth",26); egg(o,(0,-.255-h*.45,.375),(.11,.05,.07),"gum",18)
        for i in range(5): o.box((-.12+.06*i,-.255+h*.62,.405-.008*abs(i-2)),(.028,.035,.02),"tooth" if kind=="rage" else "wht",bev=.008)
    elif z:
        egg(o,(0,-.27,.31),(.15,.09,.11),"mouth",24); o.box((-.05,-.215,.41),(.03,.035,.018),"tooth",bev=.008); o.box((.06,-.32,.405),(.028,.03,.018),"tooth",bev=.008)
        blob(o,[((.09,-.30,.40),(.10,-.50,.42),.032,.022,.03),((.10,-.50,.42),(.10,-.53,.42),.045,.045,.03)],"slime",.012,0)
    else:       # big grin
        a = np.linspace(-.9,.9,14); o.tube(np.stack([.20*np.sin(a),-.16-.13*np.cos(a),.375-.05*a*a],1), .034*np.cos(a*1.1)+.012, "mouth", 12); o.tube(np.stack([.16*np.sin(a),-.155-.105*np.cos(a),.395-.045*a*a],1), .018, "wht", 10)
        for g in (-1,1): egg(o,(g*.27,-.10,.31),(.07,.05,.04),"gum",16)
    H = {"mess":[(q.uniform(-.34,.34),q.uniform(-.34,.12)) for _ in range(26)],"bald":[(-.1,0),(0,-.05),(.1,.02)],"bob":[]}.get(hair,[])
    if hair in ("mess","bob"): egg(o,(0,.14,-.07),(.455,.40,.42),hc,30)
    for x,zz in H:
        y = .08+np.sqrt(max(.02,.46**2-x*x-zz*zz)); b = A(x,y-.05,zz-.03); d = nz(A(x*1.3,.55,zz*.8+.12)+q.normal(0,.22,3)); L = q.uniform(.14,.26); o.tube([b,b+d*L*.6,b+d*L+A(.03,-.03,.05)],[.075,.05,.008],hc,10)
    if hair == "bob":
        for g in (-1,1): blob(o,[((g*.40,.10,-.05),(g*.46,-.38,.02),.13,.10,.05)],hc)
        for i in range(5): o.tube([(-.26+.13*i,.42,.22),(-.25+.13*i,.30,.40)],[.10,.05],hc,12)
    return o

def toy(pos, yaw, hd, top, legs, skin, lh, rh, lf=(.17,0,0), rf=(-.17,0,0), shoes="blk", scale=1., lean=0, fat=1., tilt=(0,0,0), hz=0, gloves=None, spl=None, air=False, R=None):
    """Body with sausage limbs; local targets in metres. Returns local->world."""
    o = s.sub(); C = A(0,.74,lean*.6); P = A(0,.46,0)
    T = [(P,C,.235*fat,.215*fat,.1),(C,C+A(0,.10,lean*.3),.205*fat,.16,.1)]
    if hz: T += [((-.16,.98,lean-.04),(.16,.98,lean-.04),.13,.13,.08),((0,1.0,lean-.2),(0,.92,lean-.24),.15,.12,.08)]
    for g,h in ((1,lh),(-1,rh)):
        sh = C+A(g*.21*fat,.05,.0); el,ha = ik(sh,h,.27,.27,(g*.7,-.5,-.3)); m = top if not spl else top
        T += [(sh,el,.095,.082,.05),(el,ha,.082,.078,.03)]; d = nz(ha-el)
        hm = gloves or (skin if isinstance(skin,str) else skin[1 if g>0 else 0]); u = nz(np.cross(d,[.1,1,.2])); w=np.cross(d,u)
        blob(o,[(ha+d*.03,ha+d*.08,.088,.082,.03),(ha+d*.05+u*.05,ha+d*.12+u*.11,.036,.032,.02)]+[(ha+d*.1+w*j*.045,ha+d*.19+w*j*.055-u*.01,.036,.032,.015) for j in(-1,0,1)],hm,.018,.004)
    blob(o,T,top,.022,.014,split=spl)
    for g,f in ((1,lf),(-1,rf)):
        f=A(*f); hip=P+A(g*.12*fat,-.06,0); kn,an=ik(hip,f+A(0,.11,0),.25,.25,(g*.15,0,1)); blob(o,[(hip,kn,.135*fat,.115,.05),(kn,an,.115,.105,.04)],legs); blob(o,[(f+A(0,.075,-.03),f+A(g*.02,.075,.16),.095,.115,.03)],shoes)
        o.box(f+A(g*.01,.012,.07),(.105,.022,.19),"wht" if shoes!="blk" else "grey",bev=.018)
    Rh = rot("y",tilt[1])@rot("x",tilt[0])@rot("z",tilt[2]); hp = C+A(0,.60,lean*.75); o.add(hd,hp,R=Rh)
    RR = rot("y",yaw) if R is None else R; s.add(o,pos,R=RR,scale=scale)
    return lambda p:A(*pos)+scale*(RR@np.asarray(p,float)), RR, (lambda p:A(*pos)+scale*(RR@(hp+Rh@np.asarray(p,float)))), RR@Rh

def phone(c, R, sc=1., m="scr"):
    o=s.sub(); o.box((0,0,0),(.13,.23,.022),"blk",bev=.018); o.quad((-.11,-.20,-.0235),(-.11,.20,-.0235),(.11,.20,-.0235),(.11,-.20,-.0235),m); egg(o,(.07,.16,.022),(.03,.03,.01),"lens",12); s.add(o,c,R=R,scale=sc)

# ---- pixel faces for screens
FACE=["............","#..........#",".##......##.",".###....###.","..##....##..","............","#..........#","##.#.##.#.##",".##########.","..#.#..#.#.."]
ARR=["...##...","...##...","...##...","...##...","########",".######.","..####..","...##..."]
HRT=[".##..##.","########","########","########",".######.","..####..","...##..."]
def pix(o,art,c,w,m,dz=.03):
    n=len(art[0]);p=w/n
    for j,r in enumerate(art):
        for i,ch in enumerate(r):
            if ch=="#":o.box((c[0]-w/2+p*(i+.5),c[1]+p*(len(art)/2-j-.5),c[2]),(p*.43,p*.43,dz),m)
def tv(w,h,d,art,aw,m,case="pur",bg="dimp"):
    o=s.sub();o.box((0,0,-d/2),(w/2,h/2,d/2),case,bev=.09);o.box((0,0,.0),(w/2-.12,h/2-.12,.03),"blk",bev=.02);o.box((0,0,.02),(w/2-.17,h/2-.17,.03),bg);pix(o,art,(0,0,.06),aw,m);return o

# ---- text turned into fat clay letters
def letters(txt,font,H,mat,depth=.16,rd=.09,drip=0,seed=0,fat=0,mats=None,track=0):
    f=ImageFont.truetype(font,200);px=H/150.;q=np.random.default_rng(seed);x=60;L=[]
    im=Image.new("L",(4200,420));d=ImageDraw.Draw(im)
    for ch in txt:
        dy=q.uniform(-9,9) if track is not None else 0;d.text((x,40+dy),ch,255,font=f);L.append(x);x+=int(f.getlength(ch))+(track or 0)
    a=np.array(im)[:,:x+60]>128
    if drip:
        im2=Image.fromarray((a*255).astype(np.uint8));d=ImageDraw.Draw(im2);xs=60
        while xs<x-20:
            col=np.where(a[:,min(xs,a.shape[1]-1)])[0]
            if len(col):
                y=col.max();l=q.uniform(15,75);r=q.uniform(6,11);d.line((xs,y-15,xs,y+l),255,int(2*r*.8));d.ellipse((xs-r*1.15,y+l-r,xs+r*1.15,y+l+r*1.6),255)
            xs+=int(q.uniform(24,58))
        a=np.array(im2)>128
    sd=(edt(~a)-edt(a)).astype(np.float32);sd=cv2.GaussianBlur(sd,(0,0),2.2)*px-fat;hh,ww=sd.shape;W=ww*px;Hh=hh*px;res=max(.012,H*.017)
    def fn(X,Y,Z):
        e=cv2.remap(sd,((X[:,:,0]+W/2)/px).astype(np.float32),((Hh/2-Y[:,:,0])/px).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[...,None]
        u=e+rd;v=np.abs(Z)-depth+rd;return np.sqrt(np.maximum(u,0)**2+np.maximum(v,0)**2)+np.minimum(np.maximum(u,v),0)-rd
    o=s.sub();m=mats or [mat];ed=np.array(L[1:])*px-W/2
    o.sdf(fn,(-W/2,-Hh/2,-depth-.05),(W/2,Hh/2,depth+.05),res,m[0],pick=lambda c:(np.minimum(np.searchsorted(ed,c[:,0]),len(m)-1),m));return o,W
F1=os.environ.get("SCUZZY_FONT","/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf")  # Archivo Black (open font licence)


# ================= THE NEST: no people. A drained server cathedral, the boss, one abandoned blaster =================
s.mat("floor",(.035,.03,.07),(.07,.05,.13),rough=.16,f0=.06,scale=1.5,bump=.02);s.mat("wall",(.07,.05,.14),(.13,.09,.22),rough=.45,scale=2,bump=.03)
s.mat("goo",(.26,.74,.02),(.42,.90,.05),rough=.05,f0=.06,scale=1.2,bump=.012);s.mat("neonh",(0,0,0),e=(8,.7,4.8));s.mat("ledc",(0,0,0),e=(.8,6,7));s.mat("ledp",(0,0,0),e=(7,.7,4.5));s.mat("spi",(0,0,0),e=(13,9,10));s.mat("tooth2",(0,0,0),e=(6.5,5.5,5.2));s.mat("sunw",(0,0,0),e=(75,56,30))
# slime lake with a walkway down the middle
X0=30
def lake(X,Z):
    f=lambda q,g:(q*g).astype(np.float32);return -.55+.05*(fbA(f(X,.7),f(Z,.7),f(X*0+3,1),3)-.5)
terrain(s,lake,-16,16,-24,10,260,260,"goo")
for i in range(90):
    x=rg.choice([-1,1])*rg.uniform(1.95,6);z=rg.uniform(-9,5.5);r=rg.uniform(.05,.30);egg(s,(x,-.55,z),(r,r*.75,r),"goo",20)
for j in range(20):
    z=6.4-j*.98
    for i in range(-1,2):s.box((i*.98,-.22+rg.uniform(-.015,.015),z),(.475,.16,.475),"floor",R=rot("y",rg.uniform(-1,1)),bev=.05)
for g in(-1,1):
    s.box((g*1.58,-.18,-3.4),(.09,.22,10),"yel",bev=.03)
    for j in range(23):z=6.4-j*.85;s.hull(np.array([(g*1.58+a,b,z+c+d) for a in(-.095,.095) for b,d in((-.39,-.16),(.045,.16)) for c in(-.17,.17)]),"blk")
    for j in range(9):   # drips over the kerb
        z=3.2-j*1.6+rg.uniform(-.3,.3)
# server towers both sides, receding
def tower(h,sd):
    o=s.sub();q=np.random.default_rng(sd);o.box((0,h/2,0),(.95,h/2,.8),"wall",bev=.08);y=.35
    while y<h-.4:
        dh=q.uniform(.16,.34);o.box((0,y+dh/2,.80),(.80,dh/2-.025,.06),["hood","pur","blk"][q.integers(3)],bev=.03)
        for k in range(q.integers(2,6)):egg(o,(-.65+.13*k,y+dh/2,.875),.035,["ledc","ledp","ledp","led"][q.integers(4)],10)
        if dh>.22:
            for k in range(6):o.box((.12+.10*k,y+dh/2,.865),(.025,dh/2-.07,.012),"blk")
        y+=dh
    return o.merge()
TW=[tower(h,i) for i,h in enumerate((5.5,7.2,6.3,8.4))]
for g in(-1,1):
    for j in range(9):
        z=4.6-j*2.15;x=g*(4.7+.25*(j%2)+.12*j);s.add(TW[(j+(g>0))%4],(x,-.7,z),R=rot("y",-g*52)@rot("z",rg.uniform(-3,3)))
        TR=rot("y",-g*52)
        for k in range(3):   # slime oozing out of the racks
            lx,ly=rg.uniform(-.7,.7),rg.uniform(2.6,4.8);L_=rg.uniform(.7,2.0);o=s.sub();blob(o,[((lx-.18,ly+.08,.84),(lx+.2,ly+.05,.84),.13,.13,.1),((lx,ly,.88),(lx+.03,ly-L_,.90),.10,.07,.12),((lx+.03,ly-L_,.90),(lx+.03,ly-L_-.12,.92),.11,.12,.08)],"slime",.028,.01);s.add(o,(x,-.7,z),R=TR)
s.box((0,5,-16.5),(16,8,.3),"wall")
# THE ALGORITHM: hundreds of stacked screens around one spiral eye
c0=A(0,4.55,-7.4)
def crt(w,h,d,art,m,bg,case):
    o=s.sub();o.box((0,0,-d/2),(w/2,h/2,d/2),case,bev=min(w,h)*.10);o.box((0,0,0),(w/2*.84,h/2*.82,.03),"blk",bev=.02);o.box((0,0,.03),(w/2*.76,h/2*.74,.02),bg,bev=.015)
    if art:pix(o,art,(0,0,.07),min(w*.55,h*.55),m,.02)
    return o.merge()
SAD=["........",".#....#.",".#....#.","........","..####..",".#....#."];BEL=["...##...","..####..",".######.",".######.",".######.","########","...##..."];PLY=[".##.....",".####...",".######.",".######.",".####...",".##....."];EX=["..##..","..##..","..##..","..##..","......","..##.."]
AR=[ARR,HRT,SAD,BEL,PLY,EX,None,HRT,ARR]
n=0
for i in range(420):
    u=rg.uniform(-1,1);a=rg.uniform(0,2*np.pi);r=np.sqrt(1-u*u);d=A(r*np.cos(a),u,r*np.sin(a))
    if d[2]<-.15:continue
    if np.hypot(d[0]*3.7,d[1]*3.4+0-.35)<1.95 and d[2]>0:continue
    if abs(d[0])<.72 and -.93<d[1]<-.42 and d[2]>0:continue
    w=rg.uniform(.6,1.25);p=c0+d*A(3.6,3.3,2.3)+A(0,0,rg.uniform(-.2,.35));t_=nz(d*A(.6,.5,.5)+A(0,-.12,1.0));u_=nz(np.cross([0,1,0],t_));R=np.stack([u_,np.cross(t_,u_),t_],1)@rot("z",rg.normal(0,9));m=["neon","neonc","neon","led"][rg.integers(4)]
    s.add(crt(w,w*rg.uniform(.7,.95),.8,AR[rg.integers(len(AR))],m,"dimb" if m=="neonc" else "dimp",["hood","pur","blk","gum","teal","navy"][rg.integers(6)]),p,R=R);n+=1
print("screens",n)
egg(s,c0+A(0,0,-.3),(3.4,3.1,2.1),"blk",40)
# eye
e0=c0+A(0,.35,2.35);s.lathe([(1.30,-.6),(1.75,-.3),(1.92,0),(1.80,.22),(1.52,.26),(1.46,.05)],e0,"hood",64,(0,-.06,1));s.lathe([(1.5,.02),(0,.10)],e0,"dimp",64,(0,-.06,1))
for i in range(16):a=i*np.pi/8;egg(s,e0+A(1.72*np.cos(a),1.72*np.sin(a),.24),.085,"steel",14)
for g in(0,np.pi):
    a=np.linspace(.5,5.2*np.pi,240);rr=.085*a;s.tube(np.stack([e0[0]+rr*np.cos(a+g),e0[1]+rr*np.sin(a+g),0*a+e0[2]+.17],1),.035+.020*rr,"neonc" if g else "neonh",10)
egg(s,e0+A(0,0,.2),(.24,.24,.12),"spi",24)
# heavy eyelid
th=np.linspace(.16*np.pi,.84*np.pi,30);blob(s,[(e0+A(1.62*np.cos(th[i]),1.55*np.sin(th[i])+.16,.34),e0+A(1.62*np.cos(th[i+1]),1.55*np.sin(th[i+1])+.16,.34),.36,.36,.1) for i in range(29)],"hood",.05,.02)
# grin of chunky keys
mc=lambda x:A(x,c0[1]-2.35+.085*x*x,c0[2]+2.62-.10*x*x)
s.tube([mc(x)-A(0,0,.25) for x in np.linspace(-2.7,2.7,40)],.52*np.sqrt(np.clip(1-(np.linspace(-1,1,40))**8,.04,1)),"mouth",20)
for i in range(11):
    x=(i-5)*.455;a_=np.degrees(np.arctan(.17*x))
    for q in(0,1):s.box(mc(x)+rot("z",a_)@A(0,.20 if q else -.20,.20),(.20,.18,.14),"tooth2" if (i*3+q)%5 else "neonh",R=rot("z",a_)@rot("y",(i-5)*3),bev=.06)
for g in(-1,1):   # antenna horns
    p=c0+A(g*1.7,2.7,.3);s.tube([p,p+A(g*.5,.7,.1),p+A(g*1.3,.95,.3)],[.14,.10,.05],"steel",14);egg(s,p+A(g*1.3,.95,.3),.2,"led",20)
# cable tentacles sprawling down and forward into the lake
for i in range(26):
    g=1 if i%2 else -1;a=c0+A(g*rg.uniform(.3,2.6),-rg.uniform(1.9,2.9),rg.uniform(-.3,1.2));e=A(g*rg.uniform(1.9,4.4),-.75,rg.uniform(-7,1.0));t=np.linspace(0,1,44)[:,None];m1=a+A(g*rg.uniform(.3,1.4),-2.0,1.2);m2=e+A(g*rg.uniform(-.5,.6),rg.uniform(1.0,2.6),-1.6)
    p=a*(1-t)**3+3*m1*t*(1-t)**2+3*m2*t*t*(1-t)+e*t**3+np.concatenate([np.sin(t*11+i)*.10,np.cos(t*9+i)*.07,0*t],1);r0=rg.uniform(.10,.22);s.tube(p,np.linspace(r0*1.25,r0*.8,44),["blk","pur","hood","dpur","teal"][i%5],14)
    if r0>.15:
        for k in range(4,40,5):d=nz(p[k+1]-p[k]);s.lathe([(0,-.05),(r0*1.35,-.05),(r0*1.45,0),(r0*1.35,.05),(0,.05)],p[k],["org","steel","pink"][i%3],18,d)
# phones dangled like fishing lures
for i,(x,y,z) in enumerate([(-2.75,2.35,1.6),(2.55,2.9,.9),(-1.75,3.5,-1.6),(1.7,1.95,-1.4),(-3.6,3.6,-2.6),(3.5,3.9,-2.4),(-.95,2.3,-4.2),(1.05,3.1,-4.6),(3.3,1.75,-3.4),(-3.3,1.5,-4)]):
    top=A(x*.7,10,z-1.8);t=np.linspace(0,1,24)[:,None];p=top*(1-t)+A(x,y,z)*t+np.concatenate([.18*np.sin(t*6+i),0*t,-.5*np.sin(t*np.pi)],1);s.tube(p,.04,"pur",10);ph=A(x,y-.42,z);R=rot("y",180+rg.uniform(-28,28)-x*6)@rot("z",rg.uniform(-14,14));R=rot("y",rg.uniform(-26,26)-x*5)@rot("z",rg.uniform(-14,14));o=s.sub();o.box((0,0,0),(.24,.42,.04),"blk",bev=.035);o.box((0,0,.035),(.205,.375,.012),["dimp","dimb"][i%2],bev=.008);pix(o,[HRT,ARR,BEL,PLY,HRT,EX,ARR,HRT,SAD,ARR][i],(0,.06,.055),.27,["neon","neonc"][i%2],.012);o.box((0,-.24,.055),(.13,.028,.01),["neon","neonc"][i%2]);o.box((-.03,-.31,.055),(.10,.018,.01),["neon","neonc"][i%2]);s.add(o,ph,R=R,scale=1.15)
    hk=np.linspace(-.3,np.pi*1.25,18);s.tube(np.stack([ph[0]+.17*np.cos(hk)-.17,ph[1]-.52-.17*np.sin(hk),0*hk+ph[2]],1),np.linspace(.03,.008,18),"steel",10)
# shaft of daylight and the blaster, dropped on the walkway; flowers where it leaked
bc=A(.12,.17,1.75)
b=s.sub();b.cyl((0,0,-.35),(0,0,.42),.13,"org",32);b.lathe([(.13,0),(.17,.04),(.17,.14),(.13,.18)],(0,0,.40),"teal",32,(0,0,1));b.cyl((0,0,.55),(0,0,.86),.065,"yel",24);b.lathe([(.05,0),(.12,.03),(.13,.12),(.07,.13),(.04,.05)],(0,0,.84),"red",28,(0,0,1))
blob(b,[((0,.24,-.22),(0,.24,.14),.15,.15,.05)],"aqua",.012,.002);b.cyl((0,.24,.27),(0,.24,.35),.08,"wht",20);blob(b,[((0,-.08,-.2),(0,-.33,-.26),.06,.065,.03)],"teal",.012,.004);b.cyl((0,-.15,.10),(0,-.15,.40),.075,"teal",20);b.tube([(0,-.12,-.12),(0,-.24,-.06),(0,-.22,.03),(0,-.12,.05)],.02,"teal",10)
for z in(-.22,-.08,.06):b.lathe([(.135,0),(.153,.02),(.135,.04)],(0,0,z),"yel",28,(0,0,1))
b.box((.135,0,-.05),(.012,.05,.12),"wht",bev=.01);s.add(b,bc+A(0,.16,0),R=rot("y",118)@rot("x",-10)@rot("z",18),scale=1.45)
def pud(P,m):blob(s,[((x,-.10,z),(x+dx,-.10,z+dz),r,r*.9,.12) for x,z,dx,dz,r in P],m,.02,.006)
pud([(.9,2.0,.35,.2,.13),(1.15,2.1,-.5,.45,.13),(.5,2.35,-.5,.1,.125),(.2,2.6,-.55,-.1,.12),(-.5,2.2,.2,.3,.12),(.7,1.55,.4,.15,.12),(-.9,2.45,.2,.1,.115)],"aqua")
for i in range(46):
    a=rg.uniform(0,6.3);r=.55+rg.gamma(2,.17);x,z=.25+r*1.25*np.cos(a),1.95+r*.75*np.sin(a)
    if abs(x)>1.42 or z>3.4:continue
    for k in range(5):q=rg.uniform(0,6.3);s.tube([(x,-.08,z),(x+.04*np.cos(q),.09,z+.04*np.sin(q)),(x+.11*np.cos(q),rg.uniform(.13,.26),z+.11*np.sin(q))],[.036,.028,.005],"grn",8)
    if i%3==0:
        h=rg.uniform(.22,.44);s.tube([(x,-.05,z),(x+.03,h,z+.03)],.018,"grn",8);c=A(x+.03,h,z+.05);m=["pink","yel","wht","org"][i//3%4]
        for q in np.arange(5)*1.257:egg(s,c+.075*A(np.cos(q),np.sin(q)*.9,.25*np.sin(-q)),(.058,.058,.032),m,14)
        egg(s,c+A(0,0,.03),.045,"yel" if m!="yel" else "brn",12)
# footprints of clean water leading in, and a rubber duck adrift
for i in range(9):z=.35-i*.72;x=(-.32 if i%2 else .25)+.1*np.sin(i);pud([(x,z,.02,-.16,.105),(x+.01,z+.17,.0,.03,.095)],"aqua")
o=s.sub();blob(o,[((0,0,-.12),(0,.02,.14),.27,.25,.1),((0,.12,-.34),(0,.02,-.2),.06,.18,.1),((0,.36,.17),(0,.37,.17),.19,.19,.06)],"yel",.02,.004);blob(o,[((-.05,.32,.36),(.05,.32,.36),.055,.055,.03)],"org",.012,.002)
for g in(-1,1):egg(o,(g*.095,.42,.32),.045,"pup",16);blob(o,[((g*.24,.05,-.12),(g*.26,.03,.06),.07,.09,.05)],"yel",.015,.003)
s.add(o,(2.35,-.34,2.05),yaw=-40,scale=1.35)
# ================= LIGHT: one warm shaft from a hole overhead, neon everywhere else =================
sn=nz((-3.2,12,3.4));SX,SZ=-3.2,3.4
for a_,b_,c_,d_ in((-30,-1.15,-30,30),(1.35,30,-30,30),(-1.15,1.35,-30,.75),(-1.15,1.35,3.25,30)):s.quad((a_+SX,12,c_+SZ),(b_+SX,12,c_+SZ),(b_+SX,12,d_+SZ),(a_+SX,12,d_+SZ),"gobo")
s.quad((-5.6,8.6,1),(-3,8.6,1),(-3,8.6,5),(-5.6,8.6,5),"softc");s.quad((2.4,8.6,1),(5,8.6,1),(5,8.6,5),(2.4,8.6,5),"softm");s.quad((-3,8.8,-4.5),(3,8.8,-4.5),(3,9.6,-2.5),(-3,9.6,-2.5),"softm")
E=np.full((64,128,3),(.05,.03,.09),np.float32)
s.write(work(N+".scn"),2560,1440,opt.spp,6,cam=(.0,3.15,10.6),tgt=(0,2.5,-2),fov=41,lens=.03,focus=8.8,env=E,sun=sn,sunc=(22,16.5,10),sunr=.02,clamp=6,fog=.012,fogc=(.92,.86,.95),fogg=.3,fogbox=(-9,-1,-18,9,10.5,12))
if not opt.regrade:render(work(N+".scn"),work(N+".raw"),opt.scale)
c,d,n=load(work(N+".raw"));k=c.shape[1]/2560
# visible daylight beam: march camera rays through the slanted shaft, stopping at scene depth
q=4;hh,ww=c.shape[0]//q,c.shape[1]//q;o_=A(0,3.15,10.6);w_=nz(A(0,2.5,-2)-o_);u_=nz(np.cross(w_,[0,1,0]));v_=np.cross(u_,w_);th=np.tan(np.radians(20.5))
yy,xx=np.mgrid[0:hh,0:ww];dr=w_+u_*(((xx+.5)/ww*2-1)*th*ww/hh)[...,None]+v_*((1-(yy+.5)/hh*2)*th)[...,None];dr/=np.linalg.norm(dr,axis=-1,keepdims=True)
dd=cv2.resize(d,(ww,hh),interpolation=cv2.INTER_NEAREST);dd=np.where(dd<=0,99,dd);B_=np.zeros((hh,ww),np.float32)
for tt in np.arange(4,15,.06):
    p_=o_+dr*tt;a1=p_[...,0]-SX*p_[...,1]/12;a2=p_[...,2]-SZ*p_[...,1]/12;g=lambda v,a,b:np.clip((v-a)/.25,0,1)*np.clip((b-v)/.25,0,1)
    B_+=g(a1,-1.15,1.35)*g(a2,.75,3.25)*(tt<dd)*np.clip(.35+p_[...,1]/9,0,1)*.06
B_=cv2.resize(cv2.GaussianBlur(B_,(0,0),1.2),(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC)[...,None];c=c+np.maximum(B_,0)*np.array([.042,.030,.015],np.float32)
im=film(bloom(c,.15,k),1.35);finish(usm(im,1.1,.35),opt.out,vig=.34,con=1.17,sat=1.15,grain=.007)
