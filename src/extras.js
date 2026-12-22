
// ---------- saved settings, courts, sound, camera ----------
const calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
const load=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}};
const store=(k,v)=>{try{v===null?localStorage.removeItem(k):localStorage.setItem(k,JSON.stringify(v))}catch{}};
let opts={opp:1,p2:'Thad',court:0,to:7,toss:true,guide:'auto',...load('dawn.settings.v1',{})};
const record={w:[0,0,0],l:[0,0,0],streak:0,best:0,...load('dawn.record.v1',{})};
// f = friction, s = sideways drift. The first court is the original one.
const courts=[
 {name:'Club sand',f:.025,s:0,c:['#bc905f','#ebcb92','#f2d7a8','#e7c48d'],about:'True and medium-paced.'},
 {name:'Fast oyster',f:.019,s:0,c:['#aaa38d','#e2ddcb','#efebdd','#d8d2bd'],about:'Balls run a long way. Use less power.'},
 {name:'Slow lawn',f:.031,s:0,c:['#8c9a5f','#c3cd93','#d3dba8','#bac586'],about:'Grass grabs the ball. Swing longer.'},
 {name:'Tilted patio',f:.025,s:.0024,c:['#b5785a','#e8b892','#f3cbaa','#dfa883'],about:'Every roll drifts right. Aim left of your target.'}
];
let surf=courts[0],phase='play';
// Where the player stands along the release line (court y). 130 is the middle.
let stand=130,spots=[130,130];
const LEFT=36,RIGHT=224,inLane=y=>Math.max(LEFT,Math.min(RIGHT,y));
function step(y){if(!aiming||busy)return draw();stand=inLane(y);suggestion=null;adjust()}
const two=()=>opts.opp===3,names=()=>['Dawn',two()?opts.p2:'Coral'];
const human=()=>!turn||two();

let muted=load('dawn.muted',false),ac=null,rumble=null;
function audio(){
 if(muted)return null;
 try{
  ac??=new (window.AudioContext||window.webkitAudioContext)();
  if(ac.state==='suspended')ac.resume();
  if(!rumble){
   const n=ac.createBuffer(1,ac.sampleRate,ac.sampleRate),d=n.getChannelData(0);
   for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
   const src=ac.createBufferSource(),lp=ac.createBiquadFilter();
   rumble=ac.createGain();rumble.gain.value=0;
   src.buffer=n;src.loop=true;lp.type='lowpass';lp.frequency.value=260;
   src.connect(lp).connect(rumble).connect(ac.destination);src.start()
  }
 }catch{return null}
 return ac
}
function tone(freq,len,vol,type='sine',wait=0){
 const a=audio();if(!a)return;
 const o=a.createOscillator(),v=a.createGain(),t=a.currentTime+wait;
 o.type=type;o.frequency.setValueAtTime(freq,t);
 v.gain.setValueAtTime(0,t);v.gain.linearRampToValueAtTime(vol,t+.004);v.gain.exponentialRampToValueAtTime(.0001,t+len);
 o.connect(v).connect(a.destination);o.start(t);o.stop(t+len+.02)
}
const buzz=ms=>{if(!muted)try{navigator.vibrate?.(ms)}catch{}};
function sfx(kind,force=1){
 const v=Math.min(1,force/3);
 if(kind==='hit'){if(force<.12)return;tone(1250,.07,.28*v+.04,'triangle');tone(620,.12,.2*v+.03);buzz(8+22*v)}
 if(kind==='rail'){if(force<.2)return;tone(170,.13,.4*v+.04,'triangle');buzz(10)}
 if(kind==='good'){tone(660,.2,.12);tone(990,.32,.12,'sine',.1)}
 if(kind==='bad')tone(150,.28,.16,'triangle');
 if(kind==='win')[523,659,784,1047].forEach((f,i)=>tone(f,.42,.13,'triangle',i*.12));
}
const rollSound=h=>{if(rumble)rumble.gain.setTargetAtTime(muted?0:Math.min(.32,h*.07),ac.currentTime,.04)};
function soundButton(){const b=$('sound');b.textContent=muted?'🔇':'🔊';b.ariaLabel=b.title=muted?'Turn sound on':'Turn sound off';b.setAttribute('aria-pressed',!muted)}
$('sound').onclick=()=>{muted=!muted;store('dawn.muted',muted);if(muted)rollSound(0);else sfx('good');soundButton()};

let toastTimer;
function toast(t,ms=1500){const e=$('toast');e.textContent=t;e.className='show';clearTimeout(toastTimer);toastTimer=setTimeout(()=>e.className='',ms)}
function confetti(){
 if(calm)return;
 const e=$('confetti'),x=e.getContext('2d'),w=e.width=e.clientWidth,h=e.height=e.clientHeight,start=performance.now();
 const bits=Array.from({length:90},()=>({x:w/2,y:h*.4,u:(Math.random()-.5)*w*1.3,v:-h*(.25+Math.random()*.7),c:['#ffcf6b','#16a598','#f0653c','#fff8df'][Math.random()*4|0],s:4+Math.random()*5,r:Math.random()*6}));
 (function fall(now){
  const t=Math.max(0,now-start)/1000;x.clearRect(0,0,w,h);if(t>2.4)return;
  for(const b of bits){x.save();x.translate(b.x+b.u*t,b.y+b.v*t+h*.75*t*t);x.rotate(b.r+t*7);x.fillStyle=b.c;x.fillRect(-b.s/2,-b.s/4,b.s,b.s/2);x.restore()}
  requestAnimationFrame(fall)
 })(start)
}

