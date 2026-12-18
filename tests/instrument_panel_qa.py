"""The instrument remains playable outside closed laboratory settings."""
import functools,http.server,json,shutil,threading
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'qa-output';OUT.mkdir(exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:'+str(server.server_port);checks=[]
def background(page,value):
 page.locator('[data-background=drone]').set_checked(value in ['drone','both'])
 page.locator('[data-background=pulse]').set_checked(value in ['pulse','both'])
def check(name,value):
 assert value,name
 checks.append(name)
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox'])
  for label,width,height in [('desktop',1280,960),('ipad',810,1080),('phone',390,844)]:
   context=browser.new_context(viewport={'width':width,'height':height},has_touch=True);page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.add_init_script('''window.__osc=[];const AC=window.AudioContext;if(AC)window.AudioContext=class extends AC{constructor(...a){super(...a);const create=this.createOscillator.bind(this);this.createOscillator=()=>{const o=create();o.__ended=false;o.addEventListener('ended',()=>o.__ended=true);__osc.push(o);return o;}}};''')
   page.goto(origin+'/?lab=harmonics',wait_until='networkidle');page.locator('#play').click();page.locator('details.controls>summary').click()
   check(label+': instrument has no collapsible-control ancestor',page.locator('#instrument-panel').evaluate('e=>!e.closest("details")'))
   check(label+': keys and ratios stay visible with settings shut',page.locator('#piano').is_visible() and page.locator('#harmonic-x').is_visible() and not page.locator('#harmonic-band').is_visible())
   check(label+': sound volume and stop are independent controls',all(page.locator('#'+n).is_visible() for n in ['instrument-sound','instrument-volume','all-sound-off']))
   background(page,'drone');page.locator('#instrument-sound').click();page.wait_for_timeout(300)
   check(label+': panel button starts a real three-voice drone',page.evaluate('__osc.filter(o=>!o.__ended).length===3') and page.locator('#sound').get_attribute('aria-pressed')=='true')
   page.locator('#harmonic-x').fill('5');page.wait_for_timeout(200);check(label+': visible fader retunes held audio',page.evaluate('Math.abs(__osc.filter(o=>!o.__ended)[0].frequency.value-550)<1'))
   page.locator('#instrument-volume').fill('12');check(label+': instrument and lab volumes remain synchronized',page.locator('#volume').input_value()=='12' and page.locator('#volume-value').text_content()=='12%')
   background(page,'keys');page.wait_for_timeout(300);key=page.locator('[data-note="0"]');key.scroll_into_view_if_needed();b=key.bounding_box();x=b['x']+b['width']/2;y=b['y']+b['height']/2;cdp=context.new_cdp_session(page)
   cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':1}]});page.wait_for_timeout(60);check(label+': touch key plays with lab settings closed',page.evaluate('__osc.filter(o=>!o.__ended).length===3'))
   cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});page.wait_for_timeout(350);check(label+': touch release stops the chord',page.evaluate('__osc.every(o=>o.__ended)'))
   page.locator('#all-sound-off').click();check(label+': mute labels synchronize',page.locator('#instrument-sound').get_attribute('aria-pressed')=='false' and page.locator('#sound').get_attribute('aria-pressed')=='false')
   check(label+': performance stays compact until tips are requested',page.locator('#instrument-panel .setting-help').count()==0);
   check(label+': separate panel layout has no horizontal overflow',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
   if label=='ipad':page.locator('#instrument-panel').scroll_into_view_if_needed();page.screenshot(path=str(OUT/'v13-ipad-instrument-panel.png'),full_page=True)
   page.locator('#root-note').select_option('0');page.locator('#root-octave').fill('3');page.locator('#instrument-view').click();page.wait_for_url('**view=instrument**');check(label+': direct play view opens the instrument',page.locator('#instrument-panel').is_visible() and not page.locator('.tabs').is_visible() and 'Harmonic Instrument' in page.title())
   check(label+': play view carries the selected musical key',page.locator('#root-note').input_value()=='0' and page.locator('#root-octave').input_value()=='3');
   check(label+': play view has no automatic sound',page.locator('#instrument-sound').get_attribute('aria-pressed')=='false' and page.evaluate('__osc.length===0'))
   check(label+': direct play view is touch-sized and contained',page.locator('[data-note="0"]').bounding_box()['height']>=44 and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
   background(page,'drone');page.locator('#instrument-sound').click();page.wait_for_timeout(80);check(label+': play view carries the selected ratios',page.locator('#harmonic-x').input_value()=='5');
   check(label+': direct play view starts sound by gesture',page.evaluate('__osc.filter(o=>!o.__ended).length===3'))
   page.locator('#all-sound-off').click();
   if label=='ipad':page.locator('#instrument-panel').scroll_into_view_if_needed();page.screenshot(path=str(OUT/'v13-ipad-play-view.png'),full_page=True)
   page.locator('#back-to-lab').click();page.wait_for_url(lambda url:parse_qs(urlsplit(url).query).get('lab')==['harmonics'] and 'view' not in parse_qs(urlsplit(url).query) and urlsplit(url).fragment=='experiment');check(label+': back link restores all five experiments',page.locator('.tabs').is_visible() and page.locator('[data-lab]').count()==5)
   page.locator('[data-lab=life]').click();check(label+': instrument hides for other experiments',not page.locator('#instrument-panel').is_visible());check(label+': no JavaScript errors',not errors);context.close()
  context=browser.new_context();page=context.new_page();requests=[];page.on('request',lambda r:requests.append(r.url));page.goto(origin+'/standalone.html?view=instrument',wait_until='networkidle');context.set_offline(True)
  check('offline standalone: direct instrument view opens',page.locator('#instrument-panel').is_visible() and page.locator('[data-note]').count()==13)
  background(page,'drone');page.locator('#instrument-sound').click();check('offline standalone: sound works without subresources',page.locator('#instrument-sound').get_attribute('aria-pressed')=='true' and len(requests)==1);browser.close()
except Exception as e:
 (OUT/'instrument-panel-qa-failure.json').write_text(json.dumps({'checks_passed':len(checks),'checks':checks,'failure':str(e)},indent=2)+'\n');raise
finally:server.shutdown()
r={'checks_passed':len(checks),'checks':checks,'scope':'Headless Chromium desktop and touch emulation; actual oscillators, not physical iPad/Safari or new listening qualification.'};(OUT/'instrument-panel-qa.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
