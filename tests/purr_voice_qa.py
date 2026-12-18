"""Capture actual cellular Web Audio before/after the low purr preset."""
import array, functools, http.server, json, math, shutil, threading, wave
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'qa-output'
OUT.mkdir(exist_ok=True)
checks = []

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
origin = 'http://127.0.0.1:' + str(server.server_address[1])

def check(name, condition):
    assert condition, name
    checks.append(name)

def capture(page, name):
    page.evaluate('window.__samples=[];window.__capturing=true;window.__created=[]')
    page.wait_for_timeout(4500)
    raw = page.evaluate('window.__capturing=false;({samples:__samples,rate:__ctx.sampleRate,tones:__created.map(o=>o.frequency.value),modulatorStarts:__created.filter(o=>o.type==="sine").map(o=>o.__startHz)})')
    samples = raw.pop('samples')
    raw['rms'] = math.sqrt(sum(x*x for x in samples)/len(samples))
    raw['peak'] = max(abs(x) for x in samples)
    raw['seconds'] = len(samples)/raw['rate']
    with wave.open(str(OUT/(name+'.wav')), 'wb') as out:
        out.setnchannels(1); out.setsampwidth(2); out.setframerate(raw['rate'])
        out.writeframes(array.array('h', (round(max(-1,min(1,x))*32767) for x in samples)).tobytes())
    check(name+': real post-compressor audio is finite, non-silent and unclipped', all(math.isfinite(x) for x in samples) and raw['rms']>1e-5 and raw['peak']<.98)
    return raw

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
        page = browser.new_page(viewport={'width':810,'height':1080}, has_touch=True)
        page.add_init_script('''window.__samples=[];window.__created=[];window.__capturing=false;const AC=window.AudioContext;window.AudioContext=class extends AC{constructor(...a){super(...a);window.__ctx=this;const recorder=this.createScriptProcessor(4096,1,1),silent=this.createGain();silent.gain.value=0;recorder.onaudioprocess=e=>{if(__capturing)__samples.push(...e.inputBuffer.getChannelData(0))};recorder.connect(silent);silent.connect(this.destination);const compressor=this.createDynamicsCompressor.bind(this);this.createDynamicsCompressor=()=>{const node=compressor(),connect=node.connect.bind(node);node.connect=(dest,...args)=>{if(dest===this.destination)connect(recorder);return connect(dest,...args)};return node};const create=this.createOscillator.bind(this);this.createOscillator=()=>{const o=create(),start=o.start.bind(o);o.start=(...args)=>{o.__startHz=o.frequency.value;__created.push(o);return start(...args)};return o}}};''')
        page.goto(origin, wait_until='networkidle')
        page.evaluate("EmergenceLab.load(EmergenceLab.create({module:'life',seed:'cell-purr-control',cells:[[31,20],[32,20],[33,20]]}))")
        page.locator('#waveform').select_option('purr')
        page.locator('#sound').click();page.locator('#play').click()
        baseline = capture(page, 'cell-purr-normal-register')
        page.locator('#sound').click();page.locator('#play').click()
        before = page.evaluate('JSON.stringify(EmergenceLab.read().model)')
        page.locator('[data-sound-preset="life-purr"]').click()
        check('purr preset does not change the cells or rules', before==page.evaluate('JSON.stringify(EmergenceLab.read().model)'))
        check('purr preset stays muted until enabled', page.locator('#sound').get_attribute('aria-pressed')=='false')
        page.locator('#sound').click();page.locator('#play').click()
        low = capture(page, 'cell-cat-purr-garden')
        (OUT/'purr-capture-debug.json').write_text(json.dumps({'normalRegister':baseline,'purrGarden':low},indent=2))
        carriers=[x for x in low['tones'] if abs(x-25)>.01]
        check('cell purr has actual low musical carriers and separate 25 Hz modulation', bool(carriers) and all(32<=x<=60 for x in carriers) and any(abs(x-25)<.01 for x in low['tones']))
        check('every purr modulator starts at 25 Hz without a 440 Hz startup glide', bool(low['modulatorStarts']) and all(abs(hz-25)<.01 for hz in low['modulatorStarts']))
        check('purr garden has a deeper pulse and a long, soft note envelope', page.locator('#life-purr-depth').input_value()=='75' and float(page.locator('#music-length').input_value())>=1.5 and float(page.locator('#music-attack').input_value())>=.08)
        page.locator('#sound').click()
        page.wait_for_timeout(350)
        page.evaluate('window.__samples=[];window.__capturing=true')
        page.wait_for_timeout(250)
        silence = page.evaluate('window.__capturing=false;__samples')
        check('cell purr sound actually becomes silent on request', page.locator('#sound').get_attribute('aria-pressed')=='false' and bool(silence) and max(abs(x) for x in silence)<1e-6)
        browser.close()
finally:
    server.shutdown()

result={'passed':len(checks),'checks':checks,'normalRegister':baseline,'purrGarden':low,'scope':'Captured actual Chromium Web Audio from a seeded three-cell garden. No microphone or acoustic recording. Cat resemblance is a subjective listening check; this does not establish physical iPad output or health effects.'}
(OUT/'purr-voice-qa.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
