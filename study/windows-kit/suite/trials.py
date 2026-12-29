from develop import *
from datetime import datetime, timezone
blocks=11
def now():return datetime.now(timezone.utc).isoformat()
from winhost import snapshot,pin
def syslog(key):
    log('host',dict(time=now(),key=key,**snapshot()))
def measure():
    dev={(r['name'],r['lang']):r for r in records('development')}
    cmds={}
    expected={}
    for name in tasks:
        for l in langs:
            r=dev[name,l]
            src=Path('src')/name/('main.'+ext[langs.index(l)])
            assert hashlib.sha256(src.read_bytes()).hexdigest()==r['sha256']
            assert generate(name,l)==src.read_text()
            cmd=commands(name,l)[2]; cmds[name,l]=cmd
            v=r['smoke']['values'][0]
            if name not in expected:expected[name]=v
            assert close(name,v,expected[name]),(name,l,v,expected[name])
        if name.startswith('s_'):assert expected[name]==expected['p_'+name[2:]]
    pin()
    done={(r['block'],r['name'],r['lang']):r for r in records('runs')}
    order=random.Random(59673)
    syslog('start')
    for b in range(blocks+1):
        repeat=5 if b==0 else 1
        block_label='5 seeds' if b==0 else f'Block {b}/{blocks}'
        allnames=list(tasks)
        order.shuffle(allnames)
        for i,name in enumerate(allnames):
            # Announce work between workloads. Do not write to the console
            # inside a measured process or between the six languages in a case.
            print(f'@@BAR Runs {len(done)} {(blocks+1)*len(tasks)*len(langs)} {block_label}  {name}',flush=True)
            ls=langs.copy()
            order.shuffle(ls)
            for k,l in enumerate(ls):
                if (b,name,l) in done:continue
                d=dict(block=b,name=name,lang=l,position=i*6+k,start=now(),**runonce(cmds[name,l],7,repeat))
                log('runs',d)
                done[b,name,l]=d
                assert close(name,d['values'][0],expected[name]),(name,l,d)
            for l in langs:
                for v,ref in zip(done[b,name,l]['values'],done[b,name,'C']['values']):
                    assert close(name,v,ref),(name,l,v,ref)
        for key in ('escape','paths','primes'):
            for l in langs:assert done[b,'s_'+key,l]['values']==done[b,'p_'+key,l]['values']
        syslog('block '+str(b))
    print(f'@@BAR Runs {len(done)} {(blocks+1)*len(tasks)*len(langs)} Launches complete',flush=True)
if __name__=='__main__':measure()
