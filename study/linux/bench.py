from emit import *
import os, sys, time, json, subprocess as sp, shutil, random, math, statistics as st, hashlib, csv, platform
from time import perf_counter_ns as ns
root=Path.cwd()
env={**os.environ,'LD_LIBRARY_PATH':str(root)+':'+os.environ.get('LD_LIBRARY_PATH',''),'BLOOD_THREADS':'4','BLOOD_JOBS':'4','SDL_VIDEODRIVER':'dummy','LC_ALL':'C','PYTHONHASHSEED':'0'}
def commands(name,l):
    p=Path('src')/name; src=p/('main.'+ext[langs.index(l)])
    out=root/'bin'/(name+'_'+l)
    gui=tasks[name][0]=='GUI'
    args={
    'Blood':['blood','build','--release','--opt','3','-o',str(out)],
    'C':['gcc','-std=gnu17','-O3','-march=x86-64-v3','-ffp-contract=off',str(src),'-o',str(out),'-pthread','-lm'],
    'C++':['g++','-std=c++20','-O3','-march=x86-64-v3','-ffp-contract=off',str(src),'-o',str(out),'-pthread','-lm'],
    'Rust':['rustc','--edition=2021','-C','opt-level=3','-C','target-cpu=x86-64-v3',str(src),'-o',str(out)],
    'Python':['python3','-m','py_compile',str(src)],
    'JS':['node','--check',str(src)]}[l]
    if gui:
        if l in ('C','C++','Rust'):args+=['-L.','-lscreen']
        if l=='Blood':
            (p/'lib').mkdir(exist_ok=True)
            shutil.copyfile('libscreen.so',p/'lib'/'libscreen.so')
    run={'Python':['python3',str(src)],'JS':['node',str(src)]}.get(l,[str(out)])
    return args,(p if l=='Blood' else root),run,(out if len(run)==1 else src)
def invoke(cmd,cwd=root):
    s=sp.run([str(root/'measure')]+cmd,cwd=cwd,capture_output=True,text=True,env=env,timeout=180)
    if s.returncode:
        raise RuntimeError(str(cmd)+'\n'+s.stdout+s.stderr)
    wall,user,system,rss,minor,major,vol,inv=map(int,s.stderr.rsplit('METRICS ',1)[1].split())
    return s.stdout,dict(wall=wall/1e6,user=user/1e3,sys=system/1e3,rss=rss,cpu=(user+system)/wall*1e5,minor=minor,major=major,vol=vol,inv=inv)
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
    print(name,l,'build %.1f'%b['wall'],'ms',result['values'][0], 'kernel %.3f'%result['kernel'][0],flush=True)
    return stat
if __name__=='__main__':
    for name in sys.argv[1:] or tasks:
        for l in os.getenv('LANGS',' '.join(langs)).split():
            try:build(name,l)
            except Exception as e:print('ERROR',name,l,str(e)[:2300],flush=True)
