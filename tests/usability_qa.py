"""User-facing names, focus continuity and audio under slow rendering."""
import functools, http.server, json, re, shutil, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'qa-output'
OUT.mkdir(exist_ok=True)
checks = []
failure = None

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
origin = 'http://127.0.0.1:' + str(server.server_address[1])

def check(name, condition):
    assert condition, name
    checks.append(name)

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'), args=['--no-sandbox'])
        for device, width, height in [('desktop', 1280, 960), ('tablet', 810, 1080), ('phone', 390, 844)]:
            context = browser.new_context(viewport={'width': width, 'height': height}, has_touch=device != 'desktop')
            page = context.new_page()
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            # Deliberately slow only visual callbacks. Audio must use its own clock.
            page.add_init_script('''const raf=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=fn=>raf(t=>setTimeout(()=>fn(performance.now()),450));''')
            page.goto(origin + '/?view=instrument', wait_until='networkidle')
            page.locator('#frequency-mode').select_option('ratios')
            x = page.get_by_role('slider', name=re.compile('^X harmonic'))
            x.focus()
            before = float(x.input_value())
            x.press('ArrowRight')
            check(device + ': named harmonic slider is keyboard adjustable', abs(float(x.input_value()) - before - .1) < .001)
            # Explicit labels must target sliders, rather than the preceding output.
            controls = page.locator('input[type=range][id]')
            check(device + ': all 46 value-bearing sliders have an associated label', controls.count() == 46 and controls.evaluate_all('(els)=>els.every(e=>e.labels.length && [...e.labels].some(l=>l.htmlFor===e.id))'))
            page.locator('#music-playground').evaluate('(e)=>e.open=true')
            page.locator('#pulse-bpm').evaluate('(e)=>e.closest("details").open=true')
            page.locator('#pulse-bpm').fill('240')
            page.locator('[data-lesson-mode]').select_option('listen')
            page.locator('#lesson-start').click()
            check(device + ': four-beat count-in never shows five', 'Count in 5' not in page.locator('#beat-count').text_content())
            page.wait_for_function('document.querySelector("#practice-status").textContent.includes("Demo complete")')
            with page.expect_download() as download:
                page.locator('#practice-export').click()
            report = json.loads(Path(download.value.path()).read_text())
            (OUT / ('slow-render-demo-' + device + '.json')).write_text(json.dumps(report, indent=2))
            check(device + ': all eight demo notes play with visual frames delayed 450 ms', len(report['scheduled']) == 8 and all(e['played'] for e in report['scheduled']) and report['audioOmissions'] == 0)
            page.locator('#keyboard-mute').click()
            check(device + ': emergency stop remains usable', page.locator('#keyboard-sound').get_attribute('aria-pressed') == 'false')
            if device == 'tablet':
                page.screenshot(path=str(OUT / 'usability-tablet-keyboard.png'))
            page.locator('#keyboard-enlarge').click()
            page.get_by_role('link', name=re.compile('^Emergence Lab')).click()
            page.locator('[data-lab=wfc]').click()
            page.locator('#force').click()
            page.locator('[data-lab=boids]').click()
            check(device + ': experiment switch replaces stale contradiction notice', 'Flocking ecology selected.' in page.locator('#notice').text_content() and 'Injected conflict' not in page.locator('#notice').text_content())
            page.locator('[data-lab=maps]').click()
            page.locator('#map-hint').click()
            # A movement button must not disable documented keyboard walking.
            page.locator('#dpad button').first.focus()
            before = page.locator('#metrics').text_content()
            for key in ['ArrowUp', 'ArrowLeft', 'ArrowDown', 'ArrowRight']:
                page.keyboard.press(key)
            check(device + ': arrow walking works after movement-button focus', page.locator('#metrics').text_content() != before)
            check(device + ': no horizontal overflow', page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
            check(device + ': no page errors', not errors)
            context.close()
        browser.close()
except Exception as error:
    failure = str(error)
    raise
finally:
    server.shutdown()
    (OUT / 'usability-qa.json').write_text(json.dumps({'passed': len(checks), 'checks': checks, 'failure': failure, 'scope': 'Automated Chromium and touch emulation, including a controlled slow-render contrast. Not physical iPad/Safari latency or a human listening study.'}, indent=2))
print(json.dumps({'passed': len(checks), 'checks': checks}, indent=2))
