"""Builds index.html from the original page plus the files in src/."""
import re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
rd = lambda p: (R / p).read_text(encoding='utf-8')
o = rd('original.html')
js = o[o.index('<script>') + 8:o.index('</script>')]
body = o[o.index('<header>'):o.index('<script>')]

def sub(s, old, new):
    assert s.count(old) == 1, (s.count(old), old[:90])
    return s.replace(old, new)
def cut(s, a, b, new):
    assert s.count(a) == 1 and s.index(b, s.index(a)), a
    i = s.index(a); return s[:i] + new + s[s.index(b, i):]

# ---- page ----
b = body
b = sub(b, '<div class=head><small>PRACTICE · PLAY · SCORE</small><h1>Dawn’s Bocce Club</h1></div>',
 '<div class=head><h1>Dawn’s Bocce Club</h1><button id=sound></button><button id=rulesBtn aria-label="Lines and rules" title="Lines and rules">?</button></div>')
b = sub(b, '<div id=tools><div id=skills></div><button id=rulesBtn>Lines &amp; rules</button></div>', '<div id=skills></div>')
b = sub(b, '<button style="float:right">Close</button>', '<button class=close>Close</button>')
b = sub(b, 'First to 7. Matches place the pallino automatically. Practice the toss in the fifth drill.',
 'In a match the opener tosses the pallino. You can turn that off in match setup. Practice the toss in the fifth drill.')
i = b.index('<div class=row><h2 id=title>'); j = b.index('<section id=panel>'); k = b.index('<button id=replay hidden>')
side = lambda t: f'<div id=side{t} class="side t{t}" hidden><b></b><strong></strong><div class=pips role=img><i></i><i></i><i></i><i></i></div><small></small></div>'
coach = '<aside id=coach><b id=coachLabel>TIP</b><span id=hint aria-live=polite></span><button id=another title="Another tip">↻</button></aside><div id=last role=status></div>'
b = b[:i] + f'''<div id=info><div class=row><h2 id=title></h2><span id=status></span></div>
<div id=five hidden aria-label="Daily challenge scores"></div><p id=promptText></p></div></div>
<div id=arena><div id=guideBar><div id=guide></div><div id=route aria-live=polite hidden></div></div>
<div id=stage><canvas id=court tabindex=0 width=680 height=1840 aria-label="Bocce court. You roll from bottom to top. Pull down and release to roll. Or use the arrow keys to aim and set power, then Enter to roll."></canvas>
{side(0)}{side(1)}<canvas id=confetti aria-hidden=true></canvas><div id=toast role=status></div></div></div>
<div id=lower><section id=panel aria-label="Shot controls"><button id=showShot aria-pressed=false>Show me</button><div id=buttons></div>
<details id=fine><summary>Fine-tune aim &amp; power</summary><div id=controls>
<label>Aim<button type=button data-n="aim,-.5" aria-label="Aim a little left">◀</button><input type=range min=-48 max=48 step=.5 id=aim><button type=button data-n="aim,.5" aria-label="Aim a little right">▶</button><output id=angle></output></label>
<label>Power<button type=button data-n="power,-1" aria-label="A little less power">−</button><input type=range min=10 max=100 id=power><button type=button data-n="power,1" aria-label="A little more power">+</button><output id=strength></output></label></div></details></section>
{coach}
''' + b[k:]
b = sub(b, '<div id=note role=status></div>', '''<div id=note role=status></div>
<div class=keys><span><i></i>You · teal</span><span><i class=red></i>Rival · coral</span><span><i class=white></i>Pallino</span></div>
<dialog id=setup aria-labelledby=setupTitle><form method=dialog id=setupForm>
<div class=row><h2 id=setupTitle>Match setup</h2><button type=button id=closeSetup>Close</button></div>
<p id=record></p>
<label>Opponent<select name=opp><option value=0>Coral · Friendly</option><option value=1>Coral · Club</option><option value=2>Coral · Expert</option><option value=3>Two players, one device</option></select></label>
<label id=p2Row>Coral side is played by<input type=text name=p2 maxlength=12 autocomplete=off></label>
<label>Court<select name=court></select><small id=courtAbout></small></label>
<label>Play to<select name=to><option value=3>3 · Quick</option><option value=7>7 · Standard</option><option value=12>12 · Full game</option></select></label>
<label>Aiming dots<select name=guide><option value=auto>Match the opponent</option><option value=full>Full path</option><option value=half>Half path</option><option value=short>Start only</option></select><small id=guideAbout></small></label>
<label class=check><input type=checkbox name=toss> Toss the pallino to open each frame</label>
<button class=go>Start new match</button></form></dialog>''')
b = sub(b, 'First to 7 wins here. Each round (a frame) has four balls per side. The opener rolls first.',
 'Tap <b>Set up</b> to pick your opponent, court and target score. Each round (a frame) has four balls per side. The opener tosses the white ball, then rolls first.')
