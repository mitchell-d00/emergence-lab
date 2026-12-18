"""Create a portable single HTML file; runtime has no dependencies."""
from pathlib import Path
import argparse
import re
root=Path(__file__).resolve().parent
s=(root/'index.html').read_text()
s=re.sub(r'<link rel="stylesheet" href="style\.css(?:\?[^"]*)?">',lambda _: '<style>\n'+(root/'style.css').read_text()+'\n</style>',s)
for name in ['engine.js','guide.js','fieldkit.js','music.js','lessons.js','app.js']:
 s=re.sub(r'<script defer src="'+re.escape(name)+r'(?:\?[^"]*)?"></script>',lambda _: '<script>\n'+(root/name).read_text().replace('</script','<\\/script')+'\n</script>',s)
# Inline scripts run only once the body exists, just like the deferred source scripts.
scripts=[]
s=re.sub(r'<script>(.*?)</script>',lambda m:scripts.append(m.group(0)) or '',s,flags=re.S)
s=s.replace('</body>','\n'+'\n'.join(scripts)+'\n</body>')
parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
s=re.sub(r'(?m)^[ \t]+$','',s)
target=root/'standalone.html'
if args.check:
 assert target.read_text()==s,'Standalone is stale: python build.py'
 print('Standalone matches the source files.')
else:target.write_text(s);print('Built standalone.html:',len(s.encode()),'bytes')
