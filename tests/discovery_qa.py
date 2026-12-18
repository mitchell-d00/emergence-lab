"""Recipes, portable active experiments, local explanations and fixed-step contrasts."""
import functools,http.server,json,shutil,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'qa-output';OUT.mkdir(exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();origin='http://127.0.0.1:'+str(server.server_port);checks=[]
def check(name,value):
 assert value,name
 checks.append(name)
def package(page):
 page.locator('#field-tools').evaluate('(el)=>el.open=true')
 with page.expect_download() as d:page.locator('#experiment-save').click()
 return json.loads(d.value.path().read_text())
def upload(page,value):
 page.locator('#experiment-file').set_input_files({'name':'experiment.json','mimeType':'application/json','buffer':json.dumps(value).encode()})
def recipe(page,id):
 page.locator('#recipe-gallery').evaluate('(el)=>el.open=true');page.locator('[data-recipe="'+id+'"]').last.click()
def state_only(p):return {k:p[k] for k in ['model','settings','view']}
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox'])
  for label,w,h in [('desktop',1280,960),('ipad',889,1180),('phone',390,844)]:
   context=browser.new_context(viewport={'width':w,'height':h},has_touch=True,accept_downloads=True);page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(origin,wait_until='networkidle');check(label+': seven named recipes with local challenges',page.locator('.recipe-card').count()==7 and 'two-beat' in page.locator('#discovery-title').text_content());page.locator('#play').click();original=package(page)
   page.locator('#discovery-start').click();check(label+': discovery opens paused and can return to previous state',page.locator('#state-badge').text_content()=='Paused' and page.locator('#discovery-return').is_visible());page.locator('#step').click();page.locator('#step').click();page.wait_for_timeout(100);check(label+': measured blinker challenge completes after its return','Observed' in page.locator('#discovery-status').text_content())
   page.locator('#cause-panel').evaluate('(el)=>el.open=true');page.wait_for_timeout(350);check(label+': cellular event counts and chart explain the actual rule','B3/S23' in page.locator('#cause-summary').text_content() and page.locator('#trend-chart').is_visible() and 'births' in page.locator('#life-pulse').text_content());page.locator('#discovery-return').click();restored=package(page);check(label+': Return restores exact prior model settings and view',state_only(restored)==state_only(original))
   for id,module,key,value in [('blinker','life','survival2',0),('nursery','boids','growth',0),('watershed','maps','sight',3),('first-turn','wfc','pin',0),('octaves','harmonics','x',1.5)]:
    recipe(page,id)
    if module=='life':page.locator('#step').click()
    if module=='boids':
     page.locator('#scatter-food').evaluate('(el)=>{for(let p=el.parentElement;p;p=p.parentElement)if(p.tagName==="DETAILS")p.open=true;}');page.locator('#scatter-food').click()
    if module=='wfc':page.locator('#step').click()
    if module=='harmonics':page.locator('#harmonic-y').fill('3.5');page.locator('#harmonic-y').dispatch_event('input')
    before=package(page);check(label+': '+module+' package declares contents and omissions',before['module']==module and before['schema']=='emergence-experiment-v1' and len(before['omitted'])>=5)
    page.locator('#reset').click();upload(page,before);page.wait_for_function('document.querySelector("#notice").textContent.startsWith("Loaded ")');after=package(page);check(label+': '+module+' full active model and settings round-trip',state_only(after)==state_only(before) and page.locator('#sound').get_attribute('aria-pressed') in [None,'false'])
    bad=json.loads(json.dumps(before));bad['settings']['unexpected']='ignored?';upload(page,bad);page.wait_for_function('document.querySelector("#notice").textContent.startsWith("Experiment not loaded")');retained=package(page);check(label+': '+module+' invalid import leaves main experiment intact',state_only(retained)==state_only(before))
    page.locator('#bench-freeze').click();page.locator('#bench-parameter').select_option(key);page.locator('#bench-value').fill(str(value));page.locator('#bench-ticks').fill('12');page.locator('#bench-run').click();check(label+': '+module+' fixed-step comparison reports both outcomes',page.locator('#bench-results').is_visible() and 'Executed' in page.locator('#bench-result-summary').text_content() and page.locator('#bench-table tbody tr').count()>=4)
    with page.expect_download() as d:page.locator('#bench-export').click()
    report=json.loads(d.value.path().read_text());page.locator('#bench-run').click()
    with page.expect_download() as d:page.locator('#bench-export').click()
    check(label+': '+module+' repeated contrast is reproducible',json.loads(d.value.path().read_text())==report)
    untouched=package(page);check(label+': '+module+' comparisons do not alter the main model',state_only(untouched)==state_only(before));page.locator('#cause-panel').evaluate('(el)=>el.open=true');page.wait_for_timeout(350);check(label+': '+module+' cause panel is available without settings',len(page.locator('#cause-summary').text_content())>60)
    if module=='wfc':check(label+': trace explains actual neighbor reductions',page.locator('#change-list li').count()>0 and 'edge could not match' in page.locator('#change-list').text_content())
   # A deliberately impossible pair remains repairable; the user owns the pins.
   recipe(page,'broken-edge');check(label+': impossible recipe retains its two conflicting user pins',package(page)['model']['data']['pins']=={'7':9,'8':0} and page.locator('#state-badge').text_content()=='Contradiction');page.locator('#tile-clear-pins').click();check(label+': releasing bad pins recovers a legal workbench',page.locator('#state-badge').text_content()=='Paused')
   # Ordinary settings still collapse without concealing the game workbench.
   page.locator('details.controls').evaluate('(el)=>el.open=false');page.wait_for_timeout(100);check(label+': optional additions retain full-width collapsed-settings layout',page.locator('#tile-workbench').is_visible() and page.evaluate('document.querySelector(".stage").getBoundingClientRect().width>=document.querySelector("#experiment").getBoundingClientRect().width-2'))
   check(label+': touch layout has no page errors or horizontal overflow',not errors and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
   if label=='ipad':
    recipe(page,'blinker');page.locator('#field-tools').evaluate('(el)=>el.open=true');page.locator('#bench-freeze').click();page.locator('#bench-ticks').fill('2');page.locator('#bench-run').click();page.locator('#comparison').scroll_into_view_if_needed();page.screenshot(path=str(OUT/'v15-comparison-ipad.png'))
   context.close()
  # Offline edition carries recipes, state files and the comparison engine.
  context=browser.new_context(accept_downloads=True);page=context.new_page();page.goto(origin+'/standalone.html',wait_until='networkidle');context.set_offline(True);recipe(page,'octaves');portable=package(page);page.locator('#bench-freeze').click();page.locator('#bench-value').fill('1.5');page.locator('#bench-run').click();check('offline standalone: recipes, full saves and comparisons work without network',portable['module']=='harmonics' and page.locator('#bench-results').is_visible());context.close();browser.close()
except Exception as e:
 (OUT/('discovery-failure-'+str(len(list(OUT.glob('discovery-*failure*.json')))+1)+'.json')).write_text(json.dumps({'passed':len(checks),'checks':checks,'failure':str(e)},indent=2));raise
finally:server.shutdown()
result={'passed':len(checks),'checks':checks,'scope':'Headless Chromium with desktop, iPad-sized and phone-sized touch viewports. Physical iPad/Safari not tested.'};(OUT/'discovery-qa.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
