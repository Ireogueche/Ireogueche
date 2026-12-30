"""Renders the terminal window (desktop + phone) with live GitHub data."""
import json,os,sys,datetime as dt,urllib.request
from html import escape
from pathlib import Path

USER='Ireogueche'
HERE=Path(__file__).resolve().parent
ASSETS=HERE.parent/'assets'
BG,BAR,EDGE='#0c0e12','#1a1d23','#2b2f38'
FG,DIM,WHITE,GREEN,BLUE='#c3c8d1','#687080','#eef0f4','#2eb398','#4a8fe7'

# ---------------------------------------------------------------- data
def gql(q,**v):
    req=urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':q,'variables':v}).encode(),
                               {'Authorization':'bearer '+os.environ['GITHUB_TOKEN']})
    r=json.load(urllib.request.urlopen(req,timeout=30))
    if r.get('errors'): sys.exit(str(r['errors']))
    return r['data']

def fetch():
    u=gql('''query($u:String!){user(login:$u){followers{totalCount}
      repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount nodes{stargazerCount languages(first:10){edges{size node{name}}}}}
      contributionsCollection{contributionYears}}}''',u=USER)['user']
    days={}
    for y in u['contributionsCollection']['contributionYears']:
        c=gql('query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){contributionsCollection(from:$f,to:$t){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}',
              u=USER,f=f'{y}-01-01T00:00:00Z',t=f'{y}-12-31T23:59:59Z')
        for w in c['user']['contributionsCollection']['contributionCalendar']['weeks']:
            for d in w['contributionDays']: days[d['date']]=d['contributionCount']
    langs={}
    repos=u['repositories']
    for r in repos['nodes']:
        for e in r['languages']['edges']:
            langs[e['node']['name']]=langs.get(e['node']['name'],0)+e['size']
    today=dt.date.today()
    return dict(repos=repos['totalCount'],stars=sum(r['stargazerCount'] for r in repos['nodes']),
        followers=u['followers']['totalCount'],total=sum(days.values()),
        langs=sorted(langs.items(),key=lambda k:-k[1])[:5],
        recent=[days.get((today-dt.timedelta(i)).isoformat(),0) for i in range(59,-1,-1)],
        synced=today.isoformat())

# ---------------------------------------------------------------- terminal
class Term:
    def __init__(s,W,fs):
        s.W,s.fs,s.cw,s.lh=W,fs,fs*.6,round(fs*1.42)
        s.y,s.t,s.o,s.css,s.n=92,0.2,[],[],0

    def text(s,x,y,segs,fs=None,delay=None):
        fs=fs or s.fs
        n=sum(len(a) for a,*_ in segs)
        if not n: return ''
        body=''.join(f'<tspan fill="{c}"{" font-weight=\"700\"" if b else ""}>{escape(a)}</tspan>' for a,c,*b in segs)
        anim=f' class="o" style="animation-delay:{delay:.3f}s"' if delay is not None else ''
        return f'<text x="{x}" y="{y}" font-size="{fs}" textLength="{n*fs*.6:.1f}" lengthAdjust="spacingAndGlyphs" xml:space="preserve"{anim}>{body}</text>'

    def line(s,segs=(),step=.02,x=16):
        if isinstance(segs,str): segs=[(segs,FG)]
        s.o.append(s.text(x,s.y,segs,delay=s.t)); s.y+=s.lh; s.t+=step

    def prompt(s,cmd=None):
        """Kali two-line prompt; types cmd, or leaves a blinking cursor."""
        x,y,cw,lh,at=16,s.y,s.cw,s.lh,s.t
        s.o.append(f'<path class="o" style="animation-delay:{at:.3f}s" d="M{x+cw*2} {y-s.fs*.3}H{x+2}V{y+lh-s.fs*.3}H{x+cw*2}" fill="none" stroke="{GREEN}" stroke-width="1.4"/>')
        s.o.append(s.text(x+cw*2.5,y,[('(',GREEN),('shepherd㉿kali',BLUE,1),(')-[',GREEN),('~',WHITE,1),(']',GREEN)],delay=at))
        y+=lh; s.y=y+lh+4
        s.o.append(s.text(x+cw*2.5,y,[('$',BLUE,1)],delay=at))
        cx=x+cw*4.5
        cur=f'x="{cx}" y="{y-s.fs*.85:.1f}" width="{cw:.1f}" height="{s.fs*1.1:.1f}" fill="{WHITE}"'
        if cmd is None:
            s.o.append(f'<g class="o" style="animation-delay:{at:.3f}s"><rect class="blink" {cur}/></g>'); return
        wait,per=.22,.024
        for i,ch in enumerate(cmd):
            if ch!=' ': s.o.append(s.text(f'{cx+i*cw:.1f}',y,[(ch,WHITE)],delay=at+wait+i*per))
        dur=len(cmd)*per; k=f'k{s.n}'; s.n+=1
        s.css.append(f'@keyframes {k}{{to{{transform:translateX({len(cmd)*cw:.1f}px)}}}}'
                     f'.{k}{{animation:vis {wait+dur+.1:.2f}s {at:.2f}s,{k} {dur:.2f}s steps({len(cmd)}) {at+wait:.2f}s both}}')
        s.o.append(f'<rect class="{k}" opacity="0" {cur}/>')
        s.t=at+wait+dur+.12

    def gap(s,n=.6): s.y+=s.lh*n

