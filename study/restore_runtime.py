"""Restore the only external archive omitted from the Windows source kit."""
from pathlib import Path
import hashlib,urllib.request,shutil,tempfile
root=Path(__file__).resolve().parent/'windows-kit'
suffix='runtime/python-3.12.10-embed-amd64.zip'
dest=root/suffix
url='https://www.python.org/ftp/python/3.12.10/'+dest.name
expected='4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3'
def check(p):
    if hashlib.sha256(p.read_bytes()).hexdigest()!=expected:
        raise RuntimeError('CPython hash mismatch. Do not run this file.')
if dest.exists():check(dest)
else:
    with tempfile.TemporaryDirectory(dir=root/'runtime') as tmp:
        p=Path(tmp)/dest.name
        with urllib.request.urlopen(url,timeout=90) as r,p.open('wb') as w:
            if not r.url.startswith('https://'):raise RuntimeError('Insecure redirect')
            shutil.copyfileobj(r,w)
        check(p)
        p.replace(dest)
print('Windows runtime verified.')
