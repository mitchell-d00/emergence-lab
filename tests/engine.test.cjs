const test=require('node:test'),a=require('node:assert/strict');
const {RNG,Life,Flock,dungeon,WFC,TILES,options}=require('../engine.js');

test('seeded RNG repeats and distinguishes seeds',()=>{const x=new RNG('same'),y=new RNG('same'),z=new RNG('different');const xs=Array.from({length:100},()=>x.next());a.deepEqual(xs,Array.from({length:100},()=>y.next()));a.notDeepEqual(xs,Array.from({length:100},()=>z.next()));a(xs.every(x=>x>=0&&x<1));});
test('Life blinker oscillates; glider translates after four generations',()=>{const m=new Life(12,12,'',0);m.clear();for(const x of [4,5,6])m.set(x,5,1);const before=m.cells.slice();m.step();a.equal(m.cells[4*12+5],1);a.equal(m.cells[5*12+4],0);m.step();a.deepEqual(m.cells,before);m.glider();const positions=[];m.cells.forEach((v,i)=>{if(v)positions.push(i);});for(let n=0;n<4;n++)m.step();for(const i of positions)a.equal(m.cells[i+13],1);a.equal(m.cells.reduce((a,b)=>a+b),5);});
test('Life wraps neighbors and clearing removes stale births',()=>{const m=new Life(5,5,'',0);m.clear();m.set(4,4,1);m.set(0,4,1);m.set(4,0,1);m.step();a(m.cells[0]);m.clear();a.equal(m.births.length,0);a.equal(m.cells.some(Boolean),false);});
test('both map generators repeat, differ across seeds, enclose and connect every floor',()=>{for(const kind of ['rooms','maze'])for(let seed=0;seed<12;seed++){const m=dungeon(String(seed),kind),repeat=dungeon(String(seed),kind);a.deepEqual(m.cells,repeat.cells);a(m.distance[m.goal.y*m.w+m.goal.x]>10);a.notDeepEqual(m.cells,dungeon('another-'+seed,kind).cells);for(let y=0;y<m.h;y++)for(let x=0;x<m.w;x++){if(!x||!y||x===m.w-1||y===m.h-1)a.equal(m.cells[y*m.w+x],0);if(m.cells[y*m.w+x])a(m.distance[y*m.w+x]>=0);}}});
function legal(m){if(!m.complete)return false;for(let y=0;y<m.h;y++)for(let x=0;x<m.w;x++){const t=TILES[options(m.domains[y*m.w+x])[0]];if(y===0&&(t&1)||x===0&&(t&8)||y===m.h-1&&(t&4)||x===m.w-1&&(t&2))return false;if(x<m.w-1){const r=TILES[options(m.domains[y*m.w+x+1])[0]];if(!!(t&2)!==!!(r&8))return false;}if(y<m.h-1){const b=TILES[options(m.domains[(y+1)*m.w+x])[0]];if(!!(t&4)!==!!(b&1))return false;}}return true;}
test('WFC completes reproducibly with independently checked adjacency and borders',()=>{for(let n=0;n<12;n++){const m=new WFC('seed-'+n,12,8),other=new WFC('seed-'+n,12,8);let limit=3000;while(!m.complete&&limit-->0){m.step();other.step();}a(limit>0);a(legal(m));a.deepEqual(m.domains,other.domains);const corrupted=new WFC('bad',2,2);corrupted.domains.fill(1<<TILES.indexOf(0));corrupted.domains[0]=1<<TILES.indexOf(2);a.equal(legal(corrupted),false);}});
test('WFC rewind restores exact decisions and RNG; injected conflict recovers a retained checkpoint',()=>{const m=new WFC('rewind',8,6);m.step();const before=m.capture();m.step();const chosen=m.domains.slice(),rng=m.rng.state;a(m.rewind());a.deepEqual(m.domains,before.domains);a.equal(m.rng.state,before.rng);m.step();a.deepEqual(m.domains,chosen);a.equal(m.rng.state,rng);const checkpoint=m.domains.slice();m.force(17);a(m.contradiction);a(m.domains.some(x=>x===0));m.step();a.equal(m.contradiction,false);a.deepEqual(m.domains,checkpoint);a.equal(m.injected,null);});
test('boids stay finite and bounded, wall counts cap, and capture population is preserved',()=>{const m=new Flock('bounded',35);for(let i=0;i<400;i++)m.addWall(i%25*38+20,Math.floor(i/25)*38+20);a(m.walls.length<=250);for(let i=0;i<90;i++)m.addFood(500,300);a.equal(m.food.length,60);for(let i=0;i<200;i++)m.step(1/60);for(const b of [...m.boids,...m.predators])for(const key of ['x','y','vx','vy'])a(Number.isFinite(b[key]));a.equal(m.boids.length,35);a.equal(m.predators.length,3);});