b = sub(b, 'The dots predict the path up to first contact.', 'The dots predict the path up to first contact, and get shorter against tougher opponents. You can pull from anywhere beside the court too. On a keyboard, use the arrow keys and Enter.')
b = sub(b, 'Changing tabs restarts the activity. This is', 'Your match is saved, so you can leave and pick it up again. <b>Retry round</b> replays the current round from the same pallino spot and puts the score back to where it was. This is')
b = sub(b, ' In a match, the game places the pallino for you.', '')
b = sub(b, '<label style="display:flex"><input style="width:20px" type=checkbox id=fast> Faster animation</label>', '<label class=check><input type=checkbox id=fast> Faster animation, no close-ups</label>')

# ---- script ----
j = js
j = sub(j, "c=document.querySelector('canvas')", "c=$('court')")
j = sub(j, 'let lastShot=null, replayId=0, level=1, challenge=null;', 'let lastShot=null, replayId=0, challenge=null;')
j = cut(j, 'function chooseLevel(){', 'function rival(){', rd('src/extras.js'))
j = cut(j, 'function rival(){', 'function remember(', '''function rival(){
 const level=opts.opp;
 let {a,p}=solve(balls[0].x,balls[0].y);
 if(level===2){
  const initial=balls;
  try{
   balls=copyCourt();for(let q of balls)if(q.t!==2)q.t=1-q.t;
   const idea=recommend();if(idea){a=idea.a;p=idea.p}
  }finally{balls=initial}
 }
 throwMatch(a+(Math.random()-.5)*[19,13,4][level],Math.min(100,Math.max(10,p+(Math.random()-.5)*[30,20,7][level]*surf.f/.025)))
}
''')
# The suggested line was worked out on every release, which delayed the roll. Do it when the replay opens.
j = cut(j, 'function remember(a,p){', 'function replay(){', 'const remember=(a,p)=>{lastShot={a,p,start:copyCourt()}};\n')
j = sub(j, 'const initial=balls;balls=shot.start.map(q=>({...q}));\n', '''const initial=balls;balls=shot.start.map(q=>({...q}));
 if(shot.reference===undefined)try{shot.reference=recommend()||null}catch{shot.reference=null}
''')
j = sub(j, 'for(let n=0;n<651;n++)', 'for(let n=0;n<901;n++)')
j = sub(j, "dailyHeader();set(0,50);options(['Roll',dailyRoll,'go']);", "dailyHeader();set(0,50);options(['Roll',doRoll,'go']);")
j = sub(j, "    try{localStorage.setItem(run.key,JSON.stringify({day:run.day,best:run.best}))}catch{}\n",
 "    store(run.key,{day:run.day,best:run.best});dayStreak(run.day);\n")
j = sub(j, "dailyHeader();options([end?'Play again':'Next target →',end?dailyStart:dailyNext,'go']);", """dailyHeader();
  toast(end?sum+' / 500':pts?'+'+pts:'No points',end?2400:1500);
  if(end&&(run.fresh||sum>=400)){sfx('win');confetti()}else sfx(pts?'good':'bad');
  options([end?'Play again':'Next target →',end?dailyStart:dailyNext,'go'],...(end?[['Share',shareDaily,'demo']]:[]));""")
