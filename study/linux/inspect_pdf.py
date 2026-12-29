import fitz,sys,glob,os
from pathlib import Path
from PIL import Image,ImageOps
import subprocess
base=Path('../tmp/pdfs')
p=sys.argv[1] if len(sys.argv)>1 else str(base/'pages.pdf')
doc=fitz.open(p)
print(len(doc),doc.embfile_names(),len(doc.get_toc()))
for i,pg in enumerate(doc):
    words=pg.get_text('words')
    assert not any('�' in w[4] for w in words)
    assert all(w[0]>=20 and w[2]<=575 and w[1]>=10 and w[3]<830 for w in words)
    if i>=17:assert pg.get_text().count('Blood')>=5
    for ix,w in enumerate(words):
        for v in words[ix+1:]:
            if abs(w[1]-v[1])>9:continue
            b=fitz.Rect(*w[:4])&fitz.Rect(*v[:4])
            if b.get_area()>min((w[2]-w[0])*(w[3]-w[1]),(v[2]-v[0])*(v[3]-v[1]))*.28:
                print('Overlap',i+1,w[4],v[4])
subprocess.run(['pdftoppm','-scale-to','1040','-png',p,str(base/'pg')],check=True)
for i in range(0,len(doc),6):
    thumb=Image.new('RGB',(3*448,2*630),'#E2E2E2')
    for j in range(min(6,len(doc)-i)):
        im=Image.open(base/('pg-%02d.png'%(i+j+1)))
        im.thumbnail((442,624),Image.Resampling.LANCZOS)
        thumb.paste(im,(j%3*448,j//3*630))
    thumb.save(base/('sheet%d.png'%(1+i//6)))
