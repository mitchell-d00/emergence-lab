"""Actual Web Audio continuity, per-event voices and the combined art/keys view.

Instrumented sources and PCM are software observations, not calibrated hearing
or a physical iOS test. Input permission and stop/load boundaries remain real.
"""
from pathlib import Path
import argparse,functools,http.server,json,os,shutil,threading
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
INIT='''window.__osc=[];const Native=window.AudioContext;window.AudioContext=class extends Native{constructor(...a){super(...a);window.__ctx=this;}createGain(){const g=super.createGain();if(!window.__master)window.__master=g;return g;}createOscillator(){const o=super.createOscillator(),start=o.start.bind(o),stop=o.stop.bind(o);o.__stops=[];o.__ended=false;o.start=at=>{o.__start=at??this.currentTime;return start(at);};o.stop=at=>{o.__stops.push(at??this.currentTime);return stop(at);};o.addEventListener('ended',()=>o.__ended=true);__osc.push(o);return o;}};'''

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--base');args=parser.parse_args()
 out=ROOT/'qa-output';out.mkdir(exist_ok=True);checks=[];errors=[];server=None;failure=None
 class Quiet(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*a):pass
 if args.base:base=args.base.rstrip('/')+'/'
 else:
  server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();base='http://127.0.0.1:'+str(server.server_port)+'/'
 def check(label,value):
  checks.append({'name':label,'passed':bool(value)});print(label+': '+str(bool(value)),flush=True);assert value,label
 def value(page,id,v,event='input'):
  page.evaluate('([id,v,event])=>{const e=document.getElementById(id);if(e.type==="checkbox")e.checked=v;else e.value=String(v);e.dispatchEvent(new Event(event,{bubbles:true}));}',[id,v,event])
 def snapshot_stops(page):page.evaluate('window.__stopsBefore=__osc.map(o=>o.__stops.length)')
 def cancellations(page):return page.evaluate('__osc.filter((o,i)=>i<__stopsBefore.length&&o.__labAudible&&o.__stops.length>__stopsBefore[i]).length')
 def prepare(browser,w=1280,h=960):
  context=browser.new_context(viewport={'width':w,'height':h},has_touch=True);page=context.new_page();page.add_init_script(INIT);page.on('pageerror',lambda e:errors.append(str(e)));return context,page
 try:
  with sync_playwright() as p:
   browser=p.chromium.launch(executable_path=os.environ.get('BROWSER_EXECUTABLE') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
   context,page=prepare(browser);page.goto(base+'?lab=harmonics')
   check('all three linked volume controls offer 0–100 and start at 20',page.evaluate('[document.getElementById("volume"),document.getElementById("instrument-volume"),document.querySelector("[data-key-volume]")].every(e=>e.min==="0"&&e.max==="100"&&e.value==="20")'))
   check('opening the page does not create or enable audio',page.evaluate('!window.__ctx') and page.locator('#sound').get_attribute('aria-pressed')=='false')
   page.locator('[data-background="drone"]').check();page.locator('#instrument-sound').click()
   page.wait_for_function('__osc.filter(o=>o.__labAudible&&!o.__ended).length===3')
   value(page,'volume',100);page.wait_for_function('Math.abs(__master.gain.value-1)<.001')
   check('100% maps to unity master gain and synchronizes instrument/keyboard',page.evaluate('document.getElementById("instrument-volume").value==="100"&&document.querySelector("[data-key-volume]").value==="100"'))
   value(page,'instrument-volume',0);page.wait_for_function('__master.gain.value<.001');check('zero volume remains zero',page.locator('#volume').input_value()=='0')
   page.evaluate('const e=document.querySelector("[data-key-volume]");e.value="35";e.dispatchEvent(new Event("input",{bubbles:true}))')
   check('keyboard volume updates the same master control',page.locator('#volume').input_value()=='35' and page.locator('#instrument-volume').input_value()=='35')
   voices=page.evaluate('Object.keys(LabMusic.voices)')
   for voice in voices:
    snapshot_stops(page);page.select_option('#instrument-voice',voice);page.wait_for_timeout(60)
    check('changing to '+voice+' preserves held wave carriers',cancellations(page)==0 and page.locator('#sound').get_attribute('aria-pressed')=='true')
   page.evaluate('window.__analyser=__ctx.createAnalyser();__analyser.fftSize=2048;__master.connect(__analyser)');page.wait_for_timeout(100)
   check('enabled wave produces nonzero PCM',page.evaluate('(()=>{const a=new Float32Array(__analyser.fftSize);__analyser.getFloatTimeDomainData(a);return a.some(v=>Math.abs(v)>1e-6)})()'))
   page.select_option('#instrument-voice','sine');value(page,'pulse-bpm',30);value(page,'tone-release',2)
   page.locator('[data-background="pulse"]').check();page.wait_for_timeout(150);snapshot_stops(page);value(page,'pulse-bpm',60)
   check('tempo changes preserve sounding pulse and wave envelopes',cancellations(page)==0)
   page.evaluate('window.__dragStart=__osc.length')
   page.evaluate('async()=>{for(let i=0;i<45;i++){const e=document.getElementById("pulse-bpm");e.value=String(100+i%20);e.dispatchEvent(new Event("input",{bubbles:true}));await new Promise(r=>setTimeout(r,25));}}')
   check('tempo dragging does not repeatedly cancel future notes before onset',page.evaluate('__osc.slice(__dragStart).filter(o=>o.__labAudible&&o.__start<__ctx.currentTime&&Math.min(...o.__stops)-o.__start>.02).length>=3'))
   page.locator('#all-sound-off').click();page.wait_for_timeout(100);check('emergency stop still disables audio and ends every source',page.locator('#sound').get_attribute('aria-pressed')=='false' and page.evaluate('__osc.every(o=>o.__ended)'))
   page.locator('.music-playground').evaluate('(el)=>el.open=true');page.locator('#rhythm-start').click();value(page,'pulse-bpm',130)
   check('changing tempo after a muted-start practice preserves the metronome',page.locator('#sound').get_attribute('aria-pressed')=='true' and page.locator('[data-background="pulse"]').is_checked() and page.locator('#practice-stop').is_disabled())
   page.locator('#keyboard-mute').click();page.locator('#keyboard-enlarge').click()
   for preset in page.locator('#tone-presets button').all():
    preset.click();check('muted preset '+preset.inner_text()+' stays muted',page.locator('#sound').get_attribute('aria-pressed')=='false')
   page.evaluate('EmergenceLab.load(EmergenceLab.create({module:"life",seed:"event-orchestra",cells:[[1,2],[2,2],[3,2]],settings:{"event-birth":true,"event-survival":true,"event-death":true,"music-notes":"3","music-bpm":"120","music-division":"1","music-length":".2","life-birth-voice":"sine","life-survival-voice":"triangle","life-death-voice":"reed"}}))')
   check('loading an experiment remains paused and silent',page.locator('#sound').get_attribute('aria-pressed')=='false' and not page.evaluate('EmergenceLab.observe().running'))
   page.evaluate('window.__lifeStart=__osc.length');page.locator('#play').click();page.locator('#sound').click();page.wait_for_timeout(900)
   check('births survivors and deaths produce their independently selected voices',page.evaluate('["sine","triangle","custom"].every(t=>__osc.slice(__lifeStart).some(o=>o.__labAudible&&o.type===t))'))
   value(page,'music-length',1.8);page.wait_for_timeout(600);snapshot_stops(page);value(page,'music-bpm',110)
   check('cell tempo changes do not cut existing notes',cancellations(page)==0)
   snapshot_stops(page);page.locator('[data-sound-preset="life-bright"]').click()
   check('garden selection preserves tails and selected event switches',cancellations(page)==0 and page.locator('#event-survival').is_checked())
   check('individual event voices survive shared garden changes',page.evaluate('["birth","survival","death"].map(k=>document.getElementById("life-"+k+"-voice").value).join(",")==="sine,triangle,reed"'))
   for k in ['birth','survival','death']:value(page,'life-'+k+'-level',0)
   page.evaluate('window.__mutedEventCount=__osc.filter(o=>o.__labAudible).length');page.wait_for_timeout(800)
   check('zero event levels stop new event notes without muting the whole engine',page.evaluate('__osc.filter(o=>o.__labAudible).length===__mutedEventCount') and page.locator('#sound').get_attribute('aria-pressed')=='true')
   for k in ['birth','survival','death']:value(page,'life-'+k+'-level',100)
   page.locator('#play').click();model=page.evaluate('JSON.stringify(EmergenceLab.read().model)')
   for preset in page.locator('#life-sound-presets button').all():preset.click();check('garden '+preset.inner_text()+' retains the paused cell model',page.evaluate('JSON.stringify(EmergenceLab.read().model)')==model)
   value(page,'life-death-level',37);packet=page.evaluate('EmergenceLab.read()');page.evaluate('p=>EmergenceLab.load(p)',packet)
   check('event voice/level settings round-trip in experiment files',page.locator('#life-death-voice').input_value()=='reed' and page.locator('#life-death-level').input_value()=='37')
   old=page.evaluate('EmergenceLab.read()');old['settings']={k:v for k,v in old['settings'].items() if not any(k.startswith('life-'+a+'-') for a in ['birth','survival','death'])};page.evaluate('p=>EmergenceLab.load(p)',old)
   check('older experiment files inherit the main voice for new parts',all(page.locator('#life-'+k+'-voice').input_value()=='main' for k in ['birth','survival','death']))
   value(page,'waveform','sine','change');value(page,'life-survival-voice','purr','change');value(page,'event-birth',False,'change');value(page,'event-survival',True,'change');value(page,'event-death',False,'change');page.evaluate('window.__purrEventStart=__osc.length');page.locator('#play').click();page.locator('#sound').click()
   page.wait_for_function('__osc.slice(__purrEventStart).some(o=>!o.__labAudible&&o.frequency.value===25)')
   check('an individual purr voice creates modulation with a non-purr main voice',page.locator('#waveform').input_value()=='sine' and page.locator('#life-survival-voice').input_value()=='purr')
   context.close()
   for label,w,h in [('desktop',1280,960),('tablet',810,1080),('phone',390,844),('landscape',844,390)]:
    context,page=prepare(browser,w,h);page.goto(base+'?lab=harmonics&view=performance');page.wait_for_timeout(150)
    canvas=page.locator('#canvas').bounding_box();keys=page.locator('#piano').bounding_box()
    check(label+': sculpture and playable keys fit together',all(r and r['x']>=0 and r['y']>=0 and r['x']+r['width']<=w+1 and r['y']+r['height']<=h+1 for r in [canvas,keys]) and (label!='phone' or canvas['height']>=160))
    check(label+': combined view has no horizontal page overflow',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    page.locator('#keyboard-sound').click();page.locator('[data-performance-background="drone"]' if page.locator('[data-performance-background="drone"]').is_visible() else '[data-background="drone"]').check();page.wait_for_timeout(100)
    page.locator('#performance-pause').click();before=page.evaluate('EmergenceLab.observe().measurement.tone_seed');image=page.locator('#canvas').screenshot();value(page,'sculpture-x',4.5);page.wait_for_timeout(120)
    check(label+': art slider updates model tones and visible sculpture while wave plays',page.locator('#harmonic-x').input_value()=='4.5' and page.evaluate('EmergenceLab.observe().measurement.tone_seed')!=before and page.locator('#canvas').screenshot()!=image and page.evaluate('__osc.some(o=>o.__labAudible&&!o.__ended)'))
    page.select_option('#sculpture-voice','triangle');check(label+': the art-side voice selection reaches the shared instrument',page.locator('#sculpture-voice').input_value()=='triangle' and page.locator('#instrument-voice').input_value()=='triangle')
    page.select_option('#frequency-mode','hz');value(page,'sculpture-x',300);check(label+': direct-Hz mode uses the same live axis slider',page.locator('#tone-x-hz').input_value()=='300' and page.locator('#sculpture-x').get_attribute('max')=='4000')
    value(page,'sculpture-volume',100);page.wait_for_function('Math.abs(__master.gain.value-1)<.001');check(label+': art volume reaches the same 100% gain',page.locator('#volume').input_value()=='100')
    if label in ['tablet','phone']:
     page.locator('#instrument-panel').evaluate('(el)=>el.scrollTop=0');cdp=context.new_cdp_session(page)
     def point(offset):
      key=page.locator('[data-note="'+str(offset)+'"]');r=key.bounding_box();return {'x':r['x']+r['width']/2,'y':r['y']+r['height']*(.4 if 'black-key' in key.get_attribute('class') else .82),'id':1}
     cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[point(0)]});value(page,'sculpture-y',420)
     check(label+': a held touch chord survives live art-slider changes',page.locator('[data-note="0"]').get_attribute('aria-pressed')=='true' and page.evaluate('__osc.filter(o=>o.__labAudible&&!o.__ended&&!o.__labReleased).length>=6'))
     cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[point(4)]})
     check(label+': touch glissando updates the visible sculpture note',page.locator('[data-note="4"]').get_attribute('aria-pressed')=='true')
     cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    page.locator('#performance-close' if page.locator('#performance-close').is_visible() else '#performance-key-toggle').click();check(label+': closing the combined view keeps sound enabled',page.locator('#sound').get_attribute('aria-pressed')=='true' and page.evaluate('!document.body.classList.contains("performance-view")'))
    page.locator('#performance-toggle').click();page.screenshot(path=str(out/('art-keys-'+label+'.png')));page.keyboard.press('Escape');page.wait_for_timeout(80)
    check(label+': Escape exits and stops sound',not page.evaluate('document.body.classList.contains("performance-view")') and page.locator('#sound').get_attribute('aria-pressed')=='false')
    context.close()
   context,page=prepare(browser);page.goto(base+'standalone.html?lab=harmonics&view=performance');check('single-file edition includes the combined controls',page.locator('#sculpture-volume').get_attribute('max')=='100' and page.locator('#performance-close').is_visible());context.close()
   check('no browser script errors',not errors);browser.close()
 except Exception as error:
  failure=str(error);raise
 finally:
  if server:server.shutdown()
  (out/'audio-continuity-qa.json').write_text(json.dumps({'scope':'Authored headless Chromium/Web Audio and emulated viewport checks; not calibrated audio, listening judgment or physical-device certification.','base':base,'checks':checks,'errors':errors,'failure':failure},indent=2)+'\n')
 print('Passed',len(checks),'audio and combined-view checks.')

if __name__=='__main__':main()