j = sub(j, 'function dailyHeader(){', '''function dayStreak(day){
 const s=load('dawn.streak.v1',{day:0,n:0});if(s.day===day)return;
 const y=new Date();y.setDate(y.getDate()-1);
 const prev=y.getFullYear()*10000+(y.getMonth()+1)*100+y.getDate();
 store('dawn.streak.v1',{day,n:s.day===prev?s.n+1:1})
}
async function shareDaily(){
 const pts=challenge.points,text='Dawn’s Bocce Club · Daily 5\\n'+pts.map(p=>p===100?'🟡':p===75?'🟢':p===50?'🔵':p===25?'⚪':'❌').join('')+' '+pts.reduce((a,b)=>a+b,0)+'/500';
 try{if(navigator.share)await navigator.share({text,url:location.href});else{await navigator.clipboard.writeText(text+'\\n'+location.href);toast('Copied. Paste it to a friend')}}
 catch(e){if(e.name!=='AbortError')toast('Couldn’t share here')}
}
function dailyHeader(){''')
j = sub(j, "$('skills').textContent='Today’s best · '+best+' / 500';", "const s=load('dawn.streak.v1',{n:0,day:0});$('skills').textContent='Today’s best · '+best+' / 500'+(s.n>1&&challenge.day-s.day<2?' · 🔥 '+s.n+' days':'');")
j = sub(j, 'const placing=()=>mode===0&&lesson===4;', "const placing=()=>mode===0?lesson===4:mode===1&&phase==='toss';")
j = sub(j, "$('rulesBtn').onclick=()=>$('rules').showModal();", "$('rulesBtn').onclick=()=>$('rules').showModal();soundButton();")
j = sub(j, "if(mode===1){chooseLevel();return}", "if(mode===1){matchButton();return}")
j = sub(j, " if(!stars[lesson]){", " sfx('good');toast(stars[lesson]?'Nice roll!':'★ Star earned');\n if(!stars[lesson]){confetti();")
j = sub(j, "scores[0]+n>=7", "scores[0]+n>=opts.to")
j = sub(j, "$('buttons').replaceChildren();", "$('buttons').className='';$('buttons').replaceChildren();")
j = sub(j, 'function setup(m){', '''function setup(m){
 camHome(true);$('toast').className='';rollSound(0);
 const want=m===1?courts[opts.court]||courts[0]:courts[0];if(want!==surf){surf=want;court()}
 ''')
