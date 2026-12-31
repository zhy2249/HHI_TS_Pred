from query import *
pages=[]
def page(section,title,sub,source):
 pages.append(dict(section=section,title=title,sub=sub,source=source,blocks=[]))
def push(k,**kw):pages[-1]['blocks'].append(dict(kind=k,**kw))
def head(t):push('head',t=t)
def note(t):push('note',t=t)
def bodytext(t):push('p',t=t)
def call(t,s):push('call',t=t,s=s)
def table(h,r,w,fmt,size=9.6,hgt=23,hi=(),gb=()):
 assert len(h)==len(w)==len(fmt) and all(len(q)==len(h)for q in r)
 push('table',columns=h,r=r,weights=w,fmt=fmt,height=hgt,size=size,hi=hi,groupbreaks=gb,heat=None)

import cairo,gi
gi.require_version('Pango','1.0');gi.require_version('PangoCairo','1.0')
from gi.repository import Pango,PangoCairo
from functools import lru_cache
W=595.28;H=841.89;L=41.5;ww=W-2*L
navy='132F46';blue='215676';teal='007C72';amber='B6552D';red='933F25';body='233D51';muted='496576';line='CEE0E4';ice='F1F6F8';pale='E3F3EF';gold='FBF0DB';white='FFFFFF'
def color(cr,t):
 cr.set_source_rgb(*(int(t[i:i+2],16)/255 for i in (0,2,4)))
def fill(cr,x,y,w,h,shade):
 color(cr,shade);cr.rectangle(x,y,w,h);cr.fill()
def join(cr,x,y,a,b,stroke=line,weight=.65):
 color(cr,stroke);cr.set_line_width(weight);cr.move_to(x,y);cr.line_to(a,b);cr.stroke()
def init(cr):
 options=cairo.FontOptions();options.set_hint_metrics(cairo.HINT_METRICS_OFF);options.set_hint_style(cairo.HINT_STYLE_NONE);cr.set_font_options(options)
@lru_cache(None)
def font(sz,strong):
 d=Pango.FontDescription();d.set_family('Noto Sans CJK SC');d.set_weight(Pango.Weight.BOLD if strong else Pango.Weight.NORMAL);d.set_absolute_size(sz*1024);return d
def layout(cr,t,size,bold=False,width=None,lead=1.54):
 l=PangoCairo.create_layout(cr);l.set_font_description(font(size,bold));l.set_text(t,-1);l.set_auto_dir(False)
 if width:l.set_width(int(width*1024));l.set_wrap(Pango.WrapMode.WORD_CHAR)
 l.set_spacing(int(size*(lead-1.45)*1024))
 assert l.get_unknown_glyphs_count()==0,t
 return l
def dims(l):return tuple(v/1024 for v in l.get_size())
def txt(cr,x,y,t,size=10,shade=body,strong=False,align='l',maximum=None):
 p=layout(cr,t,size,strong);u,h=dims(p)
 if maximum and u>maximum:
  ratio=maximum/u
  if ratio<.85:print('font fit',t,round(size*ratio,2))
  assert ratio>=.74,(t,ratio)
  p=layout(cr,t,size*ratio,strong);u,h=dims(p)
 if align=='c':x-=u/2
 if align=='r':x-=u
 color(cr,shade);cr.move_to(x,y-h/2);PangoCairo.show_layout(cr,p)
def par(cr,x,y,t,size,shade,wd,lead=1.55,draw=True):
 l=layout(cr,t,size,False,wd,lead)
 if draw:color(cr,shade);cr.move_to(x,y);PangoCairo.show_layout(cr,l)
 return dims(l)[1]
def blend(hex1,hex2,a):
 return ''.join(f'{round(int(hex1[i:i+2],16)*(1-a)+int(hex2[i:i+2],16)*a):02X}'for i in [0,2,4])
def cstyle(v,i,j,t):
 if i<0:
  if v['heat'] and j>1:return (teal if j<=4 else blue,white,True)
  return navy,white,True
 bg=pale if i in v['hi']else white if i%2==0 else ice
 fg=teal if i in v['hi']else navy if j==0 else body
 heavy=i in v['hi']or(j==0 and v['heat'] is None)
 if v['heat'] and j>=2:
  if t=='—':return 'F0F2F4','7A8C98',False
  q=float(t.replace('−','-'))*(-1 if j<=4 else 1)
  if q<0:return 'FEF1E7',red,False
  fg0=teal if j<=4 else blue
  bg=blend(white,fg0,min(.8,.045+q*1.62))
  return bg,(white if q>.34 else navy),q>=.10
 if t.startswith('+')and t.endswith('%'):fg=red
 return bg,fg,heavy
