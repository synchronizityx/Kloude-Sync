"""GAME SET / 11. Manual diagram: labelled ship cutaway. Run g07_ship_cutaway first; this reuses its clean plate. Layout is provisional."""
from _start import *
from kloudray.hud import *
import html
N="g11_ship_diagram";opt=options(N,1);F="font-family='Inter Display'"
pr=projector((.25,1.25,-104.),(.25,1.25,0),(0,1,0),12.0,2560,1440);DY=-20;px=lambda X,y:(lambda q:(q[0],q[1]))(pr(np.array([-X,y,-.9])))
im=cv2.imread(work("g07_ship_cutaway_clean.png"));assert im is not None,"run scenes/g07_ship_cutaway.py first"
v=f'<defs><linearGradient id="g" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{INK}" stop-opacity="0"/><stop offset=".35" stop-color="{INK}" stop-opacity=".9"/><stop offset="1" stop-color="{INK}" stop-opacity=".96"/></linearGradient><linearGradient id="t" x1="0" x2="0" y1="1" y2="0"><stop offset="0" stop-color="{INK}" stop-opacity="0"/><stop offset="1" stop-color="{INK}" stop-opacity=".9"/></linearGradient></defs><rect y="900" width="2560" height="540" fill="url(#g)"/><rect width="2560" height="250" fill="url(#t)"/>'
def lab(X,y,tx,ty,t,a,b='',up=True):
    p=px(X,y);ex=tx+4;yy=ty+(88 if b else 52) if up else ty-52
    return f'<path d="M{p[0]:.0f},{p[1]:.0f} L{p[0]:.0f},{yy:.0f} H{ex}" fill="none" stroke="{AMBER}" stroke-width="4"/><circle cx="{p[0]:.0f}" cy="{p[1]:.0f}" r="10" fill="{AMBER}"/><text x="{tx}" y="{ty}" {F} font-weight="700" font-size="42" fill="{BONE}">{html.escape(t)}</text><text x="{tx}" y="{ty+40}" {F} font-weight="400" font-size="28" fill="{BONE}" fill-opacity=".86">{html.escape(a)}</text>'+(f'<text x="{tx}" y="{ty+74}" {F} font-weight="400" font-size="28" fill="{BONE}" fill-opacity=".86">{html.escape(b)}</text>' if b else '')
v+=lab(-5.6,5.0,560,66,'Crew quarters','Keep them rested. Keep them calm.')+lab(6.3,5.35,1500,66,'Med bay','Strange illness, stranger cures.')+lab(12.6,5.0,2010,66,'Bridge','Pick a heading. Any heading.')
v+=lab(-12.1,1.4,90,1010,'Engine room','Repairs and upgrades,','when you can afford them.',up=False)+lab(-4.6,.9,640,1010,'Supplies','One resource. Never quite','as much as you need.',up=False)+lab(1.5,.7,1190,1010,'Brig','Where captains go after','an honest speech.',up=False)+lab(6.2,.6,1720,1010,'Beacon bay','One for every world','you land on.',up=False)
v+=f'<text x="90" y="1330" {F} font-weight="800" font-size="108" fill="{BONE}">Know your ship</text><text x="2470" y="1326" text-anchor="end" {F} font-weight="500" font-size="32" fill="{BONE}" fill-opacity=".72">Concept only. Layout and features may change.</text>'
tmp=work(N+"_base.png");cv2.imwrite(tmp,cv2.resize(im,(int(2560*opt.scale),int(1440*opt.scale)),interpolation=cv2.INTER_AREA if im.shape[1]>=2560*opt.scale else cv2.INTER_CUBIC));overlay(tmp,v,N,opt.out);print('wrote',opt.out)
