"""Real pointer glissando, voice ownership and the public experiment API."""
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
def point(page,offset):
 b=page.locator(f'[data-note="{offset}"]');r=b.bounding_box();black='black-key' in b.get_attribute('class');return {'x':r['x']+r['width']/2,'y':r['y']+r['height']*(.45 if black else .82)}
def touch(cdp,kind,points):cdp.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':points})
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox'])
  for label,w,h in [('desktop',1280,960),('ipad',810,1080),('phone',390,844)]:
   context=browser.new_context(viewport={'width':w,'height':h},has_touch=True,accept_downloads=True);page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.add_init_script('''window.__osc=[];const AC=window.AudioContext;window.AudioContext=class extends AC{constructor(...args){super(...args);const create=this.createOscillator.bind(this);this.createOscillator=()=>{const o=create();o.__ended=false;o.addEventListener('ended',()=>o.__ended=true);__osc.push(o);return o;};}};''')
   page.goto(origin,wait_until='networkidle');page.evaluate('window.__canonical=x=>JSON.stringify(x,(k,v)=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a.localeCompare(b))):v)');check(label+': API documents five models and bounded actions',page.evaluate('EmergenceLab.describe().modules.length===5&&EmergenceLab.describe().limits.advance===600'))
   for module in ['life','boids','maps','wfc','harmonics']:
    result=page.evaluate('''module=>{const a=EmergenceLab.create({module,seed:'api-repeat'}),b=EmergenceLab.create({module,seed:'api-repeat'});EmergenceLab.load(a);const loaded=EmergenceLab.read();return {same:JSON.stringify(a.model)===JSON.stringify(b.model),roundTrip:__canonical(loaded.model)===__canonical(a.model),paused:!EmergenceLab.observe().running};}''',module)
    check(label+': '+module+' seeded API creation and UI loading agree',all(result.values()))
   check(label+': API custom rules keep birth survival death and displayed code aligned',page.evaluate("(()=>{const p=EmergenceLab.create({module:'life',rules:{birth:[2],survival:[]},cells:[[5,5],[6,5]]});EmergenceLab.load(p);return EmergenceLab.observe().measurement.rule==='B2/S'&&EmergenceLab.read().settings['death-2']===true&&EmergenceLab.read().settings['survival-2']===false;})()"))
   page.evaluate("EmergenceLab.load(EmergenceLab.create({module:'life',rules:{birth:[3],survival:[2,3]}}))")
   result=page.evaluate('''()=>{EmergenceLab.load(EmergenceLab.create({module:'life',seed:'blink',cells:[[20,20],[21,20],[22,20]]}));const a=EmergenceLab.read();const r=EmergenceLab.advance(2),b=EmergenceLab.read();const cmp={parameter:'survival2',value:0,steps:2};return {two:r.executed===2&&r.measurement.generation===2,recur:JSON.stringify(a.model.data.cells)===JSON.stringify(b.model.data.cells),contrast:JSON.stringify(EmergenceLab.compare(cmp))===JSON.stringify(EmergenceLab.compare(cmp)),untouched:JSON.stringify(b.model)===JSON.stringify(EmergenceLab.read().model)};}''')
   check(label+': API runs exact generations and repeatable frozen comparisons',all(result.values()))
   result=page.evaluate('''()=>{let caught=0;const before=JSON.stringify(EmergenceLab.read());for(const f of [()=>EmergenceLab.advance(601),()=>EmergenceLab.create({module:'life',settings:{unexpected:'no'}}),()=>EmergenceLab.create({module:'life',cells:[[64,0]]}),()=>EmergenceLab.create({module:'harmonics',settings:{'harmonic-x':'2.25'}}),()=>EmergenceLab.create({module:'wfc',settings:{'tile-size':'99999x99999'}}),()=>EmergenceLab.load({...EmergenceLab.read(),settings:{...EmergenceLab.read().settings,extra:'no'}})])try{f();}catch{caught++;}return caught===6&&JSON.stringify(EmergenceLab.read().model)===JSON.stringify(JSON.parse(before).model);}''')
   check(label+': invalid API requests are rejected before replacing the model',result)
   check(label+': ecology advances exactly one simulated second',page.evaluate("EmergenceLab.load(EmergenceLab.create({module:'boids',seed:'clock'}));Math.abs(EmergenceLab.advance(60).measurement.seconds-1)<1e-9"))
   check(label+': harmonic API phase uses exact fixed ticks',page.evaluate("EmergenceLab.load(EmergenceLab.create({module:'harmonics',seed:'clock'}));Math.abs(EmergenceLab.advance(60).measurement.seconds-1)<1e-9"))
   check(label+': world API walks a legal move and leaves choices explicit',page.evaluate("EmergenceLab.load(EmergenceLab.create({module:'maps',seed:'walk'}));const m=FieldKit.restore(EmergenceLab.read().model),next=m.pathTo(m.goal.x,m.goal.y,false)[0];EmergenceLab.walk([[next.x-m.player.x,next.y-m.player.y]]).executed===1"))
   page.evaluate("EmergenceLab.load(EmergenceLab.create({module:'life',seed:'brush',cells:[[1,1]]}))");page.locator('[data-life-tool=glider]').click();canvas=page.locator('#canvas');canvas.scroll_into_view_if_needed();r=canvas.bounding_box();page.touchscreen.tap(r['x']+r['width']/2,r['y']+r['height']/2)
   check(label+': glider brush adds five cells without clearing an existing cell',page.evaluate('EmergenceLab.read().model.data.cells.reduce((a,b)=>a+b,0)===6&&EmergenceLab.observe().measurement.generation===0'))
   page.evaluate("EmergenceLab.load(EmergenceLab.create({module:'life',cells:[]}))");page.locator('[data-life-tool=blinker]').click();page.locator('#brush-turn').select_option('1');canvas.scroll_into_view_if_needed();r=canvas.bounding_box();page.touchscreen.tap(r['x']+r['width']/2,r['y']+r['height']/2)
   check(label+': rotated blinker stamps one vertical line',page.evaluate('(()=>{const a=EmergenceLab.read().model.data.cells.flatMap((v,i)=>v?[i]:[]);return a.length===3&&new Set(a.map(i=>i%64)).size===1;})()'))
   page.locator('details.controls').evaluate('(e)=>e.open=true');before=page.evaluate('JSON.stringify(EmergenceLab.read().model)');page.locator('#life-palette').select_option('orchid');page.wait_for_timeout(50);check(label+': color changes preserve the underlying experiment',page.evaluate('JSON.stringify(EmergenceLab.read().model)')==before)
   page.locator('#field-tools').evaluate('(e)=>e.open=true')
   with page.expect_download() as d:page.locator('#experiment-save').click()
   saved=json.loads(d.value.path().read_text());page.evaluate('p=>EmergenceLab.load(p)',saved);check(label+': API accepts files exported by the touch UI',page.evaluate('EmergenceLab.read().settings["brush-turn"]')=='1')
   old=json.loads(json.dumps(saved));old['settings'].pop('brush-turn');old['settings'].pop('brush-size');page.evaluate('p=>EmergenceLab.load(p)',old);check(label+': older v1.5 files receive explicit brush defaults',page.evaluate('EmergenceLab.read().settings["brush-size"]')=='1')
   page.evaluate("EmergenceLab.load(EmergenceLab.create({module:'harmonics',seed:'keys',settings:{'instrument-mode':'keys'}}))");page.locator('#instrument-sound').click();page.locator('#keyboard-enlarge').click();page.wait_for_timeout(60)
   check(label+': enlarged keyboard is a contained accessible dialog',page.locator('#keyboard-deck').get_attribute('aria-modal')=='true' and page.evaluate('document.documentElement.scrollWidth<=innerWidth') and page.locator('#keyboard-mute').is_visible())
   cdp=context.new_cdp_session(page);start=point(page,0);touch(cdp,'touchStart',[dict(start,id=1)]);check(label+': pointer down immediately starts three real oscillators',page.evaluate('__osc.filter(o=>!o.__ended).length===3'))
   count=page.evaluate('__osc.length')
   for offset in [1,2,3,4,5,6,7,8,9,10,11,12,0,12,0]:
    touch(cdp,'touchMove',[dict(point(page,offset),id=1)])
    # CDP acknowledges touch input before Chromium delivers every pointer event.
    page.wait_for_function('(n)=>document.querySelector(`[data-note="${n}"]`).getAttribute("aria-pressed")==="true"',arg=offset)
    check(label+': slide selects note '+str(offset)+' at real key geometry',page.locator(f'[data-note="{offset}"]').get_attribute('aria-pressed')=='true' and page.locator('[data-note][aria-pressed=true]').count()==1)
   check(label+': fast slides reuse voices without accumulating or dropping notes',page.evaluate('__osc.length')==count and page.evaluate('__osc.filter(o=>!o.__ended).length===3'))
   touch(cdp,'touchEnd',[]);page.wait_for_timeout(350);check(label+': lift stops every held oscillator',page.evaluate('__osc.every(o=>o.__ended)'))
   a=point(page,0);b=point(page,4);touch(cdp,'touchStart',[dict(a,id=1),dict(b,id=2)]);page.wait_for_timeout(40);check(label+': two independent fingers play two chords',page.evaluate('__osc.filter(o=>!o.__ended).length===6'))
   touch(cdp,'touchMove',[dict(point(page,7),id=1),dict(b,id=2)]);page.wait_for_function('(n)=>document.querySelector(`[data-note="${n}"]`).getAttribute("aria-pressed")==="true"',arg=7);check(label+': one finger glides while another sustains',page.locator('[data-note="4"]').get_attribute('aria-pressed')=='true' and page.locator('[data-note="7"]').get_attribute('aria-pressed')=='true')
   touch(cdp,'touchEnd',[dict(point(page,7),id=1)]);page.wait_for_timeout(350);check(label+': partial release preserves the other finger',page.evaluate('__osc.filter(o=>!o.__ended).length===3') and page.locator('[data-note="4"]').get_attribute('aria-pressed')=='true')
   touch(cdp,'touchCancel',[]);page.wait_for_timeout(350);check(label+': touch cancellation clears sound and pressed keys',page.evaluate('__osc.every(o=>o.__ended)') and page.locator('[data-note][aria-pressed=true]').count()==0)
   touch(cdp,'touchStart',[dict(point(page,n),id=i+1) for i,n in enumerate([0,3,7,12])]);page.wait_for_timeout(30);check(label+': four fingers can hold twelve harmonic voices',page.evaluate('__osc.filter(o=>!o.__ended).length===12'));touch(cdp,'touchEnd',[]);page.wait_for_timeout(350)
   a=point(page,0);touch(cdp,'touchStart',[dict(a,id=1)]);touch(cdp,'touchMove',[{'x':5,'y':5,'id':1}]);page.wait_for_timeout(350);check(label+': sliding off the piano releases the note',page.evaluate('__osc.every(o=>o.__ended)'));touch(cdp,'touchMove',[dict(a,id=1)]);page.wait_for_function('(n)=>document.querySelector(`[data-note="${n}"]`).getAttribute("aria-pressed")==="true"',arg=0);touch(cdp,'touchEnd',[]);page.wait_for_timeout(350)
   page.locator('[data-key-volume]').fill('10');check(label+': enlarged volume stays synchronized with the lab',page.locator('#volume').input_value()=='10' and page.locator('#instrument-volume').input_value()=='10')
   page.locator('#key-theme').select_option('prism');page.locator('#instrument-voice').select_option('bell');touch(cdp,'touchStart',[dict(point(page,0),id=3)]);check(label+': glass voice uses real periodic-wave oscillators',page.evaluate('__osc.filter(o=>!o.__ended).every(o=>o.type==="custom")'))
   page.locator('#keyboard-mute').evaluate('(e)=>e.click()');touch(cdp,'touchMove',[dict(point(page,4),id=3)]);touch(cdp,'touchEnd',[]);page.wait_for_timeout(350);check(label+': emergency mute prevents a still-down finger restarting audio',page.evaluate('__osc.every(o=>o.__ended)') and page.locator('#instrument-sound').get_attribute('aria-pressed')=='false')
   page.keyboard.press('Escape');check(label+': Escape restores the normal keyboard and focus',page.locator('#keyboard-deck').get_attribute('aria-modal') is None and page.evaluate('document.activeElement.id==="keyboard-enlarge"'))
   if label=='ipad':page.locator('#keyboard-deck').scroll_into_view_if_needed();page.screenshot(path=str(OUT/'v16-ipad-piano.png'))
   check(label+': no JavaScript errors or page overflow',not errors and page.evaluate('document.documentElement.scrollWidth<=innerWidth'));context.close()
  context=browser.new_context();page=context.new_page();requests=[];page.on('request',lambda r:requests.append(r.url));page.goto(origin+'/standalone.html?view=instrument',wait_until='networkidle');context.set_offline(True);page.evaluate("EmergenceLab.load(EmergenceLab.create({module:'life',cells:[[5,5],[6,5],[7,5]]}))");check('offline standalone: API can create, advance and compare without runtime requests',page.evaluate('EmergenceLab.advance(2).measurement.living===3&&EmergenceLab.compare({parameter:"survival2",value:0,steps:2}).executedA===2') and len(requests)==1);browser.close()
except Exception as e:
 (OUT/'performance-api-failure.json').write_text(json.dumps({'passed':len(checks),'checks':checks,'failure':str(e)},indent=2));raise
finally:server.shutdown()
result={'passed':len(checks),'checks':checks,'scope':'Headless Chromium desktop/tablet/phone touch emulation with real Web Audio oscillators; not physical iPad/Safari or listening qualification.'};(OUT/'performance-api-qa.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
