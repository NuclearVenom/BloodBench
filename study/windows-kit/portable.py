"""Read-only download inventory, hash-checked fetch and private extraction."""
from pathlib import Path, PurePosixPath
import os, json, hashlib, base64, shutil, struct, zipfile, tarfile, urllib.request, re
here=Path(__file__).resolve().parent
files=json.loads((here/'downloads.json').read_text())
def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
def valid(path,digest):
    if not path.is_file():return False
    if digest.startswith('sha512-'):
        with path.open('rb') as f:
            return hashlib.file_digest(f,'sha512').digest()==base64.b64decode(digest[7:])
    return sha(path)==digest
from contextlib import contextmanager
from http.client import HTTPException, IncompleteRead
from urllib.error import HTTPError, URLError

sizes=json.loads((here/'sizes.json').read_text())
CHUNK=128*1024


class InterruptedTransfer(Exception):
    """The portable package can be retried without touching other packages."""


@contextmanager
def cache_lock(cache):
    # The operating system releases the lock even if the console is closed.
    cache.mkdir(parents=True,exist_ok=True)
    with (cache/'transfer.lock').open('a+b') as lock:
        try:
            if os.name=='nt':
                import msvcrt
                lock.seek(0)
                msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
            else:
                import fcntl
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except OSError as e:
            raise RuntimeError('Download cache in use. Close other BloodBench setup windows and try again.') from e
        yield


def partial(cache,key):
    # Stable across relaunches. A different pinned archive gets a separate partial.
    version=hashlib.sha256(files[key][1].encode('ascii')).hexdigest()[:12]
    return cache/(key+'.'+version+'.part')


def inventory(cache):
    missing=[]
    for key,(_,digest) in files.items():
        state='verified'
        if not valid(cache/key,digest):
            missing.append(key)
            part=partial(cache,key)
            state='needs download'
            if part.is_file():
                state=f'{part.stat().st_size/1048576:.1f} MiB saved, will check and resume'
        print('  '+key+'   '+state)
    return missing


def describe_network(err):
    cause=getattr(err,'reason',err)
    if isinstance(err,HTTPError):
        return f'Server returned HTTP {err.code}.'
    if isinstance(cause,TimeoutError):
        return 'The connection timed out.'
    if getattr(cause,'errno',None) in (11001,11002,-2,-3) or 'getaddrinfo' in str(cause):
        return 'DNS lookup failed. Windows could not find the download server.'
    return 'Download interrupted. '+str(cause)[:240]


def open_stream(url,start,total):
    # Revisit the original HTTPS URL on every retry, including signed CDN redirects.
    # If ranges are unsupported, the response must be a complete new file.
    while True:
        headers={'User-Agent':'BloodBench-Windows/2.0','Accept-Encoding':'identity'}
        if start:headers['Range']=f'bytes={start}-'
        req=urllib.request.Request(url,headers=headers)
        try:
            incoming=urllib.request.urlopen(req,timeout=35)
        except HTTPError as e:
            e.close()
            if start and e.code in (400,416,501):
                start=0
                continue
            raise InterruptedTransfer(describe_network(e)) from e
        except (OSError,HTTPException,URLError) as e:
            raise InterruptedTransfer(describe_network(e)) from e
        if not incoming.url.lower().startswith('https://'):
            incoming.close()
            raise InterruptedTransfer('The server redirected to an insecure URL. Download refused.')
        if incoming.status==200:
            start=0
            end=total
        elif incoming.status==206:
            match=re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',incoming.headers.get('Content-Range','').strip(),re.I)
            if not match or int(match[1])!=start or int(match[3])!=total or not start<=int(match[2])<total:
                incoming.close()
                if start:
                    start=0
                    continue
                raise InterruptedTransfer('The server returned an invalid byte range.')
            end=int(match[2])+1
        else:
            incoming.close()
            raise InterruptedTransfer('Unexpected download server response.')
        length=incoming.headers.get('Content-Length')
        if length is not None and (not length.isdecimal() or int(length)!=end-start):
            incoming.close()
            raise InterruptedTransfer('Unexpected package size. Verify the network connection and retry.')
        return incoming,start,end


def save_stream(url,part,total,report):
    offset=part.stat().st_size if part.exists() else 0
    while offset<total:
        stream,start,end=open_stream(url,offset,total)
        with stream:
            if start!=offset:
                report(0,'Server requires a fresh copy of this file',True)
            offset=start
            with part.open('ab' if offset else 'wb') as out:
                while offset<end:
                    try:
                        buf=stream.read(min(CHUNK,end-offset))
                    except IncompleteRead as err:
                        if err.partial and len(err.partial)<=end-offset:
                            out.write(err.partial)
                        raise InterruptedTransfer('Connection ended during the transfer.') from err
                    except (OSError,HTTPException,URLError) as e:
                        raise InterruptedTransfer(describe_network(e)) from e
                    if not buf:
                        raise InterruptedTransfer('Connection closed before the file was complete.')
                    if len(buf)>end-offset:
                        raise InterruptedTransfer('The download exceeded its declared range.')
                    # Disk errors propagate separately from transient network failures.
                    out.write(buf)
                    offset+=len(buf)
                    if offset<total:report(offset,'',False)
                out.flush()
                os.fsync(out.fileno())