const {World,Harmonics}=require('../engine.js');
test('world encounters repeat on legal floor, never replace exits, and choices consume once',()=>{
 for(const kind of ['rooms','maze'])for(let i=0;i<8;i++){
  const m=new World('walk-'+i,kind),other=new World('walk-'+i,kind);a.deepEqual(m.encounters,other.encounters);a.deepEqual(m.cells,dungeon('walk-'+i,kind).cells);a.equal(new World('walk-'+i,kind,false).encounters.length,0);
  const keys=new Set();for(const e of m.encounters){a(m.cells[e.y*m.w+e.x]);a(!(e.x===m.goal.x&&e.y===m.goal.y));keys.add(e.y*m.w+e.x);}a.equal(keys.size,m.encounters.length);
  a.equal(m.move(2,0),false);const path=m.pathTo(m.goal.x,m.goal.y,false);a(path.length>10);for(const p of path)a(m.move(p.x-m.player.x,p.y-m.player.y));a(m.won);
 }
 const m=new World('choices');m.pending=m.encounters.find(e=>e.kind==='traveler');m.supplies=0;a.equal(m.resolve(),false);a(m.pending);m.supplies=1;a(m.resolve());a.equal(m.supplies,0);a.equal(m.relics,1);a.equal(m.resolve(),false);a.equal(m.relics,1);
 const hidden=new World('hidden','maze');a.deepEqual(hidden.pathTo(hidden.goal.x,hidden.goal.y),[]);a.deepEqual(hidden.pathTo(-1,1,false),[]);
});
test('ecology food niches, refuge, trophic levels and respawn contrast have distinct outcomes',()=>{
 const m=new Flock('niches',0);m.predators=[];m.ecology=true;m.growth=0;m.addAnimal('browser',100,100);m.boids[0].vx=m.boids[0].vy=0;m.addFood(100,100,'ground');m.step();a.equal(m.fed,0);m.addFood(100,100,'cover');m.step();a.equal(m.fed,1);
 function capture(ecology,refuge=false){const f=new Flock('capture',0);f.predators=[];f.zones=[];f.ecology=ecology;f.growth=0;f.addAnimal('browser',100,100);f.addAnimal('hunter',100,100);if(refuge)f.addZone(100,100);f.step(.001);return f;}
 a.equal(capture(true).boids.length,0);a.equal(capture(false).boids.length,1);a.equal(capture(true,true).boids.length,1);
 const f=new Flock('levels',0);f.predators=[];f.zones=[];f.ecology=true;f.addAnimal('grazer',100,100);f.addAnimal('hunter',500,500);f.addAnimal('apex',500,500);f.step(.001);a.equal(f.boids.length,1);a.equal(f.predators.filter(b=>b.species==='hunter').length,0);a.equal(f.predators.filter(b=>b.species==='apex').length,1);
});
test('ecology starvation, births, growth, erasure and caps are explicit and repeatable',()=>{
 const f=new Flock('finite',0);f.predators=[];f.ecology=true;f.growth=0;f.addAnimal('grazer',100,100);f.boids[0].energy=.001;f.step(.04);a.equal(f.boids.length,0);a.equal(f.losses,1);
 f.addAnimal('grazer',100,100);f.boids[0].energy=130;f.boids[0].age=10;f.rng.next=()=>0;f.reproduction=2;f.step(.04);a.equal(f.births,1);a.equal(f.boids.length,2);
 f.growth=8;for(let n=0;n<100;n++)f.step(.04);a(f.food.length>0);for(let n=0;n<300;n++)f.addAnimal('grazer',300,300);a(f.boids.filter(b=>b.species==='grazer').length<=120);for(let n=0;n<40;n++)f.addAnimal('apex',600,300);a.equal(f.predators.filter(b=>b.species==='apex').length,8);f.erase(300,300);a(f.removed>0);
 for(const habitat of ['meadow','wetland','reef']){const x=new Flock('repeat',18,habitat),y=new Flock('repeat',18,habitat);x.ecology=y.ecology=true;for(let n=0;n<120;n++){x.step();y.step();}a.deepEqual(x,y);for(const b of [...x.boids,...x.predators])a(Number.isFinite(b.x)&&b.x>=8&&b.x<=952&&b.y>=8&&b.y<=592);a(x.zones.length>0);}
});
test('harmonic field is finite, bounded and deterministic, with measured frequency and phase contrasts',()=>{
 const x=new Harmonics('wave'),y=new Harmonics('wave');a.equal(x.points.length,2744);for(const p of x.points){const v=x.field(p.x,p.y,p.z);a(Number.isFinite(v)&&Math.abs(v)<=1);a.equal(v,y.field(p.x,p.y,p.z));}
 const before=x.points.map(p=>x.field(p.x,p.y,p.z));x.ratios=[1,2,5];a.notDeepEqual(before,x.points.map(p=>x.field(p.x,p.y,p.z)));const tuned=x.field(.31,.27,.61);x.step(.1);a.notEqual(tuned,x.field(.31,.27,.61));a.equal(y.time,0);
});

