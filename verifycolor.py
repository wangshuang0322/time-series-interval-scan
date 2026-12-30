from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as e
from PIL import Image
import pypdfium2 as pdf
import shutil
folder=Path('定稿');src=Path('排版/彩色版/彩色汇报.pptx');old=next(folder.glob('*.pptx'))
with ZipFile(old) as a,ZipFile(src) as b:
    for i in range(1,16):
        for kind in ('slides/slide','notesSlides/notesSlide'):
            path=f'ppt/{kind}{i}.xml'
            def tx(z):return e.fromstring(z.read(path)).xpath('//*[local-name()="t"]/text()')
            assert tx(a)==tx(b),(i,kind)
m=Image.new('RGB',(1020,980),'#d0d0d0')
p=pdf.PdfDocument(str(src.with_suffix('.pdf')));assert len(p)==15
for i,page in enumerate(p):
    im=page.render(scale=.55).to_pil()
    m.paste(im.resize((336,189)),(340*(i%3),196*(i//3)))
m.save('排版/彩色核对.jpg',quality=95)
print('15 slides, 15 notes, 15 pdf pages')