def fetch(cache,bar,pause,notify=print):
    with cache_lock(cache):
        # Re-check after locking. This also permits a manually prefilled cache.
        pending=[key for key in files if not valid(cache/key,files[key][1])]
        total=sum(sizes.values())
        complete=total-sum(sizes[k] for k in pending)
        if not pending:
            bar.draw('Packages',total,total,f'{len(files)} verified')
            return
        notify(f'  {len(files)-len(pending)}/{len(files)} packages verified. Downloads can be resumed.')
        for index,key in enumerate(pending,1):
            url,digest=files[key]
            dest=cache/key
            part=partial(cache,key)
            def report(count,note='',force=False):
                bar.draw('Packages',complete+count,total,note or f'{len(files)-len(pending)+index}/{len(files)} {key}',force)
            while True:
                if valid(dest,digest):
                    part.unlink(missing_ok=True)
                    break
                if part.exists() and part.stat().st_size>sizes[key]:
                    part.unlink()
                offset=part.stat().st_size if part.exists() else 0
                if offset<sizes[key]:report(offset,force=True)
                try:
                    save_stream(url,part,sizes[key],report)
                    if not valid(part,digest):
                        part.unlink(missing_ok=True)
                        raise InterruptedTransfer('Checksum mismatch. The damaged file was discarded and will be downloaded again.')
                    part.replace(dest)
                    break
                except InterruptedTransfer as e:
                    bar.finish()
                    saved=part.stat().st_size if part.exists() else 0
                    pause(f'{key}  |  {e}\n  Saved {saved/1048576:.2f} of {sizes[key]/1048576:.2f} MiB for this file.')
            complete+=sizes[key]
            bar.draw('Packages',complete,total,'Verified '+key,True)
        bar.finish()

def safe_path(dest,rel):
    p=PurePosixPath(rel)
    if not p.parts or p.is_absolute() or '..' in p.parts or ':' in rel or '\\' in rel:
        raise ValueError('Unsafe archive path '+rel)
    f=dest.joinpath(*p.parts)
    if os.name=='nt' and len(str(f))>=240:f=Path('\\\\?\\'+str(f.resolve()))
    return f
def put(stream,path):
    path.parent.mkdir(exist_ok=True,parents=True)
    with stream, path.open('wb') as f:shutil.copyfileobj(stream,f,1024*1024)
def unpack(cache,work,bar):
    # Always extract from verified archives into an empty, per-run directory.
    for i,(name,(_,digest)) in enumerate(files.items()):
        if not valid(cache/name,digest):raise RuntimeError(name+' failed verification')
        bar.draw('Unpack',i,len(files),name,True)
        if name.endswith(('.zip','.whl')):
            with zipfile.ZipFile(cache/name) as z:
                if name=='blood.zip':
                    proof=z.read('.blood-proof-mtimes')
                    offset=0
                for member in z.infolist():
                    rel=member.filename
                    if member.is_dir():continue
                    if name=='sdl.zip':
                        if rel not in ('SDL2-2.32.4/lib/x64/SDL2.dll','SDL2-2.32.4/lib/x64/SDL2.lib'):continue
                        path=work/rel.rsplit('/',1)[1]
                    elif name=='node.zip':
                        if rel not in ('node-v24.22.3-win-x64/node.exe','node-v24.22.3-win-x64/LICENSE'):continue
                        path=work/'node'/rel.rsplit('/',1)[1]
                    elif name=='blood.zip':
                        if rel=='.blood-proof-mtimes':continue
                        path=safe_path(work/'blood',rel)
                    else:path=safe_path(work/'wheels',rel)
                    put(z.open(member),path)
                    # Restore .NET UTC ticks as in the upstream Windows Blood installer.
                    if name=='blood.zip' and re.match('^share/blood/std-store/k2-std/[0-9a-fA-F]+/proofs/',rel):
                        ticks=struct.unpack_from('<q',proof,offset)[0]
                        offset+=8
                        stamp=(ticks-621355968000000000)*100
                        os.utime(path,ns=(stamp,stamp))
                if name=='blood.zip' and offset!=len(proof):raise ValueError('Blood proof metadata mismatch')
        else:
            with tarfile.open(cache/name,mode='r|*') as t:
                for member in t:
                    if not member.isfile():continue
                    parts=PurePosixPath(member.name).parts
                    if name.startswith('rust'):
                        if len(parts)<3 or parts[1] not in ('rustc','rust-std-x86_64-pc-windows-msvc'):continue
                        if parts[2] not in ('bin','lib','share'):continue
                        dest=work/'rust'
                        rel='/'.join(parts[2:])
                    else:
                        if parts[0]!='package':raise ValueError(member.name)
                        dest=work/'node_modules'/('koffi' if name=='koffi.tgz' else '@koromix/koffi-win32-x64')
                        rel='/'.join(parts[1:])
                    put(t.extractfile(member),safe_path(dest,rel))
    bar.draw('Unpack',len(files),len(files),'Ready')
