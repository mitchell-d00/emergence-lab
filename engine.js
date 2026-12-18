/* Emergence Lab · Mitchell D. McPhetridge · MIT. Pure engines, browser + Node. */
(function(root,factory){const lib=factory();if(typeof module==='object'&&module.exports)module.exports=lib;root.Emergence=lib;})(globalThis,()=>{
 'use strict';
 const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
 class RNG {
  constructor(seed){let h=2166136261;for(const c of String(seed)){h^=c.charCodeAt(0);h=Math.imul(h,16777619);}this.state=h>>>0||1;}
  next(){let x=this.state;x^=x<<13;x^=x>>>17;x^=x<<5;this.state=x>>>0;return this.state/4294967296;}
  int(n){return Math.floor(this.next()*n);}
  shuffle(values){const a=[...values];for(let i=a.length-1;i>0;i--){const j=this.int(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
 }
 class Life {
  constructor(w=64,h=40,seed='garden',density=.23){this.w=w;this.h=h;this.rng=new RNG(seed);this.cells=Uint8Array.from({length:w*h},()=>+(this.rng.next()<density));this.age=new Uint16Array(w*h);this.generation=0;this.births=[];this.deaths=[];this.survivors=0;this.totalBirths=0;this.totalDeaths=0;this.setRules([3],[2,3]);}
  setRules(birth,survival){const mask=values=>{if(!Array.isArray(values)||values.some(n=>!Number.isInteger(n)||n<0||n>8))throw new RangeError('Neighbor counts must be integers 0–8');return values.reduce((m,n)=>m|(1<<n),0);};const b=mask(birth),s=mask(survival);this.birthMask=b;this.survivalMask=s;}
  get rule(){const digits=m=>Array.from({length:9},(_,i)=>i).filter(i=>m&(1<<i)).join('');return 'B'+digits(this.birthMask)+'/S'+digits(this.survivalMask);}
  set(x,y,value){if(x>=0&&y>=0&&x<this.w&&y<this.h){const i=y*this.w+x;this.cells[i]=+!!value;this.age[i]=0;}}
  clear(){this.cells.fill(0);this.age.fill(0);this.generation=0;this.births=[];this.deaths=[];this.survivors=0;this.totalBirths=0;this.totalDeaths=0;}
  glider(){this.clear();const x=Math.floor(this.w/3),y=Math.floor(this.h/3);for(const [a,b] of [[1,0],[2,1],[0,2],[1,2],[2,2]])this.set(x+a,y+b,1);}
  step(){const next=new Uint8Array(this.cells.length);this.births=[];this.deaths=[];this.survivors=0;
   for(let y=0;y<this.h;y++)for(let x=0;x<this.w;x++){let n=0;for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++)if(i||j)n+=this.cells[((y+j+this.h)%this.h)*this.w+(x+i+this.w)%this.w];
    const k=y*this.w+x;next[k]=+!!((this.cells[k]?this.survivalMask:this.birthMask)&(1<<n));if(next[k]&&!this.cells[k])this.births.push(k);if(this.cells[k]&&!next[k])this.deaths.push(k);if(this.cells[k]&&next[k])this.survivors++;this.age[k]=next[k]?Math.min(65535,this.age[k]+1):0;
   }this.cells=next;this.generation++;this.totalBirths+=this.births.length;this.totalDeaths+=this.deaths.length;return this.births;
  }
 }
 // Abstract feeding roles, not calibrated species. Caps protect smaller devices.
 const SPECIES={grazer:{level:1,speed:100,cap:120},browser:{level:1,speed:85,cap:80},hunter:{level:2,speed:125,cap:20},apex:{level:3,speed:112,cap:8}};
 class Flock {
  constructor(seed='flock',count=80,environment='meadow'){
   this.w=960;this.h=600;this.rng=new RNG(seed);this.weights={separation:1.6,alignment:1,cohesion:.75};this.walls=[];this.food=[];this.zones=[];this.eaten=0;this.fed=0;this.time=0;this.births=0;this.losses=0;this.introduced=0;this.removed=0;this.growth=2;this.metabolism=1;this.reproduction=.6;this.ecology=false;this.foodClock=0;this.birthEnergy=105;this.maturity=8;this.foodGain=18;this.starved=0;this.predationDeaths=0;
   this.boids=Array.from({length:clamp(count,0,180)},(_,i)=>this.spawn(i%3===0?'browser':'grazer'));this.predators=Array.from({length:3},()=>this.spawn('hunter'));this.environment=environment;this.setEnvironment(environment);
  }
  spawn(species='grazer',x,y){const a=this.rng.next()*Math.PI*2;return{x:x??60+this.rng.next()*840,y:y??60+this.rng.next()*480,vx:Math.cos(a)*70,vy:Math.sin(a)*70,species,energy:65,age:0};}
  addAnimal(species,x,y){if(!SPECIES[species])return false;const list=SPECIES[species].level===1?this.boids:this.predators,cap=list===this.boids?180:28;if(list.length>=cap||list.filter(b=>b.species===species).length>=SPECIES[species].cap)return false;list.push(this.spawn(species,clamp(x,10,950),clamp(y,10,590)));this.introduced++;return true;}
  addZone(x,y,r=70,type='refuge'){if(this.zones.length<24)this.zones.push({x:clamp(x,r,960-r),y:clamp(y,r,600-r),r,type});}
  setEnvironment(name){this.environment=['meadow','wetland','reef'].includes(name)?name:'meadow';this.zones=[];this.walls=[];
   if(this.environment==='meadow'){this.addZone(240,200,90);this.addZone(720,400,85);}
   if(this.environment==='wetland'){this.addZone(480,300,145,'water');this.addZone(280,220,85);this.addZone(690,380,95);for(let y=150;y<450;y+=35)this.addWall(470,y);}
   if(this.environment==='reef'){for(const [x,y] of [[220,170],[720,400],[510,170]]){this.addZone(x,y,90);for(let a=0;a<5;a++)this.addWall(x-40+a*20,y+25);}}
  }
  zoneAt(b,type){return this.zones.find(z=>(!type||z.type===type)&&Math.hypot(z.x-b.x,z.y-b.y)<z.r);}
  addWall(x,y){x=clamp(x,32,this.w-32);y=clamp(y,32,this.h-32);if(this.walls.length<250&&!this.walls.some(w=>Math.hypot(w.x-x,w.y-y)<13))this.walls.push({x,y,r:16});}
  addFood(x,y,niche='ground'){if(this.food.length<60)this.food.push({x:clamp(x,10,this.w-10),y:clamp(y,10,this.h-10),energy:5,niche});}
  growFood(){const cover=this.rng.next()<.5,z=cover?this.zones.find(z=>z.type==='refuge'):null;const a=this.rng.next()*Math.PI*2,r=this.rng.next()*(z?.r||0)*.8;this.addFood(z?z.x+Math.cos(a)*r:20+this.rng.next()*920,z?z.y+Math.sin(a)*r:20+this.rng.next()*560,cover?'cover':'ground');}
  erase(x,y,r=40){this.walls=this.walls.filter(o=>Math.hypot(o.x-x,o.y-y)>r);this.food=this.food.filter(o=>Math.hypot(o.x-x,o.y-y)>r);this.zones=this.zones.filter(o=>Math.hypot(o.x-x,o.y-y)>r);for(const key of ['boids','predators']){const before=this[key].length;this[key]=this[key].filter(o=>Math.hypot(o.x-x,o.y-y)>r);this.removed+=before-this[key].length;}}
  move(b,ax,ay,dt,speed){b.vx+=clamp(ax,-350,350)*dt;b.vy+=clamp(ay,-350,350)*dt;let v=Math.hypot(b.vx,b.vy)||1;const target=clamp(v,speed*.45,speed);b.vx=b.vx/v*target;b.vy=b.vy/v*target;b.x+=b.vx*dt;b.y+=b.vy*dt;
   if(b.x<8||b.x>this.w-8){b.x=clamp(b.x,8,this.w-8);b.vx*=-1;}if(b.y<8||b.y>this.h-8){b.y=clamp(b.y,8,this.h-8);b.vy*=-1;}
   for(const o of this.walls){let dx=b.x-o.x,dy=b.y-o.y,d=Math.hypot(dx,dy),limit=o.r+6;if(d<limit){if(d<.001){dx=1;dy=0;d=1;}const nx=dx/d,ny=dy/d;b.x=o.x+nx*limit;b.y=o.y+ny*limit;const dot=b.vx*nx+b.vy*ny;if(dot<0){b.vx-=2*dot*nx;b.vy-=2*dot*ny;}}}
   b.x=clamp(b.x,8,this.w-8);b.y=clamp(b.y,8,this.h-8);
  }
  avoid(b){let ax=0,ay=0;for(const o of this.walls){const dx=b.x-o.x,dy=b.y-o.y,d=Math.hypot(dx,dy);if(d<70&&d>.01){const f=500*(1-d/70);ax+=dx/d*f;ay+=dy/d*f;}}return[ax,ay];}
  step(dt=1/60){dt=clamp(dt,.001,.04);this.time+=dt;this.foodClock+=dt*this.growth;while(this.foodClock>=1){this.foodClock--;if(this.ecology)this.growFood();}const old=this.boids.map(b=>({...b}));
   this.boids.forEach((b,index)=>{let sx=0,sy=0,ax=0,ay=0,cx=0,cy=0,n=0;
    for(let i=0;i<old.length;i++){if(i===index||old[i].species!==b.species)continue;const o=old[i],dx=b.x-o.x,dy=b.y-o.y,d=Math.hypot(dx,dy);if(d<90){n++;ax+=o.vx;ay+=o.vy;cx+=o.x;cy+=o.y;if(d<30&&d>.01){sx+=dx/(d*d)*160;sy+=dy/(d*d)*160;}}}
    let fx=sx*this.weights.separation,fy=sy*this.weights.separation;if(n){fx+=(ax/n-b.vx)*this.weights.alignment+(cx/n-b.x)*this.weights.cohesion;fy+=(ay/n-b.vy)*this.weights.alignment+(cy/n-b.y)*this.weights.cohesion;}
    const refuge=this.zoneAt(b,'refuge');for(const p of this.predators){if(p.species!=='hunter')continue;const dx=b.x-p.x,dy=b.y-p.y,d=Math.hypot(dx,dy);if(d<145&&d>.01){fx+=dx/d*(145-d)*4;fy+=dy/d*(145-d)*4;}}
    if(b.species==='browser'&&!refuge){const z=this.zones.find(z=>z.type==='refuge');if(z){fx+=(z.x-b.x)*.18;fy+=(z.y-b.y)*.18;}}
    let nearest=null,dist=180;for(const f of this.food){if(f.energy<=0||f.niche!==(b.species==='browser'?'cover':'ground'))continue;const d=Math.hypot(f.x-b.x,f.y-b.y);if(d<dist){dist=d;nearest=f;}}
    if(nearest){fx+=(nearest.x-b.x)*1.1;fy+=(nearest.y-b.y)*1.1;if(dist<10){nearest.energy--;b.energy=Math.min(130,b.energy+this.foodGain);this.fed++;}}
    const [ox,oy]=this.avoid(b),water=this.zoneAt(b,'water');this.move(b,fx+ox,fy+oy,dt,SPECIES[b.species].speed*(water&&b.species==='grazer'?.65:1));
   });this.food=this.food.filter(f=>f.energy>0);
   const captured=new Set();for(const p of this.predators){if(captured.has(p))continue;const apex=p.species==='apex',targets=apex?this.predators.filter(b=>b.species==='hunter'):this.boids;let target=null,distance=Infinity;
    for(const b of targets){if(captured.has(b)||(!apex&&this.zoneAt(b,'refuge')&&b.species==='browser'))continue;const d=Math.hypot(p.x-b.x,p.y-b.y);if(d<distance){distance=d;target=b;}}
    let fx=target?(target.x-p.x)*.85:Math.cos(this.time)*20,fy=target?(target.y-p.y)*.85:Math.sin(this.time)*20;
    if(!apex)for(const a of this.predators.filter(b=>b.species==='apex')){const dx=p.x-a.x,dy=p.y-a.y,d=Math.hypot(dx,dy);if(d>0&&d<130){fx+=dx/d*(130-d)*3;fy+=dy/d*(130-d)*3;}}
    const [ox,oy]=this.avoid(p);this.move(p,fx+ox,fy+oy,dt,SPECIES[p.species].speed*(this.zoneAt(p,'water')?.75:1));
    if(target&&Math.hypot(p.x-target.x,p.y-target.y)<11){this.eaten++;p.energy=Math.min(140,p.energy+35);if(this.ecology){captured.add(target);this.losses++;this.predationDeaths++;}else Object.assign(target,this.spawn(target.species));}
   }
   for(const key of ['boids','predators']){this[key]=this[key].filter(b=>!captured.has(b));if(!this.ecology)continue;const young=[];for(const b of this[key]){b.age+=dt;b.energy-=dt*this.metabolism*(SPECIES[b.species].level===1?1:1.5);if(b.energy>this.birthEnergy&&b.age>this.maturity&&this.rng.next()<dt*this.reproduction*.08){if(this[key].length+young.length<(key==='boids'?180:28)&&this[key].filter(a=>a.species===b.species).length+young.filter(a=>a.species===b.species).length<SPECIES[b.species].cap){young.push(this.spawn(b.species,clamp(b.x+12,8,952),b.y));b.energy-=45;this.births++;}}}const before=this[key].length;this[key]=this[key].filter(b=>b.energy>0);this.losses+=before-this[key].length;this.starved+=before-this[key].length;this[key].push(...young);}
  }
 }
 function dungeon(seed='lantern',kind='rooms',w=49,h=33){
  const rng=new RNG(seed+'|'+kind),cells=new Uint8Array(w*h);const carve=(x,y)=>{if(x>0&&y>0&&x<w-1&&y<h-1)cells[y*w+x]=1;};let start;
  if(kind==='maze'){
   start={x:1,y:1};carve(1,1);const stack=[[1,1]];
   while(stack.length){const [x,y]=stack.at(-1);const choices=rng.shuffle([[2,0],[-2,0],[0,2],[0,-2]]).filter(([dx,dy])=>x+dx>0&&x+dx<w-1&&y+dy>0&&y+dy<h-1&&!cells[(y+dy)*w+x+dx]);if(!choices.length){stack.pop();continue;}const [dx,dy]=choices[0];carve(x+dx/2,y+dy/2);carve(x+dx,y+dy);stack.push([x+dx,y+dy]);}
  }else{
   const rooms=[];for(let i=0;i<160&&rooms.length<13;i++){const rw=4+rng.int(6),rh=4+rng.int(5),x=2+rng.int(w-rw-4),y=2+rng.int(h-rh-4);if(rooms.some(r=>x<r.x+r.w+2&&x+rw+2>r.x&&y<r.y+r.h+2&&y+rh+2>r.y))continue;
    const room={x,y,w:rw,h:rh,cx:Math.floor(x+rw/2),cy:Math.floor(y+rh/2)};for(let b=y;b<y+rh;b++)for(let a=x;a<x+rw;a++)carve(a,b);
    if(rooms.length){const prev=rooms.at(-1);let a=prev.cx,b=prev.cy;while(a!==room.cx){carve(a,b);a+=Math.sign(room.cx-a);}while(b!==room.cy){carve(a,b);b+=Math.sign(room.cy-b);}carve(a,b);}rooms.push(room);
   }start={x:rooms[0].cx,y:rooms[0].cy};
  }
  const distance=new Int32Array(w*h).fill(-1),queue=[start.y*w+start.x];distance[queue[0]]=0;let far=queue[0];
  for(let q=0;q<queue.length;q++){const k=queue[q],x=k%w,y=Math.floor(k/w);for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const a=x+dx,b=y+dy,n=b*w+a;if(a>=0&&b>=0&&a<w&&b<h&&cells[n]&&distance[n]<0){distance[n]=distance[k]+1;queue.push(n);if(distance[n]>distance[far])far=n;}}}
  return{w,h,cells,start,goal:{x:far%w,y:Math.floor(far/w)},distance};
 }
 // Two separable standing waves sampled in a cube. Dimensionless, illustrative field.
 class Harmonics {
  constructor(seed='harmonics',resolution=14){this.phase=new RNG(seed).next()*Math.PI*2;this.time=0;this.ratios=[2,3,4];this.points=[];for(let x=0;x<resolution;x++)for(let y=0;y<resolution;y++)for(let z=0;z<resolution;z++)this.points.push({x:x/(resolution-1)*2-1,y:y/(resolution-1)*2-1,z:z/(resolution-1)*2-1});}
  field(x,y,z){const [a,b,c]=this.ratios,t=this.time+this.phase;return(Math.cos(Math.PI*a*x)*Math.sin(Math.PI*b*y)*Math.cos(Math.PI*c*z)*Math.cos(t)+Math.sin(Math.PI*b*x)*Math.cos(Math.PI*c*y)*Math.sin(Math.PI*a*z)*Math.cos(t*1.5))/2;}
  step(dt=1/60){this.time+=clamp(dt,0,.1);}
 }
 // Exploration adds a separate seeded encounter layer; map geometry stays unchanged.
 class World {
  constructor(seed='lantern',kind='rooms',encounters=true,settings={}){
   const w=settings.w??49,h=settings.h??33;if(![w,h].every(Number.isInteger)||!['21x15','35x23','49x33'].includes(w+'x'+h))throw new RangeError('Choose a supported world size');
   Object.assign(this,dungeon(seed,kind,w,h));this.sight=settings.sight??7;this.links=settings.links!==false;this.seed=String(seed);this.kind=kind;this.hasEncounters=!!encounters;this.objective=['exit','relics','survey'].includes(settings.objective)?settings.objective:'exit';this.player={...this.start};this.seen=new Uint8Array(w*h);this.trail=new Uint8Array(w*h);this.moves=0;this.relics=0;this.supplies=3;this.hints=0;this.hintPoint=null;this.encounters=[];this.pending=null;
   const identity=new RNG(seed+'|world-name');this.name=['Amber','Mossglass','Quiet','Starlit','Silver','Forgotten','Copper','Moonlit'][identity.int(8)]+' '+['Reach','Vault','Gardens','Hollows','Crossing','Sanctum','Labyrinth','Terraces'][identity.int(8)];this.message='Welcome to '+this.name+'. Find the exit, or follow discoveries.';this.journal=[this.message];
   const rng=new RNG(seed+'|'+kind+'|encounters-v1'),floor=rng.shuffle([...this.cells.keys()].filter(i=>this.cells[i]&&this.distance[i]>3&&i!==this.goal.y*w+this.goal.x));
   const kinds=['relic','spring','traveler','thicket','shrine','outlook'],names={relic:['Lantern Shard','Golden Seed','Clockwork Feather'],spring:['Whisper Well','Moonwater Pool','Hidden Spring'],traveler:['Mapmaker','Seed Keeper','Wandering Scribe'],thicket:['Silver Brambles','Root Archive','Firefly Grove'],shrine:['Twin Lantern Shrine','Echo Altar','Keeper’s Cairn'],outlook:['Old Watchtower','Crystal Window','Cartographer’s Bench']};
   if(encounters)floor.slice(0,16).forEach((i,n)=>{const kind=kinds[n%kinds.length];this.encounters.push({x:i%w,y:Math.floor(i/w),kind,name:names[kind][rng.int(3)],done:false,discovered:false});});this.reveal();
  }
  log(text){this.journal.push(text);if(this.journal.length>60)this.journal.shift();}
  reveal(radius=this.sight){this.trail[this.player.y*this.w+this.player.x]=1;for(let y=Math.max(0,this.player.y-Math.ceil(radius));y<=Math.min(this.h-1,this.player.y+Math.ceil(radius));y++)for(let x=Math.max(0,this.player.x-Math.ceil(radius));x<=Math.min(this.w-1,this.player.x+Math.ceil(radius));x++)if(Math.hypot(x-this.player.x,y-this.player.y)<radius)this.seen[y*this.w+x]=1;}
  move(dx,dy){if(Math.abs(dx)+Math.abs(dy)!==1)return false;const x=this.player.x+dx,y=this.player.y+dy;if(x<0||y<0||x>=this.w||y>=this.h||!this.cells[y*this.w+x])return false;this.pending=null;this.hintPoint=null;this.player={x,y};this.moves++;this.reveal();this.pending=this.encounters.find(e=>!e.done&&e.x===x&&e.y===y)||null;
   const descriptions={relic:'A relic lies here. Collect it without spending supplies.',spring:'Fresh water restores two supplies, up to 20.',traveler:'A traveler offers a relic for one supply.',thicket:'Search the roots for a relic at the cost of one supply.',shrine:'Offer two supplies for two relics.',outlook:'Study the old map to reveal a wider area.'};
   if(this.pending&&this.links){if(this.pending.kind==='thicket'&&this.encounters.some(e=>e.kind==='spring'&&e.done))descriptions.thicket='Restored water feeds these roots. Search for a relic without spending supplies.';if(this.pending.kind==='traveler'&&this.relics>0)descriptions.traveler='The traveler recognizes your relic. They share their find without asking for supplies.';}
   this.message=this.won?'Exit found. '+(this.goalMet?'Your selected goal is complete.':'Your optional goal is unfinished; you can keep exploring.'):this.pending?this.pending.name+': '+descriptions[this.pending.kind]:'Exploring '+this.name+'.';if(this.pending&&!this.pending.discovered){this.pending.discovered=true;this.log('Discovered '+this.pending.name+'. '+descriptions[this.pending.kind]);}return true;
  }
  get won(){return this.player.x===this.goal.x&&this.player.y===this.goal.y;}
  get surveyed(){return this.cells.reduce((n,v,i)=>n+!!(v&&this.seen[i]),0);}
  get floorCount(){return this.cells.reduce((n,v)=>n+v,0);}
  get goalMet(){return this.won&&(this.objective==='exit'||this.objective==='relics'&&this.relics>=3||this.objective==='survey'&&this.surveyed>=Math.ceil(this.floorCount*.6));}
  resolve(accept=true){const e=this.pending;if(!e)return false;if(!accept){this.message='You leave '+e.name+' for later.';this.pending=null;return true;}const linked=this.links&&(e.kind==='thicket'&&this.encounters.some(a=>a.kind==='spring'&&a.done)||e.kind==='traveler'&&this.relics>0),cost=linked?0:({traveler:1,thicket:1,shrine:2}[e.kind]||0);if(this.supplies<cost){this.message='You need '+cost+' supplies. Find a spring, or leave this discovery for later.';return false;}this.supplies-=cost;if(e.kind==='spring')this.supplies=Math.min(20,this.supplies+2);else if(e.kind==='outlook')this.reveal(12);else this.relics+=e.kind==='shrine'?2:1;e.done=true;this.pending=null;this.message=e.name+': '+(e.kind==='spring'?'supplies replenished.':e.kind==='outlook'?'the old map reveals more of the world.':'relic'+(e.kind==='shrine'?'s':'')+' collected.');if(this.links){if(e.kind==='spring')this.message+=' Water reaches the roots: every unfinished thicket can now be searched for free.';if(linked)this.message+=e.kind==='traveler'?' Your earlier relic earned a free exchange.':' Restored water paid the search cost.';if(e.kind==='outlook'){const landmark=this.encounters.find(a=>a.kind==='shrine'&&!a.done);if(landmark){this.seen[landmark.y*this.w+landmark.x]=1;landmark.discovered=true;this.message+=' A landmark is marked: '+landmark.name+'.';}}}this.log(this.message);return true;}
  hint(){const p=this.pathTo(this.goal.x,this.goal.y,false)[0];if(!p)return null;this.hintPoint=p;this.hints++;this.seen[p.y*this.w+p.x]=1;return p;}
  save(){return{schema:'emergence-world-save-v1',message:this.message,generator:'world-1.5',links:this.links,sight:this.sight,seed:this.seed,kind:this.kind,w:this.w,h:this.h,encounters:this.hasEncounters,objective:this.objective,player:{...this.player},seen:[...this.seen],trail:[...this.trail],moves:this.moves,relics:this.relics,supplies:this.supplies,hints:this.hints,hintPoint:this.hintPoint?{...this.hintPoint}:null,flags:this.encounters.map(e=>({done:e.done,discovered:e.discovered})),pending:this.encounters.indexOf(this.pending),journal:[...this.journal]};}
  static load(data){if(!data||data.schema!=='emergence-world-save-v1'||!['world-1.4','world-1.5'].includes(data.generator)||typeof data.seed!=='string'||data.seed.length>80||!['rooms','maze'].includes(data.kind)||typeof data.encounters!=='boolean'||!['21x15','35x23','49x33'].includes(data.w+'x'+data.h)||!['exit','relics','survey'].includes(data.objective))throw new Error('Unsupported world save');const m=new World(data.seed,data.kind,data.encounters,{w:data.w,h:data.h,objective:data.objective,links:data.generator==='world-1.5'?data.links:false,sight:data.generator==='world-1.5'?data.sight:7});if(data.generator==='world-1.5'&&(typeof data.links!=='boolean'||!Number.isFinite(data.sight)||data.sight<2||data.sight>14))throw new Error('Invalid world observation settings');
   for(const key of ['seen','trail'])if(!Array.isArray(data[key])||data[key].length!==m.cells.length||data[key].some(v=>v!==0&&v!==1))throw new Error('Invalid visibility data');for(const key of ['moves','relics','hints'])if(!Number.isSafeInteger(data[key])||data[key]<0||data[key]>10000000)throw new Error('Invalid '+key);if(!Number.isInteger(data.supplies)||data.supplies<0||data.supplies>20)throw new Error('Invalid supplies');const p=data.player;if(!p||!Number.isInteger(p.x)||!Number.isInteger(p.y)||p.x<0||p.y<0||p.x>=m.w||p.y>=m.h||!m.cells[p.y*m.w+p.x])throw new Error('Explorer must occupy legal floor');if(!Array.isArray(data.flags)||data.flags.length!==m.encounters.length||data.flags.some(f=>!f||typeof f.done!=='boolean'||typeof f.discovered!=='boolean'||f.done&&!f.discovered))throw new Error('Invalid encounter flags');if(!Number.isInteger(data.pending)||data.pending< -1||data.pending>=m.encounters.length)throw new Error('Invalid pending encounter');if(!Array.isArray(data.journal)||data.journal.length>60||data.journal.some(t=>typeof t!=='string'||t.length>1000))throw new Error('Invalid journal');
   m.player={x:p.x,y:p.y};if(data.hintPoint!==null){const q=data.hintPoint;if(!q||!Number.isInteger(q.x)||!Number.isInteger(q.y)||q.x<0||q.y<0||q.x>=m.w||q.y>=m.h||!m.cells[q.y*m.w+q.x]||Math.abs(q.x-p.x)+Math.abs(q.y-p.y)!==1)throw new Error('Invalid hint');m.hintPoint={x:q.x,y:q.y};}for(const key of ['seen','trail'])m[key]=Uint8Array.from(data[key]);for(const key of ['moves','relics','supplies','hints'])m[key]=data[key];m.encounters.forEach((e,i)=>{e.done=data.flags[i].done;e.discovered=data.flags[i].discovered;});m.pending=data.pending<0?null:m.encounters[data.pending];if(m.pending&&(m.pending.done||m.pending.x!==p.x||m.pending.y!==p.y))throw new Error('Pending encounter does not match explorer');m.journal=[...data.journal];if(data.generator==='world-1.5'&&(typeof data.message!=='string'||data.message.length>2000))throw new Error('Invalid world message');m.message=data.generator==='world-1.5'?data.message:'Resumed '+m.name+'.';return m;
  }
  pathTo(x,y,visibleOnly=true){if(!Number.isInteger(x)||!Number.isInteger(y)||x<0||y<0||x>=this.w||y>=this.h)return[];const target=y*this.w+x,start=this.player.y*this.w+this.player.x;if(!this.cells[target]||(visibleOnly&&!this.seen[target]))return[];const prev=new Int32Array(this.cells.length).fill(-1),queue=[start];prev[start]=start;for(let q=0;q<queue.length&&prev[target]<0;q++){const i=queue[q],xx=i%this.w,yy=Math.floor(i/this.w);for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const a=xx+dx,b=yy+dy,n=b*this.w+a;if(a<0||b<0||a>=this.w||b>=this.h||!this.cells[n]||prev[n]>=0||(visibleOnly&&!this.seen[n]))continue;prev[n]=i;queue.push(n);}}if(prev[target]<0)return[];const path=[];for(let n=target;n!==start;n=prev[n])path.push({x:n%this.w,y:Math.floor(n/this.w)});return path.reverse();}
 }
 // Tile bits N=1 E=2 S=4 W=8; adjacent ports must match, outer edges close.
 const TILES=[0,5,10,3,6,12,9,15,1,2,4,8],DIRS=[[0,-1,1,4],[1,0,2,8],[0,1,4,1],[-1,0,8,2]];
 const options=mask=>TILES.map((_,i)=>i).filter(i=>mask&(1<<i));
 class WFC {
  constructor(seed='mosaic',w=18,h=12){this.seed=String(seed);this.pins={};this.w=w;this.h=h;this.rng=new RNG(seed);this.domains=new Uint16Array(w*h).fill((1<<TILES.length)-1);this.decisions=[];this.history=[];this.contradiction=false;this.injected=null;this.backtracks=0;this.steps=0;this.trace=[];this.note='Choose Step or Run to collapse the lowest-entropy cell.';
   for(let y=0;y<h;y++)for(let x=0;x<w;x++)for(const [dx,dy,port] of DIRS)if(x+dx<0||y+dy<0||x+dx>=w||y+dy>=h)for(const t of options(this.domains[y*w+x]))if(TILES[t]&port)this.domains[y*w+x]&=~(1<<t);
   this.propagate();
  }
  capture(){return{trace:this.trace.map(t=>({...t})),pins:{...this.pins},domains:this.domains.slice(),decisions:this.decisions.slice(),rng:this.rng.state,contradiction:this.contradiction,injected:this.injected,backtracks:this.backtracks,steps:this.steps,note:this.note};}
  restore(s){this.trace=(s.trace||[]).map(t=>({...t}));this.pins={...(s.pins||{})};this.domains=s.domains.slice();this.decisions=s.decisions.slice();this.rng.state=s.rng;this.contradiction=s.contradiction;this.injected=s.injected;this.backtracks=s.backtracks;this.steps=s.steps;this.note=s.note;}
  pin(cell,tile){if(!Number.isInteger(cell)||cell<0||cell>=this.domains.length||tile!==null&&(!Number.isInteger(tile)||tile<0||tile>=TILES.length))throw new RangeError('Invalid tile placement');this.remember();if(tile===null)delete this.pins[cell];else this.pins[cell]=tile;const fresh=new WFC(this.seed,this.w,this.h);this.domains=fresh.domains;this.rng=fresh.rng;this.decisions=[];this.injected=null;this.steps=0;this.backtracks=0;for(const [index,t] of Object.entries(this.pins))this.domains[Number(index)]&=1<<t;this.contradiction=!this.propagate();this.note=this.contradiction?'Pinned constraints conflict. Your pins remain; erase or change a pin to continue.':'Pins applied; possibilities propagated from the same seed.';return!this.contradiction;}
  clearPins(){this.remember();const fresh=new WFC(this.seed,this.w,this.h);this.pins={};this.domains=fresh.domains;this.rng=fresh.rng;this.decisions=[];this.injected=null;this.steps=0;this.backtracks=0;this.contradiction=false;this.trace=fresh.trace;this.note='All user pins released; possibilities reset from the same seed.';}
  remember(){this.history.push(this.capture());if(this.history.length>80)this.history.shift();}
  rewind(){const s=this.history.pop();if(!s)return false;this.restore(s);return true;}
  propagate(){this.trace=[];const queue=Array.from(this.domains.keys());for(let q=0;q<queue.length;q++){const k=queue[q],x=k%this.w,y=Math.floor(k/this.w);if(!this.domains[k])return false;
    for(const [dx,dy,port,opposite] of DIRS){const a=x+dx,b=y+dy;if(a<0||b<0||a>=this.w||b>=this.h)continue;const n=b*this.w+a;let valid=0;for(const j of options(this.domains[n]))if(options(this.domains[k]).some(i=>!!(TILES[i]&port)===!!(TILES[j]&opposite)))valid|=1<<j;if(valid!==this.domains[n]){if(this.trace.length<300)this.trace.push({source:k,target:n,port,opposite,before:this.domains[n],after:valid,removed:this.domains[n]&~valid});this.domains[n]=valid;if(!valid)return false;queue.push(n);}}
   }return true;
  }
  get complete(){return!this.contradiction&&this.domains.every(d=>d&&(d&(d-1))===0);}
  step(){if(this.complete)return false;this.remember();this.steps++;
   if(this.injected){const s=this.injected;this.restore(s);this.backtracks++;this.note=this.contradiction?'Injected pair released; the earlier pin conflict remains.':'Recovered: released the deliberately incompatible pair and restored its checkpoint.';return true;}
   if(this.contradiction){while(this.decisions.length){const d=this.decisions.pop();this.backtracks++;if(!d.remaining)continue;const choices=options(d.remaining),pick=choices[this.rng.int(choices.length)];this.domains=d.domains.slice();this.decisions.push({...d,remaining:d.remaining&~(1<<pick)});this.domains[d.cell]=1<<pick;this.contradiction=!this.propagate();this.note=this.contradiction?'Contradiction: backtracking continues on the next step.':'Backtracked to an alternative tile.';return true;}this.note='No alternatives remain. Reset this seed.';return false;}
   let min=99,choices=[];this.domains.forEach((d,i)=>{const n=options(d).length;if(n>1&&n<min){min=n;choices=[i];}else if(n===min)choices.push(i);});
   if(!choices.length)return false;const cell=choices[this.rng.int(choices.length)],available=options(this.domains[cell]),pick=available[this.rng.int(available.length)];this.decisions.push({domains:this.domains.slice(),cell,remaining:this.domains[cell]&~(1<<pick)});this.domains[cell]=1<<pick;this.contradiction=!this.propagate();this.note=this.contradiction?'Contradiction: no legal tile fits. Step to backtrack.':this.complete?'All neighboring ports match. Solved.':`Collapsed a ${min}-option cell; constraints propagated.`;return true;
  }
  force(index=0){if(this.injected)return;this.remember();const checkpoint=this.capture();const x=clamp(index%this.w,0,this.w-2),y=clamp(Math.floor(index/this.w),0,this.h-1),k=y*this.w+x;this.domains[k]=1<<TILES.indexOf(2);this.domains[k+1]=1<<TILES.indexOf(0);this.injected=checkpoint;this.contradiction=!this.propagate();this.note='Injected conflict: an east-open tile meets a west-closed tile. Recover releases this pair.';}
 }
 return{RNG,Life,Flock,SPECIES,dungeon,World,Harmonics,WFC,TILES,options,clamp};
});
