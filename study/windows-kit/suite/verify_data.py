from develop import *
from collections import Counter
import csv, statistics as stats
xx=records('runs')
assert len(xx)==2448
assert [i['key'] for i in records('host')]==['start']+['block '+str(b) for b in range(12)]
assert Counter(x['block'] for x in xx)==Counter({i:204 for i in range(12)})
dev=records('development')
assert len(dev)==204
for row in dev:
    n,l=row['name'],row['lang']
    src=Path('src')/n/('main.'+ext[langs.index(l)])
    assert row['sha256']==hashlib.sha256(src.read_bytes()).hexdigest()
    assert src.read_text()==generate(n,l)
    assert row['cycle']>=row['gen']+row['build']['wall']+row['smoke']['wall']
refs={r['name']:r['values'] for r in xx if r['block']==0 and r['lang']=='C'}
print('runs',len(xx),'calls',sum(len(x['kernel']) for x in xx))
print('Peak job commit KiB minimum',min(x['commit'] for x in xx))
print('body vs wall',sum(sum(x['kernel'])>x['wall'] for x in xx))
print('biggest difference',max(abs(v-refs[x['name']][i]) for x in xx for i,v in enumerate(x['values'])))
for b in range(12):
    x=[r for r in xx if r['block']==b]
    assert [r['position'] for r in x]==list(range(204))
    assert len({(r['name'],r['lang']) for r in x})==204
    for r in x:
        assert r['wall']>0 and r['commit']>0 and min(r['kernel'])>0
        assert abs(r['cpu']-100*(r['user']+r['sys'])/r['wall'])<1e-6
        assert len(r['values'])==(1 if b else 5)
        assert all(close(r['name'],v,ref) for v,ref in zip(r['values'],refs[r['name']]))
for item in csv.DictReader(open('data/summary.csv')):
    xs=[r for r in xx if r['name']==item['program'] and r['lang']==item['language'] and r['block']>0]
    for fld,v in [('wall_ms','wall'),('CPU_pct','cpu')]:
        assert float(item[fld])==stats.median(s[v] for s in xs)
    assert float(item['peak_job_commit_MiB'])*1024==stats.median(s['commit'] for s in xs)
    assert float(item['body_ms'])==stats.median(s['kernel'][0] for s in xs)
assert len(list(csv.DictReader(open('data/summary.csv'))))==204
assert len(list(csv.DictReader(open('data/builds.csv'))))==204
assert len(list(csv.DictReader(open('data/raw.csv'))))==2448
assert len(list(csv.DictReader(open('data/ratios.csv'))))==20
assert len(list(csv.DictReader(open('data/workloads.csv'))))==34
assert len(records('commands'))==204
assert len(json.loads(Path('checks/pixels.json').read_text()))==18
assert all((Path('checks')/(case+'_blood.png')).is_file() for case in ['spheres','torus','terrain'])
print('all validations passed')
