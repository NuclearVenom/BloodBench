from pathlib import Path
import fitz,io,zipfile,hashlib
import sys
dst=Path(sys.argv[1] if len(sys.argv)>1 else 'Blood-0.0.25-Ranasurya-Ghosh.pdf')
files=[Path(x) for x in ['README.md','audit_pair.py','paper.py','layout.py','equations.py','restore_runtime.py','package.py','qa.py','intervals.py','case_intervals.csv']]
for d in ['win','linux','windows-kit','marks']:
    files+=sorted(f for f in Path(d).rglob('*') if f.is_file() and '__pycache__' not in f.parts and f.name!='python-3.12.10-embed-amd64.zip')
assert not any(f.suffix.lower() in ['.exe','.dll','.pyc','.so','.zip'] for f in files)
zname='blood-two-host.zip'
with zipfile.ZipFile(zname,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in files:z.write(p,'blood-two-host/'+p.as_posix())
    z.writestr('blood-two-host/SHA256SUMS',''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.as_posix()+'\n' for p in files))
with fitz.open('manuscript.pdf') as doc:
    assert len(doc)==58 and doc.metadata['author']=='Ranasurya Ghosh'
    doc.embfile_add(zname,Path(zname).read_bytes(),filename=zname,ufilename=zname,desc='Linux and Windows benchmark records, source, frame captures and analysis code')
    doc.save(dst,garbage=4,deflate=True)
print(dst,dst.stat().st_size,len(files))
