from emit import *
import os, sys, time, json, subprocess as sp, shutil, random, math, statistics as st, hashlib, csv, platform
from time import perf_counter_ns as ns
root=Path.cwd()
env={**os.environ,'BLOOD_THREADS':'4','BLOOD_JOBS':'4','SDL_VIDEODRIVER':'dummy','PYTHONHASHSEED':'0'}
target='x86_64-pc-windows-msvc'
def commands(name,l):
    p=Path('src')/name; src=p/('main.'+ext[langs.index(l)])
    out=root/'bin'/(name+'_'+l+'.exe')
    gui=tasks[name][0]=='GUI'
    flags=['--target='+target,'-fuse-ld=lld','-O3','-march=x86-64-v3','-ffp-contract=off',str(src),'-o',str(out)]
    args={
    'Blood':['blood.exe','build','--release','--opt','3','-o',str(out)],
    'C':['clang.exe','-std=c17',*flags],
    'C++':['clang.exe','--driver-mode=g++','-std=c++20',*flags],
    'Rust':['rustc.exe','--edition=2021','--target',target,'-C','opt-level=3','-C','target-cpu=x86-64-v3','-C','linker=lld-link.exe',str(src),'-o',str(out)],
    'Python':[sys.executable,'-m','py_compile',str(src)],
    'JS':['node.exe','--check',str(src)]}[l]
    if gui:
        if l in ('C','C++'):args.append(str(root/'screen.lib'))
        if l=='Rust':args+=['-L','native=.','-l','dylib=screen']
        if l=='Blood' and not (p/'lib'/'screen.lib').exists():
            (p/'lib').mkdir(exist_ok=True)
            shutil.copyfile('screen.lib',p/'lib'/'screen.lib')
    run={'Python':[sys.executable,str(src)],'JS':['node.exe',str(src)]}.get(l,[str(out)])
    return args,(p if l=='Blood' else root),run,(out if len(run)==1 else src)
def invoke(cmd,cwd=root):
    # A single quoted argument keeps Unicode and whitespace intact through wmain.
    s=sp.run([str(root/'measure.exe'),sp.list2cmdline(cmd)],cwd=cwd,capture_output=True,
             stdin=sp.DEVNULL,encoding='utf-8',errors='replace',env=env,timeout=900)
    if s.returncode:
        raise RuntimeError(str(cmd)+'\\n'+s.stdout+s.stderr)
    wall,user,system,commit,ws,faults,processes,rd,wr=map(int,s.stderr.rsplit('METRICS ',1)[1].split())
    if commit<=0 or processes<1 or wall<=0:
        raise RuntimeError('Windows job counters unavailable. Run from a local Windows desktop.')
    return s.stdout,dict(wall=wall/1e6,user=user/1e4,sys=system/1e4,commit=commit/1024,
        ws=ws/1024 if ws else None,cpu=(user+system)/wall*1e4,faults=faults,processes=processes,
        read_bytes=rd if rd>=0 else None,write_bytes=wr if wr>=0 else None)
def runonce(cmd,seed,r):
    stdout,metrics=invoke(cmd+[str(seed),str(r)])
    outs=[];kernel=[]
    for i,line in enumerate(stdout.strip().splitlines()):
        s,v,d=line.split()
        assert int(s)==seed+i and math.isfinite(float(v)) and int(d)>=0,(cmd,s,v,d)
        outs.append(float(v));kernel.append(int(d)/1e6)
    assert len(outs)==r
    return dict(**metrics,seed=seed,values=outs,kernel=kernel)
def log(f,d):
    with open('data/'+f+'.jsonl','a') as h:print(json.dumps(d),file=h)
def close(name,x,y):
    return math.isclose(x,y,rel_tol=1e-8,abs_tol=1e-7) if tasks[name][0] in ['Matrix','Physics','Networks','Learning'] else x==y
def build(name,l,stage='trial'):
    t0=ns()
    src=output(name,l); gen=(ns()-t0)/1e6
    cmd,cwd,run,out=commands(name,l)
    _,b=invoke(cmd,cwd)
    result=runonce(run,7,1)
    elapsed=(ns()-t0)/1e6
    stat=dict(name=name,lang=l,gen=gen,cycle=elapsed,build=b,smoke=result,sloc=sum(bool(x.strip()) for x in src.read_text().splitlines()),src=src.stat().st_size,bytes=out.stat().st_size,sha256=hashlib.sha256(src.read_bytes()).hexdigest())
    log(stage,stat)
    print('@@LOG',name,l,'build %.1f'%b['wall'],'ms',result['values'][0], 'kernel %.3f'%result['kernel'][0],flush=True)
    return stat
if __name__=='__main__':
    for name in sys.argv[1:] or tasks:
        for l in os.getenv('LANGS',' '.join(langs)).split():
            try:build(name,l)
            except Exception as e:print('ERROR',name,l,str(e)[:2300],flush=True)
