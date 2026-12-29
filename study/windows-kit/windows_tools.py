"""Discover and, with consent, install the native Windows build prerequisites."""
from pathlib import Path
import sys, os, shutil, re, subprocess as sp, ctypes as c, platform

def find_vs():
    locator=Path(os.environ['ProgramFiles(x86)'])/'Microsoft Visual Studio/Installer/vswhere.exe'
    if not locator.is_file():return []
    result=sp.run([str(locator),'-products','*','-requires','Microsoft.VisualStudio.Component.VC.Tools.x86.x64',
                   '-property','installationPath','-utf8'],capture_output=True,encoding='utf-8-sig',check=True)
    return [Path(x.strip()) for x in result.stdout.splitlines() if x.strip()]

def vc_environment(folder):
    dev=folder/'Common7/Tools/VsDevCmd.bat'
    if not dev.is_file():return {}
    command='"'+os.environ['COMSPEC']+'" /d /u /s /c ""'+str(dev)+'" -no_logo -arch=x64 -host_arch=x64 >nul && set"'
    result=sp.run(command,stdout=sp.PIPE,stderr=sp.DEVNULL)
    if result.returncode:return {}
    env={}
    for row in result.stdout.decode('utf-16-le',errors='replace').splitlines():
        k,sep,v=row.partition('=')
        if k and sep:env[k.upper()]=v
    return env

def sdk_ok(env):
    include=[Path(x) for x in env.get('INCLUDE','').split(';') if x]
    lib=[Path(x) for x in env.get('LIB','').split(';') if x]
    return (all(any((d/file).is_file() for d in include) for file in ('windows.h','psapi.h','vector','stdio.h')) and
            all(any((d/file).is_file() for d in lib) for file in ('kernel32.lib','libcmt.lib','ucrt.lib')) and
            env.get('VSCMD_ARG_TGT_ARCH','').lower()=='x64')

def discover():
    installs=find_vs()
    env=None
    for vs in installs:
        candidate=vc_environment(vs)
        if sdk_ok(candidate):
            env=candidate
            break
    if not env and sdk_ok(os.environ):env=dict(os.environ)
    clang=None
    found=shutil.which('clang.exe')
    choices=[Path(os.environ['ProgramFiles'])/'LLVM/bin']
    if found:choices.append(Path(found).parent)
    choices+=[vs/'VC/Tools/Llvm/x64/bin' for vs in installs]
    choices.append(Path.home()/'scoop/apps/llvm/current/bin')
    for d in choices:
        if not all((d/p).is_file() for p in ['clang.exe','lld-link.exe']):continue
        try:
            ver=sp.check_output([str(d/'clang.exe'),'--version'],timeout=20,encoding='utf8',errors='replace')
        except (OSError,sp.SubprocessError):continue
        m=re.search(r'clang version (\d+)',ver)
        if m and int(m[1])>=16:
            clang=d
            break
    print('  Visual C++ and Windows SDK   '+('ready' if env else 'missing or incomplete'))
    print('  Clang 16+ and lld-link       '+('ready' if clang else 'missing or incomplete'))
    return env,clang

VS_HELP='Install Desktop development with C++ (MSVC x64/x86 and a Windows 10/11 SDK) in Visual Studio Installer.'
LLVM_HELP='Install the x64 LLVM distribution with clang.exe and lld-link.exe from https://releases.llvm.org/.'
def system_checks(cache):
    if sys.platform!='win32' or sys.maxsize<=2**32 or platform.machine().upper() not in ('AMD64','X86_64'):
        raise RuntimeError('Use native x64 Windows 10/11 on Intel or AMD.')
    if sys.getwindowsversion().major<10:raise RuntimeError('Windows 10 or newer is required.')
    from winhost import describe
    host=describe()
    print('  Windows build',host['build'],'  ',host['cpu'])
    print('  Available logical processors',len(host['affinity']),'  RAM %.1f GiB'%(host['ram_bytes']/2**30))
    if len(host['affinity'])<4:raise RuntimeError('At least four available logical processors are required.')
    if host['build']>=19041 and not c.windll.kernel32.IsProcessorFeaturePresent(40):
        raise RuntimeError('The x86-64-v3 profile requires AVX2.')
    space=shutil.disk_usage(cache.anchor).free/2**30
    print('  Free space on work drive %.1f GiB'%space)
    if space<4:raise RuntimeError('Free at least 4 GiB on the drive used by LOCALAPPDATA.')
    if host['ac_online']==0:print('  On battery. Plug in before timing for more stable measurements.')
    return host
