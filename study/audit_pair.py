"""Verify both archives, derive per-case results and resample whole blocks."""
from pathlib import Path
import csv,json,hashlib,math,statistics as st,random,collections
import numpy as np
from PIL import Image
from statistics import median as med,geometric_mean as gm
def read(p):return json.loads(Path(p).read_text())
def rec(p):return [json.loads(x) for x in Path(p).read_text().splitlines()]
def csvrows(p):
    with open(p,newline='',encoding='utf-8-sig') as fp:return list(csv.DictReader(fp))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify(p,manifest,skip=()):
    entries=Path(manifest).read_text().splitlines()
    for item in entries:
        h,n=item.split('  ',1)
        if n not in skip:assert sha(Path(p)/n)==h,n
    return len(entries)
assert __debug__
verify('linux','linux/SHA256SUMS')
verify('win','win/SHA256SUMS')
assert Path('win/source-checksums.txt').read_bytes()==Path('windows-kit/SOURCE_SHA256.txt').read_bytes()
verify('windows-kit','win/source-checksums.txt',('runtime/python-3.12.10-embed-amd64.zip',))
assert read('win/status.json')['status']=='complete' and read('win/status.json')['mode']=='full'
assert read('win/environment.json')['workloads_sha256']==sha('linux/workloads.py')==sha('windows-kit/suite/workloads.py')
assert read('win/environment.json')['reference_sha256']==sha('windows-kit/suite/expected.json')
assert csvrows('linux/data/workloads.csv')==csvrows('win/data/workloads.csv')
tasks={r['key']:r for r in csvrows('linux/data/workloads.csv')}
names=list(tasks);pri=names[:31];ctrl=names[31:];families=list(dict.fromkeys(tasks[n]['family'] for n in pri))
bucket={f:[n for n in pri if tasks[n]['family']==f] for f in families}
ref=read('windows-kit/suite/expected.json')
langs=['Blood','C','C++','Rust','Python','JS']
ext=dict(zip(langs,['blood','c','cpp','rs','py','js']))
hosts=['linux','win']
def close(n,v,t):
    return math.isclose(v,t,abs_tol=1e-7,rel_tol=1e-8) if tasks[n]['family'] in ['Matrix','Physics','Networks','Learning'] else v==t
def check(a,b):return math.isclose(float(a),float(b),abs_tol=1e-9,rel_tol=1e-10)
samples={};m={};runs={};dev={};rows={}
for h in hosts:
    d=Path(h)/'data'
    dev[h]={(r['name'],r['lang']):r for r in rec(d/'development.jsonl')}
    assert len(dev[h])==len(rec(d/'development.jsonl'))==204
    seq=rec(d/'runs.jsonl');runs[h]=seq
    assert len(seq)==2448 and sum(len(r['values']) for r in seq)==3264
    order=random.Random(59673);plan=[]
    for b in range(12):
        cases=[k for n in pri for k in ([n,'s_'+n[2:]] if n.startswith('p_') else [n])];order.shuffle(cases)
        for n in cases:
            ls=langs.copy();order.shuffle(ls)
            plan.extend((b,n,l) for l in ls)
    assert plan==[(r['block'],r['name'],r['lang']) for r in seq]
    for i,r in enumerate(seq):
        b,n,l=plan[i]
        assert r['position']==i%204 and r['seed']==7
        assert len(r['values'])==len(r['kernel'])==(1 if b else 5)
        assert min(r['kernel'])>0 and sum(r['kernel'])<=r['wall']
        assert check(r['cpu'],100*(r['user']+r['sys'])/r['wall'])
        assert r['commit' if h=='win' else 'rss']>0
        assert all(close(n,v,ref[n][j]) for j,v in enumerate(r['values']))
        rows[h,n,l,b]=r
    for s in ctrl:
        for l in langs:
            for b in range(12):assert rows[h,s,l,b]['values']==rows[h,'p_'+s[2:],l,b]['values']
    file=csvrows(d/'summary.csv')
    assert len(file)==len({(q['program'],q['language']) for q in file})==204
    for q in file:
        n,l=q['program'],q['language']
        e=dev[h][n,l]
        path=Path('linux' if h=='linux' else 'windows-kit')/'src'/n/('main.'+ext[l])
        assert sha(path)==e['sha256']
        assert close(n,e['smoke']['values'][0],ref[n][0])
        assert e['sloc']==sum(bool(v.strip()) for v in path.read_text().splitlines())
        rr=[rows[h,n,l,b] for b in range(1,12)]
        s=dict(wall=[r['wall'] for r in rr],body=[r['kernel'][0] for r in rr],cpu=[r['cpu'] for r in rr],cput=[r['user']+r['sys'] for r in rr],mem=[r['rss' if h=='linux' else 'commit']/1024 for r in rr],gap=[r['wall']-r['kernel'][0] for r in rr])
        samples[h,n,l]=s
        vals={k:med(x) for k,x in s.items()}
        vals.update(gen=e['gen'],build=e['build']['wall'],cycle=e['cycle'],size=e['bytes']/1024,sloc=e['sloc'],src=e['src'])
        vals['w1'],vals['w3']=np.quantile(s['wall'],[.25,.75])
        vals['b1'],vals['b3']=np.quantile(s['body'],[.25,.75])
        if h=='win':
            vals['ws']=med([r['ws']/1024 for r in rr if r['ws']]) if all(r['ws'] for r in rr) else None
        m[h,n,l]=vals
        for k,field in zip('wall body cpu cput mem gen build cycle size sloc src w1 w3 b1 b3'.split(),
            ['wall_ms','body_ms','CPU_pct','CPU_ms','RSS_MiB' if h=='linux' else 'peak_job_commit_MiB','gen_ms','build_or_check_ms','cycle_ms','file_KiB','nonblank_lines','source_bytes','wall_Q1','wall_Q3','body_Q1','body_Q3']):
            assert check(q[field],vals[k]),(q,k)
    if h=='win':
        assert len(csvrows(d/'raw.csv'))==len(seq)
        for q,r in zip(csvrows(d/'raw.csv'),seq):
            assert (q['task'],q['language'],int(q['block']),int(q['position']))==(r['name'],r['lang'],r['block'],r['position'])
            assert json.loads(q['outputs_json'])==r['values'] and json.loads(q['body_times_ms_json'])==r['kernel']
            for x,y in [('wall_ms','wall'),('user_ms','user'),('system_ms','sys'),('cpu_percent','cpu'),('peak_job_commit_KiB','commit')]:
                assert check(q[x],r[y])
        assert len(csvrows(d/'builds.csv'))==len(rec(d/'commands.jsonl'))==204
