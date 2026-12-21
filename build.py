"""Create a portable single HTML file; runtime has no dependencies."""
from pathlib import Path
import argparse
import re
import json
import hashlib
root=Path(__file__).resolve().parent
s=(root/'index.html').read_text()
s=re.sub(r'<link rel="stylesheet" href="style\.css(?:\?[^"]*)?">',lambda _: '<style>\n'+(root/'style.css').read_text()+'\n</style>',s)
for name in ['engine.js','guide.js','fieldkit.js','music.js','lessons.js','capture.js','app.js']:
 s=re.sub(r'<script defer src="'+re.escape(name)+r'(?:\?[^"]*)?"></script>',lambda _: '<script>\n'+(root/name).read_text().replace('</script','<\\/script')+'\n</script>',s)
# Inline scripts run only once the body exists, just like the deferred source scripts.
scripts=[]
s=re.sub(r'<script>(.*?)</script>',lambda m:scripts.append(m.group(0)) or '',s,flags=re.S)
s=s.replace('</body>','\n'+'\n'.join(scripts)+'\n</body>')
s=re.sub(r'(?m)^[ \t]+$','',s)
asset_names=['capture.js','engine.js','fieldkit.js','app.js','connection-protocol.js','nabu-bridge.js','connections.html','standalone.html','connection-contracts.json']
manifest={'schema':'nabu-project-v1','id':'emergence-lab','name':'Emergence Lab','simple':'Run a bounded cellular contrast and retain its reported result in MPLPB.','technical':'A versioned MessageChannel adapter exposes fixed operations over the existing page-local EmergenceLab and MPLPB APIs, with explicit session/save approval and source-byte inventory.','version':'1.0.0','status':'declared','transport':'nabu-connection-v1','entry':'https://mitchell-d00.github.io/emergence-lab/connections.html','operations':json.loads((root/'connection-contracts.json').read_text()),'limits':{'comparison_steps':120,'requests_per_session':50,'receipt_bytes':2000000},'assets':{name:hashlib.sha256(s.encode() if name=='standalone.html' else (root/name).read_bytes()).hexdigest() for name in asset_names},'guide':'https://github.com/mitchell-d00/emergence-lab/blob/main/docs/NABU_CONNECTIONS.md'}
manifest_text=json.dumps(manifest,indent=2,ensure_ascii=False)+'\n'
parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
s=re.sub(r'(?m)^[ \t]+$','',s)
target=root/'standalone.html'
if args.check:
 assert target.read_text()==s,'Standalone is stale: python build.py'
 assert (root/'.well-known/nabu-project.json').read_text()==manifest_text,'Connection manifest is stale: python build.py'
 print('Standalone matches the source files.')
else:
 target.write_text(s)
 (root/'.well-known').mkdir(exist_ok=True)
 (root/'.well-known/nabu-project.json').write_text(manifest_text)
 print('Built standalone.html and Nabu project manifest:',len(s.encode()),'bytes')