def render(d,mobile,kali,banner,art,shade):
    W=520 if mobile else 900
    T=Term(W,12 if mobile else 14)
    T.prompt('whoami'); T.line('shepherd'); T.gap()

    T.prompt('figlet -f slant IREOGUECHE')
    bfs=12 if mobile else 18
    for l in banner:
        T.o.append(T.text((W-max(map(len,banner))*bfs*.6)/2,T.y,[(l,WHITE,1)],fs=bfs,delay=T.t)); T.y+=bfs*1.08; T.t+=.03
    T.gap()

    T.prompt('neofetch --source portrait.txt')
    afs=7.6 if mobile else 8
    alh=afs*.6/.55
    top,t0=T.y-6,T.t
    grays=['#4a4f58','#5f656f','#777d87','#90959e','#a9aeb6','#c3c7ce','#dee1e6','#ffffff']
    for i,(l,q) in enumerate(zip(art,shade)):
        segs=[]; last=None
        for ch,g in zip(l,q):
            c=grays[int(g)] if g!=' ' else BG
            if c==last: segs[-1]=(segs[-1][0]+ch,c,1)
            else: segs.append((ch,c,1))
            last=c
        T.o.append(T.text(16,f'{top+(i+1)*alh:.1f}',segs,fs=afs,delay=t0+i*.016))
    bottom=top+len(art)*alh
    info=[('name','Divinegift Ireogueche'),('user',USER),('location','Nigeria'),('education','Law'),
          ('focus','Cybersecurity'),('','Information security'),('','Privacy'),('','Networking'),('','Python'),('','Technology law')]
    x,y=(16,bottom+34) if mobile else (562,top+(bottom-top)/2-135)
    t=t0+.3
    for segs in [[('shepherd',BLUE,1),('@',FG),('kali',BLUE,1)],[('-'*13,DIM)]]+[[(f'{k:<11}',BLUE,1),(v,FG)] for k,v in info]:
        T.o.append(T.text(x,y,segs,delay=t)); y+=T.lh+3; t+=.06
    T.y=(y if mobile else bottom)+28; T.t=max(t,t0+len(art)*.016)+.1

    T.prompt("grep -v '^#' ~/interests.conf")
    for k,v in [('security','concepts, threat awareness'),('networking','protocols, fundamentals'),('python','scripting, tooling'),
                ('privacy','data protection, digital rights'),('tech_law','where law meets technology')]:
        T.line([(f'{k:<12}',FG),('= ',DIM),(v,FG)])
    T.gap()

    T.prompt('cat ~/environment/tools.txt')
    T.line([(f'{"TOOL":<14}{"AREA":<24}STATUS',DIM,1)])
    for n,a,st in [('Python','programming','learning'),('Linux','operating system','learning'),('Kali Linux','security distribution','learning'),
                   ('Git','version control','exploring'),('GitHub','collaboration','exploring'),('Nmap','network discovery','studying'),
                   ('Wireshark','packet analysis','studying'),('Burp Suite','web security testing','studying')]:
        T.line(f'{n:<14}{a:<24}{st}')
    T.gap()

    T.prompt(f'./github-monitor --user {USER}')
    # progress bar fills quickly, one block at a time
    pre='[*] querying GitHub  ['
    T.o.append(T.text(16,T.y,[(pre,FG),(' '*24,FG),(']',FG)],delay=T.t))
    for i in range(24):
        T.o.append(T.text(f'{16+(len(pre)+i)*T.cw:.1f}',T.y,[('#',GREEN)],delay=T.t+i*.02))
    T.t+=.55
    T.o.append(T.text(16+(len(pre)+26)*T.cw,T.y,[('done' if d else 'pending',GREEN)],delay=T.t)); T.y+=T.lh*1.4
    if not d:
        T.line([('[!] awaiting first sync',DIM)])
    else:
        T.line(f'public repos  {d["repos"]:<8,}followers      {d["followers"]:,}')
        T.line(f'stars         {d["stars"]:<8,}contributions  {d["total"]:,}')
        T.gap(.5)
        T.line([('LANGUAGES',DIM,1)])
        total=sum(v for _,v in d['langs']) or 1
        for n,v in d['langs']:
            f=round(30*v/total)
            T.line([(f'{n[:13]:<14}',FG),('#'*f,WHITE),('.'*(30-f),EDGE),(f'{v/total:>6.0%}',DIM)])
        T.gap(.5)
        r=d['recent']; peak=max(r) or 1; H=6
        T.line([(f'CONTRIBUTIONS, LAST 60 DAYS (peak {max(r)}/day)',DIM,1)])
        hs=[0 if not v else max(1,round(v/peak*H)) for v in r]
        for row in range(H,0,-1):
            T.o.append(T.text(16,T.y,[('  |'+''.join('#' if h>=row else ' ' for h in hs),GREEN)],delay=T.t)); T.y+=T.fs; T.t+=.02
        T.line([('  +'+'-'*60,DIM)])
        T.line([(f'last sync {d["synced"]}',DIM)])
    T.gap()

    T.prompt('tail -n 4 mission.log')
    for l in ['Learn the fundamentals.','Understand systems before testing them.','Test only with permission.','Connect technology with law and privacy.']:
        T.line([('[+] ',GREEN),(l,FG)])
    T.gap()
    T.prompt()

    H=int(T.y+4)
    # window chrome: desktop panel, title bar, menu bar
    c=(f'<rect x=".5" y=".5" width="{W-1}" height="{H}" rx="7" fill="{BG}" stroke="{EDGE}"/>'
       f'<path d="M1 28V8Q1 1 8 1H{W-8}Q{W-1} 1 {W-1} 8V28Z" fill="#14161b"/>'
       f'<path transform="translate(12 6) scale(.7)" d="{kali}" fill="{BLUE}"/>'
       +T.text(40,19,[('1',WHITE,1),('  2  3  4',DIM)],fs=11)
       +T.text(W-16-10*6.6,19,[('kali-linux',DIM)],fs=11)
       +f'<rect x="1" y="28" width="{W-2}" height="44" fill="{BAR}"/><path d="M1 72H{W-1}" stroke="{EDGE}"/>'
       +T.text((W-17*7.2)/2,45,[('shepherd@kali: ~',WHITE,1),(' ',WHITE)],fs=12)
       +f'<path d="M{W-76} 41h10M{W-50} 36h9v9h-9zM{W-25} 36l9 9m0 -9l-9 9" stroke="{FG}" stroke-width="1.3" fill="none"/>'
       +T.text(14,65,[('File   Actions   Edit   View   Help',FG)],fs=11))
    css=('text{font-family:\'JetBrains Mono\',\'DejaVu Sans Mono\',Consolas,Menlo,monospace;white-space:pre}'
         '.o{animation:on 1ms linear both}@keyframes on{from{opacity:0}to{opacity:1}}'
         '@keyframes vis{0%,100%{opacity:1}}'
         '.blink{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}'
         +''.join(T.css)+'@media (prefers-reduced-motion:reduce){*{animation:none!important}}')
    label=('Terminal session: Divinegift Ireogueche, Law, Nigeria. ASCII portrait. Cybersecurity, information security, privacy, networking, Python, technology law.')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H+2}" width="{W}" height="{H+2}" role="img" aria-label="{label}">'
            f'<style>{css}</style>{c}{"".join(T.o)}</svg>'),T.t

if __name__=='__main__':
    if '--sample' in sys.argv:
        d=dict(repos=4,stars=0,followers=0,total=284,langs=[('HTML',59),('JavaScript',14),('TypeScript',10),('CSS',9),('Python',8)],
               recent=[(i*7)%11 if i%4 else 0 for i in range(60)],synced='sample')
    else:
        d=None if '--placeholder' in sys.argv else fetch()
    read=lambda n:(HERE/n).read_text().rstrip('\n').split('\n')
    for mobile,name in [(False,'terminal'),(True,'terminal-m')]:
        svg,secs=render(d,mobile,(HERE/'kali.path').read_text(),read('banner.txt'),read('portrait.txt'),read('portrait.shade'))
        (ASSETS/f'{name}.svg').write_text(svg); print(name,round(secs,1),'s')
