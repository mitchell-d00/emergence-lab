"""v1.1 controls exercised through the real UI; engine wrappers observe state only."""
import functools,http.server,json,os,shutil,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'qa-output';OUT.mkdir(exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin='http://127.0.0.1:'+str(server.server_port);checks=[]
def check(name,value):
 assert value,name
 checks.append(name)

def center(page):
 page.locator('#canvas').scroll_into_view_if_needed();b=page.locator('#canvas').bounding_box();return b['x']+b['width']*.5,b['y']+b['height']*.45

def cell(page,p):
 page.locator('#canvas').scroll_into_view_if_needed()
 return page.evaluate('''p=>{const b=document.querySelector('#canvas').getBoundingClientRect(),m=__models.World,s=Math.min((b.width-24)/(m.w*16),(b.height-24)/(m.h*16));return [b.x+(b.width-m.w*16*s)/2+(p.x*16+8)*s,b.y+(b.height-m.h*16*s)/2+(p.y*16+8)*s]}''',p)

try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox'])
  for label,width,height in [('desktop',1280,960),('tablet-touch',810,1080),('phone-touch',390,844)]:
   context=browser.new_context(viewport={'width':width,'height':height},has_touch=True)
   page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.add_init_script('''window.__models={};let library;Object.defineProperty(window,'Emergence',{get:()=>library,set:v=>{library=v;for(const name of ['World','Flock','Harmonics','Life']){const Base=v[name];v[name]=class extends Base{constructor(...a){super(...a);__models[name]=this;}}}}});''')
   page.goto(origin+'/?seed=expansion-qa',wait_until='networkidle');page.locator('#play').click()
   check(label+': all five experiments have clear descriptions',page.locator('[data-lab]').count()==5 and len(page.locator('#experiment-description').text_content())>80)
   life_before=page.evaluate('({generation:__models.Life.generation,cells:Array.from(__models.Life.cells)})');before=page.locator('#canvas').screenshot();page.locator('#life-palette').select_option('candy');page.wait_for_timeout(60)
   check(label+': palette recolors paused Life cells',before!=page.locator('#canvas').screenshot())
   page.locator('#life-color').select_option('pitch');page.locator('#life-grid').check();page.locator('#life-glow').uncheck();page.locator('#music-scale').select_option('minor');page.locator('#waveform').select_option('triangle')
   check(label+': presentation changes preserve cell generation',page.evaluate('({generation:__models.Life.generation,cells:Array.from(__models.Life.cells)})')==life_before)
   page.locator('[data-lab=boids]').click();page.locator('#play').click()
   page.locator('#environment').select_option('wetland');check(label+': habitat presets change physical zones',page.evaluate('__models.Flock.zones.some(z=>z.type==="water")&&__models.Flock.walls.length>0'))
   for tool,condition in [('apex','__models.Flock.predators.some(b=>b.species==="apex")'),('food','__models.Flock.food.some(f=>f.niche==="ground")'),('cover-food','__models.Flock.food.some(f=>f.niche==="cover")')]:
    page.locator('[data-tool='+tool+']').click();page.touchscreen.tap(*center(page));check(label+': '+tool+' brush places correct object',page.evaluate(condition))
   count=page.evaluate('__models.Flock.zones.length');page.locator('[data-tool=refuge]').click();page.touchscreen.tap(*center(page));check(label+': refuge brush adds habitat',page.evaluate('__models.Flock.zones.length')==count+1)
   page.locator('#ecology').uncheck();check(label+': finite mode can switch to respawn sandbox',page.evaluate('!__models.Flock.ecology'))
   page.locator('#growth').fill('0');page.locator('#metabolism').fill('2');check(label+': management controls reach engine',page.evaluate('__models.Flock.growth===0&&__models.Flock.metabolism===2'))
   page.locator('[data-panel=boids] details summary').filter(has_text='Flocking weights').click();page.locator('#clear-food').click();check(label+': remove-food intervention clears food',page.evaluate('__models.Flock.food.length===0'))
   page.locator('[data-lab=maps]').click();page.locator('#map-kind').select_option('maze');page.locator('#encounters').uncheck();page.locator('#fit').click()
   target=page.evaluate('__models.World.pathTo(__models.World.goal.x,__models.World.goal.y,false)[2]');page.touchscreen.tap(*cell(page,target));page.wait_for_function('__models.World.moves===3')
   check(label+': tapping visible floor walks a legal multi-step path',page.evaluate('__models.World.moves===3'))
   page.locator('#new-world').click();page.locator('#fit').click();path=page.evaluate('__models.World.pathTo(__models.World.goal.x,__models.World.goal.y,false).slice(0,3)');start=page.evaluate('__models.World.player');cdp=context.new_cdp_session(page)
   x,y=cell(page,start);cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':1}]})
   for p in path:
    x,y=cell(page,p);cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x,'y':y,'id':1}]});page.wait_for_timeout(200)
   cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});page.wait_for_function('__models.World.moves>=3')
   check(label+': finger tracing walks corridors without crossing walls',page.evaluate('__models.World.moves>=3&&__models.World.cells[__models.World.player.y*__models.World.w+__models.World.player.x]===1'))
   page.locator('#new-world').click();page.locator('#fit').click();direction=page.evaluate('''()=>{const m=__models.World,p=m.pathTo(m.goal.x,m.goal.y,false)[0];return [p.x-m.player.x,p.y-m.player.y]}''')
   # Swipe away from the explorer: dominant-axis gesture takes one legal step.
   x,y=center(page);cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':1}]});cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+direction[0]*45,'y':y+direction[1]*45,'id':1}]});cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});page.wait_for_function('__models.World.moves>=1')
   check(label+': swipe walks in its direction',page.evaluate('__models.World.moves===1'))
   page.locator('#new-world').click();selector='[data-move="'+','.join(str(v) for v in direction)+'"]';page.locator(selector).scroll_into_view_if_needed();b=page.locator(selector).bounding_box();x=b['x']+b['width']/2;y=b['y']+b['height']/2
   cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':1}]});page.wait_for_timeout(650);cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});n=page.evaluate('__models.World.moves');page.wait_for_timeout(350)
   check(label+': hold-to-walk stops on release',n>=1 and page.evaluate('__models.World.moves')==n)
   page.locator('#map-touch').select_option('pan');n=page.evaluate('__models.World.moves');x,y=center(page);page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+45,y+20,steps=4);page.mouse.up();check(label+': pan mode does not walk',page.evaluate('__models.World.moves')==n)
   page.locator('#map-touch').select_option('walk');page.locator('#encounters').check();page.locator('#fog').uncheck();page.locator('#fit').click()
   # Travel to an actual seeded relic using legal keyboard steps; no fixture is injected.
   path=page.evaluate('''()=>{const m=__models.World,e=m.encounters.find(e=>e.kind==='relic');return m.pathTo(e.x,e.y,false);}''');current=page.evaluate('__models.World.player');page.locator('#canvas').focus()
   for p in path:
    dx=p['x']-current['x'];dy=p['y']-current['y'];page.keyboard.press({(1,0):'ArrowRight',(-1,0):'ArrowLeft',(0,1):'ArrowDown',(0,-1):'ArrowUp'}[(dx,dy)]);current=p
   check(label+': seeded encounter offers a visible choice',page.locator('#world-event').is_visible());page.locator('#event-accept').click();check(label+': encounter choice updates inventory once',page.evaluate('__models.World.relics===1&&__models.World.pending===null'))
   page.locator('#world-palette').select_option('neon');page.locator('.appearance summary').click();page.locator('#theme').select_option('paper');check(label+': theme remains readable without overflow',page.evaluate('document.documentElement.dataset.theme==="paper"&&document.documentElement.scrollWidth<=innerWidth'))
   page.locator('[data-lab=harmonics]').click();page.locator('#play').click();before=page.locator('#canvas').screenshot();page.locator('#harmonic-x').fill('5');page.wait_for_timeout(70)
   check(label+': harmonic tuning changes the rendered field',page.evaluate('__models.Harmonics.ratios[0]===5') and before!=page.locator('#canvas').screenshot())
   before=page.locator('#canvas').screenshot();x,y=center(page);cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':1}]});cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+60,'y':y+25,'id':1}]});cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});page.wait_for_timeout(60);check(label+': touch drag rotates harmonic sculpture',before!=page.locator('#canvas').screenshot())
   page.locator('#sound').click();page.locator('#step').click();check(label+': harmonic sound enables by gesture',page.locator('#sound').get_attribute('aria-pressed')=='true');page.locator('#sound').click()
   check(label+': no JavaScript errors or horizontal overflow',not errors and page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
   if label=='phone-touch':page.locator('#canvas').scroll_into_view_if_needed();page.screenshot(path=str(OUT/'v11-phone-harmonics.png'),full_page=True)
   if label=='tablet-touch':page.locator('[data-lab=boids]').click();page.locator('#canvas').scroll_into_view_if_needed();page.screenshot(path=str(OUT/'v11-tablet-ecology.png'),full_page=True)
   context.close()
  context=browser.new_context();page=context.new_page();page.goto(origin+'/standalone.html',wait_until='networkidle');context.set_offline(True)
  for lab in ['maps','harmonics','boids']:page.locator('[data-lab='+lab+']').click();check('offline standalone: '+lab+' controls load',page.locator('[data-panel='+lab+']').is_visible())
  browser.close()
except Exception as e:
 (OUT/'enhancement-qa-failure.json').write_text(json.dumps({'checks_passed':len(checks),'checks':checks,'failure':str(e)},indent=2)+'\n');raise
finally:server.shutdown()
report={'checks_passed':len(checks),'checks':checks,'scope':'Headless Chromium touch contexts, not physical Safari/iPad or listening validation.'}
(OUT/'enhancement-qa.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
