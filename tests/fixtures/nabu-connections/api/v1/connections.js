/* Nabu browser connection client. MIT; Mitchell D. McPhetridge. */
'use strict';
(() => {
 const P=globalThis.NabuConnectionProtocol;
 let registry=null;
 const clone=v=>JSON.parse(P.canonical(v));
 async function ready(){if(!registry && typeof globalThis.Nabu?.connections==='function')registry=clone(globalThis.Nabu.connections());if(!registry && globalThis.NabuConnectionRegistry)registry=clone(globalThis.NabuConnectionRegistry);if(!registry){const r=await fetch('/api/v1/connections.json',{cache:'no-store'});if(!r.ok)throw Error('Connection registry unavailable');const value=await r.json();if(value.schema!=='nabu-connections-v1'||!Array.isArray(value.projects))throw Error('Unsupported registry');registry=value;}return clone(registry);}
 class Session{
  constructor(record,host){this.record=record;this.host=host;this.pending=new Map();this.channel=null;this.session=null;this.frame=null;this.closed=false;this.connected=false;}
  async open(){if(!(this.host instanceof HTMLElement))throw Error('Choose a visible tool panel');const entry=new URL(this.record.entry);if(entry.protocol!=='https:')throw Error('Published connections require HTTPS');
   this.frame=document.createElement('iframe');this.frame.title=this.record.name+' connection approval';this.frame.src=entry.href;this.host.replaceChildren(this.frame);
   return new Promise((resolve,reject)=>{const channel=new MessageChannel(),nonce=crypto.randomUUID();this.channel=channel.port1;let complete=false;
    const timeout=setTimeout(()=>fail('Connection approval timed out; no engine action was requested.'),120000);
    const fail=message=>{if(complete)return;complete=true;clearTimeout(timeout);this.close();reject(Error(message));};
    this.channel.onmessage=async event=>{const r=event.data;if(complete){this.receive(r);return;}if(!r||r.protocol!==P.PROTOCOL||r.nonce!==nonce)return;if(r.type==='rejected'){fail(r.error||'Connection declined');return;}if(r.type!=='connected')return;
     try{const manifest=P.manifest(r.manifest);if(manifest.status!=='declared')throw Error('This capability declaration is not active.');const digest=await P.digest(manifest);if(digest!==r.manifest_digest||digest!==this.record.manifest_digest)throw Error('Manifest differs from the owner-published registration. No operation was requested.');if(typeof r.session!=='string'||!r.session)throw Error('Missing adapter session');this.manifest=manifest;this.session=r.session;complete=true;this.connected=true;clearTimeout(timeout);resolve(this);}catch(e){fail(e.message);}};
    this.channel.start();this.frame.addEventListener('load',()=>{if(!complete)this.frame.contentWindow.postMessage({protocol:P.PROTOCOL,type:'connect',nonce},entry.origin,[channel.port2]);},{once:true});
   });
  }
  receive(r){if(this.closed)return;if(r?.protocol===P.PROTOCOL&&r.session===this.session&&r.type==='disconnected'){this.close();this.host.dispatchEvent(new CustomEvent('nabu-connection-closed'));return;}if(!r||r.protocol!==P.PROTOCOL||r.session!==this.session||!this.pending.has(r.id))return;const item=this.pending.get(r.id);this.pending.delete(r.id);clearTimeout(item.timer);if(!['passed','failed','not-run'].includes(r.status)){item.resolve({status:'not-established',error:'Unrecognized response; effect is not established.'});return;}item.resolve(clone(r));}
  async invoke(operation,args={}){if(this.closed||!this.connected)return {status:'not-run',error:'Connect and approve a session first.'};if(this.pending.size)return {status:'not-run',error:'Wait for the current operation.'};const id=crypto.randomUUID();let request;
   try{request={protocol:P.PROTOCOL,session:this.session,id,operation,args:clone(args)};P.request(request,this.session,this.manifest.operations);}catch(e){return {id,status:'not-run',error:e.message};}
   return new Promise(resolve=>{const timer=setTimeout(()=>{this.pending.delete(id);resolve({id,status:'not-established',error:'No response before the timeout. The operation may have executed; it was not retried.',may_have_executed:true});},120000);this.pending.set(id,{resolve,timer});this.channel.postMessage(request);});
  }
  close(){this.closed=true;this.connected=false;this.channel?.close();this.frame?.remove();for(const [id,item] of this.pending){clearTimeout(item.timer);item.resolve({id,status:'not-established',error:'Connection closed after request; effect is not established.',may_have_executed:true});}this.pending.clear();}
 }
 async function candidates(){try{const rows=JSON.parse(localStorage.getItem('nabu-connection-candidates-v1')||'[]');return Array.isArray(rows)?rows.filter(x=>x?.schema==='nabu-candidate-v1').slice(0,50):[];}catch{return [];}}
 async function announce(value){const manifest=P.manifest(value),id=await P.digest(manifest);const packet={schema:'nabu-candidate-v1',id,status:'proposed',publication:'device-local; not published in the shared registry',recorded_at:new Date().toISOString(),manifest};const rows=await candidates();if(!rows.some(x=>x.id===id)){if(rows.length>=50)throw Error('Local candidate limit reached; export or clear candidates first.');rows.push(packet);}let stored=true;try{localStorage.setItem('nabu-connection-candidates-v1',JSON.stringify(rows));}catch{stored=false;}return {...packet,stored};}
 globalThis.NabuConnections=Object.freeze({version:'1.0.0',ready,async find(query=''){const r=await ready(),q=String(query).toLowerCase();return r.projects.filter(x=>P.canonical(x).toLowerCase().includes(q));},async connect(id,host){const r=await ready(),record=r.projects.find(x=>x.id===id);if(!record||record.registration!=='owner-published'||!record.entry)throw Error('This project has no owner-published executable connection.');return new Session(record,host).open();},announce,candidates,clearCandidates(){localStorage.removeItem('nabu-connection-candidates-v1');},verifyReceipt:P.verify});
})();
