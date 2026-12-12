"""Only embed assets that exist; absent integrations get honest text fallbacks."""
from pathlib import Path
import argparse
ROOT=Path(__file__).resolve().parents[1]
START='<!-- dashboard:start -->';END='<!-- dashboard:end -->'

def picture(root,stem,alt):
    if all((root/f'generated/{stem}-{theme}.svg').is_file() for theme in ['light','dark']):
        return f'<picture><source media="(prefers-color-scheme: dark)" srcset="generated/{stem}-dark.svg"><img src="generated/{stem}-light.svg" width="100%" alt="{alt}"></picture>\n'
    return f'*{alt}: awaiting the first successful automated generation. [Generation details](docs/profile/automation.md).*\n'

def render(root=ROOT):
    def pic(stem,alt): return picture(root,stem,alt)
    s=START+'\n## GitHub engineering activity\n\n'
    s+='Public repository aggregates and the contribution calendar visible on GitHub. The calendar may include anonymized private contributions already made public in account settings. Activity counts describe participation, not engineering ability.\n\n'
    s+=pic('analytics/overview','GitHub activity overview')+'\n'+pic('analytics/activity','Daily contributions over the last 90 days')+'\n'+pic('contributions/calendar','Isometric contribution calendar')+'\n'
    s+='<details>\n<summary>Language composition, contribution rhythm and advanced analytics</summary>\n\n'
    s+=pic('analytics/languages','Language composition by public repository bytes')+'\n'+pic('analytics/streak','Current and longest contribution streak within the displayed calendar window')+'\n'
    s+=pic('summary/repos-per-language','Summary Cards: public repositories by primary language')+'\n'+pic('summary/productive-time','Summary Cards: sampled commit hours in Asia/Kolkata')+'\n'
    s+='Language composition and repository counts are not proficiency scores. Commit-hour distributions reflect the upstream sample, not a complete working-hours record.\n\n'
    s+=pic('metrics/habits','Lowlighter Metrics: recent public activity patterns')+'\n</details>\n\n## Contribution visualizations\n\n'
    s+=pic('contributions/pacman','Pac-Man traversing my real GitHub contribution calendar')+'\n'
    s+='<details>\n<summary>Contribution snake</summary>\n\n'+pic('contributions/snake','Snake animation generated from my GitHub contribution calendar')+'\n</details>\n\n'
    s+='[View the accessible GitHub contribution history](https://github.com/ershubhamkrsahu?tab=overview). Animations are supplementary; the activity chart above provides a static view.\n'+END
    p=root/'README.md';r=p.read_text()
    if START in r: r=r[:r.index(START)]+s+r[r.index(END)+len(END):]
    else: r=r.replace('## Open-source contributions',s+'\n\n## Open-source contributions')
    a='<!-- engagement:start -->';b='<!-- engagement:end -->';block=a+'\n'+pic('analytics/engagement','Public pull requests, issues and reviewed pull requests')+b
    if a in r: r=r[:r.index(a)]+block+r[r.index(b)+len(b):]
    else: r=r.replace('## Open-source contributions\n','## Open-source contributions\n\n'+block+'\n')
    p.write_text(r)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=ROOT);args=parser.parse_args();render(args.root)
