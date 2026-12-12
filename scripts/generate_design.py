"""Generate original profile artwork. Existing hero files are deliberately untouched."""
from pathlib import Path
from html import escape
import json
ROOT = Path(__file__).resolve().parents[1]
THEMES = {'dark': ('#0D1117', '#161B22', '#30363D', '#E6EDF3', '#9DA9B8', '#A5B4FC', '#38BDF8'), 'light': ('#F6F8FA', '#FFFFFF', '#D0D7DE', '#182230', '#526174', '#4F46E5', '#0369A1')}
PROJECTS = [
 ('graph-n4j','Graph N4J','CODE INTELLIGENCE', ['Parse source. Resolve relationships.', 'Explore a searchable code graph.'], 'Python · Tree-sitter · Neo4j'),
 ('dumgpt','DumbGPT','LANGUAGE MODELS', ['GPT-2-style causal transformer.', 'From-scratch training and inference.'], 'Python · PyTorch · Gradio'),
 ('routemymodel','RouteMyModel','MODEL INFRASTRUCTURE', ['Workspace-scoped inference routing.', 'Quarantined artifact validation.'], 'FastAPI · PostgreSQL · Redis · MinIO'),
 ('lumen','Lumen Browser','BROWSER ENGINEERING', ['Linux browser with a typed shell bridge.', 'Restricted prototype; not production-ready.'], 'Rust · GTK · WebKitGTK · React')]
def text(x,y,value,size=16,color='fg',**attrs):
    more=' '.join(f'{k.replace("_","-")}="{v}"' for k,v in attrs.items())
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{C[color]}" {more}>{escape(value)}</text>'
def box(x,y,w,h,label):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="url(#panel)" stroke="{C["accent"]}"/>'+text(x+w/2,y+h/2+5,label,14,text_anchor='middle')
def path(d,color='accent'):
    return f'<path d="{d}" fill="none" stroke="{C[color]}" stroke-width="2"/>'
def svg(w,h,title,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title><defs><linearGradient id="panel" x2="1" y2="1"><stop stop-color="{C["surface"]}"/><stop offset="1" stop-color="{C["bg"]}"/></linearGradient></defs><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{C["bg"]}" stroke="{C["border"]}"/><g font-family="system-ui, sans-serif">{body}</g></svg>\n'
def picture(path,alt,width='100%'):
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="{path}-dark.svg"><img src="{path}-light.svg" width="{width}" alt="{escape(alt,quote=True)}"></picture>'
def generate():
    global C
    for theme,colors in THEMES.items():
        C=dict(zip(['bg','surface','border','fg','muted','accent','blue'],colors))
        for i,(slug,name,domain,desc,stack) in enumerate(PROJECTS):
            body=text(26,34,f'0{i+1} / {domain}',12,'accent',letter_spacing='1.5')+text(26,74,name,30,font_weight='600')
            if i==0:
                body+=path('M75 165L225 120L370 168L225 216Z M75 165H370 M225 120V216','border')
                body+=path('M75 165L225 120L370 168','blue')
                body+=text(115,126,'CONTAINS',10,'accent')+text(283,126,'HAS_METHOD',10,'accent')+text(280,219,'CALLS',10,'muted')
                for x,y,label in [(75,165,'FILE'),(225,120,'CLASS'),(370,168,'METHOD'),(225,216,'FUNC')]:
                    body+=f'<circle cx="{x}" cy="{y}" r="23" fill="{C["surface"]}" stroke="{C["blue"]}"/>'+text(x,y+4,label,10,text_anchor='middle')
            elif i==1:
                body+=path('M55 163H425 M145 145V112H345V145','blue')
                for x,w,label in [(25,80,'Tokens'),(125,100,'Attention'),(245,85,'MLP'),(350,90,'Logits')]: body+=box(x,145,w,38,label)
                body+=text(235,208,'Causal attention · pre-norm · residuals',13,'muted',text_anchor='middle')
            elif i==2:
                body+=path('M100 165H160 M280 165H315V125H345 M315 165H345 M315 165V205H345','blue')
                body+=box(24,145,76,40,'API key')+box(160,145,120,40,'Gateway')
                for y,label in [(108,'GGUF'),(148,'Local API'),(188,'Demo')]: body+=box(345,y,95,34,label)
                body+=text(190,225,'Workspace access + rate limiting',13,'muted',text_anchor='middle')
            else:
                body+=f'<path d="M75 120L108 205H42Z" fill="url(#panel)" stroke="{C["accent"]}"/>'
                body+=path('M25 162H58L95 150H115 M58 162L100 177H140 M58 162L105 210H165','blue')
                for x,y,w,label in [(115,112,300,'React / TypeScript shell'),(140,155,250,'Typed command bridge'),(165,198,200,'Rust host + WebKitGTK')]: body+=box(x,y,w,33,label)
            body+=text(26,274,desc[0],16)+text(26,298,desc[1],16)+path('M26 318H434','border')+text(26,345,stack,13,'muted')
            (ROOT/f'assets/projects/{slug}-{theme}.svg').write_text(svg(460,365,name+' — '+' '.join(desc),body))
        body=text(32,38,'CONNECTED BY DESIGN',13,'accent',letter_spacing='2')
        body+=path('M355 110H445 M35 110H18V252H240 M765 110H782V252H560 M400 276V284 M400 314V340','blue')
        for x,y,w,label in [(35,86,320,'Software Engineering'),(445,86,320,'Artificial Intelligence'),(240,228,320,'System Design'),(240,340,320,'DevOps & Infrastructure')]: body+=box(x,y,w,48,label)
        for x,y,label in [(195,163,'Interfaces · APIs · testing · tooling'),(605,163,'Deep learning · LLMs · RAG · agents'),(400,304,'Scale · data · networks · reliability'),(400,416,'Foundational & developing knowledge')]: body+=text(x,y,label,15,'muted',text_anchor='middle')
        body+=text(605,190,'Deep learning: a focus for further study',14,'accent',text_anchor='middle')
        (ROOT/f'assets/diagrams/domains-{theme}.svg').write_text(svg(800,445,'Software and AI meet in system design, supported by infrastructure',body))
if __name__=='__main__':
    generate()
    print('Generated eight project cards and two domain diagrams.')
