"""Portable, two-page PDF renderer of the approved Media Kit data in the site identity.
Install reportlab and Pillow; run from any directory. The Chromium HTML renderer remains available.
"""
from pathlib import Path
from io import BytesIO
import json
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'media-kit/data.json').read_text())
COPY=json.loads((ROOT/'media-kit/translations.json').read_text())['en']
HOME=json.loads((ROOT/'assets/translations.json').read_text())['en']
OUT=ROOT/'media-kit/Ali-Alkhuzaee-Media-Kit.pdf'
INK='#101827'; NAVY='#16263e'; COPPER='#e3a86b'; BROWN='#8a4f1c'; IVORY='#f8f7f3'; SLATE='#526174'; LIGHT='#d5dce6'; RULE='#d8dbe0'
W,H=A4; M=40; CW=W-2*M
def font(name,variant,base):
 paths=[Path('/usr/share/fonts/truetype/artifacts/manrope')/f'Manrope_{variant}.ttf',Path.home()/f'Library/Fonts/Manrope_{variant}.ttf']
 for p in paths:
  if p.is_file(): pdfmetrics.registerFont(TTFont(name,str(p)));return name
 return base
REG=font('Manrope','400Regular','Helvetica'); BOLD=font('ManropeBold','700Bold','Helvetica-Bold')
def col(value):return HexColor(value)
def box(x,y,w,h,fill,stroke=None,r=6):
 c.setFillColor(col(fill));c.setStrokeColor(col(stroke or fill));c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=int(bool(stroke)))
def txt(s,x,y,size=10,color=INK,font=REG):
 c.setFont(font,size);c.setFillColor(col(color));c.drawString(x,H-y-size,s)
def right(s,x,y,size=10,color=INK,font=REG):
 c.setFont(font,size);c.setFillColor(col(color));c.drawRightString(x,H-y-size,s)
def wrap(s,x,y,w,size=10,color=INK,font=REG,leading=None,maxlines=None):
 lines=simpleSplit(s,font,size,w)
 if maxlines is not None and len(lines)>maxlines: raise ValueError(f'Text overflow: {s} ({len(lines)} lines > {maxlines})')
 for i,line in enumerate(lines):txt(line,x,y+i*(leading or size*1.35),size,color,font)
 return y+len(lines)*(leading or size*1.35)
def line(x,y,x2,color):
 c.setStrokeColor(col(color));c.setLineWidth(.7);c.line(x,H-y,x2,H-y)
def label(s,x,y,dark=False):
 txt(s.upper(),x,y,8,COPPER if dark else BROWN,BOLD)
def image(path,x,y,w,h):
 im=Image.open(ROOT/path); im.thumbnail((1200,1600)); b=BytesIO()
 if im.mode=='RGBA':
  bg=Image.new('RGBA',im.size,(22,38,62,255));bg.alpha_composite(im);im=bg
 im.convert('RGB').save(b,'JPEG',quality=87,optimize=True);b.seek(0)
 c.drawImage(ImageReader(b),x,H-y-h,w,h,preserveAspectRatio=True,anchor='c',mask='auto')
