import pypdfium2 as pdf
from PIL import Image
doc=pdf.PdfDocument('check.pdf')
im=Image.new('RGB',(1200,1710),'#dddddd')
for i,page in enumerate(doc):
    a=page.render(scale=1.5).to_pil()
    im.paste(a.resize((395,559)),(i%3*400,i//3*570))
    if i==2:a.save('eq.png')
im.save('pages.jpg',quality=91)
