"""Candidate cross-origin browser integration using actual lab/native engines.

The Nabu UI fixture is the generated candidate client. GitHub Pages URLs are
fulfilled with the exact candidate lab files and a retained public native HTML.
This is not a live-site publication check. All contexts/storage are disposable.
"""
from pathlib import Path
import argparse,contextlib,hashlib,http.server,json,mimetypes,os,threading,traceback,urllib.parse,urllib.request
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=ROOT/'tests/fixtures/nabu-connections'
NATIVE='/Combined-MPLPB-A-closed-local-ledger-of-pages-that-answers-only-from-those-pages/'
OUT=ROOT/'qa-output';OUT.mkdir(exist_ok=True)

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--native-runtime',type=Path);args=parser.parse_args()
 native=args.native_runtime
 if native is None:
  native=OUT/'connection-native-runtime.html'
  with urllib.request.urlopen('https://mitchell-d00.github.io'+NATIVE,timeout=120) as r:native.write_bytes(r.read())
 native_bytes=native.read_bytes()
 report={'scope':'Authored isolated candidate browser compatibility checks; not live publication or independent usability.','native_runtime_sha256':hashlib.sha256(native_bytes).hexdigest(),'checks':[],'errors':[],'fault_injections':['One negative fixture replaces only the iframe import method with an explicit error; native collection creation stays real. The native runtime hash identifies the unmodified baseline input.']}
 def check(name,condition):
  report['checks'].append({'name':name,'passed':bool(condition)})
  print(name+': '+str(bool(condition)),flush=True)
  assert condition,name
 class Handler(http.server.SimpleHTTPRequestHandler):
  def __init__(self,*a,**kw):super().__init__(*a,directory=str(FIXTURE),**kw)
  def log_message(self,*a):pass
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start()
 try:
  with sync_playwright() as p:
   browser=p.chromium.launch(executable_path=os.environ.get('BROWSER_EXECUTABLE','/usr/bin/chromium') if Path(os.environ.get('BROWSER_EXECUTABLE','/usr/bin/chromium')).exists() else None,headless=True,args=['--no-sandbox'])
   context=browser.new_context(viewport={'width':1000,'height':1000},accept_downloads=True,has_touch=True)
   variant='normal'
   def route(request):
    path=urllib.parse.unquote(urllib.parse.urlsplit(request.request.url).path)
    if path==NATIVE or path==NATIVE+'index.html':
     body=native_bytes
     if variant=='import-failure':
      # Install in the same script turn as API creation. An end-of-body
      # patch can arrive after the adapter has captured the original API.
      marker=b'// END MPLPB PUBLIC API'
      assert body.count(marker)==1, 'Native API export marker changed; do not silently omit the fault'
      patch=b"\n{globalThis.testCreateCalls=0;globalThis.testImportCalls=0;const originalAPI=window.MPLPB;window.MPLPB={...originalAPI,createCollection:async(...args)=>{globalThis.testCreateCalls++;return originalAPI.createCollection(...args)},importSource:async()=>{globalThis.testImportCalls++;return {ok:false,error:'Injected import failure in test fixture'}}};globalThis.testFaultInstalled=true;}\n"
      body=body.replace(marker,marker+patch,1)
     request.fulfill(status=200,content_type='text/html',body=body);return
    if path=='/emergence-lab/connections.html' and variant=='missing':
     request.fulfill(status=503,content_type='text/html',body='Tool unavailable in this explicit negative control');return
    if path=='/emergence-lab/connected-workspace.html' and variant in ['stale','withdrawn']:
     import re
     text=(ROOT/'connected-workspace.html').read_text();match=re.search(r'globalThis.NabuConnectionRegistry=(.*?);</script>',text,re.S);registry=json.loads(match[1]);entry=next(x for x in registry['projects'] if x['id']=='emergence-lab')
     if variant=='stale':entry['manifest_digest']='0'*64
     else:entry['registration']='withdrawn'
     text=text[:match.start(1)]+json.dumps(registry,ensure_ascii=False).replace('<','\\u003c')+text[match.end(1):]
     request.fulfill(status=200,content_type='text/html',body=text);return
    if path.startswith('/emergence-lab/'):

     file=(ROOT/path[len('/emergence-lab/'):]).resolve()
     if file.is_relative_to(ROOT) and file.is_file():request.fulfill(status=200,content_type=mimetypes.guess_type(str(file))[0] or 'application/octet-stream',body=file.read_bytes());return
    request.fulfill(status=404,body='Not in this isolated fixture')
   context.route('https://mitchell-d00.github.io/**',route)
   page=context.new_page();page.on('pageerror',lambda e:report['errors'].append(str(e)))
   page.on('console',lambda m:report.setdefault('console',[]).append(m.text[:800]) if m.type=='error' else None)
   page.goto('http://127.0.0.1:'+str(server.server_port),wait_until='networkidle')
   check('no engine frame or source action before connection',page.locator('#tool-frame iframe').count()==0)
   page.get_by_role('button',name='Open connected workspace',exact=True).click()
   page.wait_for_url('https://mitchell-d00.github.io/emergence-lab/connected-workspace.html')
   page.get_by_role('button',name='Connect Emergence Lab',exact=True).click()
   tool=page.frame_locator('#tool-frame iframe')
   tool.get_by_role('button',name='Decline',exact=True).click()
   page.wait_for_function("document.getElementById('connection-state').textContent.includes('not run')")
   check('declined connection recorded as not run', 'not-run' in page.locator('#connection-log').inner_text())
   page.get_by_role('button',name='Connect Emergence Lab',exact=True).click()
   tool=page.frame_locator('#tool-frame iframe')
   check('approval precedes engines',tool.locator('#lab-host iframe').count()==0 and tool.locator('#ledger-host iframe').count()==0)
   tool.get_by_role('button',name='Allow this session',exact=True).click()
   page.wait_for_function("document.getElementById('connection-state').textContent.startsWith('Connected') || document.getElementById('connection-state').textContent.startsWith('Connection not run')",timeout=30000)
   report['connection_text']=page.locator('#connection-state').inner_text()
   check('connection approved with matching manifest',report['connection_text'].startswith('Connected'))
   page.get_by_role('button',name='Run comparison',exact=True).tap()
   page.wait_for_function("!document.getElementById('download-run').disabled",timeout=30000)
   check('real glider contrast returns five versus two', 'A: 5 living cells; B: 2' in page.locator('#run-summary').inner_text())
   check('receipt bytes verify', 'digest matches' in page.locator('#receipt-check').inner_text())
   check('running has not loaded native persistence',tool.locator('#ledger-host iframe').count()==0)
   page.locator('#connection-steps').fill('121');page.get_by_role('button',name='Run comparison',exact=True).click()
   page.wait_for_function("document.querySelector('#connection-log li:last-child').textContent.includes('not-run')")
   check('excessive budget is not dispatched', 'not-run' in page.locator('#connection-log li').last.inner_text())
   page.locator('#connection-steps').fill('4')
   page.get_by_role('button',name='Save in MPLPB',exact=True).click();tool.get_by_role('button',name='Keep it unsaved',exact=True).click()
   page.wait_for_function("document.getElementById('connection-state').textContent.includes('declined')")
   check('declining save creates no native frame',tool.locator('#ledger-host iframe').count()==0)
   page.get_by_role('button',name='Save in MPLPB',exact=True).click();tool.get_by_role('button',name='Save to a new MPLPB collection',exact=True).click()
   page.wait_for_function("document.getElementById('native-state').textContent.startsWith('Saved in new') || document.getElementById('connection-state').textContent.startsWith('failed') || document.getElementById('connection-state').textContent.startsWith('not-established')",timeout=120000)
   report['save_state']=page.locator('#connection-state').inner_text()
   report['tool_state']=tool.locator('body').inner_text()
   check('actual native import succeeded','Saved in new native collection' in page.locator('#native-state').inner_text())
   page.get_by_role('button',name='Ask about this source',exact=True).click()
   page.wait_for_function("document.getElementById('native-reply').textContent!=='Not run'",timeout=30000)
   answer=json.loads(page.locator('#native-reply').text_content());report['native_answer']=answer
   check('native Strict supports the retained seed field',answer['reader']['kind']=='return' and 'nabu-first-connection' in answer['reader']['text'])
   page.locator('#native-question').fill('What time does an unrelated museum close?')
   page.get_by_role('button',name='Ask about this source',exact=True).click()
   page.wait_for_function("JSON.parse(document.getElementById('native-reply').textContent).reader.kind!=='return'",timeout=30000)
   check('missing evidence remains withheld',json.loads(page.locator('#native-reply').text_content())['reader']['kind']=='not_in_corpus')
   with page.expect_download() as downloaded:page.get_by_role('button',name='Export source collection',exact=True).click()
   dest=OUT/'connection-source-backup.json';downloaded.value.save_as(dest);backup=json.loads(dest.read_text())
   report['backup_schema']=backup.get('schema');check('portable native collection is exported',bool(backup.get('content',{}).get('collection_id')))
   check('no uncaught browser errors',not report['errors'])
   for width in [820,390]:
    page.set_viewport_size({'width':width,'height':1000});page.screenshot(path=str(OUT/f'connections-{width}.png'),full_page=True)
    check(f'no page overflow at {width}px',page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'))
   page.locator('#tool-panel>summary').click();tool.get_by_role('button',name='Disconnect',exact=True).click();page.wait_for_function("document.querySelector('#tool-frame iframe')===null");check('tool-side disconnect is reflected by its caller',page.locator('#tool-frame iframe').count()==0 and page.get_by_role('button',name='Connect Emergence Lab',exact=True).is_enabled())
   context.close()
   for variant in ['stale','withdrawn','missing','import-failure']:
    context=browser.new_context(viewport={'width':820,'height':1000},has_touch=True);context.route('https://mitchell-d00.github.io/**',route);page=context.new_page();page.on('pageerror',lambda e:report.setdefault('negative_errors',[]).append(str(e)));page.on('console',lambda m:report.setdefault('negative_console',[]).append(m.text[:800]) if m.type=='error' else None)
    if variant=='missing':page.clock.install()
    page.goto('https://mitchell-d00.github.io/emergence-lab/connected-workspace.html',wait_until='networkidle');page.get_by_role('button',name='Connect Emergence Lab',exact=True).click()
    if variant=='import-failure':
     tool=page.frame_locator('#tool-frame iframe');tool.get_by_role('button',name='Allow this session',exact=True).click();page.wait_for_function("document.getElementById('connection-state').textContent.startsWith('Connected')");page.get_by_role('button',name='Run comparison',exact=True).click();page.wait_for_function("!document.getElementById('download-run').disabled");page.get_by_role('button',name='Save in MPLPB',exact=True).click();tool.get_by_role('button',name='Save to a new MPLPB collection',exact=True).click();page.wait_for_function("document.getElementById('native-state').textContent.startsWith('Partial effect') || document.getElementById('native-state').textContent.startsWith('Saved in new') || ['failed','not-established','not-run'].some(s=>document.getElementById('connection-state').textContent.startsWith(s))",timeout=120000);report['fault_connection_state']=page.locator('#connection-state').inner_text();report['fault_native_state']=page.locator('#native-state').inner_text();native_frame=next(f for f in page.frames if f.url.startswith('https://mitchell-d00.github.io'+NATIVE));report['fault_calls']=native_frame.evaluate('({installed:globalThis.testFaultInstalled,created:globalThis.testCreateCalls,imported:globalThis.testImportCalls})');check('failed native import retains the created collection effect','Partial effect' in page.locator('#native-state').inner_text() and report['fault_calls']=={'installed':True,'created':1,'imported':1});before_retry=page.locator('#connection-log li').count();page.get_by_role('button',name='Save in MPLPB',exact=True).click();page.wait_for_function("n=>document.querySelectorAll('#connection-log li').length>n && document.querySelector('#connection-log li:last-child').textContent.includes('failed')",arg=before_retry);native_frame=next(f for f in page.frames if f.url.startswith('https://mitchell-d00.github.io'+NATIVE));check('failed import retry does not create a duplicate collection',native_frame.evaluate('globalThis.testCreateCalls')==1);context.close();continue
    if variant=='stale':
     tool=page.frame_locator('#tool-frame iframe');tool.get_by_role('button',name='Allow this session',exact=True).click()
    if variant=='missing':page.clock.fast_forward(121000)
    page.wait_for_function("document.getElementById('connection-state').textContent.startsWith('Connection not run')",timeout=15000)
    check(variant+' connection is rejected before an engine operation',page.locator('#tool-frame iframe').count()==0 and page.locator('#connection-log li').last.inner_text().find('not-run')>=0)
    report.setdefault('negative_outcomes',{})[variant]=page.locator('#connection-state').inner_text();context.close()
   browser.close()
 except Exception as exc:
  report['failure_variant']=variant
  try:
   report['failure_dom']=page.locator('body').inner_text()
   report['failure_frames']=[{'url':f.url,'body':f.locator('body').inner_text()[-8000:]} for f in page.frames if f!=page.main_frame]
  except Exception as diagnostic_error:report['diagnostic_error']=str(diagnostic_error)
  report['failure']=str(exc);report['traceback']=traceback.format_exc();raise
 finally:
  server.shutdown();(OUT/'connections-qa.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({'checks':len(report['checks']),'passed':sum(x['passed'] for x in report['checks']),'native_runtime_sha256':report['native_runtime_sha256']}))

if __name__=='__main__':main()