j = sub(j, 'document.body.className=m===2?"quiz":"";', "document.body.className=['','match','quiz','daily'][m];")
j = sub(j, "$('controls').hidden=m===2;aiming=m!==2;A.disabled=P.disabled=false}", "$('controls').hidden=m===2;aiming=m!==2;A.disabled=P.disabled=false;if(m!==1)renderBoard()}")
j = sub(j, 'A.oninput=P.oninput=adjust;', '''A.oninput=P.oninput=adjust;
document.querySelectorAll('[data-n]').forEach(b=>b.onclick=e=>{
 e.preventDefault();const [id,d]=b.dataset.n.split(',');if($(id).disabled)return;$(id).value=+$(id).value+ +d;adjust()
});
c.onkeydown=e=>{
 if(!aiming||busy||drag)return;
 const k=e.shiftKey?5:1,move={ArrowLeft:[-k,0],ArrowRight:[k,0],ArrowUp:[0,k],ArrowDown:[0,-k]}[e.key];
 if(move){e.preventDefault();set(+A.value+move[0],+P.value+move[1])}
 else if((e.key==='Enter'||e.key===' ')&&!e.repeat){e.preventDefault();doRoll()}
};''')
j = sub(j, 'c.onpointerdown=e=>{', "const stage=$('stage');\nstage.onpointerdown=e=>{")
j = sub(j, ' let r=c.getBoundingClientRect();\n drag=', ' camHome(true);audio();let r=c.getBoundingClientRect();\n drag=')
j = sub(j, 'c.setPointerCapture(e.pointerId)', 'stage.setPointerCapture(e.pointerId)')
j = sub(j, 'c.onpointermove=pull;', 'stage.onpointermove=pull;')
j = sub(j, 'c.onlostpointercapture=c.onpointercancel=', 'stage.onlostpointercapture=stage.onpointercancel=')
j = sub(j, 'c.onpointerup=e=>{', 'stage.onpointerup=e=>{')
j = sub(j, 'if(mode===0)practice(false);else if(mode===3)dailyRoll();else throwMatch(+A.value,+P.value)}}', 'doRoll()}}')
j = sub(j, "Math.round(H(x,y)/7.5));else set(d.a,d.p)", "Math.round(H(x,y)/7.5*surf.f/.025));else set(d.a,d.p)")
j = sub(j, "options(['Roll',()=>practice(false),'go']", "options(['Roll',doRoll,'go']")
j = sub(j, 'let h=H(q.u,q.v);if(!h)continue;let f=Math.max(0,1-.025/h);', 'if(!q.u&&!q.v)continue;q.v+=surf.s;let h=H(q.u,q.v),f=Math.max(0,1-surf.f/h);')
j = sub(j, 'q.v*=-.84;', "s.on?.('rail',Math.abs(q.v));q.v*=-.84;")
j = sub(j, 'q.u*=-.7}}', "s.on?.('rail',Math.abs(q.u));q.u*=-.7}}")
j = sub(j, 'if(w<=0)continue;if(y===b)', "if(w<=0)continue;s.on?.('hit',w);if(y===b)")
j = cut(j, 'function roll(t,a,p,cb', "let bg=document.createElement('canvas')", rd('src/match.js'))
# courts
j = sub(j, "let a=bg.getContext('2d');a.scale(2,2);", "let a=bg.getContext('2d');a.setTransform(2,0,0,2,0,0);")
for n, (stop, col) in enumerate([('0', '#bc905f'), ('.06', '#ebcb92'), ('.8', '#f2d7a8'), ('1', '#e7c48d')]):
    j = sub(j, f"grad.addColorStop({stop},'{col}')", f"grad.addColorStop({stop},surf.c[{n}])")
j = sub(j, "for(let i=30;i<710;i+=95)", """if(surf.s){a.strokeStyle='#7a3d2438';a.lineWidth=4;a.lineCap='round';a.lineJoin='round';for(let x=130;x<690;x+=90)for(let y of [70,130,190]){a.beginPath();a.moveTo(x-9,y-6);a.lineTo(x,y+6);a.lineTo(x+9,y-6);a.stroke()}}
for(let i=30;i<710;i+=95)""")
# suggestions understand each court
j = sub(j, 'const target=original[0],dx=target.x-48,dy=target.y-130;', 'const target=original[0],dx=target.x-48,dy=target.y-130,pace=surf.f/.025,direct=solve(target.x,target.y),drift=direct.a-Math.atan2(dy,dx)/D;')
j = sub(j, 'const angle=Math.atan2(offset*(bank?1.09:1),dx)/D;', 'const angle=Math.atan2(offset*(bank?1.09:1),dx)/D+drift;')
j = sub(j, 'const power=H(dx,offset)/7.5*(bank?1.09:1);', 'const power=bank?H(dx,offset)/7.5*1.09*pace:direct.p;')
j = sub(j, 'k<650;k++', 'k<900;k++')
j = sub(j, 'button.hidden=mode===2||mode===3;', 'button.hidden=mode===2||mode===3||mode===1&&(two()||placing()||done);')
# drawing
j = sub(j, "g.setTransform(2,0,0,2,0,0);g.clearRect(0,0,340,920);", "g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,680,1840);")
j = sub(j, "live?'Release to roll  ·  '", "live?'Release to '+(placing()?'toss':'roll')+'  ·  '")
j = sub(j, "aiming?'Pull down · Aim sideways · Lift to roll':busy?'Rolling…':done?'Frame complete':'Coral’s turn';",
 "aiming?(mode===1&&two()?names()[turn]+': pull':'Pull')+(mode===1&&placing()?' back, toss into the green':' back, aim, let go'):busy?'Rolling…':done?$('title').textContent:'Coral’s turn';")
