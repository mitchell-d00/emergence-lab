const test=require('node:test'),assert=require('node:assert/strict'),E=require('../engine.js'),K=require('../fieldkit.js');
const json=v=>JSON.parse(JSON.stringify(v));
const advance=(module,m)=>{if(module==='life'||module==='wfc')m.step();else if(module==='boids'||module==='harmonics')m.step(1/60);else{const p=m.pathTo(m.goal.x,m.goal.y,false)[0];if(p)m.move(p.x-m.player.x,p.y-m.player.y);}};
for(const id of K.recipes.map(r=>r.id))test('portable continuation: '+id,()=>{
 const {module,model}=K.recipe(id);for(let i=0;i<6;i++)advance(module,model);const snapshot=K.snapshot(module,model),copy=K.restore(json(snapshot));assert.deepEqual(K.snapshot(module,copy),snapshot);
 for(let i=0;i<9;i++){advance(module,model);advance(module,copy);assert.deepEqual(K.snapshot(module,copy),K.snapshot(module,model));}
 const frozen=json(snapshot);if(module==='life')copy.cells[0]^=1;else if(module==='boids')copy.walls.push({x:100,y:100,r:16});else if(module==='harmonics')copy.ratios[0]=7;else if(module==='maps')copy.moves++;else copy.domains[0]=0;assert.deepEqual(snapshot,frozen,'restoration must own its arrays');
});
test('injected solver checkpoint survives a portable restore and recovers exactly',()=>{
 const {model:m}=K.recipe('first-turn');m.step();m.force(9);const n=K.restore(json(K.snapshot('wfc',m)));m.step();n.step();assert.deepEqual(K.snapshot('wfc',n),K.snapshot('wfc',m));assert.equal(n.history.length,1,'only actions after loading are rewindable');
});
test('invalid states reject unsupported dimensions, masks, infinities, roles, counters and oversized collections',()=>{
 for(const [id,mutate] of [['blinker',s=>s.data.cells[0]=2],['blinker',s=>s.data.age[0]=-1],['blinker',s=>s.data.rng=0],['nursery',s=>s.data.predators[0].species='grazer'],['nursery',s=>s.data.food=Array(61).fill(s.data.food[0])],['nursery',s=>s.data.weights.alignment=Infinity],['first-turn',s=>s.data.domains[0]=65535],['first-turn',s=>s.data.w='6'],['first-turn',s=>s.data.decisions=Array(300).fill({})],['first-turn',s=>s.data.pins={constructor:0}],['watershed',s=>s.data.player={x:0,y:0}],['octaves',s=>s.data.ratios[0]=100]]){
  const r=K.recipe(id),s=K.snapshot(r.module,r.model);mutate(s);assert.throws(()=>K.restore(s),id);
 }
});
test('all A/B comparisons repeat, retain frozen inputs and identical-setting controls match',()=>{
 for(const [id,key,value] of [['blinker','survival2',1],['nursery','growth',5],['watershed','sight',7],['first-turn','pin',9],['octaves','x',1]]){
  const {module,model}=K.recipe(id),s=K.snapshot(module,model),before=json(s),r=K.compare(s,key,value,12,7);assert.deepEqual(r,K.compare(s,key,value,12,7));assert.deepEqual(s,before);assert.deepEqual(r.a,r.b,id+' identical intervention control');
 }
 assert.throws(()=>K.compare(K.snapshot('life',K.recipe('blinker').model),'__proto__',0));
 assert.throws(()=>K.compare(K.snapshot('life',K.recipe('blinker').model),'survival2',0,121));
});
test('changed rule and harmonic contrasts produce measurable differences on fixed checkpoints',()=>{
 const life=K.recipe('blinker'),s=K.snapshot('life',life.model),r=K.compare(s,'survival2',0,2);assert.notDeepEqual(r.a.data.cells,r.b.data.cells);assert.equal(r.executedA,2);assert.equal(r.executedB,2);
 const harmonic=K.recipe('octaves'),h=K.compare(K.snapshot('harmonics',harmonic.model),'x',1.5,20);assert.equal(h.a.data.time,h.b.data.time);assert.notEqual(h.seriesA.at(-1).nearNodes,h.seriesB.at(-1).nearNodes);
});
test('world A/B follows the same legal route, isolates future sight and leaves choices unresolved',()=>{
 const r=K.recipe('watershed'),comparison=K.compare(K.snapshot('maps',r.model),'sight',3,20),a=K.restore(comparison.a),b=K.restore(comparison.b);assert.deepEqual(a.player,b.player);assert.equal(a.moves,b.moves);assert.notEqual(a.surveyed,b.surveyed);assert.equal(a.relics,0);assert.equal(b.relics,0);
});
test('propagation traces describe actual edge-support removals, including a deliberate conflict',()=>{
 const m=new E.WFC('trace',6,4);m.pin(7,E.TILES.indexOf(2));assert(m.trace.length>0);for(const t of m.trace){assert.equal(t.removed,t.before&~t.after);assert(E.options(t.before).length>E.options(t.after).length);assert.equal(Math.abs(t.source%m.w-t.target%m.w)+Math.abs(Math.floor(t.source/m.w)-Math.floor(t.target/m.w)),1);}
 m.pin(8,E.TILES.indexOf(0));assert(m.contradiction);assert(m.trace.some(t=>t.after===0));m.clearPins();assert.deepEqual(m.trace,[],'released pins must not retain stale propagation witnesses');
});
test('linked discoveries require recorded actions and preserve original geometry and old saves',()=>{
 const m=K.recipe('watershed').model,go=kind=>{const e=m.encounters.find(e=>e.kind===kind&&!e.done);for(const p of m.pathTo(e.x,e.y,false))m.move(p.x-m.player.x,p.y-m.player.y);return e;};
 const cells=[...m.cells];go('spring');assert(m.resolve());m.supplies=0;go('thicket');assert(m.resolve());assert.equal(m.supplies,0);assert(m.journal.some(t=>t.includes('Restored water paid')));go('traveler');assert(m.resolve());assert(m.journal.some(t=>t.includes('earlier relic earned')));go('outlook');assert(m.resolve());const shrine=m.encounters.find(e=>e.kind==='shrine'&&!e.done);assert(m.seen[shrine.y*m.w+shrine.x]);assert.deepEqual([...m.cells],cells);assert.deepEqual(E.World.load(json(m.save())).save(),m.save());
 const old={...m.save(),generator:'world-1.4'};delete old.links;delete old.sight;const restored=E.World.load(old);assert.equal(restored.links,false);assert.equal(restored.sight,7);assert.deepEqual([...restored.cells],cells);const extra=json(m.save());extra.flags[0].x=-999;extra.flags[0].kind='unknown';const safe=E.World.load(extra);assert.equal(safe.encounters[0].x,m.encounters[0].x);assert.equal(safe.encounters[0].kind,m.encounters[0].kind);
});