def tabledraw(cr,x,y,a,f,draw=True):
 wd=[ww*u/sum(a['weights'])for u in a['weights']]
 top=y
 for i,rr in enumerate([a['columns']]+a['r'],-1):
  rh=a['height']*f if i>=0 else max(21.5,a['height']*f+.4)
  px=x
  if draw:
   for j,(t,w)in enumerate(zip(rr,wd)):
    bg,fg,strong=cstyle(a,i,j,str(t))
    fill(cr,px,y,w+.1,rh+.03,bg)
    if a['heat']and j in [2,5]:fill(cr,px,y,1.4,rh,white)
    align=a['fmt'][j];pad=5 if not a['heat']else 3.4
    size=a['size']*(min(1,f+.05)) if i>=0 else min(9.4,a['size'])
    if i<0 and a['fmt'][j]=='l':align='l'
    tx=px+(w/2 if align=='c' else w-pad if align=='r' else pad)
    txt(cr,tx,y+rh/2-.4,str(t),size,fg,strong,align,w-2*pad)
    px+=w
   if i in a['groupbreaks']:join(cr,x,y,x+ww,y,'A5C2C6',.8)
   if i>=0:join(cr,x,y+rh,x+ww,y+rh,'D9E6EA',.45)
  y+=rh
 return y-top
def cheight(key):return 186 if key=='main' else 143
def banner(cr,p,n):
 fill(cr,0,0,W,H,white);fill(cr,L,24,5,15,teal)
 txt(cr,L+12,31,'HHI    /    N1-V5      ·      BVI-DVC',9.3,navy,True)
 txt(cr,W-L,31,f'{n:02d}    {p["section"]}',9.3,teal,True,'r')
 join(cr,L,50,W-L,50)
 txt(cr,L,77,p['title'],24.5 if n==1 else 21.2,navy,True,'l',ww)
 txt(cr,L,106,p['sub'],10.05,muted,False,'l',ww)
 join(cr,L,H-46,W-L,H-46)
 txt(cr,L,H-30,p['source'],8.2,muted,False,'l',ww-47)
 txt(cr,W-L,H-30,f'{n:02d} / 08',8.7,teal,True,'r')
def drawpage(cr,p,n):
 banner(cr,p,n)
 def flow(f,gap,draw):
  y=129.0
  for i,a in enumerate(p['blocks']):
   k=a['kind']
   if i:
    y+=gap*({'head':1.33,'table':.65,'chart':.65,'note':.75,'p':1.0,'call':1.1}[k])
   if k=='head':
    if draw:fill(cr,L,y+4,3.3,11.5,teal);txt(cr,L+9,y+9.7,a['t'],12.95,navy,True)
    y+=20
   if k=='call':
    h=par(cr,L,y,a['s'],10.65*f,body,ww-27,1.56,False)+43
    if draw:
     fill(cr,L,y,ww,h,'E8F5F2');fill(cr,L,y,3,h,teal)
     txt(cr,L+13,y+17,a['t'],12.1*f,teal,True,'l',ww-26)
     par(cr,L+13,y+31,a['s'],10.65*f,body,ww-27,1.56,True)
    y+=h
   if k=='table':y+=tabledraw(cr,L,y,a,f,draw)
   if k in ('p','note'):
    y+=par(cr,L,y,a['t'],(11.05 if k=='p'else 9.45)*f,body if k=='p'else muted,ww-.2,1.63 if k=='p' else 1.56,draw)
   if k=='chart':
    if draw:chartdraw(cr,a['key'],a['r'],a['upper'],a['caption'],L,y)
    y+=cheight(a['key'])+5.5
    y+=par(cr,L,y,a['caption'],9.15*f,muted,ww-.1,1.53,draw)
  return y
 f=1
 while flow(f,8.6,False)>780 and f>.88:f-=.012
 while flow(f,13,False)<731 and f<1.05:f+=.012
 maxg=(777-flow(f,0,False))/(flow(f,1,False)-flow(f,0,False))
 gap=min(maxg,20.3)
 if gap<4.5:print('tight',n,gap)
 assert gap>=3.8,(n,gap)
 end=flow(f,gap,True)
 assert end<=785
 print('pdf page',n,'scale',round(f,3),'gap',round(gap,2),'bottom',round(end))
 cr.show_page()
def pdf():
 s=cairo.PDFSurface(str(out/'N1-V5.pdf'),W,H);cr=cairo.Context(s);init(cr)
 s.set_metadata(cairo.PDF_METADATA_TITLE,'N1-V5 · 原组 3 划分模型与 BVI-DVC 独立重训')
 s.set_metadata(cairo.PDF_METADATA_AUTHOR,'HHI · N1')
 s.set_metadata(cairo.PDF_METADATA_SUBJECT,'BVI-DVC 独立训练，56 张四位表与三类测试窗口')
 for i,p in enumerate(pages,1):
  s.add_outline(cairo.PDF_OUTLINE_ROOT,p['section']+'   '+p['title'],f'page={i}',0)
  drawpage(cr,p,i)
 s.finish()
