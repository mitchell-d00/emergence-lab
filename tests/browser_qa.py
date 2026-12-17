"""Repeatable Chromium UI checks. pip install playwright; uses installed Chromium."""
import functools,http.server,json,os,shutil,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUTPUT=Path(os.environ.get('QA_ARTIFACTS',str(ROOT/'qa-output')));OUTPUT.mkdir(parents=True,exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin='http://127.0.0.1:'+str(server.server_address[1]);results=[]
def check(name,condition):
 assert condition,name
 results.append(name)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('CHROME') or shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--no-sandbox'])
 for label,size,touch in [('desktop',(1280,960),False),('ipad-portrait',(810,1080),True),('phone',(390,844),True)]:
  context=browser.new_context(viewport={'width':size[0],'height':size[1]},has_touch=touch,permissions=['clipboard-read','clipboard-write'])
  page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.add_init_script("""window.__audioCreated=0;window.__tones=0;const AC=window.AudioContext;if(AC)window.AudioContext=class extends AC{constructor(...a){super(...a);window.__audioCreated++;const create=this.createOscillator.bind(this);this.createOscillator=()=>{const o=create(),start=o.start.bind(o);o.start=(...args)=>{window.__tones++;return start(...args)};return o}}};""")
  page.goto(origin+'/?seed=qa-garden',wait_until='networkidle')
  check(label+': no horizontal overflow',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  check(label+': audio not created on load',page.evaluate('__audioCreated===0'))
  page.locator('#glider').click();page.locator('#sound').click();page.locator('#step').click();page.wait_for_timeout(120)
  check(label+': gesture starts Web Audio and birth tones',page.evaluate('__audioCreated===1&&__tones>0'))
  page.locator('#sound').click();check(label+': mute state exposed',page.locator('#sound').get_attribute('aria-pressed')=='false')
  page.locator('[data-lab="boids"]').click();page.locator('#play').click();page.locator('[data-tool=wall]').click();page.locator('#canvas').scroll_into_view_if_needed();box=page.locator('#canvas').bounding_box();x=box['x']+box['width']*.45;y=box['y']+box['height']*.4
  if touch:page.touchscreen.tap(x,y)
  else:
   page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+70,y+25,steps=10);page.mouse.up()
  page.wait_for_function("/[1-9]\\d* wall points/.test(document.querySelector('#metrics').textContent)")
  check(label+': pointer/touch draws walls',True)
  page.locator('[data-tool=food]').click();page.locator('#canvas').scroll_into_view_if_needed();box=page.locator('#canvas').bounding_box()
  if touch:page.touchscreen.tap(box['x']+box['width']/2,box['y']+box['height']/2)
  else:page.mouse.click(box['x']+box['width']/2,box['y']+box['height']/2)
  page.locator('[data-panel=boids] details summary').filter(has_text='Flocking weights').click();page.locator('#clear-walls').click();page.wait_for_function("document.querySelector('#metrics').textContent.includes('0 wall points')")
  check(label+': wall clear works',True)
  if touch:
   page.locator('[data-tool=pan]').click();page.locator('#canvas').scroll_into_view_if_needed();box=page.locator('#canvas').bounding_box();cx=box['x']+box['width']/2;cy=box['y']+box['height']/2
   before_zoom=page.locator('#canvas').screenshot();cdp=context.new_cdp_session(page)
   cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':cx-35,'y':cy,'id':1},{'x':cx+35,'y':cy,'id':2}]})
   cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':cx-80,'y':cy,'id':1},{'x':cx+80,'y':cy,'id':2}]})
   cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});page.wait_for_timeout(70)
   check(label+': two-finger pinch changes the canvas view',before_zoom!=page.locator('#canvas').screenshot());page.locator('#fit').click()

  page.locator('[data-lab="wfc"]').click();initial=page.locator('#metrics').text_content().split(' · ')[0];page.locator('#step').click();after=page.locator('#metrics').text_content().split(' · ')[0];page.locator('#rewind').click();check(label+': solver rewind restores tile count',page.locator('#metrics').text_content().split(' · ')[0]==initial)
  page.locator('#step').click();check(label+': repeated step matches rewind',page.locator('#metrics').text_content().split(' · ')[0]==after)
  page.locator('#force').click();check(label+': forced contradiction visible',page.locator('#state-badge').text_content()=='Contradiction')
  page.locator('#recover').click();check(label+': recovery explicit',page.locator('#state-badge').text_content()!='Contradiction' and 'released' in page.locator('#notice').text_content())
  if label=='desktop':
   page.locator('#wfc-speed').fill('30');page.locator('#play').click();page.wait_for_function("document.querySelector('#state-badge').textContent==='Solved'",timeout=30000);check('desktop: WFC reaches a solved UI state',True)
  page.locator('[data-lab="maps"]').click();page.locator('#map-kind').select_option('maze');page.locator('#fog').uncheck();page.locator('#canvas').focus()
  path=page.evaluate("""()=>{const m=Emergence.dungeon(document.querySelector('#seed').value,'maze'),moves=[],dirs=[[1,0],[-1,0],[0,1],[0,-1]];let x=m.goal.x,y=m.goal.y;while(x!==m.start.x||y!==m.start.y){const [dx,dy]=dirs.find(([a,b])=>m.distance[(y+b)*m.w+x+a]===m.distance[y*m.w+x]-1);moves.push([-dx,-dy]);x+=dx;y+=dy;}return moves.reverse();}""")
  dx,dy=map(int,path[0]);page.locator('[data-move="'+str(dx)+','+str(dy)+'"]').click();page.wait_for_function("document.querySelector('#metrics').textContent.includes('1 moves')")
  check(label+': touch movement pad changes explorer position',True)
  if label=='desktop':
   page.locator('#canvas').focus();keys={(1,0):'ArrowRight',(-1,0):'ArrowLeft',(0,1):'ArrowDown',(0,-1):'ArrowUp'}
   for move in path[1:]:page.keyboard.press(keys[tuple(move)])
   check('desktop: explorer can reach generated maze exit','Exit found' in page.locator('#notice').text_content())
  page.locator('#share').click();check(label+': copied link retains seed and generator',page.evaluate("navigator.clipboard.readText()").find('map=maze')>=0)
  page.locator('#canvas').scroll_into_view_if_needed()
  if label=='ipad-portrait':page.screenshot(path=str(OUTPUT/'ipad-portrait.png'),full_page=True)
  if label=='phone':page.screenshot(path=str(OUTPUT/'phone.png'),full_page=True)
  check(label+': no JavaScript errors',not errors)
  check(label+': no overflow after switching all modes',page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
  context.close()
 context=browser.new_context();page=context.new_page();requests=[];page.on('request',lambda r:requests.append(r.url));file_validation='not run in this suite; it tests the standalone over HTTP and then offline. The earlier Cloud file-policy denial is retained in docs/VALIDATION.md'
 page.goto(origin+'/standalone.html',wait_until='networkidle')
 context.set_offline(True);page.locator('[data-lab="wfc"]').click();page.locator('#step').click();check('standalone: solver works with networking disabled',page.locator('#experiment-title').text_content()=='One possibility at a time.')
 check('standalone: no runtime subresource requests',all(not u.startswith('http') or u==origin+'/standalone.html' for u in requests));context.close();browser.close()

server.shutdown()
report={'direct_file_url':file_validation,'checks_passed':len(results),'checks':results,'scope':'Headless Chromium with desktop, iPad-sized and phone-sized touch contexts; not physical iPad/Safari or audible-listening validation.'}
(OUTPUT/'browser-qa.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