j = sub(j, "g.setTransform(0,-2,2,0,80,1460);g.drawImage", "world();g.drawImage")
j = sub(j, "g.fillRect(358,15,4,230);\ng.setTransform(2,0,0,2,0,0);", "g.fillRect(358,15,4,230);\nflat();")
j = sub(j, "if(mode===0&&lesson===10)circle(468", """if(mode===1&&!done&&!placing()&&lead()>=0){
 // Gold rings show who would score right now.
 const limit=best(1-lead());for(const b of group(lead()))if(!b.u&&!b.v&&dist(p,b)<limit-.01)circle(b.x,b.y,20,null,'#704919',5),circle(b.x,b.y,20,null,'#ffcf36',3)
}
if(mode===0&&lesson===10)circle(468""")
j = sub(j, "balls.forEach(paint);\nif(mode===2)return;", "balls.forEach(paint);\nif(mode===1&&!placing()&&!busy)measure();\nif(mode===2)return;")
j = sub(j, "i<400;i++){let moving=sim.step();if(sim.hit||sim.dead||!moving||mode===3&&i>=17)break;", "i<900;i++){let moving=sim.step();if(sim.hit||sim.dead||!moving||mode===3&&i>=17)break;if(H(b.x-48,b.y-130)>reach){cutOff=true;break}")
j = sub(j, "b=sim.b;let prev=", "b=sim.b,reach=guideReach();let cutOff=false,prev=")
j = sub(j, "if(!sim.dead&&mode!==3)circle", "if(!sim.dead&&mode!==3&&!cutOff)circle")
j = sub(j, "}\ng.setTransform(2,0,0,2,0,0);\nlet a=A.value*D", "}\nflat();\nlet a=A.value*D")
# circle() was changing the fill colour, which turned this label dark red on green.
j = sub(j, "if(!live){\n", "if(!live){\n  g.fillStyle='#ffdf9e';\n")
j = sub(j, "paint(ball(x,y,placing()?2:0))", "paint(ball(x,y,placing()?2:mode===1?turn:0))")
j = sub(j, "}else{g.fillText(busy?'Rolling…':mode===3?'Roll complete':done?'Frame complete':'Coral’s turn',170,819)}", "}else if(!busy&&!done&&mode===1)g.fillText('Coral’s turn',170,800)")
j = sub(j, 'function draw(){', '''function measure(){
 const p=balls[0],w=lead();
 for(const t of [0,1]){
  if(!done&&t!==w)continue;
  const b=nearest(t);if(!b)continue;
  const d=dist(p,b);if(d<44)continue;
  const ux=(b.x-p.x)/d,uy=(b.y-p.y)/d;
  g.beginPath();g.moveTo(p.x+ux*10,p.y+uy*10);g.lineTo(b.x-ux*b.r,b.y-uy*b.r);
  g.lineWidth=5;g.strokeStyle='#fff8df';g.stroke();g.lineWidth=2.5;g.strokeStyle=t?'#b8401f':'#00625e';g.stroke();
  if(!done)continue;
  const text=say(inches(b)),mx=40+(p.y+b.y)/2,my=730-(p.x+b.x)/2;
  g.save();flat();g.font='bold 13px system-ui';g.textAlign='center';const wd=g.measureText(text).width+12;
  g.fillStyle=t?'#8f2f15':'#00514e';g.beginPath();g.roundRect(mx-wd/2,my-10,wd,20,10);g.fill();g.fillStyle='#fff';g.fillText(text,mx,my+5);g.restore()
 }
}
function draw(){''')

