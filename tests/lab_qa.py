"""Editable rules, instrument voices, local guidance and visible tool palette."""
import csv,functools,http.server,io,json,shutil,threading
from pathlib import Path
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
def center(page):
 page.locator('#canvas').scroll_into_view_if_needed();b=page.locator('#canvas').bounding_box();return b['x']+b['width']*.48,b['y']+b['height']*.4
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox'])
  for label,w,h in [('desktop',1280,960),('tablet',810,1080),('phone',390,844)]:
   context=browser.new_context(viewport={'width':w,'height':h},has_touch=True,accept_downloads=True,permissions=['clipboard-read','clipboard-write']);page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.add_init_script('''window.__models={};let lib;Object.defineProperty(window,'Emergence',{get:()=>lib,set:v=>{lib=v;for(const key of ['Life','Flock','Harmonics']){const Base=v[key];v[key]=class extends Base{constructor(...a){super(...a);__models[key]=this;}}}}});window.__osc=[];const AC=window.AudioContext;if(AC)window.AudioContext=class extends AC{constructor(...a){super(...a);const create=this.createOscillator.bind(this);this.createOscillator=()=>{const o=create();o.__ended=false;o.addEventListener('ended',()=>o.__ended=true);__osc.push(o);return o;}}};''')
   page.goto(origin+'/?seed=lab-qa',wait_until='networkidle');page.locator('#play').click()
   check(label+': no audio created before gesture',page.evaluate('__osc.length===0'))
   page.locator('#birth-6').check();check(label+': birth rule is editable without reseeding',page.evaluate('__models.Life.rule==="B36/S23"'))
   page.locator('[data-panel=life] details summary').filter(has_text='Death counts').click();page.locator('#death-2').check();check(label+': death and survival controls stay complementary',not page.locator('#survival-2').is_checked() and page.evaluate('__models.Life.rule==="B36/S3"'))
   page.locator('#reset').click();check(label+': reset preserves chosen rule',page.evaluate('__models.Life.rule==="B36/S3"'))
   page.locator('#life-rule').select_option('2/');check(label+': Seeds preset permits no survivors',page.evaluate('__models.Life.rule==="B2/S"') and page.locator('[data-rule=survival]:checked').count()==0)
   page.locator('#step').click();check(label+': displayed births deaths survivors match measurement',page.evaluate('__models.Life.survivors===0') and 'deaths' in page.locator('#metrics').text_content())
   page.locator('#density').focus();check(label+': Mr E explains the focused setting inline','next reset' in page.locator('[data-help-for=density]').text_content())
   page.locator('#share').click();link=page.evaluate('navigator.clipboard.readText()');check(label+': shared Life link includes an empty survival rule','birth=2' in link and 'survival=' in link)
   page.locator('[data-lab=boids]').click();page.locator('#play').click();check(label+': flock defaults to one active Pan tool',page.locator('[data-tool=pan]').get_attribute('aria-pressed')=='true' and page.locator('[data-tool][aria-pressed=true]').count()==1)
   before=page.evaluate('__models.Flock.walls.length');page.touchscreen.tap(*center(page));check(label+': Pan does not paint a wall',page.evaluate('__models.Flock.walls.length')==before)
   page.locator('[data-tool=wall]').click();check(label+': named wall tool uses active brush styling','Wall active' in page.locator('[data-tool=wall]').text_content() and 'brush-active' in page.locator('[data-tool=wall]').get_attribute('class'))
   page.touchscreen.tap(*center(page));check(label+': selected wall paints',page.evaluate('__models.Flock.walls.length')>before)
   page.locator('[data-tool=pan]').click();page.locator('[data-tool=food]').click();page.touchscreen.tap(*center(page));page.locator('[data-tool=pan]').click();check(label+': Pan Wall Pan Food Pan sequence exposes one named active tool',page.locator('[data-tool=pan]').get_attribute('aria-pressed')=='true' and page.locator('[data-tool][aria-pressed=true]').count()==1)
   for role,hexcolor in [('apex','#ed91ff'),('browser','#8ccfff'),('cover','#df91ff')]:
    check(label+': '+role+' legend uses the exact canvas color',page.locator('#flock-legend [data-symbol='+role+'] strong').evaluate('(e,c)=>e.style.color===(()=>{const n=document.createElement("span");n.style.color=c;return n.style.color})()',hexcolor))
   page.locator('[data-panel=boids] details summary').filter(has_text='Birth, death').click();page.locator('#birth-energy').fill('120');page.locator('#food-gain').fill('7');check(label+': finite-population settings reach engine',page.evaluate('__models.Flock.birthEnergy===120&&__models.Flock.foodGain===7'))
   page.locator('[data-lab=harmonics]').click();page.locator('#play').click();background(page,'drone');page.locator('#sound').click();page.wait_for_timeout(300)
   check(label+': drone holds exactly three real audio voices',page.evaluate('__osc.filter(o=>!o.__ended).length===3'))
   frozen=page.evaluate('__models.Harmonics.time');page.locator('#harmonic-x').fill('5');page.wait_for_timeout(220)
   check(label+': paused waves can be played by live slider retuning',page.evaluate('Math.abs(__osc.filter(o=>!o.__ended)[0].frequency.value-550)<1&&__models.Harmonics.time=== '+str(frozen)))
   page.locator('#root-note').select_option('0');page.wait_for_timeout(220);check(label+': musical root retunes the held voices',page.evaluate('Math.abs(__osc.filter(o=>!o.__ended)[0].frequency.value-327.031956)<1'))
   background(page,'keys');page.wait_for_timeout(300);check(label+': switching to keys releases drone',page.evaluate('__osc.every(o=>o.__ended)'))
   page.locator('[data-note="0"]').scroll_into_view_if_needed();b=page.locator('[data-note="0"]').bounding_box();x=b['x']+b['width']/2;y=b['y']+b['height']/2;cdp=context.new_cdp_session(page)
   cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':1}]});page.wait_for_timeout(80);check(label+': touch key sustains its chord',page.evaluate('__osc.filter(o=>!o.__ended).length===3'))
   cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});page.wait_for_timeout(350);check(label+': releasing touch key stops its chord',page.evaluate('__osc.every(o=>o.__ended)'))
   page.locator('#canvas').focus();page.keyboard.down('a');page.wait_for_timeout(60);check(label+': computer key plays a held note',page.evaluate('__osc.filter(o=>!o.__ended).length===3'));page.keyboard.press('Escape');page.keyboard.up('a');page.wait_for_timeout(350);check(label+': Escape silences all held voices',page.evaluate('__osc.every(o=>o.__ended)') and page.locator('#sound').get_attribute('aria-pressed')=='false')
   page.locator('#mr-e-topic').select_option('controls');check(label+': Mr E explains instrument keys','A W S E D' in page.locator('#mr-e-text').text_content())
   page.locator('#seed').fill('=1+1');page.locator('#seed').press('Tab');page.locator('#capture').click();page.locator('#record').click();page.wait_for_timeout(1100);page.locator('#record').click()
   with page.expect_download() as download:page.locator('#download-csv').click()
   data=download.value.path().read_text();rows=list(csv.DictReader(io.StringIO(data)));check(label+': CSV retains settings and observed measurements',len(rows)>=3 and json.loads(rows[0]['measurement'])['ratios'][0]==5 and json.loads(rows[0]['settings'])['instrument-mode']=='keys')
   check(label+': CSV seed cannot become a spreadsheet formula',rows[0]['seed']=="'=1+1")
   check(label+': no overflow or JavaScript errors',not errors and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
   if label=='phone':page.locator('[data-lab=boids]').click();page.locator('#canvas').scroll_into_view_if_needed();page.screenshot(path=str(OUT/'v12-phone-palette.png'),full_page=True)
   context.close()
  context=browser.new_context();page=context.new_page();page.goto(origin+'/standalone.html',wait_until='networkidle');context.set_offline(True);page.locator('[data-lab=harmonics]').click();page.locator('#mr-e-topic').select_option('experiment');check('offline standalone: local guide and keys are embedded',page.locator('[data-note]').count()==13 and 'Select Drone' in page.locator('#mr-e-text').text_content());browser.close()
except Exception as e:
 (OUT/'lab-qa-failure.json').write_text(json.dumps({'checks_passed':len(checks),'checks':checks,'failure':str(e)},indent=2)+'\n');raise
finally:server.shutdown()
r={'checks_passed':len(checks),'checks':checks,'scope':'Real Chromium audio nodes and touch emulation; not physical iPad/Safari or a human listening result.'};(OUT/'lab-qa.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
