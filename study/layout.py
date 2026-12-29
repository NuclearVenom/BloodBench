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
ink='#142B3B';muted='#435D6C';rule='#CAD6DA';light='#F1F5F6';accent='#A31D3D';pink='#F9EDF0';teal='#006B63';blue='#215D89';white='#FFFFFF';gold='#8C541A'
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
PAPER_TITLE='An Empirical Evaluation of Blood 0.0.25'
AUTHOR='Ranasurya Ghosh'
def start(p):
    global pdf,number
    pdf=canvas.Canvas(str(p),pagesize=A4,pageCompression=1,initialFontName='S',initialFontSize=10,initialLeading=14)
    pdf.setTitle(PAPER_TITLE)
    pdf.setAuthor(AUTHOR)
    pdf.setSubject('Execution time, resource use and build cost across six languages on Linux and Windows')
    pdf.setKeywords('Blood, C, C++, Rust, Python, JavaScript, empirical software engineering, benchmarking')
    pdf.setCreator('ReportLab and pdfLaTeX')
    pdf.showOutline()
    number=0
def page(tag,title,subtitle='',section=''):
    global number
    if number:pdf.showPage()
    number+=1
    pdf.bookmarkPage('p'+str(number))
    pdf.addOutlineEntry(title,'p'+str(number),level=0 if number<=24 else 1,closed=(number==24))
    if number>1:
        rect(L,26,4,9,accent)
        text(L+11,34,'BLOOD 0.0.25',8.7,'B',ink)
        text(L+88,34,'/   LINUX AND WINDOWS',8.3,'M',muted)
        if not section:
            section=('STUDY DESIGN' if number<7 else 'PERFORMANCE' if number<12 else 'APPLICATIONS' if number<16 else 'RESOURCE USE AND BUILD COST' if number<19 else 'INTERPRETATION' if number<23 else 'RESEARCH RECORD')
        text(R,34,section,8.5,'B',muted,'r');line(L,44,R,44)
        cap(68,tag.split('    /    ')[-1] if number<25 else tag)
        text(L,100,title,22.25,'T',ink,mw=S)
        if subtitle:para(L,112,S,subtitle,10.45,14.8,'S',muted,159)
    line(L,802,R,802)
    text(L,819,'RANASURYA GHOSH',8.15,'B',ink)
    text(L+99,819,'/    EMPIRICAL SOFTWARE STUDY',8.05,'M',muted)
    text(R-25,819,'28 DEC 2026',8.0,'M',muted,'r')
    text(R,819,str(number).zfill(2),9.4,'B',accent,'r')
def end():pdf.save()
def link(x,y,t,url,w=S):
    text(x,y,t,9.05,'M',teal,mw=w)
    pdf.linkURL(url,(x,H-y-3,x+min(width(t,'M',9.05),w),H-y+10),relative=0,thickness=0)
def table(y,headers,rows,widths=None,rh=22,fs=9.5,first=1,emph=None,x=L,w=S,headsize=8.45,guide=None):
    widths=widths or [w/len(headers)]*len(headers)
    widths=[k*w/sum(widths) for k in widths]
    def put(vals,top,head=False,bold=False,idx=None):
        xp=x
        for j,(v,sz) in enumerate(zip(vals,widths)):
            col=white if head else (accent if bold else ink)
            if isinstance(v,tuple):v,col=v
            f='B' if head or bold else ('M' if j<first else 'S')
            offset=5
            if guide=='systems' and head:
                col=ink
                if j>0:
                    img('marks/'+['','linux','windows11'][j]+'.png',xp+5,top+(rh-14)/2,14,14)
                    offset=25
            if guide=='languages' and not head and j==0 and idx<6:
                if idx==0:
                    img('marks/blood.png',xp+5,top+(rh-13)/2,46,13)
                    offset=57
                else:
                    mark=['','c','cplusplus','rust','python','javascript'][idx]
                    img('marks/'+mark+'.png',xp+5,top+(rh-13)/2,13,13)
                    offset=25
            text(xp+offset if j<first else xp+sz-5,top+rh*.5+(headsize if head else fs)*.34,v,headsize if head else fs,f,col,'l' if j<first else 'r',sz-offset-4)
            xp+=sz
    rect(x,y,w,rh,'#DFEAED' if guide=='systems' else ink);put(headers,y,True)
    for i,vals in enumerate(rows):
        top=y+rh*(i+1);bold=(emph==i or (type(emph)==list and i in emph))
        if bold or i%2==1:rect(x,top,w,rh,pink if bold else light)
        put(vals,top,bold=bold,idx=i)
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
