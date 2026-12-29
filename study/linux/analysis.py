from trials import *
from statistics import median as med,geometric_mean as gm
from collections import OrderedDict
import numpy as np
mainkeys=[n for n in tasks if not n.startswith('s_')]
controls=[n for n in tasks if n.startswith('s_')]
allkeys=mainkeys+controls
ids={n:'W%02d'%(i+1) for i,n in enumerate(mainkeys)}
ids.update({n:'S%02d'%(i+1) for i,n in enumerate(controls)})
families=list(dict.fromkeys(tasks[n][0] for n in mainkeys))
within={f:[n for n in mainkeys if tasks[n][0]==f] for f in families}
langnames=['Blood','C','C++','Rust','Python','JS']
def qs(a,q):
    x=sorted(a); k=(len(x)-1)*q
    return x[int(k)]+(k-int(k))*(x[math.ceil(k)]-x[int(k)])
def q25(a):return qs(a,.25)
def q75(a):return qs(a,.75)
def load_data():
    global dev,results,m,raw,pilot,writing,bs,actual
    dev={(r['name'],r['lang']):r for r in records('development')}
    assert len(dev)==204
    times=records('marks')
    writing={n:(times[i+1][2]-times[i][2])/1e9 for i,n in enumerate(mainkeys)}
    for n in controls:writing[n]=writing['p_'+n[2:]]
    seq=records('runs')
    actual=len(seq)
    data={(r['name'],r['lang'],r['block']):r for r in seq}
    assert len(data)==len(seq)
    assert len(data)==(blocks+1)*204
    m={};raw={};pilot={}
    for n in allkeys:
        for l in langs:
            d=dev[n,l]
            r=[data[n,l,i] for i in range(1,blocks+1) if (n,l,i) in data]
            assert len(r)==blocks
            for x in r:assert close(n,x['values'][0],dev[n,'C']['smoke']['values'][0])
            pilot[n,l]=data[n,l,0]
            raw[n,l]=dict(wall=[x['wall'] for x in r],rss=[x['rss']/1024 for x in r],body=[x['kernel'][0] for x in r],cpu=[x['cpu'] for x in r],cput=[x['user']+x['sys'] for x in r],faults=[x['minor'] for x in r],csw=[x['vol']+x['inv'] for x in r])
            m[n,l]={k:med(v) for k,v in raw[n,l].items()}
            m[n,l].update(w1=q25(raw[n,l]['wall']),w3=q75(raw[n,l]['wall']),b1=q25(raw[n,l]['body']),b3=q75(raw[n,l]['body']),gen=d['gen'],build=d['build']['wall'],cycle=d['cycle'],size=d['bytes']/1024,sloc=d['sloc'],answer=dev[n,'C']['smoke']['values'][0],src=d['src'],shared=writing[n])
    bs={}
def ratio(n,l,base='C',field='wall'):
    return m[n,l][field]/m[n,base][field]
def group(l,base='C',field='wall',ns=None):
    return gm(ratio(n,l,base,field) for n in (ns or mainkeys))
def middle(l,field,ns=None):
    return med(m[n,l][field] for n in (ns or mainkeys))
def ci(l,base='C',field='wall'):
    if (l,base,field) in bs:return bs[l,base,field]
    if l==base:return (1.,1.)
    picks=np.random.default_rng(82761).integers(0,blocks,(5000,blocks))
    def resample(k):
        a=np.array([raw[n,k][field] for n in mainkeys])
        return np.median(a[:,picks],axis=2)
    result=np.quantile(np.exp(np.log(resample(l)/resample(base)).mean(axis=0)),[.025,.975])
    bs[l,base,field]=result
    return result
def describe():
    print('n',actual)
    for l in langs:
        print(l,'wall,body vs C',*[round(group(l,field=k),3) for k in ['wall','body']], 'rss cpu build cycle sloc',*[round(middle(l,k),3) for k in ['rss','cpu','build','cycle','sloc']])
        print('faster than Blood', *[sum(ratio(n,l,'Blood',k)<1 for n in mainkeys) for k in ('wall','body')])
    for f,ns in within.items():
        print(f,*['%.2f'%group('Blood','C',k,ns) for k in ['wall','body']])
    for n in allkeys:
        print(ids[n],n,' '.join('%.2f'%m[n,l]['wall'] for l in langs),'B/C=%.2f body=%.2f'%(ratio(n,'Blood'),ratio(n,'Blood',field='body')))
    for l in langs:print(l,[(round(m[n,l]['wall']/m['p_'+n[2:],l]['wall'],2),round(m['p_'+n[2:],l]['cpu'])) for n in controls])
def export():
    with open('data/summary.csv','w') as h:
        wr=csv.writer(h)
        wr.writerow(['id','program','family','language','wall_ms','RSS_MiB','body_ms','CPU_pct','CPU_ms','minor_faults','context_switches','wall_Q1','wall_Q3','body_Q1','body_Q3','gen_ms','build_or_check_ms','cycle_ms','file_KiB','nonblank_lines','reference','source_bytes','shared_interval_s'])
        for n in allkeys:
            for l in langs:wr.writerow([ids[n],n,tasks[n][0],l,*m[n,l].values()])
    with open('data/ratios.csv','w') as h:
        wr=csv.writer(h);wr.writerow(['comparison','field','geometric_ratio','low','high'])
        for l in langs:
            for field in ('wall','body'):
                wr.writerow([l+'/C',field,group(l,'C',field),*ci(l,'C',field)])
    with open('data/workloads.csv','w') as h:
        wr=csv.writer(h);wr.writerow(['id','key','family','name','description'])
        for n in allkeys:wr.writerow([ids[n],n,*tasks[n][:3]])
if __name__=='__main__':
    load_data();describe()
    export()
