from analyze import *
from PIL import Image
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
d=Document()
sec=d.sections[0]
sec.page_width=Cm(21);sec.page_height=Cm(29.7)
sec.left_margin=sec.right_margin=Cm(2.4);sec.top_margin=sec.bottom_margin=Cm(2.2)
def fmt(p,s,n=12,b=False,c='18344B'):
    r=p.add_run(s);r.font.name='Times New Roman';r.font.size=Pt(n);r.bold=b;r.font.color.rgb=RGBColor.from_string(c)
    r._element.rPr.rFonts.set(qn('w:eastAsia'),'微软雅黑' if b else '宋体')
    return r
fmt(sec.header.paragraphs[0],'计算机视觉课程实践                                      时间序列分类研究',10,True,'157972')
f=sec.footer.paragraphs[0];f.alignment=1
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');f._p.append(field)
def p(s,n=12,b=False,center=False):
    a=d.add_paragraph();a.paragraph_format.line_spacing=Pt(max(18,n+7));a.paragraph_format.space_after=Pt(5)
    if center:a.alignment=1
    elif n==12 and not b:a.paragraph_format.first_line_indent=Pt(24)
    fmt(a,s,n,b,'116D68' if b and n<18 else '152F45')
def h(s):p(s,15,True)
def page(s):
    d.add_page_break();p(s,19,True)
def table(rows):
    z=d.add_table(rows=0,cols=len(rows[0].split('|')))
    for i,row in enumerate(rows):
        for cell,s in zip(z.add_row().cells,row.split('|')):
            a=cell.paragraphs[0];a.alignment=1;a.paragraph_format.space_before=Pt(2);a.paragraph_format.space_after=Pt(2)
            fmt(a,s,10.5,i==0,'FFFFFF' if not i else '143347')
            sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'145764' if not i else ['EDF4F5','F6F9FA'][i%2]);cell._tc.get_or_add_tcPr().append(sh)
def pics(files,caption):
    a=d.add_paragraph();a.alignment=1
    for file in files:
        a.add_run('  ').add_picture(file+'.png',width=Cm(14/len(files)))

    p(caption,10,False,True)
