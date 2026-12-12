"""Validate profile SVGs, local links, identity invariants and immutable workflow refs."""
from pathlib import Path
import argparse
import base64
import re
import math
import subprocess
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]

def validate_svg(path):
    data=path.read_bytes()
    assert 50<len(data)<=3_000_000, f'Invalid asset size: {path}'
    assert b'<!ENTITY' not in data and b'<!DOCTYPE' not in data, f'DTD forbidden: {path}'
    root=ET.fromstring(data)
    assert root.tag=='{http://www.w3.org/2000/svg}svg',path
    assert 'viewBox' in root.attrib or ('width' in root.attrib and 'height' in root.attrib),path
    if 'viewBox' in root.attrib:
        v=[float(x) for x in root.attrib['viewBox'].replace(',',' ').split()]
        assert len(v)==4 and all(math.isfinite(x) for x in v) and v[2]>0 and v[3]>0,path
    for node in root.iter():
        tag=node.tag.split('}')[-1]
        assert tag not in ('script','iframe','audio','video','object','embed','link','meta','form'),f'Unsafe element {tag}: {path}'
        for key,value in node.attrib.items():
            assert not key.split('}')[-1].lower().startswith('on'),f'Event handler: {path}'
            assert not re.search(r'url\(\s*[\"\']?(?!#)[a-zA-Z/]',value),f'External URL: {path}'
            if key.split('}')[-1] in ('href','src'):
                if tag=='image' and value.startswith('data:image/png;base64,'):
                    png=base64.b64decode(value.split(',',1)[1],validate=True)
                    assert png.startswith(b'\x89PNG\r\n\x1a\n') and len(png)<50000,path
                else: assert value.startswith('#'),f'External reference: {path}'
        if tag=='style':
            css=node.text or ''
            assert not re.search(r'@import|url\(\s*["\']?(?!#)[a-zA-Z/]',css),f'External CSS: {path}'
    assert not re.search(rb'(gh[pousr]_[A-Za-z0-9]{25,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[A-Z0-9]{16})',data),path
    return root

def validate_action_refs(source):
    for action in re.findall(r'uses:\s*([^\s]+)', source):
        if action == './upstream-metrics':
            # Local Metrics must come from a SHA-pinned checkout, never a moving branch.
            assert re.search(
                r'uses: actions/checkout@[a-f0-9]{40}\s+with:\s+'
                r'repository: lowlighter/metrics\s+ref: [a-f0-9]{40}\s+'
                r'path: upstream-metrics\s+persist-credentials: false', source), action
        else:
            assert re.search(r'@[a-f0-9]{40}$', action), action

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--assets',type=Path);args=parser.parse_args()
    if args.assets:
        files=list(args.assets.rglob('*.svg'));assert files,'No generated SVGs'
        for path in files: validate_svg(path)
        print(f'Validated {len(files)} generated SVGs');return
    files=list((ROOT/'assets').rglob('*.svg'))+list((ROOT/'generated').rglob('*.svg'))
    for path in files: validate_svg(path)
    # Include new files so a pre-commit check covers the entire proposed publication.
    paths=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=ROOT).decode().split('\0')
    for name in filter(None,paths):
        p=ROOT/name
        if p.suffix in ('.png','.gif'): continue
        data=p.read_bytes()
        assert not re.search(rb'(gh[pousr]_[A-Za-z0-9]{25,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[A-Z0-9]{16}|-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----)',data),f'Potential secret: {name}'
        if p.suffix=='.md':
            content=data.decode()
            assert len(re.findall(r'^```',content,re.M))%2==0,f'Unbalanced Markdown fence: {name}'
            for target in re.findall(r'(?<!!)\[[^\]]+\]\(([^)]+)\)',content):
                if not re.match(r'[a-z]+:|#',target): assert (p.parent/target.split('#')[0]).exists(),f'Missing link: {name}: {target}'
    readme=(ROOT/'README.md').read_text()
    intro=readme.split('## About me')[1].split('## Engineering domains')[0]
    for project in ['Graph N4J','DumbGPT','RouteMyModel','Lumen Browser']: assert project not in intro
    for fact in ['Shubham Kumar Sahu','10 years of programming experience','2028','Ranchi, Jharkhand','Indian Institute of Information Technology, Allahabad']: assert fact in intro
    assert 'Graph N4J GPT' not in readme and 'Skyline Hop' not in readme
    selected=readme.split('## Selected repositories')[1].split('## ')[0]
    links=re.findall(r'href="https://github.com/ershubhamkrsahu/([^"]+)"',selected)
    assert links==['graph-n4j','DumGPT2_124M','RouteMyModel','lumen-browser'],links
    for image in re.findall(r'<img\b[^>]*>',readme): assert re.search(r'alt="[^"]+"',image),image
    for target in re.findall(r'(?:src|srcset)="([^"]+)"',readme):
        assert not target.startswith('http'),f'Profile image should be cached: {target}'
        assert (ROOT/target).is_file(),f'Missing image: {target}'
    for workflow in (ROOT/'.github/workflows').glob('*.yml'):
        s=workflow.read_text()
        validate_action_refs(s)
        assert 'permissions:' in s and 'timeout-minutes:' in s and 'concurrency:' in s,workflow
    print(f'PASS: {len(files)} SVGs, identity, exactly four projects, local image links, alt text and workflow SHA pins.')
if __name__=='__main__': main()
