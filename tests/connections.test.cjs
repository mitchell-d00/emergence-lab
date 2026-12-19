'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),P=require('../connection-protocol.js');
const contracts=require('../connection-contracts.json'),request=(v,s)=>P.request(v,s,contracts);
const valid=(operation,args={})=>({protocol:P.PROTOCOL,session:'session',id:'request',operation,args});
test('only the declared bounded methods and exact request fields are accepted',()=>{
 assert.equal(request(valid('lab.compare',{seed:'sample',steps:4}),'session').args.steps,4);
 for(const operation of ['eval','chat','readPage','fetch','deleteCollection'])assert.throws(()=>request(valid(operation),'session'));
 for(const steps of [0,121,1.5,'4',NaN])assert.throws(()=>request(valid('lab.compare',{seed:'sample',steps}),'session'));
 assert.throws(()=>request({...valid('describe'),extra:true},'session'));
 assert.throws(()=>request(valid('lab.compare',{seed:'sample',steps:4,url:'https://example.org'}),'session'));
 assert.throws(()=>request(valid('describe'),'other-session'));
 assert.throws(()=>request(valid('ledger.query',{receiptId:'run',question:'x'.repeat(301)}),'session'));
});
test('integrity verification detects changed source, measurements and claimed status',async()=>{
 const body={schema:'nabu-run-v1',id:'run',status:'passed',request:{seed:'sample'},result:{living:5}};
 const sealed=await P.seal(body);assert(await P.verify(sealed));
 for(const patch of [{result:{living:6}},{status:'failed'},{request:{seed:'other'}}])assert.equal(await P.verify({...sealed,...patch}),false);
 assert.equal(await P.verify({schema:'other',digest:sealed.digest}),false);
 assert.equal(await P.digest({b:2,a:1}),await P.digest({a:1,b:2}));
 await assert.rejects(()=>P.digest({notJSON:NaN}));
 await assert.rejects(()=>P.digest({tooLarge:'x'.repeat(2000000)}));
});
test('manifest validation preserves a transport boundary and rejects unsafe entries',()=>{
 const fs=require('node:fs');const m=JSON.parse(fs.readFileSync('.well-known/nabu-project.json'));
 assert.equal(P.manifest(m).id,'emergence-lab');
 for(const patch of [{entry:'javascript:alert(1)'},{entry:'https://user:password@example.org'},{transport:'eval'},{operations:['eval']},{limits:{comparison_steps:-1}}])assert.throws(()=>P.manifest({...m,...patch}));
 const copy=P.manifest(m);delete copy.operations.describe;assert.equal(Object.keys(m.operations).length,5);
});
