/* Scoped Nabu adapter. Uses existing public APIs; no engine or proof-rule changes. */
'use strict';
(() => {
 const P=globalThis.NabuConnectionProtocol,$=id=>document.getElementById(id);
 const MPLPB_PATH='/Combined-MPLPB-A-closed-local-ledger-of-pages-that-answers-only-from-those-pages/';
 let pending=null,active=null,labPromise=null,ledgerPromise=null,saveDecision=null,sourceManifest=null;
 const runs=new Map(),saved=new Map();
 const say=s=>{$('status').textContent=s;};
 function stop(reason='Disconnected.'){if(active){active.port.postMessage({protocol:P.PROTOCOL,type:'disconnected',session:active.session,reason});active.port.close();active=null;}if(pending){pending.port.close();pending=null;}if(saveDecision)saveDecision(false);runs.clear();saved.clear();labPromise=null;ledgerPromise=null;$('lab-host').replaceChildren();$('ledger-host').replaceChildren();$('permission').hidden=true;$('connected').hidden=true;$('save-permission').hidden=true;say(reason);}
 function secureOrigin(origin){try{const u=new URL(origin);return u.protocol==='https:'||(u.protocol==='http:'&&['localhost','127.0.0.1'].includes(u.hostname));}catch{return false;}}
 async function manifest(){if(!sourceManifest){const r=await fetch('.well-known/nabu-project.json',{cache:'no-store'});if(!r.ok)throw Error('Capability manifest unavailable');sourceManifest=P.manifest(await r.json());}return sourceManifest;}
 async function verifyAssets(m){for(const [path,want] of Object.entries(m.assets)){const r=await fetch(path,{cache:'no-store'});if(!r.ok)throw Error('Runtime asset unavailable: '+path);const bytes=await r.arrayBuffer(),hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(x=>x.toString(16).padStart(2,'0')).join('');if(hash!==want)throw Error('Runtime asset changed: '+path);}}
 async function frame(host,path,name,apiName){
  let html=null;if(apiName==='EmergenceLab'){const m=await manifest(),r=await fetch('./standalone.html',{cache:'no-store'});if(!r.ok)throw Error('Portable lab unavailable');const raw=await r.arrayBuffer(),hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',raw))].map(x=>x.toString(16).padStart(2,'0')).join('');if(hash!==m.assets['standalone.html'])throw Error('Portable lab changed; refresh its registration');html=new TextDecoder().decode(raw);}
  return new Promise((resolve,reject)=>{const f=document.createElement('iframe');f.title=name;if(html===null)f.src=path;else f.srcdoc=html;$(host).append(f);let timer;const timeout=setTimeout(()=>{clearInterval(timer);f.remove();reject(Error(name+' startup timed out'));},90000);timer=setInterval(async()=>{try{const api=f.contentWindow[apiName];if(api){clearInterval(timer);if(apiName==='MPLPB'){const ready=await api.ready();if(!ready.ok)throw Error(ready.error);}clearTimeout(timeout);resolve(api);}}catch(e){clearInterval(timer);clearTimeout(timeout);f.remove();reject(e);}},150);});
 }
 function lab(){return labPromise||(labPromise=frame('lab-host','./index.html?lab=life','Emergence Lab engine','EmergenceLab').catch(e=>{labPromise=null;throw e;}));}
 function ledger(){return ledgerPromise||(ledgerPromise=frame('ledger-host',MPLPB_PATH,'MPLPB source checker','MPLPB').catch(e=>{ledgerPromise=null;throw e;}));}
 function native(r){if(!r?.ok)throw Error(r?.error||'Native operation failed');return r.data;}
 function show(data){$('result').hidden=false;$('result-summary').textContent=data.status||'Operation completed';$('result-details').textContent=JSON.stringify(data,null,2).slice(0,8000);}
 function approveSave(run){return new Promise(resolve=>{$('save-description').textContent='Save run '+run.id+' with seed “'+run.request.seed+'” and its reported results. This action creates a collection; running the experiment did not save it.';$('save-permission').hidden=false;$('save-permission').scrollIntoView({block:'nearest'});saveDecision=answer=>{saveDecision=null;$('save-permission').hidden=true;resolve(answer);};$('approve-save').onclick=()=>saveDecision?.(true);$('decline-save').onclick=()=>saveDecision?.(false);});}
 async function perform(operation,args,connection){
  if(operation==='describe')return {manifest:await manifest(),authority:'Bounded adapter only; saving requires a separate local click.',saved_collections_this_session:saved.size};
  if(operation==='lab.compare'){
   const api=await lab();if(active!==connection)throw Error('Connection ended');api.pause();
   const base=api.create({module:'life',seed:args.seed,rules:{birth:[3],survival:[2,3]},cells:[[21,19],[22,20],[20,21],[21,21],[22,21]]});
   const contrast=api.compare({base,parameter:'survival2',value:0,steps:args.steps});
   const result={executedA:contrast.executedA,executedB:contrast.executedB,unit:contrast.unit,measurementA:contrast.seriesA.at(-1),measurementB:contrast.seriesB.at(-1),comparison:contrast};
   const receipt=await P.seal({schema:'nabu-run-v1',id:crypto.randomUUID(),recorded_at:new Date().toISOString(),status:'passed',tool:'emergence-lab',application:api.describe().application,manifest:await manifest(),request:{...args,parameter:'survival2',value:0},base,result,scope:'Observed API return from this adapter. Digest checks retained bytes, not independent execution or scientific validity.'});
   if(active!==connection)throw Error('Connection ended');runs.set(receipt.id,receipt);show({status:'Experiment returned; not yet saved to MPLPB.',id:receipt.id,A:result.measurementA,B:result.measurementB});return receipt;
  }
  const run=runs.get(args.receiptId);if(!run||!await P.verify(run))throw Object.assign(Error('Unknown or changed run in this connection'),{notRun:true});
  if(operation==='ledger.retain'){
   if(saved.has(run.id))return {...saved.get(run.id),reused:true};
   if(!await approveSave(run))return {status:'not-run',reason:'Save declined; no collection created.'};
   if(active!==connection)throw Error('Connection ended');const api=await ledger();if(active!==connection)throw Error('Connection ended');
   const label='Nabu experiment '+run.id;
   const created=native(await api.createCollection(label)),corpus=created.corpus;
   if(typeof corpus!=='string')throw Error('Native engine returned no collection key');
   const row={status:'created',corpus,receiptId:run.id,title:label};saved.set(run.id,row);
   const A=run.result.measurementA,B=run.result.measurementB;
   const source='Name: '+label+'\n\nExperiment seed: '+run.request.seed+'\n\nReceipt digest: '+run.digest+'\n\nA living cells: '+A.living+'\n\nB living cells: '+B.living+'\n\nReported steps: '+run.request.steps+'\n\nScope: Locally supplied experiment output. Not an independently fetched or reproduced experiment.\n\nReceipt JSON: '+JSON.stringify(run);
   try{row.import=native(await api.importSource({corpus,title:label,url:new URL('connections.html#'+run.id,location.href).href,text:source}));row.status='saved';}
   catch(e){row.status='failed';row.error='Collection was created, but import failed: '+e.message;show(row);throw Object.assign(Error(row.error),{partialEffect:{...row,collection_created:true,source_imported:false}});}
   show(row);return {...row};
  }
  const entry=saved.get(run.id);if(!entry||entry.status!=='saved')throw Object.assign(Error('Save this run successfully before querying or exporting it'),{notRun:true});const api=await ledger();
  if(operation==='ledger.query'){const reply=native(await api.query(args.question,{corpus:entry.corpus,mode:'supported',effort:'standard'}));show({status:'Native Strict response; inspect support separately.',reader:reply.reader});return {receiptId:run.id,corpus:entry.corpus,result:reply};}
  if(operation==='ledger.export')return {receiptId:run.id,corpus:entry.corpus,backup:native(await api.exportCollection({corpus:entry.corpus}))};
  throw Error('Unknown operation');
 }
 async function handle(event,connection){
  const input=event.data,id=typeof input?.id==='string'?input.id:'invalid';
  const reply=(status,data,error)=>{if(active===connection)connection.port.postMessage({protocol:P.PROTOCOL,session:connection.session,id,status,...(data===undefined?{}:{data}),...(error?{error}:{} )});};
  try{P.request(input,connection.session,sourceManifest.operations);if(connection.busy)throw Error('Another operation is active');if(connection.ids.has(id))throw Error('Request ID already used');if(connection.ids.size>=50)throw Error('Session request budget exhausted');connection.ids.add(id);}
  catch(e){reply('not-run',undefined,e.message);return;}
  connection.busy=true;try{const data=await perform(input.operation,input.args,connection);reply(data?.status==='not-run'?'not-run':data?.status==='failed'?'failed':'passed',data);}
  catch(e){const status=e.notRun?'not-run':'failed';reply(status,e.partialEffect,e.message);show({status,operation:input.operation,error:e.message});}
  finally{connection.busy=false;}
 }
 addEventListener('message',event=>{const d=event.data;if(event.source!==parent||parent===window||!secureOrigin(event.origin)||!d||d.protocol!==P.PROTOCOL||d.type!=='connect'||typeof d.nonce!=='string'||d.nonce.length>80||event.ports.length!==1)return;if(active||pending){event.ports[0].close();return;}pending={port:event.ports[0],origin:event.origin,nonce:d.nonce};$('requester').textContent=event.origin;$('permission').hidden=false;say('Review the requesting page, then allow or decline.');});
 $('allow').onclick=async()=>{if(!pending)return;const request=pending;pending=null;$('permission').hidden=true;say('Checking the adapter manifest and deployed asset bytes…');try{const m=await manifest();if(m.status!=='declared')throw Error('Capability declaration is withdrawn or inactive');await verifyAssets(m);const connection={...request,session:crypto.randomUUID(),ids:new Set(),busy:false};active=connection;connection.port.onmessage=e=>handle(e,connection);connection.port.start();connection.port.postMessage({protocol:P.PROTOCOL,type:'connected',nonce:request.nonce,session:connection.session,manifest:m,manifest_digest:await P.digest(m)});$('connected').hidden=false;$('connection-note').textContent='Connected to '+connection.origin+'. Each experiment is bounded and silent; saving asks separately.';say('Connected. Choose an action in Nabu.');}catch(e){request.port.postMessage({protocol:P.PROTOCOL,type:'rejected',nonce:request.nonce,error:e.message});request.port.close();say('Connection not run: '+e.message);}};
 $('deny').onclick=()=>{if(pending){pending.port.postMessage({protocol:P.PROTOCOL,type:'rejected',nonce:pending.nonce,error:'Connection declined.'});pending.port.close();pending=null;}$('permission').hidden=true;say('Connection declined; no engine action ran.');};
 $('disconnect').onclick=()=>stop();addEventListener('pagehide',()=>stop('Connection closed.'));
})();
