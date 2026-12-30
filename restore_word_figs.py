from pathlib import Path
from zipfile import ZipFile
import shutil
doc=next(Path('定稿').glob('*.docx'))
backup=Path('排版/论文原黑白版')
backup.mkdir(exist_ok=True)
for f in [doc,doc.with_suffix('.pdf')]:
    if not (backup/f.name).exists():shutil.copy2(f,backup/f.name)
assets={'word/media/image%d.png'%i:Path(f+'.png').read_bytes() for i,f in enumerate(['scan','matched','freq'],1)}
dest=Path('排版/论文彩色图.docx')
with ZipFile(doc) as z, ZipFile(dest,'w') as o:
    for item in z.infolist():
        o.writestr(item,assets.get(item.filename,z.read(item.filename)))
with ZipFile(doc) as z,ZipFile(dest) as w:
    assert w.testzip() is None
    assert {n for n in z.namelist() if z.read(n)!=w.read(n)}==set(assets)
dest.replace(doc)
print('Only 3 image files changed')