test('editable cellular rules obey each of nine neighbor counts for birth and survival',()=>{
 for(let n=0;n<=8;n++)for(const alive of [0,1])for(const allow of [false,true]){const m=new Life(7,7,'rules',0);m.clear();m.setRules(!alive&&allow?[n]:[],alive&&allow?[n]:[]);const neighbors=[[-1,-1],[0,-1],[1,-1],[-1,0],[1,0],[-1,1],[0,1],[1,1]];m.set(3,3,alive);for(const [x,y] of neighbors.slice(0,n))m.set(3+x,3+y,1);m.step();a.equal(m.cells[3*7+3],+allow,`${n} neighbors, alive=${alive}, allow=${allow}`);}
 const m=new Life();a.equal(m.rule,'B3/S23');a.throws(()=>m.setRules([9],[2]),RangeError);a.equal(m.rule,'B3/S23');m.setRules([3,6],[2,3]);a.equal(m.rule,'B36/S23');
});
test('cell birth, survivor and death measurements reconcile and reset without erasing rules',()=>{
 for(const [birth,survive] of [[[3],[2,3]],[[3,6],[2,3]],[[2],[]],[[],[]],[[0],[]]]){const m=new Life(18,12,'counts');m.setRules(birth,survive);let tb=0,td=0;for(let i=0;i<12;i++){const before=m.cells.reduce((a,b)=>a+b,0);m.step();const after=m.cells.reduce((a,b)=>a+b,0);a.equal(before+m.births.length-m.deaths.length,after);a.equal(m.survivors+m.births.length,after);a.equal(m.survivors+m.deaths.length,before);tb+=m.births.length;td+=m.deaths.length;a.equal(m.totalBirths,tb);a.equal(m.totalDeaths,td);}const rule=m.rule;m.clear();a.equal(m.totalDeaths,0);a.equal(m.totalBirths,0);a.equal(m.rule,rule);}
});
test('ecological birth threshold, maturity and food gain alter actual outcomes; losses reconcile by cause',()=>{
 function eligible(threshold,age){const f=new Flock('gate',0);f.predators=[];f.ecology=true;f.growth=0;f.addAnimal('grazer',100,100);f.boids[0].age=10;f.boids[0].energy=110;f.birthEnergy=threshold;f.maturity=age;f.rng.next=()=>0;f.step(.01);return f;}
 a.equal(eligible(120,8).births,0);a.equal(eligible(100,20).births,0);a.equal(eligible(100,8).births,1);
 const f=new Flock('gain',0);f.predators=[];f.ecology=true;f.growth=0;f.metabolism=0;f.foodGain=7;f.addAnimal('grazer',100,100);f.boids[0].vx=f.boids[0].vy=0;const before=f.boids[0].energy;f.addFood(100,100);f.step(.001);a.equal(f.boids[0].energy,before+7);f.boids[0].energy=-1;f.food=[];f.step(.001);a.equal(f.starved,1);a.equal(f.losses,f.starved+f.predationDeaths);
});
