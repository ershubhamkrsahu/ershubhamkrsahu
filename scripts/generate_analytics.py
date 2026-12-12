"""Fetch public-scoped GitHub data and render aggregate charts without repository names."""
import argparse
from collections import Counter
from datetime import date
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import time
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
USER = 'ershubhamkrsahu'
QUERY = '''query($login:String!,$cursor:String){user(login:$login){
contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount contributionLevel color}}}}
repositories(first:100,after:$cursor,privacy:PUBLIC,ownerAffiliations:OWNER){totalCount pageInfo{hasNextPage endCursor} nodes{isFork stargazerCount forkCount languages(first:100){edges{size node{name}}}}}}
rateLimit{remaining resetAt}}'''

def api(path, fields=()):
    command=['gh','api',path,'--method','POST' if path=='graphql' else 'GET']
    for key,value in fields: command+=['-f',key+'='+value]
    for attempt in range(3):
        result=subprocess.run(command,capture_output=True,text=True)
        if result.returncode==0:
            data=json.loads(result.stdout)
            if 'errors' in data: raise RuntimeError('GitHub returned GraphQL errors; keeping previous assets')
            return data
        if attempt<2: time.sleep(2**attempt)
    raise RuntimeError('GitHub API request failed; keeping previous assets')

class PublicCalendar(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids={}; self.counts={}; self.levels={}; self.current=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='td' and 'data-date' in a:
            self.ids[a['id']]=a['data-date']; self.levels[a['data-date']]=int(a['data-level'])
        if tag=='tool-tip': self.current=a.get('for')
    def handle_data(self,data):
        if self.current in self.ids:
            m=re.match(r'(No|[\d,]+) contributions? on ',data.strip())
            if m: self.counts[self.ids[self.current]]=0 if m[1]=='No' else int(m[1].replace(',',''))
    def handle_endtag(self,tag):
        if tag=='tool-tip': self.current=None

def collect():
    cursor=None; repos=[]; calendar=None
    while True:
        fields=[('query',QUERY),('login',USER)]
        if cursor: fields.append(('cursor',cursor))
        data=api('graphql',fields)['data']; user=data['user']
        if data['rateLimit']['remaining']<20: raise RuntimeError('GitHub API budget low; retry next scheduled run')
        calendar=user['contributionsCollection']['contributionCalendar']
        page=user['repositories'];repos.extend(page['nodes'])
        if not page['pageInfo']['hasNextPage']: break
        cursor=page['pageInfo']['endCursor']
    # Verify every day against the anonymous public view before publishing any calendar.
    public=subprocess.run(['curl','-fsSL','--retry','2','--max-time','30',f'https://github.com/users/{USER}/contributions'],check=True,capture_output=True,text=True)
    parser=PublicCalendar();parser.feed(public.stdout)
    days=[d for w in calendar['weeks'] for d in w['contributionDays']]
    assert len(days)>=350 and sum(d['contributionCount'] for d in days)==calendar['totalContributions']
    assert len(parser.counts)>=350, 'Public calendar incomplete'
    # Anonymous calendar is authoritative: viewer-dependent dates can differ from GraphQL.
    levels=['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE']
    for d in days:
        d['contributionCount']=parser.counts[d['date']]
        d['contributionLevel']=levels[parser.levels[d['date']]]
    calendar['totalContributions']=sum(d['contributionCount'] for d in days)
    langs=Counter()
    for repo in repos:
        if not repo['isFork']:
            for edge in repo['languages']['edges']: langs[edge['node']['name']]+=edge['size']
    counts={}
    for label,query in {'Pull requests':f'author:{USER} type:pr is:public','Issues':f'author:{USER} type:issue is:public','PRs reviewed':f'reviewed-by:{USER} type:pr is:public','External PRs':f'author:{USER} type:pr is:public -user:{USER}'}.items():
        counts[label]=api('search/issues',[('q',query),('per_page','1')])['total_count']
    return {'user':USER,'as_of':days[-1]['date'],'source':'GitHub GraphQL public repositories; anonymous GitHub contribution calendar; public issue search', 'calendar':calendar,'languages':dict(langs),'counts':counts,'repositories':len(repos),'stars':sum(r['stargazerCount'] for r in repos),'forks':sum(r['forkCount'] for r in repos)}

def streaks(days):
    longest=run=0
    for d in days:
        run=run+1 if d['contributionCount'] else 0; longest=max(longest,run)
    # An unfinished current day does not break yesterday's active streak.
    recent=days[:-1] if days and days[-1]['contributionCount']==0 else days
    current=0
    for d in reversed(recent):
        if not d['contributionCount']: break
        current+=1
    return current,longest

def render(data,out):
    days=[d for w in data['calendar']['weeks'] for d in w['contributionDays']]
    current,longest=streaks(days)
    for theme,bg,fg,muted,accent in [('dark','#0D1117','#E6EDF3','#9DA9B8','#A5B4FC'),('light','#F6F8FA','#182230','#526174','#4F46E5')]:
        def text(x,y,s,size=15,color=None): return f'<text x="{x}" y="{y}" fill="{color or fg}" font-size="{size}">{escape(str(s))}</text>'
        def save(name,title,body,height):
            svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {height}" role="img"><title>{escape(title)}</title><rect width="800" height="{height}" rx="14" fill="{bg}"/><g font-family="system-ui, sans-serif">'+text(28,35,title,19,accent)+body+text(28,height-18,'GitHub · '+data['as_of']+' · public data / publicly visible calendar',12,muted)+'</g></svg>'
            ET.fromstring(svg);(out/f'{name}-{theme}.svg').write_text(svg)
        values=[('Contributions',data['calendar']['totalContributions']),('Public repos',data['repositories']),('Stars',data['stars']),('Forks',data['forks'])]
        body=''
        for i,(label,value) in enumerate(values): body+=text(28+i*192,85,value,30)+text(28+i*192,115,label,14,muted)
        body+=text(28,151,'Contributions: displayed calendar window; repository counts: current public totals.',13,muted)
        save('overview','Engineering activity',body,195)
        body=''.join(text(28+i*255,86,n,30)+text(28+i*255,116,label,14,muted) for i,(label,n) in enumerate([('Calendar contributions',sum(d['contributionCount'] for d in days)),('Current streak · days',current),('Longest in window · days',longest)]))
        body+=text(28,151,days[0]['date']+' → '+days[-1]['date']+' · GitHub calendar days · activity is not a measure of ability',13,muted)
        save('streak','Contribution rhythm',body,195)
        window=days[-90:];peak=max(1,max(d['contributionCount'] for d in window))
        pts=' '.join(f'{30+i*740/(len(window)-1):.1f},{175-d["contributionCount"]*115/peak:.1f}' for i,d in enumerate(window))
        body=f'<path d="M30 175H770" stroke="{muted}"/><polyline points="{pts}" fill="none" stroke="{accent}" stroke-width="2"/>'+text(30,205,window[0]['date'],12,muted)+text(660,205,window[-1]['date'],12,muted)+text(30,60,f'Peak: {peak} / day',12,muted)
        save('activity','Daily contributions · trailing 90 days',body,245)
        lang=sorted(data['languages'].items(),key=lambda x:-x[1]);total=sum(v for _,v in lang)
        body=text(28,62,'Bytes in owned public non-fork repositories; not time spent or proficiency.',13,muted)
        for i,(label,value) in enumerate(lang[:6]):
            y=96+i*32;body+=text(28,y,label,14)+f'<rect x="220" y="{y-13}" width="{value/total*450:.1f}" height="15" rx="3" fill="{accent}"/>'+text(690,y,f'{value/total:.1%}',13)
        save('languages','Language composition',body,320)
        body=''
        for i,(label,value) in enumerate(data['counts'].items()): body+=text(28+i*192,85,value,30)+text(28+i*192,115,label,14,muted)
        body+=text(28,150,'All-time public search totals; reviewed PRs ≠ individual review events.',13,muted)
        body+=text(28,174,'External PRs exclude repositories owned by this account.',13,muted)
        save('engagement','Open-source engagement',body,215)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--snapshot',type=Path);parser.add_argument('--output',type=Path,default=ROOT/'generated/analytics');args=parser.parse_args()
    data=json.loads(args.snapshot.read_text()) if args.snapshot else collect()
    args.output.mkdir(parents=True,exist_ok=True)
    render(data,args.output);(args.output/'public-data.json').write_text(json.dumps(data,indent=2)+'\n')
    print('Generated 10 aggregate SVGs from verified public data.')
