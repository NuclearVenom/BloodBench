from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor,Color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from pathlib import Path
import sys,math
W,H=A4
L=40;R=W-L;S=R-L
for alias,file in [('S','open-sans/OpenSans-Regular'),('B','open-sans/OpenSans-Bold'),('M','open-sans/OpenSans-Semibold'),('T','noto/NotoSerif-Bold'),('A','noto/NotoSerif-Regular'),('K','dejavu/DejaVuSansMono')]:
    fm.registerFont(TTFont(alias,'/usr/share/fonts/truetype/'+file+'.ttf'))
fm.registerFontFamily('S',normal='S',bold='B',italic='M',boldItalic='B')
fm.registerFontFamily('A',normal='A',bold='T',italic='A',boldItalic='T')
ink='#13293B';muted='#455F70';rule='#CDD8DB';light='#F1F5F6';accent='#AF233B';pink='#FAEDEF';teal='#066D69';blue='#306686';white='#FFFFFF';gold='#8C541A'
palette={'Blood':accent,'C':ink,'C++':'#396C91','Rust':'#914923','Python':'#675493','JS':teal}
def color(x):return HexColor(x) if isinstance(x,str) else x
def mix(c,t,base=white):
    t=max(0,min(t,1)); c=color(c);b=color(base)
    return Color(*[a*t+v*(1-t) for a,v in zip(c.rgb(),b.rgb())])
def width(t,f,s):return fm.stringWidth(str(t),f,s)
def text(x,y,t,s=10,f='S',c=ink,a='l',mw=None):
    t=str(t)
    if mw and width(t,f,s)>mw:
        news=s*mw/width(t,f,s)
        if news<s*.89:print('SHRINK',number,t,round(s,2),round(news,2))
        s=news
    pdf.setFillColor(color(c));pdf.setFont(f,s)
    pos=x-{'r':1,'m':.5,'l':0}[a]*width(t,f,s)
    if pos<10 or pos+width(t,f,s)>W-10:print('OUTSIDE',number,t)
    pdf.drawString(pos,H-y,t)
def line(x,y,x1,y1,c=rule,w=.55):
    pdf.setStrokeColor(color(c));pdf.setLineWidth(w);pdf.line(x,H-y,x1,H-y1)
def rect(x,y,w,h,c):
    pdf.setFillColor(color(c));pdf.rect(x,H-y-h,w,h,fill=1,stroke=0)
def dot(x,y,r,c):
    pdf.setFillColor(color(c));pdf.circle(x,H-y,r,stroke=0,fill=1)
def img(p,x,y,w,h):
    pdf.drawImage(str(p),x,H-y-h,w,h,preserveAspectRatio=True,anchor='c',mask='auto')
def para(x,y,w,t,s=10.4,lh=15,f='S',c=ink,lim=None):
    pp=Paragraph(t,ParagraphStyle('body',fontName=f,fontSize=s,leading=lh,textColor=color(c),splitLongWords=0,spaceBefore=0,spaceAfter=0,allowWidows=1))
    _,h=pp.wrap(w,9999)
    if y+h>(lim or 789)+.25:print('OVERFLOW',number,round(y+h,1),lim,t[:45])
    pp.drawOn(pdf,x,H-y-h)
    return y+h
def sec(y,t,x=L):text(x,y,t,13.5,'B')
def small(y,t,x=L,w=S,lim=None):return para(x,y,w,t,9.15,12.9,'S',muted,lim)
def cap(y,t,x=L):text(x,y,t.upper(),8.6,'B',accent)
def note(y,h,heading,t):
    rect(L,y,S,h,light);rect(L,y,2.5,h,teal)
    text(L+13,y+18,heading,10.8,'B',teal)
    para(L+13,y+25,S-26,t,9.8,14.1,lim=y+h-5)
def start(p):
    global pdf,number
    pdf=canvas.Canvas(str(p),pagesize=A4,pageCompression=1)
    pdf.setTitle('Blood 0.0.25 in practice | A six-language benchmark study')
    pdf.setAuthor('OpenAI Codex | automated benchmark study')
    pdf.setSubject('Performance, memory and development measurements for 204 programs on Linux')
    pdf.setKeywords('Blood, C, C++, Rust, Python, JavaScript, benchmark, review')
    pdf.showOutline()
    number=0
