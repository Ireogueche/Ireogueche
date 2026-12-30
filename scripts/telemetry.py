"""Draws assets/telemetry*.svg from the GitHub API. Run by the 'telemetry' workflow."""
import json,os,sys,datetime as dt,urllib.request
from pathlib import Path
from ui import *
USER='Ireogueche'
ASSETS=Path(__file__).resolve().parent.parent/'assets'

def gql(q,**v):
    req=urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':q,'variables':v}).encode(),{'Authorization':'bearer '+os.environ['GITHUB_TOKEN']})
    r=json.load(urllib.request.urlopen(req,timeout=30))
    if r.get('errors'): sys.exit(str(r['errors']))
    return r['data']

def fetch():
    u=gql('''query($u:String!){user(login:$u){followers{totalCount}
      repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount nodes{stargazerCount languages(first:10){edges{size node{name color}}}}}
      contributionsCollection{contributionYears}}}''',u=USER)['user']
    days={}
    for y in u['contributionsCollection']['contributionYears']:
        c=gql('query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}',
              u=USER,f=f'{y}-01-01T00:00:00Z',t=f'{y}-12-31T23:59:59Z')
        for w in c['user']['contributionsCollection']['contributionCalendar']['weeks']:
            for d in w['contributionDays']: days[d['date']]=d['contributionCount']
    langs={}
    for r in u['repositories']['nodes']:
        for e in r['languages']['edges']:
            n=e['node']['name']; size,col=langs.get(n,(0,e['node']['color'] or CY)); langs[n]=(size+e['size'],col)
    today=dt.date.today().isoformat()
    seq=[days[k] for k in sorted(days) if k<=today]
    best=run=0
    for n in seq:
        run=run+1 if n else 0; best=max(best,run)
    tail=seq[:-1] if seq and not seq[-1] else seq   # today may still be empty
    cur=0
    for n in reversed(tail):
        if not n: break
        cur+=1
    return dict(repos=u['repositories']['totalCount'],stars=sum(r['stargazerCount'] for r in u['repositories']['nodes']),
        followers=u['followers']['totalCount'],total=sum(seq),current=cur,longest=best,
        langs=sorted(langs.items(),key=lambda k:-k[1][0])[:5],recent=seq[-60:],synced=today)

def draw(d,mob):
    W=520 if mob else 900
    o=prompt(24,26,f'github-monitor --user {USER}',size=12 if mob else 14)
    val=lambda k:'--' if d is None else f'{d[k]:,}'
    def block(x,y,w,title,items,accent):
        s=panel(x,y,w,180,title,accent)
        for i,(k,key,c) in enumerate(items):
            s+=t(x+18,y+64+i*31,k,DIM,13)+t(x+w-18,y+65+i*31,val(key),c,18,True,anchor='end')
        return s
    stats=[('public repos','repos',CY),('stars earned','stars',YE),('followers','followers',PU),('contributions','total',GR)]
    def lang(x,y,w):
        s=panel(x,y,w,180,'top languages',PU)
        if not d or not d['langs']: return s+t(x+18,y+70,'awaiting data',DIM,13)
        total=sum(v[0] for _,v in d['langs'])
        for i,(n,(size,col)) in enumerate(d['langs']):
            yy=y+56+i*25; pct=size/total
            s+=t(x+18,yy,n[:14],TXT,12)+f'<rect x="{x+124}" y="{yy-9}" width="{w-192}" height="8" rx="4" fill="{LINE}"/><rect x="{x+124}" y="{yy-9}" width="{max(4,(w-192)*pct):.0f}" height="8" rx="4" fill="{col}"/>'+t(x+w-14,yy,f'{pct:.0%}',DIM,12,anchor='end')
        return s
    def streak(x,y,w):
        s=panel(x,y,w,180,'contribution streak',GR)
        s+=t(x+w/2,y+100,val('current'),CY,48,True,anchor='middle')+t(x+w/2,y+124,'day current streak',DIM,13,anchor='middle')
        return s+t(x+w/2,y+158,f'longest: {val("longest")} days',PU,13,True,anchor='middle')
    def graph(y):
        s=panel(18,y,W-36,180,'activity · last 60 days',CY)
        base,left,width=y+158,34,W-68
        for g in range(4): s+=f'<line x1="{left}" x2="{left+width}" y1="{base-g*34}" y2="{base-g*34}" stroke="{LINE}" stroke-dasharray="3 5"/>'
        if not d: return s+t(W/2,y+102,'awaiting first sync',DIM,13,anchor='middle')
        r=d['recent']; top=max(r+[1]); step=width/max(1,len(r)-1)
        pts=' '.join(f'{left+i*step:.1f},{base-v/top*108:.1f}' for i,v in enumerate(r))
        s+=f'<polygon points="{left},{base} {pts} {left+(len(r)-1)*step:.1f},{base}" fill="{BL}" opacity=".18"/><polyline points="{pts}" fill="none" stroke="{CY}" stroke-width="2"/>'
        return s+t(W-40,y+22,f'peak {max(r)}/day',DIM,12,anchor='end')
    if mob:
        o+=block(18,42,484,'stats',stats,CY)+lang(18,232,484)+streak(18,422,484)+graph(612); H=822
    else:
        o+=block(18,42,280,'stats',stats,CY)+lang(310,42,330)+streak(652,42,230)+graph(234); H=452
    o+=t(24,H-12,'last sync: '+(d['synced'] if d else 'pending'),DIM,11)
    return frame(W,H-0,o,'GitHub statistics, languages, streak and activity graph')

if __name__=='__main__':
    d=None if '--placeholder' in sys.argv else fetch()
    (ASSETS/'telemetry.svg').write_text(draw(d,False))
    (ASSETS/'telemetry-m.svg').write_text(draw(d,True))
