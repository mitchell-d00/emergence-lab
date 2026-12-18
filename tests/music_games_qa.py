"""Audio-clock metronome, self-playing lighted demos and local learning games."""
import functools,http.server,json,shutil,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'qa-output';OUT.mkdir(exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:'+str(server.server_port);checks=[]
def check(name,ok):
 assert ok,name
 checks.append(name)
def score_result(page):
 with page.expect_download() as d:page.locator('#practice-export').click()
 return json.loads(d.value.path().read_text())
def point(page,n,id=1):
 key=page.locator(f'[data-note="{n}"]');r=key.bounding_box();pt={'x':r['x']+r['width']/2,'y':r['y']+r['height']*(.4 if 'black-key' in key.get_attribute('class') else .82),'id':id}
 hit=page.evaluate('p=>({hit:document.elementFromPoint(p.x,p.y)?.closest("[data-note]")?.dataset.note,element:document.elementFromPoint(p.x,p.y)?.outerHTML.slice(0,120),header:document.querySelector(".keyboard-heading").getBoundingClientRect().bottom,sound:EmergenceLab.observe().measurement.sound_enabled})',pt)
 if hit.get('hit')!=str(n):
  page.screenshot(path=str(OUT/'game-pointer-miss.png'));raise RuntimeError(str({'note':n,'point':pt,'hit':hit}))
 return pt
def touch(cdp,kind,points):cdp.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':points})
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox'])
  for label,w,h in [('desktop',1280,960),('ipad',810,1080),('phone',390,844)]:
   context=browser.new_context(viewport={'width':w,'height':h},has_touch=True,accept_downloads=True);page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.add_init_script('''window.__osc=[];window.__peaks=[];const AC=window.AudioContext;window.AudioContext=class extends AC{constructor(...a){super(...a);window.__ctx=this;const make=this.createOscillator.bind(this),gain=this.createGain.bind(this);this.createOscillator=()=>{const o=make(),start=o.start.bind(o);o.__ended=false;o.addEventListener('ended',()=>o.__ended=true);o.start=(at)=>{o.__at=at??this.currentTime;return start(at);};__osc.push(o);return o;};this.createGain=()=>{const g=gain(),r=g.gain.linearRampToValueAtTime.bind(g.gain);g.gain.linearRampToValueAtTime=(v,t)=>{__peaks.push({v,t});return r(v,t);};return g;};}};''')
   page.goto(origin+'/?view=instrument',wait_until='networkidle');page.evaluate("EmergenceLab.load(EmergenceLab.create({module:'harmonics',seed:'teaching'}))");page.locator('#keyboard-enlarge').click();page.locator('.metronome-settings').evaluate('(e)=>e.open=true');page.locator('#pulse-bpm').fill('120');page.locator('#keyboard-sound').click();page.locator('[data-background=pulse]').check();page.wait_for_timeout(1600)
   times=page.evaluate('[...new Set(__osc.map(o=>o.__at))].sort((a,b)=>a-b)');check(label+': metronome schedules exact half-second intervals at120 BPM',len(times)>=3 and all(abs(times[i+1]-times[i]-.5)<1e-7 for i in range(len(times)-1)))
   check(label+': beat accents have a different scheduled amplitude',page.evaluate('__peaks.some(p=>Math.abs(p.v-.065)<1e-8)&&__peaks.some(p=>Math.abs(p.v-.04)<1e-8)'))
   check(label+': bouncing beat guide is visible while pulse runs',page.locator('#beat-guide').is_visible() and '120 BPM' in page.locator('#beat-count').text_content())
   page.evaluate("window.__tempoTaps=[];document.querySelector('#tap-tempo').addEventListener('click',()=>__tempoTaps.push(performance.now()),true)");page.locator('#tap-tempo').click();page.wait_for_timeout(500);page.locator('#tap-tempo').click();tempo=int(page.locator('#pulse-bpm').input_value());expected=page.evaluate('Math.max(30,Math.min(240,Math.round(60000/(__tempoTaps[1]-__tempoTaps[0]))))');check(label+': tap tempo converts the actual two tap times into BPM',abs(tempo-expected)<=1)
   page.locator('#keyboard-mute').click();page.locator('#pulse-bpm').fill('240');page.locator('#music-playground').evaluate('(e)=>e.open=true')
   check(label+': built-in lessons progress from first steps through advanced study',len(page.evaluate('EmergenceLab.lessons()'))==6 and any(s['difficulty'].startswith('Advanced') for s in page.evaluate('EmergenceLab.lessons()')))
   page.evaluate("EmergenceLab.addLesson({id:'software-demo',title:'Software demo control',source:'Automated three-note control',difficulty:'Test',beatsPerBar:4,events:[{notes:[0],beats:1},{notes:[2],beats:1},{notes:[4],beats:1}]})")
   page.locator('[data-lesson-song]').select_option('software-demo');page.locator('[data-lesson-mode]').select_option('listen');page.locator('[data-lesson-click]').uncheck();before=page.evaluate('__osc.length');page.locator('#lesson-start').click()
   for n in [0,2,4]:
    page.wait_for_function('(n)=>document.querySelector(`[data-note="${n}"]`).classList.contains("key-demo")&&__osc.some(o=>!o.__ended&&o.__at<=__ctx.currentTime&&Math.abs(o.frequency.value-220*2**(n/12))<.01)',arg=n)
    check(label+': demo plays note '+str(n)+' while its key lights',page.locator(f'[data-note="{n}"]').get_attribute('class').find('key-demo')>=0)
   page.wait_for_function('document.querySelector("#practice-status").textContent.includes("Demo complete")');report=score_result(page);check(label+': demo records three actual scheduled steps without grading the listener',len(report['scheduled'])==3 and all(r['played'] for r in report['scheduled']) and report['hits'] is None and report['audioOmissions']==0)
   page.locator('[data-lesson-song]').select_option('two-notes');page.locator('[data-lesson-mode]').select_option('follow');page.locator('#lesson-start').click();page.wait_for_function("document.querySelector('[data-note=\"0\"]').getBoundingClientRect().bottom<innerHeight");cdp=context.new_cdp_session(page);touch(cdp,'touchStart',[point(page,4)]);page.wait_for_function("document.querySelector('[data-note=\"4\"]').getAttribute('aria-pressed')==='true'");touch(cdp,'touchEnd',[]);check(label+': free-time mode waits after a wrong note',page.locator('[data-note="0"]').get_attribute('class').find('key-target')>=0)
   for n in [0,2,0,2,0,0,2,0]:touch(cdp,'touchStart',[point(page,n)]);touch(cdp,'touchEnd',[])
   page.wait_for_function('document.querySelector("#practice-status").textContent.includes("whole piece")');report=score_result(page);check(label+': following lighted keys completes the piece at the player pace',report['completed'] and report['hits']==8 and report['missed']==0 and report['extraAttempts']==1)
   page.evaluate("EmergenceLab.addLesson({id:'software-chord',title:'Chord control',source:'Automated chord control',beatsPerBar:3,events:[{notes:[],beats:.5},{notes:[0,4,7],beats:1},{notes:[],beats:.5},{notes:[2,5,9],beats:1}]})");page.locator('[data-lesson-song]').select_option('software-chord');page.locator('#lesson-start').click();touch(cdp,'touchStart',[point(page,0)]);check(label+': chord teaching waits for the remaining fingers',len(page.locator('[data-note].key-target').all())==3);touch(cdp,'touchStart',[point(page,0),point(page,4,2),point(page,7,3)]);touch(cdp,'touchEnd',[]);check(label+': a held chord advances to the next highlighted chord',page.locator('[data-note="2"]').get_attribute('class').find('key-target')>=0);touch(cdp,'touchStart',[point(page,2),point(page,5,2),point(page,9,3)]);touch(cdp,'touchEnd',[]);page.wait_for_function('document.querySelector("#practice-status").textContent.includes("whole piece")');check(label+': chord score completes without inventing timing grades',score_result(page)['hits']==2)
   page.locator('#pulse-bpm').fill('120');page.evaluate("EmergenceLab.addLesson({id:'software-timed',title:'Timed control',source:'Automated timing control',beatsPerBar:4,events:[{notes:[0],beats:1}]})");page.locator('[data-lesson-song]').select_option('software-timed');page.locator('[data-lesson-mode]').select_option('challenge');page.locator('[data-lesson-click]').check();start=page.evaluate('__osc.length');page.locator('#lesson-start').click();page.wait_for_function('(i)=>__osc.length>i',arg=start);page.evaluate('''(i)=>{const anchor=Math.min(...__osc.slice(i).map(o=>o.__at));setTimeout(()=>{const k=document.querySelector('[data-note="0"]');k.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));setTimeout(()=>k.dispatchEvent(new KeyboardEvent('keyup',{key:'Enter',bubbles:true})),40);},Math.max(0,(anchor+2.02-__ctx.currentTime)*1000));}''',start);page.wait_for_function('document.querySelector("#practice-status").textContent.includes("Timed piece finished")');report=score_result(page);check(label+': timed key challenge grades a software-clock note against the score',report['hits']==1 and report['missed']==0 and report['mode']=='challenge')
   page.locator('[data-lesson-click]').check();start=page.evaluate('__osc.length');page.locator('#rhythm-start').click();page.locator('#rhythm-tap').evaluate('(e)=>e.click()');page.wait_for_function('(i)=>__osc.length>i',arg=start)
   page.evaluate('''(i)=>{const future=__osc.slice(i).map(o=>o.__at),anchor=Math.min(...future),period=.5;for(let i=0;i<16;i++)setTimeout(()=>document.querySelector('#rhythm-tap').click(),Math.max(0,(anchor+(4+i)*period-__ctx.currentTime)*1000));}''',start)
   page.wait_for_function('document.querySelector("#practice-status").textContent.includes("Beat round finished")');report=score_result(page);check(label+': rhythm game matches software-clock positive controls and keeps the early extra tap',report['targets']==16 and report['hits']==16 and report['extraAttempts']>=1 and all(abs(v['offsetMs'])<226 for v in report['answers'].values()))
   page.locator('#rhythm-start').click();page.locator('#pulse-bpm').fill('180');check(label+': changing tempo stops a scored round instead of rewriting its timing basis','Tempo changed' in page.locator('#practice-status').text_content() and page.locator('#practice-stop').is_disabled());page.locator('#pulse-bpm').fill('240')
   try:page.evaluate("EmergenceLab.addLesson({id:'invalid',title:'Invalid',source:'Test',beatsPerBar:4,events:[{notes:[13],beats:1}]})");valid=False
   except Exception:valid=True
   check(label+': invalid custom scores are rejected before joining the lesson catalog',valid and not any(s['id']=='invalid' for s in page.evaluate('EmergenceLab.lessons()')))
   check(label+': all game UI stays on screen without page errors',not errors and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
   if label=='ipad':page.screenshot(path=str(OUT/'v17-music-games-ipad.png'))
   context.close()
  context=browser.new_context();page=context.new_page();requests=[];page.on('request',lambda q:requests.append(q.url));page.goto(origin+'/standalone.html?view=instrument',wait_until='networkidle');context.set_offline(True);page.locator('#music-playground').evaluate('(e)=>e.open=true');page.locator('[data-lesson-mode]').select_option('listen');page.locator('#lesson-start').click();page.wait_for_timeout(100);check('offline standalone: self-playing lessons and beat guide work without subresources',len(requests)==1 and page.locator('#practice-stop').is_enabled() and page.locator('#beat-guide').is_visible());page.locator('#practice-stop').click();browser.close()
except Exception as e:
 (OUT/'music-games-failure.json').write_text(json.dumps({'passed':len(checks),'checks':checks,'failure':str(e),'last_report':locals().get('report')},indent=2));raise
finally:server.shutdown()
result={'passed':len(checks),'checks':checks,'scope':'Automated Chromium keyboard/touch and software-generated timing controls, not measurements of human rhythm skill or physical device/audio-output latency.'};(OUT/'music-games-qa.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
