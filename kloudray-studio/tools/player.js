// A test player. It runs, jumps, climbs, hits and skates its way from the title screen to the ending.
(()=>{const G=window.game; window.hist=new Set(); let lastx=0,stuck=0; window.bot=setInterval(()=>{const m=G.me,S=G.S,P=(k,v)=>G.press(k,v); hist.add(m.now); for(const f of S.foes)hist.add('foe:'+f.b.name+':'+f.now); if(G.mode!=='play'){for(const k of ['left','right','jump','hit','skate','up','down'])P(k,false);return;}
 let goal=S.chest.t<0?S.chest.x:S.door.x, up=false;
 const L=S.ladder; if(L&&!S.did){ if(m.y>2.9||m.x>L.x+1.5&&m.y>1)S.did=1; else if(m.x>L.x-3&&m.x<L.x+1){goal=L.x; if(Math.abs(m.x-L.x)<.3)up=true;} }
 P('up',up);
 const dx=goal-m.x; P('right',!up&&dx>.15);P('left',!up&&dx<-.15);
 P('down',Math.abs(dx)<.4&&m.y>1&&!up);P('skate',S.chest.t>=0||(m.x>22&&m.x<24));
 const f=S.foes.find(f=>f.hp>0&&f.x-m.x>-.3&&f.x-m.x<1.5&&Math.abs(f.y-m.y)<1), b=S.boxes.find(b=>b.x-m.x>0&&b.x-m.x<1.05&&m.y<b.h);
 P('hit',!!f&&!m.act&&f.x-m.x<1.3);
 const s=S.shelves.find(s=>s.x-m.x>-.2&&s.x-m.x<1.3&&s.y>m.y+.6&&s.y-m.y<2.7&&!S['d'+s.x]); 
 if(m.ground&&(b||s)){P('jump',false);setTimeout(()=>P('jump',true),0); if(s){S['d'+s.x]=1; if(s.y-m.y>1.45)setTimeout(()=>{P('jump',false);setTimeout(()=>P('jump',true),30)},330);}} else if(m.vy<0&&!m.ground)P('jump',false);
 stuck=Math.abs(m.x-lastx)<.01?stuck+1:0; lastx=m.x; if(stuck>25&&!up&&m.ground){P('jump',false);setTimeout(()=>P('jump',true),20);stuck=0;}
 },30);})();