def link(url,x,y,w,h):c.linkURL(url,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def base(dark,n,tag):
 c.setFillColor(col(INK if dark else IVORY));c.rect(0,0,W,H,fill=1,stroke=0)
 box(M,30,27,27,NAVY,COPPER,r=13);txt('A',M+9,35,13,COPPER,BOLD)
 txt('ALI ALKHUZAEE',M+37,37,11,IVORY if dark else INK,BOLD)
 right(tag,W-M,37,8,COPPER if dark else BROWN,BOLD)
 line(M,69,W-M,'#34445d' if dark else RULE)
 line(M,H-42,W-M,'#34445d' if dark else RULE)
 txt('ALIALKHUZAEE.COM',M,H-31,8,LIGHT if dark else SLATE,BOLD);link('https://alialkhuzaee.com',M,H-32,130,13)
 right(f'0{n} / 02',W-M,H-31,8,LIGHT if dark else SLATE,BOLD)
def build():
 global c
 c=canvas.Canvas(str(OUT),pagesize=A4,pageCompression=1)
 c.setTitle('Ali Alkhuzaee | Media Kit & Brand Partnerships');c.setAuthor('Ali Alkhuzaee')
 base(True,1,'MEDIA KIT / DEC 2026')
 label('AI & TECHNOLOGY CREATOR',M,87,True)
 txt('Partner with',M,105,31,IVORY,BOLD);txt('Ali Alkhuzaee',M,140,31,COPPER,BOLD)
 txt('PhD in Computer Engineering',M,186,11,IVORY,BOLD)
 wrap('AI, technology & n8n automation',M,205,296,11,LIGHT,BOLD)
 wrap('Connect your brand with an Arabic-speaking audience through practical technology demonstrations, clear storytelling and useful digital education.',M,229,290,11,LIGHT,REG,14.7,maxlines=5)
 box(357,86,198,215,NAVY,'#34445d',8)
 image('assets/portraits/ali-standing-half-533.webp',365,91,182,204)
 label('FACEBOOK PERFORMANCE',M,324,True);right('21 DECEMBER 2026',W-M,324,8,LIGHT,BOLD)
 gap=8;mw=(CW-3*gap)/4
 for i,m in enumerate(DATA['metrics']):
  x=M+i*(mw+gap);box(x,343,mw,66,NAVY,'#34445d')
  txt(m['value'],x+10,353,19,COPPER,BOLD);wrap(m['label']['en'],x+10,379,mw-20,8.2,IVORY,REG,10,maxlines=2)
 wrap('30-day Facebook Insights supplied by creator; followers use the public rounded count.',M,416,CW,8,LIGHT,REG,10,maxlines=2)
 label('WHY PARTNER WITH ALI?',M,450,True)
 gap=9; cardw=(CW-gap)/2
 for i,(title,desc) in enumerate(COPY['whyCards']):
  x=M+(i%2)*(cardw+gap); y=468+(i//2)*78
  box(x,y,cardw,69,NAVY,'#34445d')
  txt(title,x+11,y+9,10.4,IVORY,BOLD);wrap(desc,x+11,y+26,cardw-22,9,LIGHT,REG,11.5,maxlines=3)
 label('LANGUAGES & COLLABORATION',M,637,True)
 box(M,656,CW,86,NAVY,'#34445d')
 for i,(abbr,lang) in enumerate([('AR','Arabic'),('EN','English'),('RU','Russian')]):
  x=M+14+i*165;txt(abbr,x,666,21,COPPER,BOLD);txt(lang,x,693,10,IVORY,BOLD)
 txt('Based in Belgium & Ukraine • Arabic-first content • International brand campaigns',M+14,720,8.6,LIGHT)
 c.showPage()
 base(False,2,'BRAND PARTNERSHIPS')
 label('WAYS TO WORK TOGETHER',M,86)
 txt('A format that fits your product.',M,101,21,INK,BOLD)
 formats=COPY['formats'];gap=8;fw=(CW-2*gap)/3
 for i,(title,desc) in enumerate(formats):
  row=i//3;cc=i%3;x=M+cc*(fw+gap);y=132+row*53
  if i==6:
   box(M,y,CW,44,'#ffffff',RULE,5);txt(title,M+10,y+6,10,INK,BOLD);wrap(desc,M+10,y+20,CW-20,8.3,SLATE,leading=10,maxlines=2)
  else:
   box(x,y,fw,48,'#ffffff',RULE,5);ty=wrap(title,x+8,y+4,fw-16,9,INK,BOLD,10,maxlines=2)
   wrap(desc,x+8,ty+1,fw-16,7.2,SLATE,REG,8.4,maxlines=2)
 label('TOP PERFORMING FACEBOOK REELS',M,292)
 txt('Public rounded lifetime views, observed 21 December 2026.',M,307,8.4,SLATE)
 gap=9;vw=(CW-4*gap)/5; vh=vw*16/9
 for i,v in enumerate(DATA['work']):
  x=M+i*(vw+gap);y=325
  image(v['thumbnail'].lstrip('/'),x,y,vw,vh)
  link(v['url'],x,y,vw,vh)
  txt(v['views']+' views',x,y+vh+5,11,BROWN,BOLD)
  wrap(v['title']['en'],x,y+vh+21,vw,8.5,INK,BOLD,10.5,maxlines=4)
  txt('Watch Reel',x,y+vh+49,8.3,BROWN,BOLD);link(v['url'],x,y+vh+48,vw,14)
 label('CONNECT WITH ALI',M,577)
 gap=7;pw=(CW-3*gap)/4
 for i,(name,url) in enumerate(DATA['platforms'].items()):
  x=M+(i%4)*(pw+gap);y=593+(i//4)*29
  box(x,y,pw,23,'#ffffff',RULE,4);txt(name,x+8,y+5,9,INK,BOLD);link(url,x,y,pw,23)
 box(M,664,CW,117,NAVY,None,7)
 label('BUSINESS INQUIRIES',M+14,677,True)
 txt("Let's plan your campaign.",M+14,691,19,IVORY,BOLD)
 wrap('Share your product, campaign objective, timeline and proposed budget.',M+14,716,CW-28,10,LIGHT)
 txt('ali@alialkhuzaee.com',M+14,738,14,COPPER,BOLD);link('mailto:ali@alialkhuzaee.com',M+14,738,230,18)
 txt('Belgium: +32 467 68 52 50   •   Ukraine: +380 63 717 17 71',M+14,761,8.5,LIGHT)
 link('tel:+32467685250',M+14,760,140,12);link('tel:+380637171771',M+155,760,150,12)
 c.showPage();c.save();print(OUT)
if __name__=='__main__':build()
