function roll(t,a,p,cb,demo=false){
 if(busy)return;
 const tossing=placing();
 if(!t&&!demo&&!(mode===1&&(tossing||two())))remember(a,p);
 suggestion=null;drag=null;busy=true;aiming=false;trail=[];A.disabled=P.disabled=true;
 options(['Rolling…',()=>{}]);msg(mode===1?'':'Watch where the ball slows down.');
 const before={points:lead()<0?0:count()*(lead()===0?1:-1),pallino:{...balls[0]}};
 const s=simulate(t,a,p),id=token,quick=$('fast').checked;
 let last=performance.now(),acc=0,n=0,close=false;
 s.on=sfx;audio();buzz(12);
 function finish(){
  if(id!==token)return;
  busy=false;A.disabled=P.disabled=false;s.before=before;camHome();cb(s)
 }
 function tick(now){
  if(id!==token)return rollSound(0);
  acc+=Math.max(0,Math.min(100,now-last))*(quick?.45:close?.085:.125);last=now;
  while(n<acc){
   n++;if(n%3===0)trail.push([s.b.x,s.b.y]);
   const moving=s.step();
   if(!moving||n>900||(mode===1&&!tossing&&balls[0].x<360)){
    for(const q of balls)q.u=q.v=0;
    rollSound(0);draw();
    if(close)setTimeout(finish,550);else finish();
    return
   }
  }
  if(!close&&!quick&&!calm&&!tossing&&s.b.u>0&&dist(s.b,balls[0])<135){close=true;camGo(1.3,balls[0])}
  rollSound(Math.max(...balls.map(q=>H(q.u,q.v))));
  draw();requestAnimationFrame(tick)
 }
 requestAnimationFrame(tick)
}
function doRoll(){if(mode===0)practice(false);else if(mode===3)dailyRoll();else throwMatch(+A.value,+P.value)}

// The start of the current round, so it can be played again from the same spot.
let roundStart=null,lastTry=null;
const saveMatch=()=>store('dawn.match.v1',{scores,frame,opening,used,turn,done,phase,balls,roundStart,lastTry,spots});
function markRound(){const q=balls[0];roundStart={x:q.x,y:q.y,opening,scores:[...scores],record:JSON.stringify(record)}}
const canRetry=()=>roundStart&&used[0]+used[1]>0;
function retryRound(){
 const s=roundStart,w=lead();
 if(done&&balls[0].x>=360)lastTry=w<0?0:count()*(w?-1:1);
 phase='play';setup(1);
 scores=[...s.scores];opening=turn=s.opening;used=[0,0];done=false;
 Object.assign(record,JSON.parse(s.record));store('dawn.record.v1',record);
 balls=[ball(s.x,s.y,2)];feedback='Same pallino, same opener. ';set(0,55);toast('Round restarted');play()
}
const tally=v=>v?names()[v<0?1:0]+' +'+Math.abs(v):'a tie';
function match(fresh){
 const m=fresh===true?null:load('dawn.match.v1',null);
 if(m&&Array.isArray(m.balls)&&Array.isArray(m.scores)&&Array.isArray(m.used)&&(m.phase==='toss'||m.balls[0]?.t===2)){
  phase=m.phase;setup(1);
  ({scores,frame,opening,used,turn,done,balls}=m);roundStart=m.roundStart||null;lastTry=m.lastTry??null;spots=m.spots||[130,130];result=done;feedback='';set(0,55);play();return
 }
 store('dawn.match.v1',null);scores=[0,0];spots=[130,130];frame=1;opening=0;newFrame()
}
function newFrame(){
 phase=opts.toss?'toss':'play';setup(1);
 balls=opts.toss?[]:[ball(490+Math.random()*115,70+Math.random()*120,2)];
 used=[0,0];turn=opening;done=false;feedback='';roundStart=lastTry=null;if(!opts.toss)markRound();set(0,55);play()
}
const w2=(who,n)=>who<0?0:who?-n:n;
function later(ms,f){const id=token;setTimeout(()=>{if(id===token)f()},ms)}
function play(){
 saveMatch();
 const who=lead(),n=count(),N=names(),name=N[turn];
 stand=spots[turn];
 aiming=human()&&!done;$('controls').hidden=!aiming;
 $('status').textContent='Frame '+frame+' · First to '+opts.to;
 renderBoard();
 if(placing()){
  $('title').textContent=name+' to toss';
  $('promptText').textContent='The white pallino must stop inside the green band.';
  msg(feedback);feedback='';draw();
  if(!human()){options(['Coral’s toss',()=>{}]);later(400,rival);return}
  hint(two()?name+', pick your spot. Short, long or near a rail.':'You choose the target. Toss it to a distance you roll well.');
  options(['Toss the pallino',doRoll,'go']);return
 }
 if(done){
  const end=Math.max(...scores)>=opts.to;
  $('title').textContent=end?N[who]+' wins!':who<0?'Tied frame':N[who]+' scores '+n;
  $('promptText').textContent=who<0?'Closest balls are level, so nobody scores.':'Every gold-ringed ball counts one point.';
  const v=w2(who,n);
  msg((lastTry===null?'':'Last try: '+tally(lastTry)+'. This time: '+tally(v)+(v>lastTry&&!two()?'. Better!':'.')+' ')+(end&&!two()?(who?'Coral takes this one. Ready for another?':'You win, Dawn!'+(record.streak>1?' That’s '+record.streak+' in a row.':'')):'The dashed circle marks the other side’s best ball. Only balls inside it score.'));
  if(!two())strategy();
  options([end?'Play again':'Next frame →',()=>{if(end)match(true);else{frame++;newFrame()}},'go'],...(canRetry()?[['↺ Retry round',retryRound]]:[]));
  camGo(1.3,balls[0]);draw();return
 }
 $('title').textContent=name+' to roll';
 $('promptText').textContent=who<0?'Nobody has the point yet.':N[who]+(who===0&&!two()?' (you)':'')+' would score '+n+' right now.';
 if(two())hint(who<0||who===turn?name+', set the mark. Just short of the pallino is a good spot.':name+' is out. Roll closer than '+N[1-turn]+', or knock their ball away.');
 else strategy();
 draw();
 if(!human()){msg('');options(['Coral’s turn',()=>{}]);later(400,rival)}
 else{msg(feedback);options(['Roll',doRoll,'go'],...(canRetry()?[['↺ Retry round',retryRound]]:[]))}
}
function tossMatch(a,p){
 roll(turn,a,p,s=>{
  const b=s.b,ok=!s.dead&&b.x-9>360&&b.x+9<642;
  if(ok){phase='play';turn=opening;markRound();toast('Pallino is in play')}
  else{balls=[];sfx('bad');feedback=(s.dead||b.x+9>=642?'Too long. ':'Too short. ')+names()[1-turn]+' gets to try the toss.';turn=1-turn;toast('Missed the zone')}
  trail=[];set(0,55);play()
 })
}
function throwMatch(a,p){
 spots[turn]=stand;
 if(placing())return tossMatch(a,p);
 const t=turn,N=names();used[t]++;renderBoard();
 roll(t,a,p,s=>{
  if(balls[0].x<360){
   if(!t&&!two()){lastReview='You knocked the pallino back across center. Try less power or leave room beside it.';showReview=true;renderCoach()}
   done=true;aiming=false;$('controls').hidden=true;
   $('title').textContent='Frame void';$('promptText').textContent='No score change.';toast('Frame void');
   msg('The pallino came back across center. Replay with the same opener.');
   options(['Replay frame',newFrame,'go'],['↺ Same pallino',retryRound]);renderBoard();draw();return
  }
  if(!t&&!two())critique(s);
  const w=lead(),n=count();
  feedback=s.dead?(two()?N[t]:t?'Coral':'Your roll')+' hit the end wall, so that ball is out. ':'';
  if(used[0]+used[1]===8){
   done=result=true;
   if(w>=0){scores[w]+=n;opening=w}
   const end=Math.max(...scores)>=opts.to;
   if(end&&!two()){
    record[w?'l':'w'][opts.opp]++;record.streak=w?0:record.streak+1;record.best=Math.max(record.best,record.streak);store('dawn.record.v1',record)
   }
   toast(end?N[w]+' wins!':w<0?'Tied. No points':N[w]+' +'+n,2200);
   if(end&&(two()||!w)){sfx('win');confetti()}else sfx(w===0||two()&&w>0?'good':'bad');
   play();
   if(end)store('dawn.match.v1',null);
   return
  }
  toast(s.dead?'Dead ball':w<0?'Dead level':w===t?N[w]+(n>1?' holds '+n:' takes the point'):N[w]+' still closest');
  if(s.dead)sfx('bad');else if(w===t&&!t)sfx('good');
  turn=used[0]===4?1:used[1]===4?0:w<0?t:1-w;
  set(0,55);play()
 })
}