def page(tag,title,subtitle='',section='EXPERIMENTAL REVIEW'):
    global number
    if number:pdf.showPage()
    number+=1
    pdf.bookmarkPage('p'+str(number));pdf.addOutlineEntry(title,'p'+str(number),level=0)
    rect(L,26,8,8,accent)
    text(L+15,33.5,'BLOOD   /   0.0.25',9,'B',ink)
    text(R,33.5,section,8.5,'M',muted,'r');line(L,44,R,44)
    line(L,802,R,802)
    text(L,818,'SIX-LANGUAGE BENCHMARK STUDY     /     LINUX x86-64',8,'M',muted)
    text(R,818,str(number).zfill(2),9,'B',accent,'r')
    cap(68,tag)
    text(L,100,title,23,'T',ink,mw=S)
    if subtitle:para(L,112,S,subtitle,10.45,14.8,'S',muted,159)
def end():pdf.save()
def link(x,y,t,url,w=S):
    text(x,y,t,9.05,'M',teal,mw=w)
    pdf.linkURL(url,(x,H-y-3,x+min(width(t,'M',9.05),w),H-y+10),relative=0,thickness=0)
def table(y,headers,rows,widths=None,rh=22,fs=9.5,first=1,emph=None,x=L,w=S,headsize=8.45):
    widths=widths or [w/len(headers)]*len(headers)
    widths=[k*w/sum(widths) for k in widths]
    def put(vals,top,head=False,bold=False):
        xp=x
        for j,(v,sz) in enumerate(zip(vals,widths)):
            col=white if head else (accent if bold else ink)
            if isinstance(v,tuple):v,col=v
            f='B' if head or bold else ('M' if j<first else 'S')
            text(xp+5 if j<first else xp+sz-5,top+rh*.5+(headsize if head else fs)*.34,v,headsize if head else fs,f,col,'l' if j<first else 'r',sz-9)
            xp+=sz
    rect(x,y,w,rh,ink);put(headers,y,True)
    for i,vals in enumerate(rows):
        top=y+rh*(i+1);bold=(emph==i or (type(emph)==list and i in emph))
        if bold or i%2==1:rect(x,top,w,rh,pink if bold else light)
        put(vals,top,bold=bold)
    bottom=y+rh*(len(rows)+1)
    line(x,bottom,x+w,bottom)
    return bottom
def num(v):
    if v>=10000:return f'{v:,.0f}'
    if v>=1000:return f'{v:,.1f}'
    if v>=100:return f'{v:.1f}'
    if v>=1:return f'{v:.2f}'
    return f'{v:.3f}'
def rat(v):
    return (f'{v:.3f}' if v<.1 else f'{v:.2f}' if v<10 else f'{v:.1f}' if v<100 else f'{v:.0f}')
def mult(v):return rat(v)+'×'
def fmtcheck(x):
    return f'{x:,.0f}' if x==int(x) else f'{x:.10g}'
def mathline(x,y,t,size=14,c=ink,align='l'):
    from matplotlib.textpath import TextPath
    from matplotlib.path import Path as MP
    fig=TextPath((0,0),'$'+t+'$',size=size,usetex=False)
    b=fig.get_extents()
    pdf.saveState()
    pdf.translate(x-(b.width/2 if align=='c' else 0),H-y)
    p=pdf.beginPath()
    for pts,cmd in fig.iter_segments(curves=True):
        if cmd==MP.MOVETO:p.moveTo(*pts)
        elif cmd==MP.LINETO:p.lineTo(*pts)
        elif cmd==MP.CURVE3:
            a1,a2,d1,d2=pts
            p.curveTo((last[0]+2*a1)/3,(last[1]+2*a2)/3,(d1+2*a1)/3,(d2+2*a2)/3,d1,d2)
        elif cmd==MP.CURVE4:p.curveTo(*pts)
        elif cmd==MP.CLOSEPOLY:p.close()
        if len(pts):last=pts[-2:]
    pdf.setFillColor(color(c)); pdf.drawPath(p,stroke=0,fill=1,fillMode=1);pdf.restoreState()
