"""Package the approved Nabu client snapshot on the tools' first-party origin."""
from pathlib import Path
import argparse,json,re,hashlib
ROOT=Path(__file__).resolve().parent
FIXTURE=ROOT/'tests/fixtures/nabu-connections'
text=(FIXTURE/'index.html').read_text()
registry=json.loads((FIXTURE/'api/v1/connections.json').read_text())
manifest=json.loads((ROOT/'.well-known/nabu-project.json').read_text())
canonical=json.dumps(manifest,sort_keys=True,separators=(',',':'),ensure_ascii=False)
expected=next(r for r in registry['projects'] if r['id']=='emergence-lab')['manifest_digest']
if hashlib.sha256(canonical.encode()).hexdigest()!=expected:
 raise ValueError('Nabu registry snapshot does not approve this adapter manifest; review and synchronize it before packaging the connection workspace.')
bootstrap=json.dumps(registry,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
text=text.replace('<head>','<head><script>globalThis.NabuConnectionRegistry='+bootstrap+';</script>',1)
def local_path(url):return FIXTURE/url.split('?',1)[0].lstrip('/')
text=re.sub(r'<link\b[^>]*rel="stylesheet"[^>]*href="(/[^"]+)"[^>]*>',lambda m:'<style>'+local_path(m.group(1)).read_text()+'</style>',text)
text=re.sub(r'<script\b[^>]*src="(/[^"]+)"[^>]*></script>',lambda m:'<script>'+local_path(m.group(1)).read_text().replace('</script','<\\/script')+'</script>',text)
text=re.sub(r'<link\b[^>]*href="https://fonts\.[^"]+"[^>]*>','',text)
text=re.sub(r'(href|src)="(/[^\"]*)"',lambda m:m.group(1)+'="https://nabu-observation-index.games-inc-5395.chatgpt.site'+m.group(2)+'"',text)
scripts=[]
text=re.sub(r'<script>(.*?)</script>',lambda m:scripts.append(m.group(0)) or '',text,flags=re.S)
text=text.replace('</body>','\n'+'\n'.join(scripts)+'\n</body>')
text=text.replace('<title>Connections | Nabu</title>','<title>Nabu connected workspace · Emergence Lab</title>')
target=ROOT/'connected-workspace.html'
parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
if args.check:assert target.read_text()==text,'Connected workspace is stale: python build_connections.py'
else:target.write_text(text)
print('Connected workspace matches source.' if args.check else 'Built first-party connected workspace: '+str(len(text.encode()))+' bytes')
