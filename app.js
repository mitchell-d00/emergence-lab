/* Emergence Lab · Mitchell D. McPhetridge · MIT */
(() => {
 'use strict';
 const E=globalThis.Emergence,$=id=>document.getElementById(id),canvas=$('canvas'),ctx=canvas.getContext('2d');
 const params=new URLSearchParams(location.search),ids=['life','boids','maps','wfc'];let active=ids.includes(params.get('lab'))?params.get('lab'):'life';
 $('seed').value=(params.get('seed')||'small-worlds').slice(0,80);$('map-kind').value=params.get('map')==='maze'?'maze':'rooms';
 const state={},running={life:true,boids:true,maps:false,wfc:false},view={zoom:1,x:0,y:0};let cssW=640,cssH=400,last=0,accumulator=0,metricsAt=0,selected=0,moveCount=0;
 const notes={life:['CONWAY’S GAME OF LIFE','A garden that plays itself.','Draw to plant or erase · Pinch to zoom'],boids:['LOCAL RULES, COLLECTIVE MOTION','A flock, not a script.','Draw walls or drop food · Pinch to zoom'],maps:['DETERMINISTIC GENERATION','Somewhere worth getting lost.','Drag to pan · Pinch to zoom · Use the pad to walk'],wfc:['WAVE FUNCTION COLLAPSE','One possibility at a time.','Tap to select a tile · Step, rewind or contradict']};
 const tell=text=>{$('notice').textContent=text;};
 function seed(){return $('seed').value.trim()||'small-worlds';}
 function reveal(){const m=state.maps;for(let y=0;y<m.h;y++)for(let x=0;x<m.w;x++)if(Math.hypot(x-m.player.x,y-m.player.y)<7)m.seen[y*m.w+x]=1;}
 function reset(){
  if(active==='life')state.life=new E.Life(64,40,seed(),Number($('density').value)/100);
  if(active==='boids'){state.boids=new E.Flock(seed());for(const key of ['separation','alignment','cohesion'])state.boids.weights[key]=Number($(key).value);scatterFood();}
  if(active==='maps'){const m=E.dungeon(seed(),$('map-kind').value);m.player={...m.start};m.seen=new Uint8Array(m.w*m.h);state.maps=m;moveCount=0;reveal();}
  if(active==='wfc'){state.wfc=new E.WFC(seed());selected=0;running.wfc=false;}
  accumulator=0;fit();buttons();updateMetrics();
 }
 function scatterFood(){const f=state.boids;if(!f)return;for(let i=0;i<15;i++)f.addFood(30+f.rng.next()*900,30+f.rng.next()*540);}
 function world(){if(active==='life')return[640,400];if(active==='boids')return[960,600];if(active==='maps')return[state.maps.w*16,state.maps.h*16];return[state.wfc.w*24,state.wfc.h*24];}
 function transform(){const [w,h]=world(),scale=Math.min((cssW-24)/w,(cssH-24)/h)*view.zoom;return{s:scale,x:(cssW-w*scale)/2+view.x,y:(cssH-h*scale)/2+view.y};}
 function fit(){view.zoom=1;view.x=0;view.y=0;}
 function resize(){const b=canvas.getBoundingClientRect();cssW=b.width;cssH=b.height;const dpr=Math.min(devicePixelRatio||1,2);canvas.width=Math.round(cssW*dpr);canvas.height=Math.round(cssH*dpr);}
 function point(clientX,clientY){const b=canvas.getBoundingClientRect(),t=transform();return{x:(clientX-b.left-t.x)/t.s,y:(clientY-b.top-t.y)/t.s};}
 function zoomAt(factor,x,y){const old=view.zoom,next=E.clamp(old*factor,.65,5),ratio=next/old;view.x=(view.x-(x-cssW/2))*ratio+(x-cssW/2);view.y=(view.y-(y-cssH/2))*ratio+(y-cssH/2);view.zoom=next;}
 function buttons(){const map=active==='maps';$('play').disabled=map;$('step').disabled=map;$('play').textContent=map?'Explore':running[active]?'Pause':'Run';$('dpad').hidden=!map;$('sound').hidden=active!=='life';$('rewind').disabled=active!=='wfc'||!state.wfc?.history.length;$('recover').disabled=active!=='wfc'||!state.wfc?.contradiction;$('force').disabled=active!=='wfc'||!!state.wfc?.injected;}
 function activate(id){active=id;for(const b of document.querySelectorAll('[data-lab]'))b.setAttribute('aria-pressed',String(b.dataset.lab===id));for(const panel of document.querySelectorAll('[data-panel]'))panel.hidden=panel.dataset.panel!==id;const n=notes[id];$('experiment-kicker').textContent=n[0];$('experiment-title').textContent=n[1];$('canvas-hint').textContent=n[2];canvas.setAttribute('aria-label',`${n[1]} ${n[2]}. Explanations and controls follow.`);if(!state[id])reset();fit();accumulator=0;last=0;buttons();updateMetrics();if(audio)audio.master.gain.setTargetAtTime(id==='life'&&audio.enabled?Number($('volume').value)/100:0,audio.ctx.currentTime,.08);}
 let audio=null;
 async function toggleAudio(){
  try{if(!audio){const Context=window.AudioContext||window.webkitAudioContext;if(!Context){tell('Web Audio is unavailable in this browser. The simulation still works.');return;}const ac=new Context(),master=ac.createGain(),compressor=ac.createDynamicsCompressor();master.gain.value=0;master.connect(compressor);compressor.connect(ac.destination);audio={ctx:ac,master,enabled:false,voices:0};}
   audio.enabled=!audio.enabled;if(audio.enabled)await audio.ctx.resume();audio.master.gain.setTargetAtTime(audio.enabled?Number($('volume').value)/100:0,audio.ctx.currentTime,.08);$('sound').textContent=audio.enabled?'Sound on':'Sound off';$('sound').setAttribute('aria-pressed',String(audio.enabled));tell(audio.enabled?'Sound enabled. Cell births become a sparse pentatonic voice.':'Sound muted.');
  }catch(error){tell('Audio could not start. Try Sound on again after interacting with the page.');}
 }
 function sonify(births){if(!audio?.enabled||active!=='life'||audio.ctx.state!=='running'||!births.length)return;const scale=[0,2,4,7,9];
  for(let n=0;n<Math.min(4,births.length);n++){if(audio.voices>=12)break;const cell=births[Math.floor(n*births.length/Math.min(4,births.length))],pitch=scale[(cell%64)%5]+Math.floor((cell%64)/16)*12+48;const at=audio.ctx.currentTime+n*.035,osc=audio.ctx.createOscillator(),gain=audio.ctx.createGain();osc.type='sine';osc.frequency.value=440*2**((pitch-69)/12);gain.gain.setValueAtTime(0,at);gain.gain.linearRampToValueAtTime(.13,at+.025);gain.gain.exponentialRampToValueAtTime(.001,at+.7);osc.connect(gain);gain.connect(audio.master);audio.voices++;osc.onended=()=>{audio.voices--;osc.disconnect();gain.disconnect();};osc.start(at);osc.stop(at+.75);}
 }
 function step(){if(active==='life')sonify(state.life.step());else if(active==='boids')state.boids.step(1/60);else if(active==='wfc'){if(!state.wfc.step()||state.wfc.complete)running.wfc=false;tell(state.wfc.note);}buttons();}
 function walk(dx,dy){if(active!=='maps')return;const m=state.maps,x=m.player.x+dx,y=m.player.y+dy;if(x<0||y<0||x>=m.w||y>=m.h||!m.cells[y*m.w+x])return;m.player={x,y};moveCount++;reveal();if(x===m.goal.x&&y===m.goal.y)tell('Exit found. Try another seed or switch the generator for a new world.');updateMetrics();}
 function updateMetrics(){let text='',badge=running[active]?'Running':'Paused';
  if(active==='life'){const m=state.life;text=`Generation ${m.generation} · ${m.cells.reduce((a,b)=>a+b,0)} living cells · ${m.births.length} births`;}
  if(active==='boids'){const m=state.boids;text=`${m.boids.length} prey · ${m.predators.length} predators · ${m.walls.length} wall points · ${m.eaten} captures · ${m.fed} feeds`;}
  if(active==='maps'){const m=state.maps,won=m.player.x===m.goal.x&&m.player.y===m.goal.y;badge=won?'Exit found':'Exploring';text=`${$('map-kind').value==='maze'?'Perfect maze':'Rooms & corridors'} · ${m.w} × ${m.h} tiles · ${moveCount} moves · seed: ${seed()}`;}
  if(active==='wfc'){const m=state.wfc,done=m.domains.filter(d=>d&&(d&(d-1))===0).length;badge=m.contradiction?'Contradiction':m.complete?'Solved':badge;text=`${done}/${m.domains.length} tiles resolved · ${m.backtracks} recoveries/backtracks · ${m.history.length} rewind points`;}
  $('metrics').textContent=text;$('state-badge').textContent=badge;
 }
 function draw(){const dpr=Math.min(devicePixelRatio||1,2);ctx.setTransform(dpr,0,0,dpr,0,0);ctx.fillStyle='#0c141c';ctx.fillRect(0,0,cssW,cssH);const t=transform();ctx.translate(t.x,t.y);ctx.scale(t.s,t.s);
  if(active==='life'){const m=state.life;ctx.fillStyle='#15232b';ctx.fillRect(0,0,640,400);for(let i=0;i<m.cells.length;i++){if(!m.cells[i])continue;ctx.fillStyle=m.age[i]<2?'#e8b56d':m.age[i]<8?'#a8e0c1':'#548c7f';ctx.fillRect(i%64*10+1,Math.floor(i/64)*10+1,8,8);}}
  if(active==='boids'){const m=state.boids;ctx.strokeStyle='#20313c';ctx.lineWidth=1;for(let x=0;x<=960;x+=60){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,600);ctx.stroke();}for(let y=0;y<=600;y+=60){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(960,y);ctx.stroke();}
   for(const w of m.walls){ctx.beginPath();ctx.arc(w.x,w.y,w.r,0,Math.PI*2);ctx.fillStyle='#53616c';ctx.fill();ctx.strokeStyle='#88949a';ctx.stroke();}
   for(const f of m.food){ctx.fillStyle='#e8b56d';ctx.beginPath();ctx.arc(f.x,f.y,3+f.energy*.45,0,Math.PI*2);ctx.fill();}
   for(const [list,color,size] of [[m.boids,'#9cdbbe',6],[m.predators,'#f09891',10]])for(const b of list){ctx.save();ctx.translate(b.x,b.y);ctx.rotate(Math.atan2(b.vy,b.vx));ctx.fillStyle=color;ctx.beginPath();ctx.moveTo(size,0);ctx.lineTo(-size*.7,-size*.55);ctx.lineTo(-size*.35,0);ctx.lineTo(-size*.7,size*.55);ctx.closePath();ctx.fill();ctx.restore();}
  }
  if(active==='maps'){const m=state.maps,fog=$('fog').checked;for(let y=0;y<m.h;y++)for(let x=0;x<m.w;x++){const i=y*m.w+x;if(fog&&!m.seen[i])continue;ctx.fillStyle=m.cells[i]?'#293d44':'#52636a';ctx.fillRect(x*16,y*16,15,15);}
   if(!fog||m.seen[m.goal.y*m.w+m.goal.x]){ctx.fillStyle='#9cdbbe';ctx.fillRect(m.goal.x*16+3,m.goal.y*16+3,10,10);ctx.fillStyle='#173329';ctx.fillRect(m.goal.x*16+6,m.goal.y*16+5,4,8);}ctx.fillStyle='#e8b56d';ctx.beginPath();ctx.arc(m.player.x*16+8,m.player.y*16+8,5,0,Math.PI*2);ctx.fill();
  }
  if(active==='wfc'){const m=state.wfc;for(let i=0;i<m.domains.length;i++){const x=i%m.w*24,y=Math.floor(i/m.w)*24,opts=E.options(m.domains[i]);ctx.fillStyle=!opts.length?'#873a43':opts.length===1?'#243c3b':'#1a2734';ctx.fillRect(x+1,y+1,22,22);
    if(opts.length===1){const tile=E.TILES[opts[0]];ctx.strokeStyle='#a9d9c5';ctx.lineWidth=4;ctx.lineCap='round';for(const [bit,dx,dy] of [[1,0,-12],[2,12,0],[4,0,12],[8,-12,0]])if(tile&bit){ctx.beginPath();ctx.moveTo(x+12,y+12);ctx.lineTo(x+12+dx,y+12+dy);ctx.stroke();}if(!tile){ctx.fillStyle='#698f80';ctx.fillRect(x+10,y+10,4,4);}}
    else if(opts.length){ctx.fillStyle='#78879b';for(let n=0;n<opts.length;n++){ctx.beginPath();ctx.arc(x+5+n%4*4,y+7+Math.floor(n/4)*5,1,0,Math.PI*2);ctx.fill();}}
    if(i===selected){ctx.lineWidth=2;ctx.strokeStyle='#e8b56d';ctx.strokeRect(x+1,y+1,22,22);}
   }}
 }
 function frame(time){if(document.hidden){last=0;requestAnimationFrame(frame);return;}const dt=last?Math.min(.08,(time-last)/1000):0;last=time;
  if(running[active]){accumulator+=dt;const interval=active==='boids'?1/60:1/Number($(active==='life'?'life-speed':'wfc-speed').value);let n=0;while(accumulator>=interval&&n++<5){accumulator-=interval;step();if(!running[active])break;}}else accumulator=0;
  draw();if(time-metricsAt>250){updateMetrics();metricsAt=time;}requestAnimationFrame(frame);
 }
 const pointers=new Map();let drag=null,pinch=null;
 function paint(p){if(active==='life'){const m=state.life;m.set(Math.floor(p.x/10),Math.floor(p.y/10),$('life-brush').value==='plant');}if(active==='boids'){const m=state.boids;if($('flock-brush').value==='wall')m.addWall(p.x,p.y);else if($('flock-brush').value==='food'&&(!drag?.lastFood||Math.hypot(p.x-drag.lastFood.x,p.y-drag.lastFood.y)>22)){m.addFood(p.x,p.y);if(drag)drag.lastFood=p;}}}
 canvas.addEventListener('pointerdown',e=>{if(e.button!==0&&e.pointerType==='mouse')return;canvas.focus({preventScroll:true});canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});if(pointers.size===1){drag={x:e.clientX,y:e.clientY,startX:e.clientX,startY:e.clientY};if(active==='wfc'){const p=point(e.clientX,e.clientY);selected=E.clamp(Math.floor(p.y/24),0,state.wfc.h-1)*state.wfc.w+E.clamp(Math.floor(p.x/24),0,state.wfc.w-1);}}else if(pointers.size===2){const [a,b]=[...pointers.values()];pinch={distance:Math.hypot(a.x-b.x,a.y-b.y),x:(a.x+b.x)/2,y:(a.y+b.y)/2};}});
 canvas.addEventListener('pointermove',e=>{if(!pointers.has(e.pointerId))return;pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});if(pointers.size===2&&pinch){const [a,b]=[...pointers.values()],distance=Math.hypot(a.x-b.x,a.y-b.y),x=(a.x+b.x)/2,y=(a.y+b.y)/2,rect=canvas.getBoundingClientRect();zoomAt(distance/Math.max(1,pinch.distance),x-rect.left,y-rect.top);view.x+=x-pinch.x;view.y+=y-pinch.y;pinch={distance,x,y};return;}
  if(pointers.size!==1||!drag||pinch)return;const dx=e.clientX-drag.x,dy=e.clientY-drag.y;if(active==='maps'||active==='wfc'||(active==='boids'&&$('flock-brush').value==='pan')){view.x+=dx;view.y+=dy;}else{drag.painted=true;const length=Math.hypot(dx,dy),steps=Math.max(1,Math.ceil(length/5));for(let n=1;n<=steps;n++)paint(point(drag.x+dx*n/steps,drag.y+dy*n/steps));}drag.x=e.clientX;drag.y=e.clientY;
 });
 function release(e){if(drag&&!pinch&&!drag.painted&&pointers.size===1&&(active==='life'||active==='boids'))paint(point(e.clientX,e.clientY));if(active==='maps'&&drag&&!pinch&&Math.hypot(e.clientX-drag.startX,e.clientY-drag.startY)<8){const p=point(e.clientX,e.clientY),m=state.maps,dx=Math.floor(p.x/16)-m.player.x,dy=Math.floor(p.y/16)-m.player.y;if(Math.abs(dx)+Math.abs(dy)===1)walk(dx,dy);}pointers.delete(e.pointerId);if(!pointers.size){drag=null;pinch=null;}}
 canvas.addEventListener('pointerup',release);canvas.addEventListener('pointercancel',e=>{pointers.delete(e.pointerId);if(!pointers.size){drag=null;pinch=null;}});
 canvas.addEventListener('wheel',e=>{e.preventDefault();const b=canvas.getBoundingClientRect();zoomAt(Math.exp(-e.deltaY*.0015),e.clientX-b.left,e.clientY-b.top);},{passive:false});
 for(const b of document.querySelectorAll('[data-lab]'))b.onclick=()=>activate(b.dataset.lab);
 for(const b of document.querySelectorAll('[data-move]'))b.onclick=()=>walk(...b.dataset.move.split(',').map(Number));
 document.addEventListener('keydown',e=>{if(/INPUT|SELECT|TEXTAREA|BUTTON/.test(e.target.tagName))return;const moves={ArrowUp:[0,-1],w:[0,-1],ArrowDown:[0,1],s:[0,1],ArrowLeft:[-1,0],a:[-1,0],ArrowRight:[1,0],d:[1,0]};if(active==='maps'&&moves[e.key]){e.preventDefault();walk(...moves[e.key]);}});
 $('play').onclick=()=>{running[active]=!running[active];buttons();};$('step').onclick=()=>{running[active]=false;step();updateMetrics();};$('reset').onclick=()=>{reset();tell('Reset this experiment from its starting seed.');};$('fit').onclick=fit;$('sound').onclick=toggleAudio;
 $('new-seed').onclick=()=>{$('seed').value='world-'+(globalThis.crypto?.getRandomValues?crypto.getRandomValues(new Uint32Array(1))[0].toString(36):Math.random().toString(36).slice(2,9));reset();};
 $('seed').addEventListener('change',reset);$('map-kind').addEventListener('change',()=>{if(active==='maps')reset();});$('new-world').onclick=reset;
 $('glider').onclick=()=>{state.life.glider();running.life=false;tell('A five-cell glider. Step four times to watch it travel.');buttons();};$('clear-life').onclick=()=>{state.life.clear();running.life=false;buttons();};$('clear-walls').onclick=()=>{state.boids.walls=[];};$('scatter-food').onclick=scatterFood;
 $('rewind').onclick=()=>{running.wfc=false;state.wfc.rewind();tell('Rewound one action, including solver choices and random state.');buttons();updateMetrics();};$('force').onclick=()=>{running.wfc=false;state.wfc.force(selected);tell(state.wfc.note);buttons();updateMetrics();};$('recover').onclick=()=>{running.wfc=false;state.wfc.step();tell(state.wfc.note);buttons();updateMetrics();};
 for(const id of ['life-speed','wfc-speed','density','volume','separation','alignment','cohesion'])$(id).addEventListener('input',()=>{const value=Number($(id).value),out=$(id+'-value');if(out)out.textContent=['density','volume'].includes(id)?value+'%':['separation','alignment','cohesion'].includes(id)?value.toFixed(1):value;if(state.boids&&id in state.boids.weights)state.boids.weights[id]=value;if(id==='volume'&&audio)audio.master.gain.setTargetAtTime(audio.enabled&&active==='life'?value/100:0,audio.ctx.currentTime,.05);});
 $('share').onclick=async()=>{const url=new URL(location.href);url.search='';url.searchParams.set('seed',seed());url.searchParams.set('lab',active);if(active==='maps')url.searchParams.set('map',$('map-kind').value);const value=location.protocol==='file:'?`seed: ${seed()} · experiment: ${active}`:url.href;try{await navigator.clipboard.writeText(value);tell('Copied starting seed link. Drawn edits and current progress are not included.');}catch{$('notice').textContent='Copy this starting point: '+value;}};
 document.addEventListener('visibilitychange',()=>{last=0;accumulator=0;if(audio){if(document.hidden)audio.ctx.suspend();else if(audio.enabled)audio.ctx.resume().catch(()=>{});}});
 new ResizeObserver(resize).observe(canvas.parentElement);window.addEventListener('resize',resize);activate(active);resize();requestAnimationFrame(frame);
})();
