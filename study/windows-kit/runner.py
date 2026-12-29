"""BloodBench native Windows runner. Start via Run-Benchmarks.cmd."""
import os, sys, shutil, tempfile, subprocess as sp, traceback, zipfile, json, argparse, time
from pathlib import Path
from datetime import datetime, timezone

here=Path(__file__).resolve().parent
sys.path[0:0]=[str(here),str(here/'suite')]
from portable import sha,inventory,fetch,unpack
import windows_tools as wt
from console_ui import Progress, SaveSetup, pause_setup

def now():return datetime.now(timezone.utc).isoformat()
def write_json(path,values):
    path.write_text(json.dumps(values,indent=2,ensure_ascii=True)+'\n',encoding='utf-8')
def verify_source(bar):
    lines=(here/'SOURCE_SHA256.txt').read_text(encoding='utf-8').splitlines()
    count=0
    bar.draw('Check',0,len(lines),'Source files')
    for line in lines:
        digest,name=line.split('  ',1)
        if sha(here/name)!=digest:
            raise RuntimeError('Changed or corrupted file '+name+'. Extract a fresh copy of the ZIP.')
        count+=1
        bar.draw("Check",count,len(lines),"Source files")
    if len(list((here/'src').glob('*/main.*')))!=204:raise RuntimeError('Incomplete source directory')
    print('  Verified',count,'kit files, including all 204 programs.')
def archive(folder):
    def contents():return sorted(f for f in folder.rglob('*') if f.is_file())
    sums=[sha(f)+'  '+f.relative_to(folder).as_posix() for f in contents() if f.name!='SHA256SUMS']
    (folder/'SHA256SUMS').write_text('\n'.join(sums)+'\n',encoding='utf8')
    output=folder.with_suffix('.zip')
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as z:
        for f in contents():z.write(f,f.relative_to(folder.parent).as_posix())
    with zipfile.ZipFile(output) as z:
        if z.testzip() is not None:raise RuntimeError('Archive failed CRC verification')
    return output
def compile_helpers(work,run):
    # Clang checks positional .lib arguments as files in the working directory.
    # Forward SDK library names to lld-link, which searches the VS LIB paths.
    flags=['--target=x86_64-pc-windows-msvc','-fuse-ld=lld','-O3','-std=c17']
    for filename in ['measure.c','screen.c','SDL2.lib','SDL2.dll']:
        if not (work/filename).is_file():
            raise RuntimeError('Missing local helper input '+filename+'. Check the extracted files.')
    print('  Compiling measure.exe with the Windows Kernel32 API...',flush=True)
    run(['clang.exe',*flags,'measure.c','-lkernel32','-o','measure.exe'])
    if not (work/'measure.exe').is_file():raise RuntimeError('Missing measurement executable')
    print('  Linking screen.dll with the extracted SDL2 x64 import library...',flush=True)
    run(['clang.exe',*flags,'-shared','screen.c',str(work/'SDL2.lib'),'-o','screen.dll'])
    for filename in ['screen.dll','screen.lib']:
        if not (work/filename).is_file():raise RuntimeError('Missing graphics helper output '+filename)
    for dll in ['screen.dll','SDL2.dll']:shutil.copy2(work/dll,work/'bin'/dll)
