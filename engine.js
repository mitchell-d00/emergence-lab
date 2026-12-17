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
  constructor(w=64,h=40,seed='garden',density=.23){this.w=w;this.h=h;this.rng=new RNG(seed);this.cells=Uint8Array.from({length:w*h},()=>+(this.rng.next()<density));this.age=new Uint16Array(w*h);this.generation=0;this.births=[];}
  set(x,y,value){if(x>=0&&y>=0&&x<this.w&&y<this.h){const i=y*this.w+x;this.cells[i]=+!!value;this.age[i]=0;}}
  clear(){this.cells.fill(0);this.age.fill(0);this.generation=0;this.births=[];}
  glider(){this.clear();const x=Math.floor(this.w/3),y=Math.floor(this.h/3);for(const [a,b] of [[1,0],[2,1],[0,2],[1,2],[2,2]])this.set(x+a,y+b,1);}
  step(){const next=new Uint8Array(this.cells.length);this.births=[];
   for(let y=0;y<this.h;y++)for(let x=0;x<this.w;x++){let n=0;for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++)if(i||j)n+=this.cells[((y+j+this.h)%this.h)*this.w+(x+i+this.w)%this.w];
    const k=y*this.w+x;next[k]=+(n===3||(this.cells[k]&&n===2));if(next[k]&&!this.cells[k])this.births.push(k);this.age[k]=next[k]?Math.min(65535,this.age[k]+1):0;
   }this.cells=next;this.generation++;return this.births;
  }
 }
 class Flock {
  constructor(seed='flock',count=80){this.w=960;this.h=600;this.rng=new RNG(seed);this.weights={separation:1.6,alignment:1,cohesion:.75};this.walls=[];this.food=[];this.eaten=0;this.fed=0;this.time=0;
   this.boids=Array.from({length:count},()=>this.spawn());this.predators=Array.from({length:3},()=>this.spawn());
  }
  spawn(){const a=this.rng.next()*Math.PI*2;return{x:60+this.rng.next()*840,y:60+this.rng.next()*480,vx:Math.cos(a)*70,vy:Math.sin(a)*70};}
  addWall(x,y){x=clamp(x,32,this.w-32);y=clamp(y,32,this.h-32);if(this.walls.length<250&&!this.walls.some(w=>Math.hypot(w.x-x,w.y-y)<13))this.walls.push({x,y,r:16});}
  addFood(x,y){if(this.food.length<60)this.food.push({x:clamp(x,10,this.w-10),y:clamp(y,10,this.h-10),energy:5});}
  move(b,ax,ay,dt,speed){b.vx+=clamp(ax,-350,350)*dt;b.vy+=clamp(ay,-350,350)*dt;let v=Math.hypot(b.vx,b.vy)||1;const target=clamp(v,speed*.45,speed);b.vx=b.vx/v*target;b.vy=b.vy/v*target;b.x+=b.vx*dt;b.y+=b.vy*dt;
   if(b.x<8||b.x>this.w-8){b.x=clamp(b.x,8,this.w-8);b.vx*=-1;}if(b.y<8||b.y>this.h-8){b.y=clamp(b.y,8,this.h-8);b.vy*=-1;}
   for(const o of this.walls){let dx=b.x-o.x,dy=b.y-o.y,d=Math.hypot(dx,dy),limit=o.r+6;if(d<limit){if(d<.001){dx=1;dy=0;d=1;}const nx=dx/d,ny=dy/d;b.x=o.x+nx*limit;b.y=o.y+ny*limit;const dot=b.vx*nx+b.vy*ny;if(dot<0){b.vx-=2*dot*nx;b.vy-=2*dot*ny;}}}
  }
  avoid(b){let ax=0,ay=0;for(const o of this.walls){const dx=b.x-o.x,dy=b.y-o.y,d=Math.hypot(dx,dy);if(d<70&&d>.01){const f=500*(1-d/70);ax+=dx/d*f;ay+=dy/d*f;}}return[ax,ay];}
  step(dt=1/60){dt=clamp(dt,.001,.04);this.time+=dt;const old=this.boids.map(b=>({...b}));
   this.boids.forEach((b,index)=>{let sx=0,sy=0,ax=0,ay=0,cx=0,cy=0,n=0;
    for(let i=0;i<old.length;i++){if(i===index)continue;const o=old[i],dx=b.x-o.x,dy=b.y-o.y,d=Math.hypot(dx,dy);if(d<90){n++;ax+=o.vx;ay+=o.vy;cx+=o.x;cy+=o.y;if(d<30&&d>.01){sx+=dx/(d*d)*160;sy+=dy/(d*d)*160;}}}
    let fx=sx*this.weights.separation,fy=sy*this.weights.separation;
    if(n){fx+=(ax/n-b.vx)*this.weights.alignment+(cx/n-b.x)*this.weights.cohesion;fy+=(ay/n-b.vy)*this.weights.alignment+(cy/n-b.y)*this.weights.cohesion;}
    for(const p of this.predators){const dx=b.x-p.x,dy=b.y-p.y,d=Math.hypot(dx,dy);if(d<145&&d>.01){fx+=dx/d*(145-d)*4;fy+=dy/d*(145-d)*4;}}
    let nearest=null,dist=180;for(const f of this.food){const d=Math.hypot(f.x-b.x,f.y-b.y);if(d<dist){dist=d;nearest=f;}}
    if(nearest){fx+=(nearest.x-b.x)*1.1;fy+=(nearest.y-b.y)*1.1;if(dist<10&&nearest.energy>0){nearest.energy--;this.fed++;}}
    const [ox,oy]=this.avoid(b);this.move(b,fx+ox,fy+oy,dt,105);
   });
   this.food=this.food.filter(f=>f.energy>0);
   for(const p of this.predators){let target=this.boids[0],distance=Infinity;for(const b of this.boids){const d=Math.hypot(p.x-b.x,p.y-b.y);if(d<distance){distance=d;target=b;}}
    const [ox,oy]=this.avoid(p);this.move(p,(target.x-p.x)*.85+ox,(target.y-p.y)*.85+oy,dt,125);
    if(distance<11){const replacement=this.spawn();Object.assign(target,replacement);this.eaten++;}
   }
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
 // Tile bits N=1 E=2 S=4 W=8; adjacent ports must match, outer edges close.
 const TILES=[0,5,10,3,6,12,9,15,1,2,4,8],DIRS=[[0,-1,1,4],[1,0,2,8],[0,1,4,1],[-1,0,8,2]];
 const options=mask=>TILES.map((_,i)=>i).filter(i=>mask&(1<<i));
 class WFC {
  constructor(seed='mosaic',w=18,h=12){this.w=w;this.h=h;this.rng=new RNG(seed);this.domains=new Uint16Array(w*h).fill((1<<TILES.length)-1);this.decisions=[];this.history=[];this.contradiction=false;this.injected=null;this.backtracks=0;this.steps=0;this.note='Choose Step or Run to collapse the lowest-entropy cell.';
   for(let y=0;y<h;y++)for(let x=0;x<w;x++)for(const [dx,dy,port] of DIRS)if(x+dx<0||y+dy<0||x+dx>=w||y+dy>=h)for(const t of options(this.domains[y*w+x]))if(TILES[t]&port)this.domains[y*w+x]&=~(1<<t);
   this.propagate();
  }
  capture(){return{domains:this.domains.slice(),decisions:this.decisions.slice(),rng:this.rng.state,contradiction:this.contradiction,injected:this.injected,backtracks:this.backtracks,steps:this.steps,note:this.note};}
  restore(s){this.domains=s.domains.slice();this.decisions=s.decisions.slice();this.rng.state=s.rng;this.contradiction=s.contradiction;this.injected=s.injected;this.backtracks=s.backtracks;this.steps=s.steps;this.note=s.note;}
  remember(){this.history.push(this.capture());if(this.history.length>80)this.history.shift();}
  rewind(){const s=this.history.pop();if(!s)return false;this.restore(s);return true;}
  propagate(){const queue=Array.from(this.domains.keys());for(let q=0;q<queue.length;q++){const k=queue[q],x=k%this.w,y=Math.floor(k/this.w);if(!this.domains[k])return false;
    for(const [dx,dy,port,opposite] of DIRS){const a=x+dx,b=y+dy;if(a<0||b<0||a>=this.w||b>=this.h)continue;const n=b*this.w+a;let valid=0;for(const j of options(this.domains[n]))if(options(this.domains[k]).some(i=>!!(TILES[i]&port)===!!(TILES[j]&opposite)))valid|=1<<j;if(valid!==this.domains[n]){this.domains[n]=valid;if(!valid)return false;queue.push(n);}}
   }return true;
  }
  get complete(){return!this.contradiction&&this.domains.every(d=>d&&(d&(d-1))===0);}
  step(){if(this.complete)return false;this.remember();this.steps++;
   if(this.injected){const s=this.injected;this.restore(s);this.backtracks++;this.note='Recovered: released the deliberately incompatible pair and restored its checkpoint.';return true;}
   if(this.contradiction){while(this.decisions.length){const d=this.decisions.pop();this.backtracks++;if(!d.remaining)continue;const choices=options(d.remaining),pick=choices[this.rng.int(choices.length)];this.domains=d.domains.slice();this.decisions.push({...d,remaining:d.remaining&~(1<<pick)});this.domains[d.cell]=1<<pick;this.contradiction=!this.propagate();this.note=this.contradiction?'Contradiction: backtracking continues on the next step.':'Backtracked to an alternative tile.';return true;}this.note='No alternatives remain. Reset this seed.';return false;}
   let min=99,choices=[];this.domains.forEach((d,i)=>{const n=options(d).length;if(n>1&&n<min){min=n;choices=[i];}else if(n===min)choices.push(i);});
   if(!choices.length)return false;const cell=choices[this.rng.int(choices.length)],available=options(this.domains[cell]),pick=available[this.rng.int(available.length)];this.decisions.push({domains:this.domains.slice(),cell,remaining:this.domains[cell]&~(1<<pick)});this.domains[cell]=1<<pick;this.contradiction=!this.propagate();this.note=this.contradiction?'Contradiction: no legal tile fits. Step to backtrack.':this.complete?'All neighboring ports match. Solved.':`Collapsed a ${min}-option cell; constraints propagated.`;return true;
  }
  force(index=0){if(this.injected)return;this.remember();const checkpoint=this.capture();const x=clamp(index%this.w,0,this.w-2),y=clamp(Math.floor(index/this.w),0,this.h-1),k=y*this.w+x;this.domains[k]=1<<TILES.indexOf(2);this.domains[k+1]=1<<TILES.indexOf(0);this.injected=checkpoint;this.contradiction=!this.propagate();this.note='Injected conflict: an east-open tile meets a west-closed tile. Recover releases this pair.';}
 }
 return{RNG,Life,Flock,dungeon,WFC,TILES,options,clamp};
});
