from develop import *
from datetime import datetime, timezone
blocks=11
def now():return datetime.now(timezone.utc).isoformat()
def syslog(key):
    log('host',dict(time=now(),key=key,cpu=Path('/sys/fs/cgroup/cpu.stat').read_text(),load=os.getloadavg(),affinity=list(os.sched_getaffinity(0))))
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
    os.sched_setaffinity(0,set(sorted(os.sched_getaffinity(0))[-4:]))
    done={(r['block'],r['name'],r['lang']):r for r in records('runs')}
    order=random.Random(59673)
    syslog('start')
    for b in range(blocks+1):
        repeat=5 if b==0 else 1
        allnames=list(tasks)
        order.shuffle(allnames)
        for i,name in enumerate(allnames):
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
            print(b,i,name,now(),flush=True)
        for key in ('escape','paths','primes'):
            for l in langs:assert done[b,'s_'+key,l]['values']==done[b,'p_'+key,l]['values']
        syslog('block '+str(b))
if __name__=='__main__':measure()
