"""Actual cell music: opt-in garden parts, scale companions and a separate beat."""
import argparse,functools,http.server,json,os,shutil,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--base');args=parser.parse_args();out=ROOT/'qa-output';out.mkdir(exist_ok=True);checks=[];errors=[];failure=None;server=None
 class Quiet(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*a):pass
 if args.base:base=args.base.rstrip('/')+'/'
 else:
  server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start();base='http://127.0.0.1:'+str(server.server_port)+'/'
 def check(label,value):checks.append({'name':label,'passed':bool(value)});print(label+': '+str(bool(value)),flush=True);assert value,label
 def setval(page,id,v):page.locator('#'+id).evaluate('(e,v)=>{if(e.type==="checkbox")e.checked=v;else e.value=String(v);e.dispatchEvent(new Event(e.tagName==="SELECT"||e.type==="checkbox"?"change":"input",{bubbles:true}));}',v)
 def load(page,settings={}):page.evaluate('settings=>EmergenceLab.load(EmergenceLab.create({module:"life",seed:"life-orchestra",cells:[[1,2],[2,2],[3,2]],settings:{"music-bpm":"180","music-division":"4","music-notes":"4","music-length":"0.1","life-speed":"12",...settings}}))',settings)
 try:
  with sync_playwright() as p:
   browser=p.chromium.launch(executable_path=os.environ.get('BROWSER_EXECUTABLE') or shutil.which('chromium'),args=['--no-sandbox']);context=browser.new_context(viewport={'width':1280,'height':1000});page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
   page.add_init_script('''window.__osc=[];const Native=window.AudioContext;window.AudioContext=class extends Native{constructor(...a){super(...a);window.__ctx=this;}createOscillator(){const o=super.createOscillator();__osc.push(o);return o;}};''')
   page.goto(base+'?lab=life');page.locator('#play').click();defaults=page.evaluate('EmergenceLab.read().settings')
   check('original birth-only default, single melody, manual tempo and no beat',defaults['event-birth'] and not defaults['event-survival'] and not defaults['event-death'] and defaults['life-tempo-source']=='manual' and not defaults['life-beat'] and all(defaults['life-'+k+'-garden']=='main' and defaults['life-'+k+'-counter']=='off' for k in ['birth','survival','death']))
   check('opening the lab stays silent',page.evaluate('!window.__ctx'))
   before=page.evaluate('JSON.stringify(EmergenceLab.read().model)')
   for k,g in [('birth','bright'),('survival','purr'),('death','glass')]:page.select_option('#life-'+k+'-garden',g)
   check('three gardens are independent and do not change the paused grid',page.evaluate('JSON.stringify(EmergenceLab.read().model)')==before and [page.locator('#life-'+k+'-garden').input_value() for k in ['birth','survival','death']]==['bright','purr','glass'])
   check('garden selection does not enable audio',page.evaluate('!window.__ctx'))
   page.locator('[data-sound-preset="life-soft"]').click()
   check('a shared garden preserves every individual garden',all(page.locator('#life-'+k+'-garden').input_value()==g for k,g in [('birth','bright'),('survival','purr'),('death','glass')]))
   for mask in range(1,8):
    enabled=[k for i,k in enumerate(['birth','survival','death']) if mask&(1<<i)];load(page,{**{'event-'+k:k in enabled for k in ['birth','survival','death']},**{'life-'+k+'-garden':'main' for k in ['birth','survival','death']}});page.locator('#play').click();page.locator('#sound').click();page.wait_for_timeout(650);played=page.evaluate('Object.keys(EmergenceLab.observe().measurement.sonification.lastScheduled).sort()');check('event mix '+str(mask)+' plays only its selected parts',played==sorted(enabled));page.locator('#sound').click()
   load(page,{'event-birth':True,'event-survival':True,'event-death':True,'music-scale':'major','life-root':'7','life-birth-garden':'bright','life-survival-garden':'purr','life-death-garden':'glass','life-birth-counter':'2','life-survival-counter':'4','life-death-counter':'octave'});page.locator('#play').click();page.locator('#sound').click();page.wait_for_timeout(800)
   report=page.evaluate('EmergenceLab.observe().measurement.sonification.lastScheduled')
   check('all parts actually play scale companions and expose exact note frequencies',len(report)==3 and all(len(v['midi'])==2 and len(v['hz'])==2 for v in report.values()) and all((n-7)%12 in [0,2,4,5,7,9,11] for v in report.values() for n in v['midi']))
   check('purr garden creates its 25 Hz modulation independently',page.evaluate('__osc.some(o=>!o.__labAudible&&o.frequency.value===25)'))
   check('last-scheduled readouts include notes and their generation',all('Hz), gen ' in page.locator('#life-'+k+'-readout').inner_text() for k in ['birth','survival','death']))
   page.locator('#play').click();before=page.evaluate('JSON.stringify(EmergenceLab.read().model)');page.locator('[data-life-mix="birth"]').click();check('birth-only shortcut restores the original filter combination without editing cells',page.locator('#event-birth').is_checked() and not page.locator('#event-survival').is_checked() and not page.locator('#event-death').is_checked() and before==page.evaluate('JSON.stringify(EmergenceLab.read().model)'))
   page.locator('[data-life-mix="all"]').click();check('all-three shortcut enables the three parts',all(page.locator('#event-'+k).is_checked() for k in ['birth','survival','death']))
   page.locator('[data-life-mix="none"]').click();page.wait_for_timeout(250);page.evaluate('window.__before=__osc.length');page.wait_for_timeout(300);check('muting event parts schedules no new event notes',page.evaluate('__osc.length===__before'))
   page.locator('#sound').click();load(page,{'event-birth':False,'event-survival':False,'event-death':False,'life-beat':True,'life-beat-voice':'triangle','life-beat-level':'50'});page.evaluate('window.__before=__osc.length');page.locator('#sound').click();page.wait_for_timeout(850)
   check('optional voiced beat plays over a paused grid with all event parts off',page.evaluate('__osc.slice(__before).filter(o=>o.__labAudible&&o.type==="triangle").length>=2') and not page.evaluate('EmergenceLab.observe().running') and page.evaluate('Object.keys(EmergenceLab.observe().measurement.sonification.lastScheduled).length===0'))
   setval(page,'life-beat',False);page.wait_for_timeout(160);page.evaluate('window.__before=__osc.length');page.wait_for_timeout(450);check('turning beat off stops new beats without re-enabling event parts',page.evaluate('__osc.length===__before') and not page.locator('#event-birth').is_checked())
   page.select_option('#life-tempo-source','births');check('paused birth-driven tempo targets 40 BPM and reports zero activity',page.evaluate('(()=>{const t=EmergenceLab.observe().measurement.sonification;return t.targetBpm===40&&t.estimatedBirthsPerSecond===0})()'))
   page.locator('#play').click();page.wait_for_timeout(400);check('running births drive a bounded measured target',page.evaluate('(()=>{const m=EmergenceLab.observe().measurement,t=m.sonification;return t.targetBpm>40&&t.targetBpm<=180&&t.estimatedBirthsPerSecond===m.births*12&&t.bpm>=40&&t.bpm<=180})()'))
   page.locator('#play').click();setval(page,'music-bpm',123);page.select_option('#life-tempo-source','manual');check('manual tempo is still directly selectable',page.evaluate('EmergenceLab.observe().measurement.sonification.bpm===123'))
   setval(page,'life-beat',True);page.select_option('#life-beat-voice','flute');packet=page.evaluate('EmergenceLab.read()');page.evaluate('p=>EmergenceLab.load(p)',packet);check('full experiment round-trip retains settings and loads silently',page.locator('#life-beat').is_checked() and page.locator('#life-beat-voice').input_value()=='flute' and page.locator('#sound').get_attribute('aria-pressed')=='false')
   old=page.evaluate('EmergenceLab.read()');old['settings']={k:v for k,v in old['settings'].items() if not (k.startswith('life-beat') or k=='life-tempo-source' or k.endswith('-garden') or k.endswith('-counter'))};page.evaluate('p=>EmergenceLab.load(p)',old);check('older saves opt out of all new layers on load',not page.locator('#life-beat').is_checked() and page.locator('#life-tempo-source').input_value()=='manual' and page.locator('#life-birth-garden').input_value()=='main' and page.locator('#life-birth-counter').input_value()=='off')
   for module in ['boids','maps','wfc','harmonics']:
    names=page.evaluate('m=>EmergenceLab.describe().modules.find(x=>x.id===m).settings.map(s=>s.id)',module);check(module+' settings exclude the life orchestra',not any(k.startswith('life-beat') or k.endswith('-garden') for k in names))
   context.close()
   for label,w,h in [('tablet',810,1080),('phone',390,844)]:
    c=browser.new_context(viewport={'width':w,'height':h},has_touch=True);pg=c.new_page();pg.goto(base+'?lab=life');pg.locator('[data-life-mix="all"]').tap();check(label+': touch toggles all parts and the panel fits the page',all(pg.locator('#event-'+k).is_checked() for k in ['birth','survival','death']) and pg.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    check(label+': all new controls have readable labels',pg.locator('#life-orchestra input,#life-orchestra select').evaluate_all('(es)=>es.every(e=>e.labels.length>0)'))
    pg.locator('#life-orchestra').screenshot(path=str(out/('life-orchestra-'+label+'.png')));c.close()
   context=browser.new_context();page=context.new_page();page.goto(base+'standalone.html?lab=life');check('single-file edition contains the same opt-in parts',page.locator('#life-orchestra').is_visible() and not page.locator('#life-beat').is_checked());context.close();check('no browser errors',not errors);browser.close()
 except Exception as e:failure=str(e);raise
 finally:
  if server:server.shutdown()
  (out/'life-orchestra-qa.json').write_text(json.dumps({'base':base,'scope':'Authored Chromium/Web Audio and emulated touch checks; not calibrated listening or physical iPad/Safari certification.','checks':checks,'errors':errors,'failure':failure},indent=2)+'\n')
 print('Passed',len(checks),'life orchestra checks.')
if __name__=='__main__':main()
