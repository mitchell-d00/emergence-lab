"""Cellular play ergonomics and real, local MediaRecorder audio-file export."""
import argparse,functools,http.server,json,os,shutil,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
INIT='''window.__contexts=[];window.__recorders=[];window.__micCalls=0;window.__NativeRecorder=window.MediaRecorder;const NativeContext=window.AudioContext;window.AudioContext=class extends NativeContext{constructor(...a){super(...a);__contexts.push(this);}};if(window.MediaRecorder){const Native=window.MediaRecorder;window.MediaRecorder=class extends Native{constructor(...a){super(...a);__recorders.push(this);}};}if(navigator.mediaDevices)navigator.mediaDevices.getUserMedia=()=>{__micCalls++;throw new Error('Microphone must never be requested');};'''

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--base');args=parser.parse_args();out=ROOT/'qa-output';out.mkdir(exist_ok=True);checks=[];errors=[];details={};failure=None;server=None
 class Quiet(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*a):pass
 if args.base:base=args.base.rstrip('/')+'/'
 else:
  server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();base='http://127.0.0.1:'+str(server.server_port)+'/'
 def check(name,passed):checks.append({'name':name,'passed':bool(passed)});print(name+': '+str(bool(passed)),flush=True);assert passed,name
 def setval(pg,id,v):pg.locator('#'+id).evaluate('(e,v)=>{if(e.type==="checkbox")e.checked=v;else e.value=String(v);e.dispatchEvent(new Event(e.tagName==="SELECT"||e.type==="checkbox"?"change":"input",{bubbles:true}));}',v)
 def snapshot(pg):return pg.evaluate('JSON.stringify(EmergenceLab.read().model)')
 def load_music(pg,settings={}):pg.evaluate('settings=>EmergenceLab.load(EmergenceLab.create({module:"life",seed:"recordable-blinker",cells:[[1,2],[2,2],[3,2]],settings:{"music-bpm":"120","music-length":"0.2","life-speed":"12",...settings}}))',settings)
 def decode(pg):return pg.evaluate('''async()=>{const data=await(await fetch(document.getElementById('life-record-player').src)).arrayBuffer(),ctx=new AudioContext();try{const b=await ctx.decodeAudioData(data);let sum=0,peak=0;for(let c=0;c<b.numberOfChannels;c++){const a=b.getChannelData(c);for(const x of a){sum+=x*x;peak=Math.max(peak,Math.abs(x));}}return{duration:b.duration,sampleRate:b.sampleRate,channels:b.numberOfChannels,rms:Math.sqrt(sum/(b.length*b.numberOfChannels)),peak};}finally{await ctx.close();}}''')
 def ready(pg):pg.wait_for_function('document.getElementById("life-record-status").textContent.startsWith("Take ready")',timeout=10000)
 try:
  with sync_playwright() as p:
   browser=p.chromium.launch(executable_path=os.environ.get('BROWSER_EXECUTABLE') or shutil.which('chromium'),args=['--no-sandbox'])
   for label,w,h in [('desktop',1280,960),('tablet',810,1080),('phone',390,844),('landscape',844,390)]:
    c=browser.new_context(viewport={'width':w,'height':h},has_touch=True,accept_downloads=True);pg=c.new_page();pg.add_init_script(INIT);pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(base+'?lab=life&view=play')
    check(label+': direct play view opens without audio or recording',pg.locator('#life-play-mixer').is_visible() and pg.evaluate('__contexts.length===0&&__recorders.length===0'))
    canvas=pg.locator('#canvas').bounding_box();pane=pg.locator('#life-orchestra').bounding_box()
    check(label+': canvas and mixer share the viewport',all(r and r['x']>=0 and r['y']>=0 and r['x']+r['width']<=w+1 and r['y']+r['height']<=h+1 for r in [canvas,pane]) and canvas['height']>=150)
    check(label+': no horizontal overflow',pg.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    check(label+': three large named switches are visible',all(pg.locator('#life-mix-'+k+'-switch').is_visible() and pg.locator('#life-mix-'+k+'-switch').bounding_box()['height']>=44 for k in ['birth','survival','death']))
    pg.locator('#life-mix-survival-switch').tap();check(label+': switch changes the real survivor setting',pg.locator('#event-survival').is_checked())
    pg.locator('#life-mix-birth-level').press('Home');pg.locator('#life-mix-birth-level').press('ArrowRight');check(label+': fader changes the original audio level',pg.locator('#life-birth-level').input_value()=='1')
    pg.select_option('#life-mix-death-garden','somber');check(label+': garden mirror changes the real garden',pg.locator('#life-death-garden').input_value()=='somber')
    check(label+': selected garden name remains readable',pg.locator('#life-mix-death-garden-name').inner_text()=='Somber garden')
    pg.locator('#life-play-tempo').press('End');check(label+': tempo fader changes the original musical clock',pg.locator('#music-bpm').input_value()=='180')
    setval(pg,'life-play-volume',20);pg.locator('#life-play-volume').press('ArrowRight');check(label+': volume fader changes the real master setting',pg.locator('#volume').input_value()=='21');setval(pg,'life-play-volume',20)
    check(label+': input changes preserve the modal focus boundary',pg.locator('#experiment').get_attribute('aria-modal')=='true')
    before=pg.locator('#canvas').bounding_box();pg.locator('#life-orchestra').evaluate('(e)=>e.scrollTop=e.scrollHeight');after=pg.locator('#canvas').bounding_box();check(label+': scrolling the mixer leaves the canvas in place',all(abs(before[k]-after[k])<1 for k in ['x','y','width','height']))
    # The sticky stop remains accessible even at the bottom of the mixer.
    stop=pg.locator('#life-sound-stop').bounding_box();check(label+': stop all sound stays on screen',stop and stop['y']>=0 and stop['y']+stop['height']<=h+1)
    pg.locator('#life-original').click();check(label+': original preset returns all optional parts to default',pg.locator('#event-birth').is_checked() and not pg.locator('#event-survival').is_checked() and pg.locator('#life-death-garden').input_value()=='main' and pg.locator('#life-birth-level').input_value()=='100' and not pg.locator('#life-beat').is_checked() and pg.locator('#music-bpm').input_value()=='90')
    check(label+': UI mirrors never become experiment settings',not any(k.startswith('life-mix-') or k in ['life-play-tempo','life-play-volume'] for k in pg.evaluate('Object.keys(EmergenceLab.read().settings)')))
    pg.locator('#life-orchestra').evaluate('(e)=>e.scrollTop=0');pg.screenshot(path=str(out/('cellular-play-'+label+'.png')));c.close()
   context=browser.new_context(viewport={'width':1280,'height':1000},accept_downloads=True);page=context.new_page();page.add_init_script(INIT);page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base+'?lab=life&view=play');load_music(page)
   setval(page,'life-birth-garden','glass');setval(page,'life-birth-counter','2');setval(page,'life-beat',True);setval(page,'music-scale','minor');setval(page,'volume',37);before=snapshot(page);page.locator('#life-original').click()
   check('original tinkling does not reset cells, rule, paused state or volume',snapshot(page)==before and not page.evaluate('EmergenceLab.observe().running') and page.locator('#volume').input_value()=='37' and page.locator('#music-scale').input_value()=='pentatonic' and page.locator('#life-birth-counter').input_value()=='off')
   page.locator('#play').click();page.locator('#sound').click();page.locator('#life-play-toggle').click();check('closing play view preserves sound and the running grid',page.locator('#sound').get_attribute('aria-pressed')=='true' and page.evaluate('EmergenceLab.observe().running') and not page.evaluate('document.body.classList.contains("life-play-view")'))
   page.locator('#life-play-open').click();check('play view reopens with a modal focus boundary',page.locator('#experiment').get_attribute('aria-modal')=='true' and page.evaluate('document.activeElement.id==="life-play-toggle"'))
   page.locator('#sound').click();page.locator('#life-recording>summary').click();page.locator('#life-record-start').click();page.wait_for_function('document.getElementById("life-record-status").textContent.startsWith("Recording ·")');page.wait_for_timeout(1250)
   check('record starts by gesture and captures without a microphone',page.evaluate('__recorders.length===1&&__micCalls===0') and page.locator('#sound').get_attribute('aria-pressed')=='true')
   page.locator('#life-original').click();check('original tinkling remains playable during recording',page.evaluate('EmergenceLab.observe().measurement.sonification.recording.state==="recording"'))
   page.locator('#life-play-toggle').click();check('closing the play layout does not interrupt a take',page.evaluate('EmergenceLab.observe().measurement.sonification.recording.state==="recording"'));page.locator('#life-play-open').click();page.locator('#life-record-stop').click();ready(page)
   first=page.evaluate('EmergenceLab.observe().measurement.sonification.recording.clip');details['firstTake']=first;details['decodedLoud']=decode(page)
   check('finished take decodes to real nonzero lab audio',details['decodedLoud']['duration']>.5 and details['decodedLoud']['rms']>1e-5 and first['bytes']>1000)
   with page.expect_download() as d:page.locator('#life-record-download').click()
   download=d.value;dest=out/download.suggested_filename;download.save_as(dest);details['download']={'name':dest.name,'bytes':dest.stat().st_size};check('downloaded audio bytes match the retained take',dest.stat().st_size==first['bytes'] and dest.suffix in ['.webm','.m4a','.ogg'])
   setval(page,'volume',0);page.wait_for_timeout(850);page.locator('#life-record-start').click();check('previous take stays downloadable while the next records',page.evaluate('EmergenceLab.observe().measurement.sonification.recording.clip.name')==first['name']);page.wait_for_timeout(850);page.locator('#life-record-stop').click();ready(page);details['decodedMuted']=decode(page)
   check('recording follows the master volume rather than an unmuted source',details['decodedMuted']['rms']<details['decodedLoud']['rms']/100)
   second=page.evaluate('EmergenceLab.observe().measurement.sonification.recording.clip');page.evaluate('()=>{window.MediaRecorder=class{static isTypeSupported(){return true;}constructor(){throw new Error("injected recorder start failure");}};}');page.locator('#life-record-start').click();page.wait_for_timeout(100)
   check('record-start failure preserves the previous take and reports the error',page.evaluate('EmergenceLab.observe().measurement.sonification.recording.clip.name')==second['name'] and 'injected recorder start failure' in page.locator('#life-record-status').inner_text() and page.locator('#life-record-download').is_enabled())
   page.evaluate('()=>{window.MediaRecorder=window.__NativeRecorder;}');setval(page,'volume',20);page.locator('#life-record-start').click();page.wait_for_timeout(450);page.locator('#life-sound-stop').click();ready(page)
   check('stop all sound finishes recording and pauses take playback',page.locator('#sound').get_attribute('aria-pressed')=='false' and page.locator('#life-record-player').evaluate('(e)=>e.paused') and page.evaluate('EmergenceLab.observe().measurement.sonification.recording.state==="ready"'))
   page.locator('#life-record-start').click();page.wait_for_timeout(450);page.keyboard.press('Escape');ready(page);check('Escape exits play, finishes recording and mutes audio',not page.evaluate('document.body.classList.contains("life-play-view")') and page.locator('#sound').get_attribute('aria-pressed')=='false')
   page.locator('#life-play-open').click();page.locator('#life-record-start').click();page.wait_for_timeout(450);page.evaluate('Object.defineProperty(document,"hidden",{configurable:true,get:()=>true});document.dispatchEvent(new Event("visibilitychange"))');ready(page);page.evaluate('Object.defineProperty(document,"hidden",{configurable:true,get:()=>false});document.dispatchEvent(new Event("visibilitychange"))');check('injected page-hide finishes the take without auto-restarting it',page.evaluate('EmergenceLab.observe().measurement.sonification.recording.state==="ready"'))
   page.locator('#life-record-start').click();page.wait_for_timeout(450);page.evaluate('EmergenceLab.load(EmergenceLab.create({module:"boids",seed:"switch-test"}))');page.wait_for_function('document.getElementById("life-record-status").textContent.startsWith("Take ready")');check('changing experiments finishes the take and closes the Life view',not page.evaluate('document.body.classList.contains("life-play-view")') and page.locator('#sound').get_attribute('aria-pressed')=='false')
   page.locator('[data-lab="life"]').click();check('returning to Life retains the most recent take in this tab',page.locator('#life-record-download').is_enabled());context.close()
   context=browser.new_context();page=context.new_page();page.add_init_script('window.MediaRecorder=undefined');page.goto(base+'?lab=life&view=play');page.locator('#life-recording>summary').click();check('unsupported recording has a clear message without breaking play',not page.locator('#life-record-start').is_enabled() and 'unavailable' in page.locator('#life-record-status').inner_text() and page.locator('#life-mix-birth-switch').is_enabled());context.close()
   context=browser.new_context();page=context.new_page();page.goto(base+'?lab=life&view=play');details['shortLimit']=page.evaluate('''async()=>{const ctx=new AudioContext();await ctx.resume();const osc=ctx.createOscillator(),gain=ctx.createGain();gain.gain.value=.03;osc.connect(gain);gain.connect(ctx.destination);osc.start();const take=new LabCapture.Capture({maxSeconds:.15});take.start(ctx,gain);await new Promise((resolve,reject)=>{let tries=0;const t=setInterval(()=>{if(take.read().state==='ready'){clearInterval(t);resolve();}else if(++tries>80){clearInterval(t);reject(new Error('Limit did not finish'));}},30);});const data=take.read();osc.stop();await ctx.close();return data;}''');check('a shortened real recorder time budget auto-finishes a valid take',details['shortLimit']['clip']['bytes']>0 and details['shortLimit']['clip']['reason']=='Recording time limit reached');context.close()
   context=browser.new_context();page=context.new_page();page.goto(base+'standalone.html?lab=life&view=play');check('portable single-file edition includes the same play and recorder surface',page.locator('#life-play-mixer').is_visible() and page.locator('#life-recording').is_visible() and page.evaluate('typeof LabCapture.Capture==="function"'));context.close();check('no uncaught page errors',not errors);browser.close()
 except Exception as exc:
  failure=str(exc)
  try:page.screenshot(path=str(out/'cellular-play-failure.png'));details['failureText']=page.locator('body').inner_text()[-6000:]
  except Exception:pass
  raise
 finally:
  if server:server.shutdown()
  (out/'cellular-play-qa.json').write_text(json.dumps({'base':base,'scope':'Actual Chromium MediaRecorder/Web Audio with decoded output, authored state/fault checks and emulated viewports. Not physical iOS/Safari or calibrated hearing.','checks':checks,'details':details,'errors':errors,'failure':failure},indent=2)+'\n')
 print('Passed',len(checks),'cellular play/recording checks.')
if __name__=='__main__':main()
