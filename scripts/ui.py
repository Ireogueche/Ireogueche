"""Shared drawing kit for the profile terminal."""
from html import escape
BG,PANEL,LINE='#060912','#0b1224','#1e2c4f'
TXT,DIM,CY,BL,PU,GR,YE,RD='#c9d6ea','#6b7a99','#38e1ff','#4d8dff','#b48cff','#3ddc97','#ffd166','#ff5f6d'
CSS='''text{font-family:'JetBrains Mono','DejaVu Sans Mono',Consolas,Menlo,monospace;white-space:pre}
.in{animation:in .25s ease-out both}@keyframes in{from{opacity:0;transform:translateY(3px)}to{opacity:1;transform:none}}
.led{animation:led 1.6s steps(1) infinite}@keyframes led{50%{opacity:.2}}
.cur{animation:led 1s steps(1) infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}'''

def t(x,y,s,c=TXT,size=14,bold=False,delay=None,anchor=None,cls=''):
    a=f' font-weight="700"' if bold else ''
    if anchor: a+=f' text-anchor="{anchor}"'
    if delay is not None: cls+=' in'; a+=f' style="animation-delay:{delay:.2f}s"'
    if cls: a+=f' class="{cls.strip()}"'
    fit='' if anchor or len(s)<2 else f' textLength="{len(s)*size*0.6:.1f}" lengthAdjust="spacingAndGlyphs"'
    return f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}"{a}{fit} xml:space="preserve">{escape(s)}</text>'

def parts(x,y,seq,size=14,delay=None):
    out=[]
    for s,c in seq:
        out.append(t(x,y,s,c,size,delay=delay)); x+=len(s)*size*0.6
    return ''.join(out)

def prompt(x,y,cmd,path='~',size=14,delay=None):
    return parts(x,y,[('shepherd',GR),('@',DIM),('kali',BL),(':',DIM),(path,PU),('$ ',DIM),(cmd,TXT)],size,delay)

def panel(x,y,w,h,title,accent=CY):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{PANEL}" stroke="{LINE}"/>'
            f'<rect x="{x+12}" y="{y}" width="46" height="2" fill="{accent}"/>'
            +t(x+14,y+22,title,accent,12,True)
            +f'<line x1="{x+1}" y1="{y+32}" x2="{x+w-1}" y2="{y+32}" stroke="{LINE}"/>'
            +led(x+w-16,y+17,GR,(x+y)%7/5))

def led(x,y,c=GR,d=0):
    return f'<circle cx="{x}" cy="{y}" r="4" fill="{c}" class="led" style="animation-delay:{d:.1f}s"/>'

def frame(w,h,body,label,top=False,bottom=False):
    """One horizontal slice of the window: side borders line up between slices."""
    if top: shape=f'<path d="M1 {h}V12Q1 1 12 1H{w-12}Q{w-1} 1 {w-1} 12V{h}"'
    elif bottom: shape=f'<path d="M1 0V{h-12}Q1 {h-1} 12 {h-1}H{w-12}Q{w-1} {h-1} {w-1} {h-12}V0"'
    else: shape=f'<path d="M1 0V{h}M{w-1} 0V{h}"'
    fill=(f'<path d="M1 {h}V12Q1 1 12 1H{w-12}Q{w-1} 1 {w-1} 12V{h}Z" fill="{BG}"/>' if top else
          f'<path d="M1 0V{h-12}Q1 {h-1} 12 {h-1}H{w-12}Q{w-1} {h-1} {w-1} {h-12}V0Z" fill="{BG}"/>' if bottom else
          f'<rect x="1" width="{w-2}" height="{h}" fill="{BG}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">'
            f'<style>{CSS}</style>{fill}{body}{shape} fill="none" stroke="#2b4474" stroke-width="2"/></svg>')