def install_missing(env,clang,pause):
    required=[]
    if not env:required.append('Microsoft.VisualStudio.2022.BuildTools')
    if not clang:required.append('LLVM.LLVM')
    if not required:return env,clang
    winget=shutil.which('winget.exe')
    if not winget:
        raise RuntimeError('WinGet is unavailable. Install App Installer from Microsoft Store or set up tools manually.\n'+
                           (VS_HELP if not env else '')+'\n'+(LLVM_HELP if not clang else ''))
    print('\nWindows needs system software. WinGet may require a download of several GB, license acceptance and administrator approval.')
    print('  '+', '.join(required))
    if input('Start these installations with WinGet? [y/N] ').strip().lower() not in ('y','yes'):
        raise RuntimeError('System installation declined. See START-HERE.txt for setup options.')
    for tool in required:
        is_vs=tool.startswith('Microsoft.')
        cmd=[winget,'install','--source','winget','--exact','--id',tool,'--architecture','x64']
        if is_vs:
            cmd=cmd[:-2]+['--override','--wait --passive --norestart --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended']
        # WinGet owns its own installer cache. Recheck before every retry so
        # setup never reinstalls a tool that finished while the console waited.
        while not (env if is_vs else clang):
            rc=sp.call(cmd)
            env,clang=discover()
            if (env if is_vs else clang):break
            reason=f'WinGet did not finish installing {tool} (exit {rc}).'
            help_text=VS_HELP if is_vs else LLVM_HELP
            pause(reason+'\n  '+help_text+'\n  If Windows requires a restart, save and exit before restarting.')
            env,clang=discover()
    if not env or not clang:
        raise RuntimeError('System tools are incomplete. Reopen the launcher after installation.')
    return env,clang
def configure(work,env,clang):
    os.environ.update(env)
    for k in list(os.environ):
        if k.startswith(('BLOOD_','PYTHON','CARGO_','RUSTFLAGS','RUSTC_','NODE_','SDL_','VSCMD_START_DIR')) or k in {
            'CAPTURE','CC','CXX','CL','_CL_','LINK','_LINK_','LIBRARY_PATH','CPATH','LANGS','RUSTUP_TOOLCHAIN','RUSTC'}:
            os.environ.pop(k,None)
    paths=[work/'blood/bin',work/'rust/bin',work/'node',clang,work,Path(sys.executable).parent]
    os.environ.update(PATH=os.pathsep.join([str(p) for p in paths]+[os.environ['PATH']]),
          BLOOD_CC=str(clang/'clang.exe'),BLOOD_STD_STORE=str(work/'blood/share/blood/std-store'),
          BLOOD_THREADS='4',BLOOD_JOBS='4',SDL_VIDEODRIVER='dummy',OPENBLAS_NUM_THREADS='1',PYTHONHASHSEED='0')
    tmp=work/'tmp'
    tmp.mkdir(exist_ok=True)
    os.environ.update(TMP=str(tmp),TEMP=str(tmp))
def versions(work):
    v={'python':sys.version.split(' ')[0],'vc_tools':os.getenv('VCTOOLSVERSION'),'windows_sdk':os.getenv('WINDOWSSDKVERSION'),
       'sdl':'2.32.4','koffi':'3.5.1'}
    for tool in ['blood','clang','lld-link','rustc','node']:
        out=sp.check_output([tool+'.exe','--version'],cwd=work,stderr=sp.STDOUT,encoding='utf8',errors='replace',timeout=90)
        v[tool]=out.splitlines()[0]
        print('  '+v[tool])
    for tool,version in [('blood','0.0.25'),('node','24.22.3'),('rustc','1.101.0'),('python','3.12.10')]:
        if version not in v[tool]:raise RuntimeError('Unexpected version for '+tool)
    return v