def bench(mode):
    if sys.platform!='win32':raise RuntimeError('This package targets native Windows x64.')
    if sys.version_info[:3]!=(3,12,10) or not __debug__:raise RuntimeError('Start with the included CMD launcher.')
    print('\nBloodBench  |  Windows x64  |  Blood 0.0.25  |  '+mode.upper(),flush=True)
    print('\n[1/5] Checking system requirements and source integrity')
    bar=Progress()
    verify_source(bar)
    base=Path(os.environ['LOCALAPPDATA'])/'BloodBench'
    cache=base/'cache-v1'
    host=wt.system_checks(base)
    vc,clang=wt.discover()
    missing=inventory(cache)
    if mode=='check':
        if missing:print('\nThe runner will fetch the missing portable packages on the first run.')
        if not vc:print(wt.VS_HELP)
        if not clang:print(wt.LLVM_HELP)
        if not vc or not clang:print('Run-Benchmarks.cmd can offer installation through WinGet.')
        print('Offline checks finished. Quick-Test.cmd additionally compiles and tests 24 programs.')
        return 0 if vc and clang and not missing else 2

    quick=mode=='quick'
    name='Blood-Windows-'+mode+'-'+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%SZ')
    output=here/'results'
    dest=output/name
    dest.mkdir(parents=True)
    logfile=output/(name+'.local.log')
    shutil.copyfile(here/'SOURCE_SHA256.txt',dest/'source-checksums.txt')
    shutil.copyfile(here/'downloads.json',dest/'downloads.json')
    shutil.copyfile(here/'RESULTS.md',dest/'RESULTS.md')
    status=dict(kit='native-windows-3',mode=mode,status='incomplete',started_utc=now(),setup_pauses=0)
    info=dict(host=host,reference_sha256=sha(here/'suite/expected.json'),
        workloads_sha256=sha(here/'suite/workloads.py'),settings=dict(affinity=host['affinity'][-4:],
        workers=4,timing_blocks=0 if quick else 11,order_seed=None if quick else 59673,
        seeds=[7] if quick else list(range(7,12)),target_cpu='x86-64-v3',SDL_VIDEODRIVER='dummy',
        platform='Windows x64',memory_metric='peak job commit',wall_timer='QueryPerformanceCounter'))
    work=None
    old_env=dict(os.environ)
    def checkpoint():
        write_json(dest/'status.json',status)
        write_json(dest/'environment.json',info)
        if work:
            for sub in ['data','checks']:
                if (work/sub).is_dir():shutil.copytree(work/sub,dest/sub,dirs_exist_ok=True)
    with logfile.open('w',encoding='utf8') as local:
        def echo(line):
            bar.finish()
            print(line,flush=True)
            print(line,file=local,flush=True)
        def pause(reason):
            bar.finish()
            status.update(status='paused',paused_utc=now(),setup_pauses=status['setup_pauses']+1)
            checkpoint()
            pause_setup(reason,'Quick-Test.cmd' if quick else 'Run-Benchmarks.cmd',echo)
            status.update(status='incomplete',resumed_utc=now())
            checkpoint()
        def phase(label):
            status['phase']=label
            checkpoint()
            echo('\n'+label)
        def run(cmd):
            print('Launching '+sp.list2cmdline(cmd),file=local,flush=True)
            with sp.Popen(cmd,cwd=work,stdout=sp.PIPE,stderr=sp.STDOUT,stdin=sp.DEVNULL,
                          encoding='utf-8',errors='replace') as p:
                try:
                    for line in p.stdout:
                        line=line.rstrip()
                        if line.startswith('@@BAR '):
                            _,label,n,total,detail=line.split(' ',4)
                            bar.draw(label,int(n),int(total),detail)
                            if int(n)==int(total) or not int(n)%24:
                                print(line,file=local,flush=True)
                        elif line.startswith('@@LOG '):
                            print(line[6:],file=local,flush=True)
                        else:
                            echo(line)
                    if p.wait():raise RuntimeError('Failed command '+sp.list2cmdline(cmd)+' (exit '+str(p.returncode)+'). See the local log for details.')
                except BaseException:
                    if p.poll() is None:p.kill()
                    raise
        def py(script,*args):run([sys.executable,'-B','-X','utf8','-u','phase.py',script,*args])
        try:
            phase('[2/5] Preparing the native toolchain')
            vc,clang=wt.install_missing(vc,clang,pause)
            fetch(cache,bar,pause,echo)
            echo('All portable packages verified. The rest of this run works offline.')
            work=Path(tempfile.mkdtemp(prefix='w-',dir=base))
            for d in ['data','checks','src','bin']:(work/d).mkdir()
            for f in (here/'suite').iterdir():
                if f.is_file():shutil.copyfile(f,work/f.name)
            shutil.copytree(here/'src',work/'reference')
            unpack(cache,work,bar)
            wt.configure(work,vc,clang)
            info['versions']=wt.versions(work)
            echo('Building Windows measurement and graphics helpers...')
            compile_helpers(work,run)
            py('preflight.py')
            info['versions'].update(json.loads((work/'checks'/'libraries.json').read_text()))
            echo('Running an untimed SDL test in every language...')
            py('execute.py','probe')
            phase('[3/5] Building and checking '+('24' if quick else '204')+' programs')
            py('execute.py','build-test' if quick else 'build')
            if not quick:
                phase('Checking numerical results, training, rendering and UI frames')
                py('audit.py')
            phase('[4/5] '+('Checking the short sample' if quick else 'Running five inputs and eleven randomized timing blocks'))
            py('execute.py','quick' if quick else 'measure')
            phase('[5/5] Validating outputs and packaging the results')
            if not quick:
                bar.draw('Finish',0,4,'Rendering and comparing pixels',True)
                py('pixels.py')
                bar.draw('Finish',1,4,'Analysing measurements',True)
                py('execute.py','analyze')
                bar.draw('Finish',2,4,'Validating records',True)
                py('verify_data.py')
            bar.draw('Finish',3 if not quick else 0,4 if not quick else 1,'Writing ZIP',True)
            status.update(status='complete',phase='finished',finished_utc=now())
        except SaveSetup:
            status.update(status='paused',saved_utc=now())
            echo('Setup saved. Reopen '+('Quick-Test.cmd' if quick else 'Run-Benchmarks.cmd')+' to continue. No measurements were started.')
        except BaseException as e:
            status.update(status='incomplete',error=type(e).__name__,stopped_utc=now())
            traceback.print_exc(file=local)
            echo('\nINCOMPLETE. '+str(e))
            echo('Detailed local log (review before sharing)  '+str(logfile))
        finally:
            checkpoint()
            saved=status['status']=='paused'
            if not saved:
                package=archive(dest)
                if status['status']=='complete':
                    n=1 if quick else 4
                    bar.draw('Finish',n,n,'ZIP verified',True)
            os.environ.clear()
            os.environ.update(old_env)
            if work:
                shutil.rmtree(work,ignore_errors=True)
                if work.exists():echo('A temporary folder could not be fully removed  '+str(work))
        if saved:return 3
        ok=status['status']=='complete'
        if ok:
            echo('\n'+('QUICK TEST PASSED. Run Run-Benchmarks.cmd for the full study.' if quick else 'FULL RUN COMPLETE. Send this ZIP back in the chat.'))
        else:echo('Partial results only. Do not use as a finished benchmark.')
        echo(str(package))
    try:os.startfile(str(output))
    except OSError:pass
    return 0 if ok else 1

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['check','quick','full'])
    try:sys.exit(bench(parser.parse_args().mode))
    except Exception:
        traceback.print_exc()
        sys.exit(1)
