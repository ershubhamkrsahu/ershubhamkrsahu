"""Cache the public summary-card service; no credentials or private data are sent."""
from pathlib import Path
import argparse
import subprocess
from xml.etree import ElementTree as ET

parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=Path('generated/summary'));args=parser.parse_args()
args.output.mkdir(parents=True,exist_ok=True)
failed=[]
cache={}
for theme,upstream in [('light','github'),('dark','github_dark')]:
    for card in ['repos-per-language','productive-time']:
        url=f'https://github-profile-summary-cards.vercel.app/api/cards/{card}?username=ershubhamkrsahu&theme={upstream}&timeZone=Asia%2FKolkata'
        result=subprocess.run(['curl','-fsSL','--retry','2','--max-time','45',url],capture_output=True)
        try:
            assert result.returncode==0
            root=ET.fromstring(result.stdout)
            assert root.tag.endswith('svg') and len(result.stdout)<1000000
            words=' '.join(root.itertext()).lower()
            assert not any(x in words for x in ['something went wrong','api rate limit','could not resolve','mock data'])
            cache[f'{card}-{theme}.svg']=result.stdout
        except (AssertionError,ET.ParseError): failed.append(card+'-'+theme)
if failed: raise SystemExit('Summary fetch failed (previous files untouched): '+', '.join(failed))
for filename,data in cache.items(): (args.output/filename).write_bytes(data)
print('Cached four public summary cards.')
