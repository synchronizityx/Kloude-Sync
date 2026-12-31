"""GAME SET / 10. Manual diagram: the six-stage chapter loop. Needs the other images rendered first. Concept, features may change."""
from _start import *
from kloudray.hud import *
import html
N="g10_chapter_loop";opt=options(N,1);I=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"images")
C=[('Aboard the ship','Manage the crew, the supplies and','the captain\'s cover story.','g07_ship_cutaway',BONE),('Through space','Dodge hazards and asteroids.','Sometimes, fight.','g09_space_gameplay',BONE),('Arrive on a planet','Explore one self-contained world','and meet whoever lives there.','g06_valley',BONE),
('Face the challenge','Negotiate, solve a problem or fight.','Not every world needs combat.','g08_planet_gameplay',BONE),('Resolve and depart','Place a beacon, live with the','consequences, move on.','g05_beacon',BONE),('Interlude','One scene from somewhere else.','You see it. The crew can\'t.','08_emerging_threat',BONE)]
F="font-family='Inter Display'";w,h=700,394;X=[130,930,1730];Y=[262,846]
pos=[(X[0],Y[0]),(X[1],Y[0]),(X[2],Y[0]),(X[2],Y[1]),(X[1],Y[1]),(X[0],Y[1])]
v=f'<defs><radialGradient id="b" cx=".5" cy=".45" r=".8"><stop offset="0" stop-color="#1a2c33"/><stop offset="1" stop-color="#0a1215"/></radialGradient></defs><rect width="2560" height="1440" fill="url(#b)"/>'
rg=np.random.default_rng(10);v+=''.join(f'<circle cx="{rg.uniform(0,2560):.0f}" cy="{rg.uniform(0,1440):.0f}" r="{rg.uniform(.8,2.4):.1f}" fill="{BONE}" fill-opacity="{rg.uniform(.08,.35):.2f}"/>' for _ in range(260))
v+=f'<text x="130" y="158" {F} font-weight="800" font-size="92" fill="{BONE}">How a chapter plays</text><text x="2430" y="152" text-anchor="end" {F} font-weight="500" font-size="32" fill="{BONE}" fill-opacity=".72">Concept only. Features may change.</text>'
def arrow(a,b):
    d=np.array(b,float)-a;L=np.hypot(*d);d/=L;n=np.array([-d[1],d[0]]);e=np.array(b,float);q=e-d*30;return f'<path d="M{a[0]},{a[1]} L{q[0]:.0f},{q[1]:.0f}" stroke="{AMBER}" stroke-width="12"/><path d="M{e[0]:.0f},{e[1]:.0f} L{(q+n*25)[0]:.0f},{(q+n*25)[1]:.0f} L{(q-n*25)[0]:.0f},{(q-n*25)[1]:.0f} Z" fill="{AMBER}"/>'
v+=arrow((834,459),(926,459))+arrow((1634,459),(1726,459))+arrow((1726,1043),(1634,1043))+arrow((926,1043),(834,1043))
v+=arrow((2496,459),(2496,459+1)) if 0 else f'<path d="M2434,459 H2478 V1043 H2466" fill="none" stroke="{AMBER}" stroke-width="12"/><path d="M2434,1043 l34,-25 v50 z" fill="{AMBER}"/><path d="M126,1043 H82 V459 H94" fill="none" stroke="{AMBER}" stroke-width="12"/><path d="M126,459 l-34,-25 v50 z" fill="{AMBER}"/>'
for i,((x,y),(t,a,b,im,c)) in enumerate(zip(pos,C)):
    p=os.path.join(I,im+'.png');u,iw,ih=embed(p,1100)
    v+=f'<clipPath id="c{i}"><path d="M{x+26},{y} H{x+w} V{y+h-26} L{x+w-26},{y+h} H{x} V{y+26} Z"/></clipPath><image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" xlink:href="{u}" clip-path="url(#c{i})"/><path d="M{x+26},{y} H{x+w} V{y+h-26} L{x+w-26},{y+h} H{x} V{y+26} Z" fill="none" stroke="{BONE}" stroke-opacity=".6" stroke-width="3"/>'
    v+=f'<circle cx="{x+44}" cy="{y+h}" r="43" fill="{AMBER}"/><text x="{x+44}" y="{y+h+17}" text-anchor="middle" {F} font-weight="800" font-size="48" fill="{INK}">{i+1}</text>'
    v+=f'<text x="{x+106}" y="{y+h+52}" {F} font-weight="700" font-size="44" fill="{BONE}">{html.escape(t)}</text><text x="{x+106}" y="{y+h+96}" {F} font-weight="400" font-size="31" fill="{BONE}" fill-opacity=".85">{html.escape(a)}</text><text x="{x+106}" y="{y+h+134}" {F} font-weight="400" font-size="31" fill="{BONE}" fill-opacity=".85">{html.escape(b)}</text>'
W,H=int(2560*opt.scale),int(1440*opt.scale);cv2.imwrite(opt.out,raster(v,W,H,N)[...,:3]);print('wrote',opt.out)
