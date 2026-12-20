const fs=require('fs'),assert=require('node:assert/strict'),old=require('./baseline-music.cjs'),now=require('../../../music.js');let cases=0;
for(const scale of Object.keys(old.scales))for(const pattern of ['columns','arpeggio','chord'])for(const generation of [0,1,17,100])for(let cell=0;cell<2560;cell+=7)for(let i=0;i<4;i++){
 const o={scale,pattern,generation,root:0,octave:3,span:3};assert.deepEqual(now.lifeChord(cell,i,o,'off'),[old.lifeMidi(cell,i,o)]);cases++;
}
for(const [k,v] of Object.entries(old.defaults.life))assert.deepEqual(now.defaults.life[k],v);
const record={baseline:'12585daf95d2566452490a6e84ddc09ea9ac699e',scope:'Pure musical mapping comparison, not calibrated listening.',unchangedLegacyDefaultSettings:true,identicalSingleMelodyCases:cases,passed:true};fs.writeFileSync(require('node:path').join(__dirname,'default-parity.json'),JSON.stringify(record,null,2)+'\n');console.log(record);
