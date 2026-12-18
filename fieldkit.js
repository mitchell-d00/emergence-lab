/* Portable experiments, recipes and bounded comparisons · Mitchell D. McPhetridge · MIT. */
(function(root,factory){const E=typeof module==='object'&&module.exports?require('./engine.js'):root.Emergence,kit=factory(E);if(typeof module==='object'&&module.exports)module.exports=kit;root.FieldKit=kit;})(globalThis,E=>{
 'use strict';
 const modules=['life','boids','maps','wfc','harmonics'];
 const plain=v=>JSON.parse(JSON.stringify(v,(_,x)=>ArrayBuffer.isView(x)?[...x]:x));
 const need=(ok,message)=>{if(!ok)throw new Error(message);};
 const number=(v,min=0,max=1e12)=>{need(Number.isFinite(v)&&v>=min&&v<=max,'Number outside supported range');return v;};
 const integer=(v,min=0,max=1e12)=>{number(v,min,max);need(Number.isInteger(v),'Expected an integer');return v;};
 const array=(a,n,check)=>{need(Array.isArray(a)&&a.length===n,'Wrong array length');a.forEach(check);return a;};
 const text=(v,max=1000)=>{need(typeof v==='string'&&v.length<=max,'Invalid text');return v;};
 const bool=v=>{need(typeof v==='boolean','Expected true or false');return v;};
 const copyNumbers=(target,source,keys,min=0,max=1e12)=>{for(const key of keys)target[key]=number(source[key],min,max);};
 function snapshot(module,m){
  need(modules.includes(module),'Unknown experiment');
  const data=module==='maps'?m.save():module==='wfc'?{w:m.w,h:m.h,...m.capture()}:module==='life'?{w:m.w,h:m.h,cells:m.cells,age:m.age,birthMask:m.birthMask,survivalMask:m.survivalMask,generation:m.generation,births:m.births,deaths:m.deaths,survivors:m.survivors,totalBirths:m.totalBirths,totalDeaths:m.totalDeaths,rng:m.rng.state}:module==='boids'?{...m,rng:m.rng.state}:{time:m.time,phase:m.phase,ratios:m.ratios};
  return plain({module,seed:m.seed||'small-worlds',data});
 }
 function restore(s){
  need(s&&modules.includes(s.module),'Unsupported experiment');text(s.seed,80);const d=s.data;need(d&&typeof d==='object','Missing experiment state');let m;
  if(s.module==='maps'){m=E.World.load(d);need(m.seed===s.seed,'World seed mismatch');}
  if(s.module==='life'){
   need(d.w===64&&d.h===40,'Unsupported cellular grid');m=new E.Life(64,40,s.seed,0);m.cells=Uint8Array.from(array(d.cells,2560,v=>integer(v,0,1)));m.age=Uint16Array.from(array(d.age,2560,v=>integer(v,0,65535)));
   for(const k of ['birthMask','survivalMask'])m[k]=integer(d[k],0,511);for(const k of ['generation','survivors','totalBirths','totalDeaths'])m[k]=integer(d[k]);
   for(const k of ['births','deaths']){need(Array.isArray(d[k])&&d[k].length<=2560,'Invalid cell events');m[k]=d[k].map(i=>integer(i,0,2559));}m.rng.state=integer(d.rng,1,4294967295);
  }
  if(s.module==='boids'){
   need(['meadow','wetland','reef'].includes(d.environment),'Unknown habitat');m=new E.Flock(s.seed,0,d.environment);m.ecology=bool(d.ecology);m.weights={};copyNumbers(m.weights,d.weights,['separation','alignment','cohesion'],0,3);
   copyNumbers(m,d,['eaten','fed','time','births','losses','introduced','removed','starved','predationDeaths']);
   for(const [k,lo,hi] of [['growth',0,8],['metabolism',0,3],['reproduction',0,2],['foodClock',0,1],['birthEnergy',70,130],['maturity',0,30],['foodGain',1,40]])m[k]=number(d[k],lo,hi);
   for(const [key,cap,fields] of [['walls',250,['x','y','r']],['zones',24,['x','y','r']],['food',60,['x','y','energy']],['boids',180,['x','y','vx','vy','energy','age']],['predators',28,['x','y','vx','vy','energy','age']]]){
    need(Array.isArray(d[key])&&d[key].length<=cap,'Object cap exceeded');m[key]=d[key].map(v=>{need(v&&typeof v==='object','Invalid habitat object');const out={};for(const f of fields)out[f]=number(v[f],['vx','vy','energy'].includes(f)?-1000:0,f==='age'?1e12:2000);number(out.x,0,960);number(out.y,0,600);if('r'in out)number(out.r,1,300);if(key==='zones'){need(['water','refuge'].includes(v.type),'Invalid habitat zone');out.type=v.type;}if(key==='food'){need(['ground','cover'].includes(v.niche),'Invalid food niche');integer(out.energy,1,5);out.niche=v.niche;}if(['boids','predators'].includes(key)){need(Object.hasOwn(E.SPECIES,v.species)&&(key==='boids')===(E.SPECIES[v.species].level===1),'Invalid animal role');out.species=v.species;}return out;});
   }for(const [species,spec] of Object.entries(E.SPECIES))need([...m.boids,...m.predators].filter(b=>b.species===species).length<=spec.cap,'Species cap exceeded');m.rng.state=integer(d.rng,1,4294967295);
  }
  if(s.module==='harmonics'){m=new E.Harmonics(s.seed);m.phase=number(d.phase,0,Math.PI*2);m.time=number(d.time);m.ratios=array(d.ratios,3,v=>number(v,.5,8)).slice();}
  if(s.module==='wfc'){
   need(Number.isInteger(d.w)&&Number.isInteger(d.h)&&['6x4','12x8','18x12'].includes(d.w+'x'+d.h),'Unsupported tile grid');m=new E.WFC(s.seed,d.w,d.h);const n=d.w*d.h,mask=(1<<E.TILES.length)-1;
   const domains=a=>Uint16Array.from(array(a,n,v=>integer(v,0,mask)));
   function frame(v,depth=0){need(v&&depth<2,'Invalid solver checkpoint');need(v.pins&&typeof v.pins==='object'&&!Array.isArray(v.pins)&&Object.keys(v.pins).length<=n,'Invalid pins');const pins={};for(const [k,t] of Object.entries(v.pins)){need(/^(0|[1-9]\d*)$/.test(k),'Invalid pin index');integer(Number(k),0,n-1);pins[k]=integer(t,0,11);}need(Array.isArray(v.decisions)&&v.decisions.length<=n,'Invalid solver decisions');const decisions=v.decisions.map(a=>({domains:domains(a.domains),cell:integer(a.cell,0,n-1),remaining:integer(a.remaining,0,mask)}));
    const trace=v.trace||[];need(Array.isArray(trace)&&trace.length<=300,'Invalid propagation trace');const checked=trace.map(t=>{const row={source:integer(t.source,0,n-1),target:integer(t.target,0,n-1),port:integer(t.port,1,8),opposite:integer(t.opposite,1,8),before:integer(t.before,0,mask),after:integer(t.after,0,mask),removed:integer(t.removed,0,mask)};need([1,2,4,8].includes(row.port)&&({1:4,2:8,4:1,8:2})[row.port]===row.opposite&&Math.abs(row.source%d.w-row.target%d.w)+Math.abs(Math.floor(row.source/d.w)-Math.floor(row.target/d.w))===1&&row.removed===(row.before&~row.after)&&row.removed>0&&(row.after&~row.before)===0,'Invalid reduction witness');return row;});
    return{pins,domains:domains(v.domains),decisions,rng:integer(v.rng,1,4294967295),contradiction:bool(v.contradiction),injected:v.injected?frame(v.injected,depth+1):null,backtracks:integer(v.backtracks),steps:integer(v.steps),note:text(v.note,5000),trace:checked};
   }m.restore(frame(d));m.history=[];
  }
  m.seed=s.seed;return m;
 }
 function measure(module,m){
  if(module==='life')return{generation:m.generation,living:m.cells.reduce((a,b)=>a+b,0),births:m.births.length,survivors:m.survivors,deaths:m.deaths.length};
  if(module==='boids')return{seconds:m.time,...Object.fromEntries(Object.keys(E.SPECIES).map(k=>[k,[...m.boids,...m.predators].filter(b=>b.species===k).length])),food:m.food.length,births:m.births,starved:m.starved,eaten:m.predationDeaths};
  if(module==='maps')return{moves:m.moves,revealed:m.surveyed,relics:m.relics,supplies:m.supplies,discoveries:m.encounters.filter(e=>e.done).length};
  if(module==='wfc')return{steps:m.steps,resolved:m.domains.filter(d=>d&&(d&(d-1))===0).length,impossible:m.domains.filter(d=>!d).length,backtracks:m.backtracks};
  return{seconds:m.time,nearNodes:m.points.filter(p=>Math.abs(m.field(p.x,p.y,p.z))<.18).length,x:m.ratios[0],y:m.ratios[1],z:m.ratios[2]};
 }
 const parameters={life:[['survival2','Survive with 2 neighbors',0,1,1]],boids:[['growth','Plant growth / second',0,8,.5],['metabolism','Energy use',0,3,.1],['reproduction','Reproduction',0,2,.1]],maps:[['sight','Reveal radius / tiles',2,14,1]],wfc:[['pin','Pin selected cell / shape index',0,11,1]],harmonics:[['x','X harmonic',.5,8,.1],['y','Y harmonic',.5,8,.1],['z','Z harmonic',.5,8,.1]]};
 function compare(base,key,value,ticks=60,cell=0){
  const spec=parameters[base.module]?.find(p=>p[0]===key);need(spec,'Unsupported comparison');number(value,spec[2],spec[3]);integer(ticks,1,120);if(['survival2','pin','sight'].includes(key))integer(value,spec[2],spec[3]);
  const a=restore(base),b=restore(base),module=base.module;let before;
  if(module==='life'){before=+(!!(b.survivalMask&4));b.survivalMask=value?b.survivalMask|4:b.survivalMask&~4;}
  else if(module==='harmonics'){const i=['x','y','z'].indexOf(key);before=b.ratios[i];b.ratios[i]=value;}
  else if(module==='wfc'){integer(cell,0,b.domains.length-1);before=b.pins[cell]??'no pin';if(before!==value)b.pin(cell,value);}
  else{before=b[key];b[key]=value;}
  const path=module==='maps'?a.pathTo(a.goal.x,a.goal.y,false).slice(0,ticks):[];let executedA=0,executedB=0;const seriesA=[measure(module,a)],seriesB=[measure(module,b)];
  const advance=(m,i)=>{if(module==='life'){m.step();return true;}if(module==='boids'||module==='harmonics'){m.step(1/60);return true;}if(module==='wfc')return m.step();const p=path[i];return !!p&&m.move(p.x-m.player.x,p.y-m.player.y);};
  for(let i=0;i<ticks;i++){executedA+=+!!advance(a,i);executedB+=+!!advance(b,i);seriesA.push(measure(module,a));seriesB.push(measure(module,b));}
  return{schema:'emergence-comparison-v1',module,seed:base.seed,parameter:key,before,after:value,cell:module==='wfc'?cell:null,requestedTicks:ticks,executedA,executedB,unit:module==='life'?'generations':module==='wfc'?'solver actions':module==='maps'?'same route moves':'fixed 1/60-second ticks',base:plain(base),a:snapshot(module,a),b:snapshot(module,b),seriesA,seriesB};
 }
 const recipes=[
  {id:'blinker',module:'life',name:'A two-beat garden',description:'A three-cell blinker repeats every two generations. Change survival at 2 to test what keeps it alive.',challenge:'Step twice. Does the original line return?'},
  {id:'glider',module:'life',name:'Five cells on a journey',description:'A Conway glider changes shape, then travels diagonally across the wrapping grid.',challenge:'Step four times and look for the same shape one cell diagonally away.'},
  {id:'nursery',module:'boids',name:'A sheltered nursery',description:'Two feeding niches, two hunters and both foods. Growth is generous; coexistence is a question to investigate.',challenge:'Keep both herbivores present for 20 simulated seconds. Try food and refuge brushes.'},
  {id:'watershed',module:'maps',name:'Follow the water',description:'Restore a spring, then search a thicket for free. Relics earn a traveler’s help; outlooks mark a shrine.',challenge:'Restore a spring, then complete a thicket search. Your journal records the connection.'},
  {id:'first-turn',module:'wfc',name:'One edge changes the next',description:'A small board with an east-opening end pinned inside it. Its neighbor must leave a west opening.',challenge:'Select the cell beside the amber pin. Inspect its remaining shapes, then solve the board.'},
  {id:'broken-edge',module:'wfc',name:'An impossible handshake',description:'An east-open end meets a closed tile. Both user pins stay visible so you can repair the cause.',challenge:'Erase or change one conflicting pin, then solve. Recover alone cannot erase your pins.'},
  {id:'octaves',module:'harmonics',name:'An octave sculpture',description:'Ratios 1:2:4 form an integer harmonic pattern. The same ratios tune the playable instrument.',challenge:'Change X from 1 to 1.5; compare the pattern, then return it to 1. Sound is optional.'}
 ];
 function recipe(id){const r=recipes.find(r=>r.id===id);need(r,'Unknown recipe');let m;const seed='recipe-'+id;
  if(r.module==='life'){m=new E.Life(64,40,seed,0);m.clear();if(id==='glider')m.glider();else for(let x=30;x<=32;x++)m.set(x,20,1);}
  if(r.module==='boids'){m=new E.Flock(seed,24);m.predators=m.predators.slice(0,2);m.ecology=true;m.growth=5;for(let i=0;i<30;i++)m.growFood();}
  if(r.module==='maps')m=new E.World(seed,'rooms',true,{w:35,h:23});
  if(r.module==='wfc'){m=new E.WFC(seed,6,4);m.pin(7,E.TILES.indexOf(2));if(id==='broken-edge')m.pin(8,E.TILES.indexOf(0));}
  if(r.module==='harmonics'){m=new E.Harmonics(seed);m.ratios=[1,2,4];}m.seed=seed;return{...r,model:m};
 }
 return{modules,plain,snapshot,restore,measure,parameters,compare,recipes,recipe};
});
