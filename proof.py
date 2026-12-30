from pathlib import Path
import pypdfium2 as pdf
from PIL import Image
for file in Path('定稿').glob('*.pdf'):
 d=pdf.PdfDocument(str(file))
 ppt='汇报' in file.name
 w,h=(444,250) if ppt else (310,438)
 m=Image.new('RGB',((w+6)*3,((len(d)+2)//3)*(h+7)),'#aaaaaa')
 for i,page in enumerate(d):
    a=page.render(scale=1.55).to_pil()
    a.save('排版/'+('s' if ppt else 'p')+str(i+1)+'.png')
    m.paste(a.resize((w,h)),(i%3*(w+6),i//3*(h+7)))
    print(i+1,page.get_textpage().get_text_range()[:65].replace('\r\n',' '))
 m.save('排版/'+('talk' if ppt else 'doc')+'.jpg',quality=94)