# ---- natural throw: step along the release line, swing back, let go ----
j = sub(j, "start:copyCourt()}", "s:stand,start:copyCourt()}")
j = sub(j, "const initial=balls;balls=shot.start.map(q=>({...q}));", "const initial=balls,from=stand;balls=shot.start.map(q=>({...q}));stand=shot.s;")
j = sub(j, " }finally{balls=initial}\n const dialog", " }finally{balls=initial;stand=from}\n const dialog")
j = sub(j, "g.beginPath();g.moveTo(48,130);", "g.beginPath();g.moveTo(48,shot.s);")
j = cut(j, "function rival(){", "const remember=", """// Coral picks a place to stand, then a shot from there.
function lineUp(y){
 // Expert looks for the best shot from one spot, seeing the court as if Coral were teal.
 const from=stand,initial=balls;
 try{stand=y;balls=copyCourt();for(const q of balls)if(q.t!==2)q.t=1-q.t;const r=recommend();return r&&{a:r.a,p:r.p,score:r.score,y}}
 finally{balls=initial;stand=from}
}
function rival(){
 const level=opts.opp,y=75+Math.random()*110,from=stand;
 const wobble=(n,w)=>n+(Math.random()-.5)*w;
 stand=y;const toss=placing(),aim=toss?solve(425+Math.random()*165,75+Math.random()*110):solve(balls[0].x,balls[0].y);stand=from;
 if(toss)return walkTo(y,wobble(aim.a,2),wobble(aim.p,.04*aim.p));
 const go=s=>walkTo(s.y,wobble(s.a,[19,13,4][level]),Math.min(100,Math.max(10,wobble(s.p,[30,20,7][level]*surf.f/.025))));
 if(level<2)return go({y,...aim});
 // One spot per frame, so the screen never freezes while Coral thinks.
 const spotsLeft=[75,102,130,158,185];let top=null;
 (function think(){
  if(!spotsLeft.length)return go(top||{y,...aim});
  const r=lineUp(spotsLeft.pop());if(r&&(!top||r.score>top.score))top=r;
  later(16,think)
 })()
}
function walkTo(y,a,p){
 const from=stand,id=token,start=performance.now(),ms=calm?1:200+Math.abs(y-from)*5;
 requestAnimationFrame(function walk(now){
  if(id!==token)return;
  const k=Math.max(0,Math.min(1,(now-start)/ms));stand=from+(y-from)*k;draw();
  if(k<1)requestAnimationFrame(walk);else later(250,()=>throwMatch(a,p))
 })
}
""")
b = sub(b, '<div id=controls>\n', """<div id=controls>
<label>Stand<button type=button data-n="stand,-6" aria-label="Step left">◀</button><input type=range min=36 max=224 step=1 id=stand><button type=button data-n="stand,6" aria-label="Step right">▶</button><output id=spot></output></label>
""")
b = sub(b, 'Pull down and release to roll. Or use the arrow keys to aim and set power, then Enter to roll.',
 'Slide sideways to step along the release line. Pull down and release to roll. Or use A and D to step, the arrow keys to aim and set power, then Enter to roll.')
