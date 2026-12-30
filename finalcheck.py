from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as et
from PIL import Image
import pypdfium2 as pdf
from docx import Document
folder=Path('定稿')
with ZipFile(next(folder.glob('*.pptx'))) as z:
    assert not z.testzip()
    for i in range(1,16):
        r=et.fromstring(z.read('ppt/notesSlides/notesSlide%d.xml'%i))
        assert 'Notes' in ''.join(r.itertext()) and 'Sources' in ''.join(r.itertext())
    print('notes: 15')
doc=Document(next(folder.glob('*.docx')))
print('tables, images:',len(doc.tables),len(doc.inline_shapes))
for f in folder.glob('*.pdf'):
    d=pdf.PdfDocument(str(f))
    assert len(d)==(15 if '汇报' in f.name else 8)
    print('PDF',len(d))
m=Image.new('RGB',(1280,720))
for i,n in enumerate([2,4,5,11]):m.paste(Image.open('排版/s'+str(n)+'.png').resize((640,360)),(i%2*640,i//2*360))
m.save('排版/final.jpg',quality=92)
with ZipFile('方案B_课程论文与汇报.zip','w',ZIP_DEFLATED) as z:
    for f in folder.iterdir():
        if f.suffix in ('.docx','.pptx','.pdf') and not f.name.startswith('~'):z.write(f,f.name)
with ZipFile('方案B_课程论文与汇报.zip') as z:assert len(z.namelist())==4 and z.testzip()==None
