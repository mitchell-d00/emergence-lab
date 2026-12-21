/* Local Web Audio performance capture · Mitchell D. McPhetridge · MIT. */
(function(root,factory){const lib=factory();if(typeof module==='object'&&module.exports)module.exports=lib;root.LabCapture=lib;})(globalThis,()=>{
 'use strict';
 const types=['audio/webm;codecs=opus','audio/mp4','audio/ogg;codecs=opus','audio/webm'];
 function supported(){return typeof globalThis.MediaRecorder==='function';}
 function extension(type){return type.includes('mp4')?'m4a':type.includes('ogg')?'ogg':'webm';}
 class Capture{
  constructor({onchange=()=>{},maxSeconds=600,maxBytes=20*1024*1024}={}){
   if(!Number.isFinite(maxSeconds)||maxSeconds<=0||!Number.isFinite(maxBytes)||maxBytes<=0)throw new Error('Positive recording limits required');
   this.onchange=onchange;this.maxSeconds=maxSeconds;this.maxBytes=maxBytes;this.run=null;this.clip=null;this.error=null;
  }
  read(){const r=this.run;return{schema:'emergence-audio-take-v1',available:supported(),state:r?(r.stopping?'stopping':'recording'):this.error?'failed':this.clip?'ready':supported()?'idle':'unavailable',elapsedSeconds:r?(performance.now()-r.wallStart)/1000:0,bytes:r?r.bytes:0,limits:{seconds:this.maxSeconds,bytes:this.maxBytes},error:this.error,clip:this.clip?{name:this.clip.name,type:this.clip.blob.type,bytes:this.clip.blob.size,durationSeconds:this.clip.durationSeconds,startedAt:this.clip.startedAt,reason:this.clip.reason,partial:this.clip.partial}:null};}
  emit(){this.onchange(this.read());}
  start(context,source){
   if(this.run)throw new Error('A recording is already running or finishing');
   if(!supported())throw new Error('Recording is unavailable in this browser');
   if(!context||context.state!=='running'||typeof context.createMediaStreamDestination!=='function'||!source?.connect)throw new Error('Enable lab sound before recording');
   let destination=null,recorder=null,r=null;
   try{
    destination=context.createMediaStreamDestination();const type=types.find(t=>MediaRecorder.isTypeSupported?.(t));recorder=new MediaRecorder(destination.stream,type?{mimeType:type,audioBitsPerSecond:128000}:undefined);
    r={recorder,destination,source,wallStart:performance.now(),startedAt:new Date().toISOString(),chunks:[],bytes:0,stopping:false,error:null,reason:'Stopped by user',finished:false,timer:null};
    recorder.addEventListener('dataavailable',event=>{if(r.finished||!event.data?.size)return;r.chunks.push(event.data);r.bytes+=event.data.size;if(r.bytes>=this.maxBytes)this.stop('Recording size limit reached');});
    recorder.addEventListener('error',event=>{r.error=event.error?.message||'The browser stopped the recording';this.stop('Browser recording error');});
    recorder.addEventListener('stop',()=>this.finish(r));
    source.connect(destination);this.error=null;this.run=r;recorder.start(1000);
    r.timer=setInterval(()=>{if(this.run!==r)return;if((performance.now()-r.wallStart)/1000>=this.maxSeconds)this.stop('Recording time limit reached');else this.emit();},500);
    this.emit();return this.read();
   }catch(error){
    if(r){r.finished=true;clearInterval(r.timer);}if(destination){try{source.disconnect(destination);}catch{}for(const t of destination.stream.getTracks())t.stop();}
    if(this.run===r)this.run=null;this.error=error.message||String(error);this.emit();throw error;
   }
  }
  stop(reason='Stopped by user'){
   const r=this.run;if(!r||r.stopping)return false;r.stopping=true;r.reason=reason;r.durationSeconds=Math.max(0,(performance.now()-r.wallStart)/1000);clearInterval(r.timer);
   try{if(r.recorder.state!=='inactive')r.recorder.stop();else this.finish(r);}catch(error){r.error=error.message||String(error);this.finish(r);}
   this.emit();return true;
  }
  finish(r){
   if(r.finished)return;r.finished=true;clearInterval(r.timer);try{r.source.disconnect(r.destination);}catch{}for(const t of r.destination.stream.getTracks())t.stop();
   const type=r.recorder.mimeType||r.chunks[0]?.type||'audio/webm',blob=new Blob(r.chunks,{type});
   if(blob.size&&(!r.error||!this.clip)){this.clip={blob,name:'emergence-life-'+r.startedAt.replace(/[:.]/g,'-')+'.'+extension(type),durationSeconds:r.durationSeconds??Math.max(0,(performance.now()-r.wallStart)/1000),startedAt:r.startedAt,reason:r.reason,partial:!!r.error};this.error=r.error;}
   else this.error=r.error||'No audio file was produced; the previous take is still available';
   if(this.run===r)this.run=null;this.emit();
  }
 }
 return{Capture,supported,extension};
});