for n in ['spheres','torus','terrain','panel','grid','scroll']:
    im=[Image.open(f'{h}/checks/{n}.png') for h in hosts]
    assert im[0].mode==im[1].mode and im[0].size==im[1].size and im[0].tobytes()==im[1].tobytes()
    if n in ['spheres','torus','terrain']:
        for h in hosts:
            px=Image.open(f'{h}/checks/{n}_blood.png').tobytes()
            assert px==im[0].tobytes()
            for l in langs:assert read(f'{h}/checks/pixels.json')[n+'_'+l]==hashlib.sha256(px).hexdigest()
assert all(rows['linux',n,l,b]['values']==rows['win',n,l,b]['values'] for n in names for l in langs for b in range(12))
assert all(r['ac_online']==1 and not r['battery_saver'] for r in rec('win/data/host.jsonl'))
assert all((r['user']+r['sys'])%15.625==0 for r in runs['win'] if r['block'])
assert sum(not r['cpu'] for r in runs['win'] if r['block'])==551
assert sum(t['cpu']==0 for key,t in m.items() if key[0]=='win')==41
def val(h,n,l='Blood',k='wall'):return m[h,n,l][k]
def rel(h,n,l='Blood',k='wall',base='C'):return val(h,n,l,k)/val(h,n,base,k)
def group(h,l='Blood',k='wall',base='C',ns=pri):return gm(rel(h,n,l,k,base) for n in ns)
def middle(h,l,k,ns=pri):return med(val(h,n,l,k) for n in ns)
def speed(h,n,l='Blood',k='wall'):return val(h,'s_'+n[2:],l,k)/val(h,n,l,k)
def wins(h,l='C',k='wall'):return sum(rel(h,n,'Blood',k,l)<1 for n in pri)
def boot():
    picks=np.random.default_rng(82761).integers(0,11,(5000,11))
    out={}
    for h in hosts:
        for k in ['wall','body']:
            means={}
            for l in langs:
                a=np.array([samples[h,n,l][k] for n in pri])
                means[l]=np.log(np.median(a[:,picks],axis=2)).mean(axis=0)
            for x in langs:
                for y in langs:
                    lo,hi=np.quantile(np.exp(means[x]-means[y]),[.025,.975])
                    out[h,x,k,y]=(group(h,x,k,y),lo,hi)
        for q in csvrows(f'{h}/data/ratios.csv'):
            x,y=q['comparison'].split('/')
            assert all(check(q[j],v) for j,v in zip(['geometric_ratio','low','high'],out[h,x,q['field'],y]))
    return out
if __name__=='__main__':
    intervals=boot()
    print('Audited raw logs, summaries, files, bootstrap and images')
    print('Windows zero CPU',sum(r['block'] and not r['cpu'] for r in runs['win']))
    for h in hosts:
        print(h)
        for l in langs:
            print(l,*[round(middle(h,l,k),3) for k in ['wall','body','gap','cpu','mem','gen','build','cycle']],wins(h,l),wins(h,l,'body'),'zero runs',sum(1 for r in runs[h] if r['block'] and r['lang']==l and not r['cpu']))
        print('Blood vs C')
        for n in pri:print(n,*[round(val(h,n,'Blood',k),3) for k in ('wall','body')],*[round(rel(h,n,'Blood',k),3) for k in ('wall','body')])