b = sub(b, 'You still control the roll. Pull the teal ball down.', 'You still control the roll. Slide sideways to step along the release line and find a clear lane. Then pull the ball down.')
b = sub(b, 'use the arrow keys and Enter.', 'use A and D to step, the arrow keys to aim and Enter to roll.')
j = sub(j, "Pull down for power, pull right to aim left. Return", "Slide sideways to step along the line. Pull down for power, pull right to aim left. Return")
j = sub(j, "let b=ball(48,130,placing()?2:t)", "let b=ball(48,stand,placing()?2:t)")
j = sub(j, "lastShot=null;$('five').hidden", "stand=130;lastShot=null;$('five').hidden")
j = sub(j, "function resetLesson(){", "function resetLesson(){stand=130;")
j = sub(j, "if(demo){clearReview();", "if(demo){stand=130;clearReview();")
j = sub(j, "action='Try '+(a===0", "action=(Math.abs(stand-130)>6?'From the middle, try ':'Try ')+(a===0")
j = sub(j, "dy=p.y-130,dx=p.x-48;", "dy=p.y-stand,dx=p.x-48;")
j = sub(j, "Math.abs((q.y-130)*dx", "Math.abs((q.y-stand)*dx")
j = sub(j, "block.y<130+dy*", "block.y<stand+dy*")
j = sub(j, "$(id).value=+$(id).value+ +d;adjust()", "$(id).value=+$(id).value+ +d;$(id).oninput()")
j = sub(j, "A.oninput=P.oninput=adjust;", "A.oninput=P.oninput=adjust;$('stand').oninput=()=>step(+$('stand').value);")
j = sub(j, "ArrowDown:[0,-k]}[e.key];\n", "ArrowDown:[0,-k]}[e.key],side={a:-6,d:6}[e.key.toLowerCase()];\n if(side){e.preventDefault();return step(stand+side)}\n")
# A sideways slide steps. A pull down swings back. After a step, the pull starts from the new spot.
j = cut(j, " const dx=(drag.x-e.clientX)*drag.scale", "const stage=$('stage');", """ if(!drag.pulling){
  const sx=(e.clientX-drag.x)*drag.scale,down=(e.clientY-drag.y)*drag.scale;
  if(drag.slide&&Math.abs(e.clientX-drag.lx)>=Math.abs(e.clientY-drag.ly))drag.y=e.clientY;
  else if(down>14&&(drag.slide||Math.abs(sx)<=2*down)){drag.pulling=true;if(drag.slide)drag.x=e.clientX}
  if(!drag.pulling&&(drag.slide||Math.abs(sx)>12&&Math.abs(sx)>2*Math.abs(down))){drag.slide=drag.moved=true;step(drag.s+sx)}
  drag.lx=e.clientX;drag.ly=e.clientY;
  if(!drag.pulling)return
 }
 const dx=(drag.x-e.clientX)*drag.scale,dy=(e.clientY-drag.y)*drag.scale;
 drag.moved ||= H(dx,dy)>9;
 drag.ready=dy>14&&H(dx,dy)>=21;
 if(drag.ready)set(Math.max(-48,Math.min(48,Math.round(2*Math.atan2(dx,dy)/D)/2)),Math.min(100,Math.round(H(dx,dy)/1.96)));
 else draw()
}
""")
j = sub(j, "drag={x:e.clientX,y:e.clientY,", "drag={x:e.clientX,y:e.clientY,lx:e.clientX,ly:e.clientY,s:stand,")
j = cut(j, "let r=c.getBoundingClientRect(),x=682-", "};\nfunction learn(i)", """const r=c.getBoundingClientRect(),x=682-(e.clientY-r.top)*d.scale,cx=(e.clientX-r.left)*d.scale-40,y=cx-stand;
 set(d.a,d.p);
 if(d.moved||cx<15||cx>245)return;
 if(x>30)set(Math.atan2(y,x)/D,Math.round(H(x,y)/7.5*surf.f/.025));
 else if(x>-60&&Math.abs(y)>24)step(cx)
""")
j = sub(j, "path=[[48,130]]", "path=[[48,stand]]")
j = sub(j, "function recommend(){\n const original=balls;", "function recommend(){\n const original=balls,from=stand;")
j = sub(j, "if(mode===0)return trial(", "if(mode===0){stand=130;return trial(")
j = sub(j, "...lessons[lesson][4],true);", "...lessons[lesson][4],true)}")
j = sub(j, "dy=target.y-130,pace", "dy=target.y-stand,pace")
j = sub(j, "[dy,-198-dy,198-dy]", "[dy,62-target.y-stand,458-target.y-stand]")
j = sub(j, "return choice?trial(choice.a,choice.p,true):null;\n }finally{balls=original}", "return choice?{...trial(choice.a,choice.p,true),score:choice.score}:null;\n }finally{balls=original;stand=from}")
j = sub(j, "if(mode===0&&trail.length)adjust();", "if(mode===0){stand=130;adjust()}")
j = sub(j, "if(H(b.x-48,b.y-130)>reach)", "if(H(b.x-48,b.y-from)>reach)")
j = sub(j, "cutOff=false,prev={x:48,y:130}", "cutOff=false,from=stand,prev={x:48,y:stand}")
j = sub(j, "function draw(){\n", """function player(t,hx,hy){
 // Seen from above, standing beside the ball with the throwing arm out to it.
 const x=stand,y=752,shirt=t?'#e85f39':'#16a598',dark=t?'#96321a':'#075f5a';
 g.save();
 const oval=(cx,cy,rx,ry,fill)=>{g.beginPath();g.ellipse(cx,cy,rx,ry,0,0,7);g.fillStyle=fill;g.fill()};
 oval(x+4,y+6,30,17,'#0004');
 oval(x-9,y-15,6,12,'#fff3d6');oval(x+9,y-19,6,12,'#fff3d6');
 g.lineCap='round';
 for(const [w,color] of [[15,dark],[11,'#e9b48c']]){g.beginPath();g.moveTo(x+22,y);g.lineTo(hx,hy);g.lineWidth=w;g.strokeStyle=color;g.stroke()}
 oval(x,y,29,16,dark);oval(x,y,27,14,shirt);
 oval(x,y-1,15,15,'#a9793f');oval(x,y-1,13.5,13.5,'#f0d49a');oval(x,y-1,8,8,'#fae6b8');
 g.restore()
}
function draw(){
 $('stand').value=stand;const off=Math.round((stand-130)/.94);$('spot').textContent=off?(off<0?'← ':'→ ')+Math.abs(off)+'%':'Middle';
""")
j = sub(j, "' back, aim, let go')", "' back, aim, let go')+(mode===1&&placing()?'':' · slide to step')")
j = cut(j, "let a=A.value*D,len=live", "court();learn(0);", """let a=A.value*D,len=live?(snap||1)*1.2*P.value:0,bx=40+stand,x=bx-len*Math.sin(a),y=682+len*Math.cos(a);
function line(x1,y1,x2,y2,w,color){g.beginPath();g.moveTo(x1,y1);g.lineTo(x2,y2);g.lineWidth=w;g.strokeStyle=color;g.lineCap='round';g.stroke()}
g.textAlign='center';g.font='bold 20px system-ui';g.fillStyle='#ffdf9e';
const who=mode===1?turn:0,waiting=mode===1&&!busy&&!aiming&&!done;
if(aiming||waiting){
 if(ready){line(326,668,326,72,8,'#ffffff26');line(326,668,326,668-5.96*P.value,6,'#ffbf6d')}
 player(who,x,y+6);
 if(aiming&&!live){
  for(const s of [-1,1])if(s<0?stand>LEFT:stand<RIGHT){const u=bx+s*38;line(u,674,u+s*8,682,4,'#075453');line(u+s*8,682,u,690,4,'#075453')}
  const u=Math.max(66,Math.min(274,bx));
  g.fillText(drag?.slide?'Stand here':drag?'Pull down':'Pull back',u,806);
  line(bx,822,bx,866,5,'#ffd999');line(bx-14,852,bx,866,5,'#ffd999');line(bx+14,852,bx,866,5,'#ffd999')
 }
 if(aiming)circle(x,y,25,'#fff5d533','#fff8dc',3);
 paint(ball(x,y,placing()?2:who));
 if(waiting){g.fillStyle='#ffdf9e';g.fillText('Coral’s turn',170,810)}
}else if(busy)player(who,bx+6,690)
}
""")

icon = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%23123f42'/%3E%3Ccircle cx='27' cy='36' r='18' fill='%2316a598'/%3E%3Ccircle cx='48' cy='19' r='8' fill='%23fff8df'/%3E%3C/svg%3E"
html = f'''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="theme-color" content="#123f42"><link rel=icon href="{icon}"><title>Dawn’s Bocce Club</title>
<style>
{rd('src/style.css')}</style>
{b}<script>{j}</script></html>
'''
(R / 'index.html').write_text(html, encoding='utf-8', newline='\n')
(R / 'src' / '_check.js').write_text(j, encoding='utf-8')
ids = re.findall(r'id=(\w+)', b); assert len(ids) == len(set(ids)), 'duplicate ids'
print('ok', len(html))