// Camera. Court point (x,y) sits at (40+y, 730-x) on the 340x920 canvas.
const cam={z:1,x:0,y:0},goal2={z:1,x:0,y:0};
let camOn=false,camLast=0;
function camGo(z,p){
 if(calm)return;
 const lim=(v,min)=>Math.max(min,Math.min(0,v));
 goal2.z=z;goal2.x=170-170*z;goal2.y=lim(330-(730-p.x)*z,920-920*z);
 camRun()
}
function camHome(snapNow){goal2.z=1;goal2.x=goal2.y=0;if(snapNow)Object.assign(cam,goal2);else camRun()}
function camRun(){if(!camOn){camOn=true;camLast=performance.now();requestAnimationFrame(camStep)}}
function camStep(now){
 const k=1-Math.exp(-Math.max(0,Math.min(60,now-camLast))/110);camLast=now;
 for(const i of ['z','x','y'])cam[i]+=(goal2[i]-cam[i])*k;
 if(Math.abs(goal2.z-cam.z)<.003&&H(goal2.x-cam.x,goal2.y-cam.y)<.6){Object.assign(cam,goal2);camOn=false}else requestAnimationFrame(camStep);
 if(!busy)draw()
}
const flat=()=>g.setTransform(2*cam.z,0,0,2*cam.z,2*cam.x,2*cam.y);
const world=()=>g.setTransform(0,-2*cam.z,2*cam.z,0,2*(cam.x+40*cam.z),2*(cam.y+730*cam.z));

// Bocce balls are about 4.2 inches across, so use that as the ruler.
const inches=b=>Math.max(0,dist(b,balls[0])-b.r-9)*4.2/32;
const nearest=t=>group(t).sort((a,b)=>dist(a,balls[0])-dist(b,balls[0]))[0];
const say=n=>n<.1?'touching':n<12?n.toFixed(1)+'\u00a0in':(n/12).toFixed(1)+'\u00a0ft';

// Aim and power that would stop a lone ball on a spot, on the current court.
function solve(x,y){
 const saved=balls,want=Math.atan2(y-stand,x-48),far=H(x-48,y-stand);
 let a=want/D,p=far/7.5*surf.f/.025;
 try{for(let i=0;i<5;i++){
  balls=[];const s=simulate(0,a,Math.min(100,p));let n=0;while(n++<900&&s.step());
  a+=(want-Math.atan2(s.b.y-stand,s.b.x-48))/D;
  p*=Math.max(.7,Math.min(1.4,far/H(s.b.x-48,s.b.y-stand)))
 }}finally{balls=saved}
 return {a:Math.max(-48,Math.min(48,a)),p:Math.max(10,Math.min(100,p))}
}

function renderBoard(){
 const on=mode===1;
 for(const t of [0,1]){
  const e=$('side'+t);e.hidden=!on;if(!on)continue;
  const live=!placing()&&group(t).length,h=live&&lead()===t;
  e.className='side t'+t+(turn===t&&!done?' turn':'')+(h?' holds':'');
  e.querySelector('b').textContent=names()[t];
  e.querySelector('strong').textContent=scores[t];
  e.querySelectorAll('i').forEach((q,i)=>q.className=i<4-used[t]?'on':'');
  e.querySelector('.pips').setAttribute('aria-label',(4-used[t])+' balls left');
  e.querySelector('small').textContent=live?(h?(done?'Scores ':'Holds ')+count()+' · ':'Closest ')+say(inches(nearest(t))):''
 }
}
function matchButton(){
 const b=document.createElement('button'),l=document.createElement('span'),r=document.createElement('span');
 l.textContent=(two()?'Dawn vs '+opts.p2:'Coral · '+levels[opts.opp])+' · '+courts[opts.court].name+' · to '+opts.to;
 r.textContent='⚙ Set up';b.append(l,r);b.onclick=openSetup;$('skills').append(b)
}
const F=n=>$('setupForm').elements[n];
function setupHints(){
 $('p2Row').hidden=F('opp').value!=='3';
 $('courtAbout').textContent=courts[F('court').value].about;
 $('guideAbout').textContent=F('guide').value==='auto'?['Friendly shows the full path and stopping spot.','Club shows about half the path.','Expert shows only the start of the path.','Two players see about half the path.'][F('opp').value]:''
}
function openSetup(){
 if(busy||drag)return;
 F('opp').value=opts.opp;F('p2').value=opts.p2;F('court').value=opts.court;F('to').value=opts.to;F('toss').checked=opts.toss;F('guide').value=opts.guide;
 const w=record.w.reduce((a,b)=>a+b),l=record.l.reduce((a,b)=>a+b);
 $('record').textContent=w+l?'Dawn vs Coral: '+w+' won, '+l+' lost'+(record.streak>1?' · '+record.streak+' in a row!':'')+(record.best>1?' · Best streak '+record.best:''):'No finished matches against Coral yet.';
 setupHints();$('setup').showModal()
}
courts.forEach((q,i)=>F('court').append(new Option(q.name,i)));
$('setupForm').oninput=setupHints;
$('closeSetup').onclick=()=>$('setup').close();
$('setupForm').onsubmit=()=>{
 opts={opp:+F('opp').value,p2:F('p2').value.trim().slice(0,12)||'Guest',court:+F('court').value,to:+F('to').value,toss:F('toss').checked,guide:F('guide').value};
 store('dawn.settings.v1',opts);match(true)
};
// How far the aiming dots reach, in court units.
function guideReach(){
 if(mode!==1)return Infinity;
 const k=opts.guide==='auto'?['full','half','short','half'][opts.opp]:opts.guide;
 return {full:Infinity,half:300,short:120}[k]
}
