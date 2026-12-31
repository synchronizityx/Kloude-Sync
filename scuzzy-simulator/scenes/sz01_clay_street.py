"""SCUZZY SIMULATOR key art, rendered with the Kloude-Sync path tracer. Look: claymation toy diorama."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kloudray"))  # shared engine
from kloudray import *
from kloudray.cli import options
from kloudray.engine import work, render, load
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt
N = "sz01_clay_street"; opt = options(N, 96); s = Scene(); rg = np.random.default_rng(7)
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

# ================= SET =================
edge=lambda z:.55+.35*np.sin(z*1.7)+.2*np.sin(z*4.1)
s.box((0,-.62,-1.6),(8.4,.5,4.35),"dpur",bev=.08)                                   # plinth
for i in range(-9,10):
    for j in range(-6,4):
        x,z=i*.92,j*.92-.35;cl=x<edge(z)-.2
        if z>-2.9 and z<2.6:s.box((x,-.10+rg.uniform(-.012,.012),z),(.445,.10,.445),["peach","cream"][(i+j)%2] if cl else ["asph","dpur"][(i+j)%2],R=rot("y",rg.uniform(-1.5,1.5)),bev=.05)
# cleaning edge: glossy water puddles, slime puddles on the infected side
def puddle(x,z,r,m,sd):
    q=np.random.default_rng(sd);blob(s,[((x+q.normal(0,r),-.11,z+q.normal(0,r*.5)),(x+q.normal(0,r),-.11,z+q.normal(0,r*.5)),r*.0+.15,.15,.12) for _ in range(6)],m,.025,.01)
for i in range(7):z=-2+i*.72;puddle(edge(z)-.1,z,.26,"aqua",i)
for i,(x,z) in enumerate([(2.5,1.9),(4.1,2.0),(5.4,-.4),(3.3,-.9),(1.7,-1.9)]):puddle(x,z,.24,"slime",40+i)
# plants on the clean side
for i in range(95):
    x,z=rg.uniform(-7,-.6),rg.choice([rg.uniform(-2.9,-2.3),rg.uniform(2.05,2.5),rg.uniform(-2.9,-2.0)])
    for k in range(4):a=rg.uniform(0,6.3);s.tube([(x,-.02,z),(x+.05*np.cos(a),.13,z+.05*np.sin(a)),(x+.13*np.cos(a),rg.uniform(.2,.36),z+.13*np.sin(a))],[.045,.035,.006],"grn",8)
    if i%4==0:
        h=rg.uniform(.3,.55);s.tube([(x,0,z),(x+.03,h,z+.03)],.022,"grn",8);c=A(x+.03,h,z+.05);m=["pink","yel","wht","org"][i//4%4]
        for a in np.arange(5)*1.257:egg(s,c+.085*A(np.cos(a),np.sin(a),0),(.065,.065,.035),m,12)
        egg(s,c+A(0,0,.03),.05,"yel" if m!="yel" else "brn",12)
# laundromat
L=s.sub();L.box((0,2.1,0),(2.5,2.1,1.1),"mint",bev=.12);L.box((0,4.25,0),(2.65,.16,1.22),"cream",bev=.07);L.box((-.15,.95,1.08),(2.0,.85,.06),"wht",bev=.05);L.box((-.15,.95,1.12),(1.9,.76,.05),"navy")
for i in range(3):
    x=-1.35+1.2*i;L.box((x,.8,1.18),(.50,.58,.10),"wht",bev=.06);L.lathe([(.36,0),(.38,.05),(.32,.09),(.28,.06)],(x,.76,1.27),"steel",36,(0,0,1));egg(L,(x,.76,1.27),(.28,.28,.09),"aqua",26);[egg(L,(x-.3+.2*k,1.26,1.29),.045,["red","yel","grn"][k],12) for k in range(3)]
for i in range(9):L.box((-2.0+.5*i,1.98,1.45),(.25,.05,.42),["red","wht"][i%2],R=rot("x",24),bev=.03);egg(L,(-2.0+.5*i,1.80,1.83),(.25,.11,.05),["red","wht"][i%2],18)
for i in range(3):
    x=-1.5+1.5*i;L.box((x,3.25,1.1),(.44,.52,.06),"wht",bev=.04);L.box((x,3.25,1.13),(.35,.43,.05),"sky",bev=.02);L.box((x,2.70,1.25),(.5,.09,.14),"brn",bev=.03)
    for k in range(5):egg(L,(x-.36+.18*k,2.86,1.27),rg.uniform(.08,.12),["grn","pink","yel","grn","org"][(k+i)%5],14)
T,_=letters("LAUNDROMAT",F1,.26,"wht",.05,.02,track=None);L.box((-.4,2.36,1.14),(1.5,.24,.05),"navy",bev=.04);L.add(T,(-.4,2.35,1.22))
s.add(L,(-5.5,0,-4.1),yaw=9)
B2=s.sub();B2.box((0,2.4,0),(1.3,2.4,1),"peach",bev=.12);B2.box((0,4.85,0),(1.4,.14,1.1),"wht",bev=.06);[B2.box((-.6+1.2*(i%2),1.4+1.6*(i//2),1.0),(.34,.48,.06),"wht",bev=.04) or B2.box((-.6+1.2*(i%2),1.4+1.6*(i//2),1.04),(.26,.40,.05),"sky",bev=.02) for i in range(4)];s.add(B2,(-9.3,0,-4.4),yaw=14)
B=s.sub();B.box((0,2.9,0),(1.35,2.9,1),"gum",bev=.12);B.box((0,5.85,0),(1.45,.14,1.1),"cream",bev=.06)
for i in range(6):B.box((-.6+1.2*(i%2),1.5+1.5*(i//2),1.0),(.36,.48,.06),"wht",bev=.04);B.box((-.6+1.2*(i%2),1.5+1.5*(i//2),1.04),(.28,.40,.05),"win",bev=.02)
s.add(B,(-1.35,0,-5.0),yaw=-4)
# infected skyline
for x,z,w,h,yw in((1.6,-6.2,1.1,4.6,4),(7.0,-5.2,1.2,5.6,-9),(4.4,-9.5,1.6,7.5,3),(.6,-10,1.3,6.2,0),(8.6,-9,1.4,8.5,0),(-3.4,-11,1.6,7.4,2)):
    b=s.sub();cl=x<-1;b.box((0,h/2,0),(w,h/2,.9),"sky" if cl else ["dpur","pur"][int(h)%2],bev=.1)
    for i in range(int(w*2/.5)):
        for j in range(int(h/.62)-1):
            if rg.random()<.62:b.box((-w+.32+i*.5,.6+j*.62,.9),(.14,.18,.03),"wht" if cl else "winp" if rg.random()<.75 else "win",bev=.01)
    s.add(b,(x,0,z),yaw=yw)
s.add(tv(1.7,1.7,.3,ARR,.9,"neonc","blk","dimb"),(1.75,3.35,-4.6),yaw=8);s.cyl((1.75,0,-4.8),(1.75,2.6,-4.8),.08,"grey",16)
# THE ALGORITHM: a stack of screens with cable tentacles
bs=A(4.55,4.45,-4.4);s.add(tv(3.7,2.9,1.2,FACE,2.75,"neon","hood","dimp"),bs,R=rot("y",-14)@rot("x",7)@rot("z",-4))
for g in(-1,1):s.tube([bs+A(g*.7,1.4,-.6),bs+A(g*1.0,1.9,-.6),bs+A(g*1.5,2.15,-.5)],.05,"steel",12);egg(s,bs+A(g*1.5,2.15,-.5),.12,"led",16)
for i,(dx,dy) in enumerate([(-2.35,-.5),(2.35,.4),(-1.2,-2.0),(1.5,-2.05)]):s.add(tv(1.2,1.0,.6,[ARR,HRT,HRT,ARR][i],.55,["neonc","neon","neon","neonc"][i],"blk",["dimb","dimp"][i in(1,2)]),bs+A(dx,dy,-.1),R=rot("y",-10+i*5)@rot("z",rg.uniform(-12,12)))
for i in range(13):
    a=bs+A(rg.uniform(-1.8,1.8),-1.2,-.4);e=A(1.2+i*.42,.0 if i%3 else rg.uniform(1.9,2.5),rg.uniform(-3.6,-2.2));t=np.linspace(0,1,26)[:,None];m=(a+e)/2+A(rg.normal(0,.9),-.6,.5);p=a*(1-t)**2+2*m*t*(1-t)+e*t*t+np.sin(t*9+i)*.12;s.tube(p,np.linspace(.13,.065,26),["blk","pur","hood"][i%3],12)
    if i%3==0:phone(e+A(0,-.2,0),rot("y",150+rg.uniform(-30,30))@rot("z",rg.uniform(-15,15)),1.1,"scrp")
# lamp post
s.tube([(5.0,0,-1.2),(5.0,2.5,-1.2),(4.9,2.85,-1.1),(4.6,2.95,-1.0)],[.11,.07,.06,.06],"teal",16);egg(s,(4.5,2.85,-1.0),(.2,.13,.2),"winp",20);s.lathe([(.22,0),(.2,.12),(.1,.2)],(5.0,0,-1.2),"teal",24)
# clay clouds on the clean side
for x,y,z in((-6.6,6.6,-9),(-4.6,5.9,-13)):blob(s,[((x+k*.62,y+rg.uniform(-.1,.25),z),(x+k*.62,y,z),rg.uniform(.42,.7),.5,.15) for k in range(-2,3)],"wht",.05,.02)

# ================= CAST =================
# hero: leaping, blaster at the hip
hd=head("hero","skA","mess","brn",seed=3)
hd.tube([(np.sin(a)*.475,.29,np.cos(a)*.455-.02) for a in np.linspace(0,2*np.pi,36)],.045,"blk",10,cap=False)
for g in(-1,1):hd.lathe([(.145,0),(.15,.07),(.115,.10),(.1,.06)],(g*.165,.34,.38),"org",28,(g*.12,.35,1));egg(hd,(g*.168,.36,.43),(.112,.112,.05),"lens",22)
HR=rot("y",58)@rot("x",-6)@rot("z",0);w,RR,hw,_=toy((-2.35,1.12,1.05),0,hd,"yel","yel","skA",(.10,.80,.50),(-.20,.62,.24),lf=(.20,.20,.34),rf=(-.16,.02,-.42),shoes="red",scale=1.22,tilt=(4,-26,0),gloves="teal",R=HR)
b=s.sub()   # blaster along +z
b.cyl((0,0,-.35),(0,0,.42),.13,"org",28);b.lathe([(.13,0),(.17,.04),(.17,.14),(.13,.18)],(0,0,.40),"teal",28,(0,0,1));b.cyl((0,0,.55),(0,0,.86),.065,"yel",20);b.lathe([(.05,0),(.12,.03),(.13,.12),(.07,.13),(.04,.05)],(0,0,.84),"red",24,(0,0,1))
blob(b,[((0,.17,-.22),(0,.17,.12),.125,.125,.05)],"aqua");b.cyl((0,.17,.22),(0,.17,.29),.08,"wht",18);b.box((0,-.20,-.16),(.05,.15,.075),"teal",R=rot("x",14),bev=.03);b.cyl((0,-.16,.12),(0,-.16,.40),.075,"teal",18)
for z in(-.2,-.05,.1):b.lathe([(.135,0),(.15,.02),(.135,.04)],(0,0,z),"yel",24,(0,0,1))
gun=w((.02,.58,.46));aim=A(.92,2.12,1.15);gd=nz(aim-gun+A(0,.10,0));u0=nz(np.cross([0,1,0],gd));s.add(b,gun,R=np.stack([u0,np.cross(gd,u0),gd],1),scale=1.30)
for g in(-1,1):   # tank pack
    p=[w((g*.13,.52,-.34)),w((g*.13,.98,-.34))];s.tube([p[0],p[1]],.17,"teal",24);egg(s,p[1],.17,"org",22);egg(s,p[0],.17,"org",22)
t=np.linspace(0,1,16);cp=[]   # cape, streaming back-left
for i in range(16):
    for j in range(13):
        v=j/12-.5;cp.append(w((v*(.42+.75*t[i])+.10*np.sin(t[i]*6)*t[i],1.0-.22*t[i]+.10*np.sin(v*13+t[i]*5)*t[i]+.05,-.30-1.55*t[i]-.05*np.cos(v*13)*t[i])))
cp=np.array(cp);f=[[i*13+j,i*13+j+1,i*13+j+13] for i in range(15) for j in range(12)]+[[i*13+j+1,i*13+j+14,i*13+j+13] for i in range(15) for j in range(12)]
th=A(0,.035,.02);s.mesh(cp,f,"red");s.mesh(cp+th,f,"red")
# doomscroller: being washed, right half (our left) already healed
sp=lambda c:c[:,0]+.05*np.sin(c[:,1]*16)>-.02
hz=head("doom",("skC","zk"),None,"brn",split=sp)
dw,_,dh,DR=toy((1.62,0,.80),-24,hz,("sky","hood"),"jean",("skC","zk"),(.22,.72,.52),(-.12,.74,.52),scale=1.5,lean=.10,fat=1.28,tilt=(8,0,4),hz=1,shoes="red",spl=lambda c:c[:,0]+.05*np.sin(c[:,1]*16)>-.02)
phone(dw((.05,.90,.66)),rot("y",-24)@rot("x",-24),1.55)
# ragebaiter + megaphone
hr=head("rage","rage",None,"blk")
for i in range(5):hr.tube([(-.2+.1*i,.44-.02*abs(i-2),.05),(-.24+.12*i,.66,.0),(-.2+.1*i+.05,.84-.05*abs(i-2),.02)],[.10,.075,.008],"org" if i%2 else "yel",12)
rw,_,rh_,_=toy((3.30,0,.55),-38,hr,"red","navy","rage",(.30,.98,.34),(-.40,1.2,.16),scale=1.22,lean=.06,tilt=(-6,-6,-6),shoes="wht")
m=s.sub();m.lathe([(.06,0),(.09,.02),(.10,.2),(.27,.52),(.30,.55),(.27,.53),(.08,.22),(0,.2)],(0,0,0),"wht",32,(0,0,1));m.lathe([(.285,.525),(.31,.56),(.30,.585),(.265,.54)],(0,0,0),"red",32,(0,0,1));s.add(m,rw((.24,1.07,.36)),yaw=-52,scale=1.25)
for i in range(3):   # shout bolts
    d=nz(A(-1,.35-.45*i+.3,.55));c=rw((.24,1.07,.36))+d*(1.12);
    s.tube([c,c+d*.2+A(0,.05,0),c+d*.18-A(0,.02,0),c+d*.42],[.02,.05,.05,.008],"yel",8)
# parasocial hugging a heart screen
hp=head("para","zk2","bob","pink")
for g in(-1,1):hp.hull(np.array([(g*.14,.46,.02),(g*.38,.36,.02),(g*.33,.72,.0),(g*.26,.44,.12),(g*.26,.44,-.08)]),"pink");egg(hp,(g*.47,-.0,0),(.09,.16,.16),"wht",22)
hp.tube([(.47*np.cos(a),.06+.47*np.sin(a),-.02) for a in np.linspace(.1,np.pi-.1,20)],.045,"wht",12)
pw,_,_,_=toy((4.85,0,1.45),-26,hp,"mint","pur","zk2",(.26,.62,.36),(-.26,.66,.36),scale=1.18,tilt=(12,8,10),shoes="pink")
q=s.sub();q.box((0,0,0),(.27,.25,.06),"wht",bev=.05);q.box((0,0,.05),(.22,.20,.02),"dimp");pix(q,HRT,(0,0,.075),.30,"neon",.012);s.add(q,pw((0,.70,.38)),R=rot("y",-20)@rot("x",-8),scale=1.25)
# bothead walking into the lamp post
hb=head("bot","zk3",None,"brn");hb.box((0,.10,.38),(.36,.19,.16),"wht",bev=.08);hb.box((0,.10,.53),(.30,.13,.03),"blk",bev=.02);[hb.lathe([(.075,0),(.09,.015),(.075,.03)],(g*.09,.10,.555),"neonc",22,(0,0,1)) for g in(-1,1)];hb.tube([(np.sin(a)*.455,.12,np.cos(a)*.43) for a in np.linspace(.8,5.5,24)],.05,"blk",10)
toy((4.18,0,-1.05),28,hb,"org","grey","zk3",(.36,.95,.42),(-.36,1.0,.42),lf=(.17,0,.16),rf=(-.17,0,-.18),scale=1.2,lean=.1,tilt=(-10,0,8))
# shuffling crowd
for i,(x,z,yw,sk) in enumerate(((1.25,-2.0,-10,"zk2"),(2.45,-1.75,-22,"zk3"),(5.9,-2.0,-30,"zk"),(3.2,-2.7,8,"zk"),(6.5,-.4,-35,"zk3"),(.9,-3.1,10,"zk3"),(5.0,-3.0,-12,"zk2"))):
    h=head("back" if i%2 else "doom",sk,["mess","bald","mess","bob","mess"][i%5],["blk","brn","grey","pur"][i%4],seed=i)
    cw,_,_,_=toy((x,0,z),yw,h,["grey","navy","teal","pur","hood"][i%5],["blk","jean"][i%2],sk,(.14,.72,.48),(-.14,.72,.48),scale=1.12+.12*(i%2),lean=.1,tilt=(8,rg.uniform(-12,12),rg.uniform(-14,14)));phone(cw((0,.88,.58)),rot("y",yw)@rot("x",-25),1.2,["scr","scrp"][i%2])
# rescued citizens
hc=head("ok","skB","mess","blk",seed=11);toy((-5.35,0,.55),32,hc,"org","jean","skB",(.42,1.42,.10),(-.44,1.38,.10),scale=1.25,tilt=(-10,0,-6),shoes="wht")
hc=head("ok","skC","bob","blond");bw,_,_,_=toy((-3.95,0,1.75),62,hc,"pink","navy","skC",(.12,.62,.50),(-.16,.55,.48),scale=1.15,tilt=(-6,-28,6),shoes="yel",lf=(.17,0,.2),rf=(-.17,0,-.15))
bk=s.sub();bk.lathe([(0,0),(.17,0),(.25,.38),(.275,.40),(.24,.40),(.17,.05)],(0,0,0),"red",32,(0,0,1));egg(bk,(0,0,.34),(.235,.235,.10),"aqua",24);s.add(bk,bw((0,.60,.50)),R=rot("y",62)@rot("x",-22),scale=1.15)
a0=bw((0,.80,.98));P=[(a0+A(.0,0,0),a0+A(.32,.22,.05),.17,.13,.1),(a0+A(.32,.22,.05),a0+A(.68,.14,.1),.13,.07,.08),(a0+A(.2,.1,0),a0+A(.5,-.08,.12),.11,.05,.08),(a0+A(.25,.2,0),a0+A(.42,.48,-.05),.09,.035,.08)];blob(s,P,"aqua",.018,.02)
# main jet: fat ropey stream, splash crown and droplets
nz0=gun+gd*1.30*.98;T_=np.linspace(0,1,15);J=nz0*(1-T_[:,None])+aim*T_[:,None]+np.stack([0*T_,.26*np.sin(T_*np.pi),0*T_],1)
PR=[(J[i],J[i+1],.075+.15*T_[i]**.8+.022*np.sin(i*2.3),.075+.15*T_[i+1]**.8+.022*np.sin((i+1)*2.3),.08) for i in range(14)]
tw=lambda ph:J+np.stack([0*T_,(.09+.13*T_)*np.sin(T_*13+ph),(.09+.13*T_)*np.cos(T_*13+ph)],1)
for ph in(0,2.1,4.2):Q=tw(ph);PR+=[(Q[i],Q[i+1],.045+.03*T_[i],.045+.03*T_[i+1],.06) for i in range(14)]
for i in range(15):
    d=nz(A(-.75,rg.normal(0,1.0)+.25,rg.normal(0,.8)+.25));l=rg.uniform(.35,.85);c=aim+A(.02,0,.0);mid=c+d*l*.55;PR+=[(c,mid,.13,.075,.1),(mid,c+d*l+A(-.05,.06,0),.075,.028,.05)]
blob(s,PR,"aqua",.02,.02)
for i in range(120):
    d=nz(A(rg.normal(-.5,.7),rg.normal(.35,.8),rg.normal(.35,.7)));c=aim+d*rg.uniform(.6,1.75);
    if c[1]>.05:s_=rg.uniform(.018,.065);egg(s,c,(s_,s_*1.15,s_),"aqua",12)
for i in range(40):   # celebratory confetti and stars
    c=aim+A(rg.normal(-.2,.8),rg.uniform(-.2,1.2),rg.uniform(.1,.9));s.box(c,(.045,.028,.008),["yel","pink","wht","lime","org"][i%5],R=rot("x",rg.uniform(0,180))@rot("z",rg.uniform(0,180)))
for i,(x,y,r) in enumerate(((.15,3.15,.17),(2.0,3.52,.15),(.62,3.55,.11),(2.55,3.05,.10))):
    a=np.arange(10)*np.pi/5+np.pi/2+i*.3;rr=np.where(np.arange(10)%2,.48*r,r);pts=np.stack([x+rr*np.cos(a),y+rr*np.sin(a),0*a+1.5],1)
    v=np.vstack([pts,[(x,y,1.5+r*.45),(x,y,1.5-r*.45)]]);s.mesh(v,[[j,(j+1)%10,10] for j in range(10)]+[[(j+1)%10,j,11] for j in range(10)],"yel")

# ================= TITLE =================
T,W=letters("SCUZZY",F1,1.12,"slime",.20,.10,drip=1,seed=4,fat=.035,track=4);K,_=letters("SCUZZY",F1,1.12,"blk",.10,.06,seed=4,fat=.13,track=4)
R=rot("z",3)@rot("x",4);c=A(-1.75,4.93,-.9);s.add(T,c,R=R,scale=1.1);s.add(K,c+A(.03,-.04,-.26),R=R,scale=1.1)
T,W2=letters("SIMULATOR",F1,.66,"aqua",.15,.08,seed=8,fat=.02,track=6);K,_=letters("SIMULATOR",F1,.66,"blk",.08,.05,seed=8,fat=.10,track=6);c=A(-1.62,3.90,-.65);s.add(T,c,R=R);s.add(K,c+A(.02,-.03,-.19),R=R)
for x in(-3.4,-1.6,.4):s.cyl((x,5.2,-1.1),(x,12,-1.1),.014,"steel",8)
# hazard strip on the front of the set
s.box((0,-.36,2.78),(8.3,.21,.04),"yel",bev=.02)
for g in(-1,1):
    for i in range(12):x=g*(2.75+.42*i);s.hull(np.array([(x-.17,-.565,2.80),(x+.03,-.565,2.80),(x+.17,-.155,2.80),(x-.03,-.155,2.80),(x-.17,-.565,2.83),(x+.03,-.565,2.83),(x+.17,-.155,2.83),(x-.03,-.155,2.83)]),"blk")
T,_=letters("INFECTIOUS CONNECTIOUS",F1,.235,"blk",.035,.015,track=None);s.add(T,(0,-.42,2.85))

# ================= LIGHT =================
sn=nz((-.52,.66,.62));x0=1.0-12*sn[0]/sn[1]*-1
s.quad((x0,12,-9),(40,12,-9),(40,12,40),(x0,12,40),"gobo")
s.quad((8.6,1.5,4.5),(8.6,5.5,4.5),(8.6,5.5,.5),(8.6,1.5,.5),"softm");s.quad((3,8.5,3),(6,8.5,3),(6,8.5,5.5),(3,8.5,5.5),"softc")
s.quad((-1.5,7.6,8),(1.5,7.6,8),(1.5,9,7),(-1.5,9,7),"softw")
D=directions(512);x=D[...,0]/np.maximum(.2,-D[...,2]);k=np.clip((x+.02)*3.2+.5,0,1)[...,None];k=k*k*(3-2*k);el=np.clip(D[...,1]*4.5+.1,0,1)[...,None]
E=(A(1.05,.86,.62)*(1-el)+A(.10,.42,.95)*el)*(1-k)+(A(.62,.09,.46)*(1-el)+A(.07,.03,.22)*el)*k;E=np.where(D[...,1:2]<-.02,E*.35,E).astype(np.float32)
s.write(work(N+".scn"),2560,1440,opt.spp,6,cam=(0,3.3,14.2),tgt=(0,2.37,0),fov=30.8,lens=.075,focus=13.2,env=E,sun=sn,sunc=(6.4,5.2,3.9),sunr=.05,clamp=6)
if not opt.regrade:render(work(N+".scn"),work(N+".raw"),opt.scale)
c,d,n=load(work(N+".raw"));k=c.shape[1]/2560
im=film(bloom(c,.13,k),.92);finish(usm(im,1.1,.35),opt.out,vig=.22,con=1.10,sat=1.16,grain=.006)
