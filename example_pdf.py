"""Build the fictional Smart Brief explainer. Requires reportlab, fonttools, brotli."""
from pathlib import Path
from io import BytesIO
import json
from validation import validate_content
from xml.etree.ElementTree import parse
from fontTools.ttLib import TTFont as TT
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.reportLabPen import ReportLabPen
from fontTools.svgLib.path import parse_path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.graphics import renderPDF

base=Path(__file__).resolve().parent
dist=base/'dist'
data=json.loads((base/'content.json').read_text(encoding='utf-8'))
validate_content(data)
sample=data['example']
if len(sample["components"]) != 3 or any(len(c["fields"]) > 3 for c in sample["components"]):
    raise ValueError("The example PDF layout fits three components with up to three fields each")
filename=dist/sample['path'].lstrip('/')
for font,f,w in [('Display','display',700),('Body','body',440),('Bold','body',640),('Mono','mono',700)]:
    face=TT(dist/'fonts'/f'{f}.woff2')
    if 'fvar' in face: face=instantiateVariableFont(face,{'wght':w})
    face.flavor=None
    mem=BytesIO()
    face.save(mem)
    mem.seek(0)
    pdfmetrics.registerFont(TTFont(font,mem))
W,H=A4
ink='#101935'; blue='#1B32F2'; soft='#4c5368'; rule='#c9ccd1'; rust='#a3391c'
c=Canvas(str(filename), pagesize=A4, pageCompression=1,invariant=True)
c.setTitle('Smart Brief | Illustrative example for a fictional app')
c.setAuthor('Servieon Labs')
c.setSubject('Manually written example. This is not generated Smart Brief output.')
def draw(x,y,txt,font='Body',size=10.5,color=ink,align='left'):
    c.setFillColor(HexColor(color))
    c.setFont(font,size)
    if align=='right': c.drawRightString(x,H-y,txt)
    else: c.drawString(x,H-y,txt)
def line(y,x=43,end=W-43,color=rule,width=.65):
    c.setLineWidth(width);c.setStrokeColor(HexColor(color));c.line(x,H-y,end,H-y)
def box(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def lines(text,room,font,size):
    out=[];row=''
    for word in text.split():
        cand=(row+' '+word).strip()
        if pdfmetrics.stringWidth(cand,font,size)>room:
            assert row
            out.append(row);row=word
        else: row=cand
    if row:out.append(row)
    return out
def para(x,y,txt,room,size=10.5,leading=15,color=ink):
    for row in lines(txt,room,'Body',size):
        draw(x,y,row,'Body',size,color)
        y+=leading
    return y
def mark():
    p=ReportLabPen(None)
    parse_path(next(iter(parse(dist/'art/mark.svg').getroot())).attrib['d'].replace('M99','ZM99')+'Z',p)
    p.path.fillColor=HexColor(blue);p.path.strokeColor=None
    c.saveState();c.translate(42,H-30);c.scale(.285,-.285)
    from reportlab.graphics.shapes import Drawing
    shape=Drawing(100,100)
    shape.add(p.path)
    renderPDF.draw(shape,c,0,0)
    c.restoreState()
box(0,0,W,H,'#fffcf7')
mark()
draw(76,50,'Servieon Labs','Display',16)
draw(W-43,48,'SMART BRIEF    /    ILLUSTRATIVE EXAMPLE','Mono',10,rust,'right')
line(70,color=ink,width=1)
draw(43,116,'Technical design document','Display',34)
draw(43,149,sample['app'],'Display',22,blue)
box(43,170,W-86,50,'#f7eada')
draw(56,190,'Fictional application','Bold',10.6,rust)
draw(56,207,'Written for this website to illustrate the concept. This is not generated Smart Brief output.','Body',10,ink)
draw(43,250,'Purpose','Display',16)
para(43,271,'Employees request equipment for a period of time. A request must be rejected if the return date is earlier than the pickup date.',490)
for i,item in enumerate(sample['components']):
    y=315+i*132
    line(y)
    draw(43,y+23,'0'+str(i+1),'Mono',12,blue)
    draw(70,y+24,item['name'],'Display',16.5)
    draw(W-43,y+24,item['title'],'Bold',11.2,blue,'right')
    for j,(label,value) in enumerate(item['fields']):
        draw(70,y+44+j*15,label,'Bold',10,soft)
        draw(186,y+44+j*15,value,'Body',10.2)
    bottom=para(70,y+95,item['description'],475,10.5,14.7)
    assert bottom<=y+130
line(711)
draw(43,737,'Expected behaviour','Display',15.5)
para(43,758,'With a pickup date of 10 May, a return date of 9 May fails validation. A return on 10 May or later passes the date check.',500)
line(790,color=ink,width=.9)
draw(43,812,'SERVIEON LABS     /     FICTIONAL EXAMPLE','Mono',9.5,soft)
draw(W-43,812,'01   /   01','Mono',9.5,soft,'right')
c.showPage();c.save()
print(filename.name)