// A fresh layout every question. Later questions leave tighter calls.
function layout(i){
 for(;;){
  const win=Math.random()<.5?0:1,k=1+Math.floor(Math.random()*4);
  const rest=[...Array(4-k).fill(win),1-win,1-win,1-win].sort(()=>Math.random()-.5);
  const order=[...Array(k).fill(win),1-win,...rest],set=[ball(360,130,2)];
  let r=30+Math.random()*10;
  for(const [j,t] of order.entries()){
   let q=null;
   for(let tries=0;tries<80&&!q;tries++){
    const a=Math.random()*Math.PI*2,b=ball(360+Math.cos(a)*r,130+Math.sin(a)*r,t);
    if(b.y>33&&b.y<227&&set.every(o=>dist(o,b)>=o.r+b.r+2))q=b
   }
   if(!q)break;
   set.push(q);r+=j===k-1?26-i*3:15+Math.random()*16
  }
  if(set.length===9)return set
 }
}
function question(i){
 setup(2);quiz=i;
 hint(['Find the closest ball first. Only that team can score.','Ignore how many balls surround the target. Distance decides.','Count from the center outward and stop at the first rival ball.','A ball behind the pallino counts just as much as one in front.','If two balls look equally close, measure before moving either one.'][i]);
 $('title').textContent='Who scores?';$('status').textContent='Question '+(i+1)+' of 5';
 $('promptText').textContent='All eight balls are in. Count outward from the white ball.';
 balls=layout(i);draw();msg('Stop counting when you reach the other team’s closest ball.');
 options(...[0,1].flatMap(t=>[1,2,3,4].map(n=>[(t?'Coral ':'Teal ')+n,()=>answer(t,n),t?'demo':'go'])))
}
function answer(t,n){
 result=true;const w=lead(),k=count(),ok=t===w&&n===k;if(ok)right++;
 toast(ok?'Exactly!':(w?'Coral ':'Teal ')+k);sfx(ok?'good':'bad');if(ok&&quiz===4&&right===5)confetti();
 draw();msg((ok?'Exactly! ':'Take another look. ')+(w?'Coral':'Teal')+' scores '+k+'. Only the gold-ringed balls are inside the dashed circle.');
 $('status').textContent=right+' correct out of '+(quiz+1);
 options([quiz===4?'Try again':'Next question →',()=>{if(quiz===4){right=0;question(0)}else question(quiz+1)},'go'],['Play a match',match]);
 $('buttons').className='next'
}
