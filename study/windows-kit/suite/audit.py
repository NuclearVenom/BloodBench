"""Supplementary algorithm, training, rendering and pixel checks, outside measured trials."""
from develop import *
import numpy as np
from PIL import Image
from collections import deque
out=Path('checks');out.mkdir(exist_ok=True)
dev={(r['name'],r['lang']):r['smoke']['values'][0] for r in records('development')}
audit={}
def check(n,v):
    assert close(n,v,dev[n,'C']),(n,v,dev[n,'C'])
    audit[n]=float(v)
    print('verified',n,v,flush=True)
def gen(x=7):
    while True:
        x=x*48271%2147483647
        yield x
def basic():
    k=np.arange(128**2).reshape(128,128)
    check('gemm',np.sum((((7*k+7)%53-26)/32 @ (((11*k+7)%37-18)/32))*(1+k%17)))
    k=np.arange(1024**2).reshape(1024,1024)
    check('transpose',np.sum(((k*7+3)%257).T*(1+k%29)))
    i=np.arange(192);a=((37*i[:,None]+23*i+7)%29-14)/32+120*np.eye(192)
    check('lu',np.linalg.solve(a,i+7)@(i+1))
    a,b=0,1
    for _ in range(30):a,b=b,a+b
    check('fib',a)
    def queens(cols,asc,desc):
        row=len(cols)
        if row==11:return 1
        return sum(queens(cols|{i},asc|{i+row},desc|{i-row}) for i in range(11) if i not in cols and i+row not in asc and i-row not in desc and (row or i!=7))
    check('queens',queens(set(),set(),set()))
    g=gen();check('heap',sum(x*(i%31+1) for i,x in enumerate(sorted(next(g)%1000003 for _ in range(45000)))))
    q=deque([7]);depth={7:1}
    while q:
        v=q.popleft()
        for j in range(5):
            t=(v+1+j*(12*v+7919))%150000
            if t not in depth:q.append(t);depth[t]=depth[v]+1
    assert len(depth)==150000
    check('bfs',sum((k+1)*d for k,d in depth.items()))
    s=[i*(i+7)%23 for i in range(1,961)];t=[j*(j+73)%23 for j in range(1,961)]
    old=list(range(961))
    for i,x in enumerate(s):
        row=[i+1]
        for j,y in enumerate(t):row.append(min(old[j]+(x!=y),old[j+1]+1,row[j]+1))
        old=row
    check('edit',old[-1])
    import math
    start=9000000+7*997
    primes=np.ones(start+32000,dtype=bool)
    for i in range(2,math.isqrt(len(primes))+1):
        if primes[i]:primes[i*i::i]=False
    check('p_primes',sum(np.nonzero(primes[start:])[0]+start))
    for n in ['spheres','torus','terrain']:
        src=generate(n,'Python').replace('return float(s)','return s, pixels')
        module={'__name__':'check'};exec(src,module)
        val,pix=module['kernel'](7);check(n,val)
        width=192 if n=='torus' else 256
        Image.fromarray(np.array(pix).reshape(-1,width).clip(0,255).astype('uint8')).save(out/(n+'.png'))
def gui():
    for n in ('panel','grid','scroll'):
        frames=[]
        for l in langs:
            cmd=commands(n,l)[2]
            if Path('capture.rgba').exists():Path('capture.rgba').unlink()
            sp.run(cmd+['7','1'],env={**env,'CAPTURE':'1'},check=True,capture_output=True)
            frames.append(Path('capture.rgba').read_bytes())
        assert len(set(frames))==1
        a=np.frombuffer(frames[0],dtype='<u4')
        check(n,((a&0xffffff)*(np.arange(len(a))%31+1)).sum())
        Image.frombytes('RGB',(480,320),frames[0],'raw','BGRX').save(out/(n+'.png'))
def ml():
    for n,count in [('xorfit',4000),('means',24),('ridge',48),('svm',20)]:
        src=generate(n,'Python')
        losses=[]
        for rounds in (1,count):
            md={'__name__':'check'}
            copy=src.replace('range(0, '+str(count)+'):','range(0, '+str(rounds)+'):')
            assert copy!=src or rounds==count
            copy=copy.replace('    return (','    return loss, (')
            exec(copy,md);loss,v=md['kernel'](7);losses.append(loss)
        check(n,v);assert losses[1]<losses[0]
        audit[n+'_loss']=losses;print('losses',n,losses)
    for n in ['gravity','reaction','wave']:
        src=generate(n,'Python').replace('    return s','    return s, locals()')
        md={'__name__':'check'};exec(src,md)
        val,d=md['kernel'](7);check(n,val)
        if n=='gravity':
            x=[((i*173+7)%199-99)/100 for i in range(96)]
            y=[((i*i+7*i)%211-105)/100 for i in range(96)]
            drift=max(abs(sum(d['u'])-sum(y)*.1),abs(sum(d['v'])+sum(x)*.1))
            assert drift<1e-10;audit['drift']=drift
        else:
            for key in (['u','v'] if n=='reaction' else ['u']):
                a=np.array(d[key]).reshape((80,80) if n=='reaction' else (96,96))
                assert np.isfinite(a).all()
                b=1 if n=='reaction' and key=='u' else 0
                assert (a[[0,-1],:]==b).all() and (a[:,[0,-1]]==b).all()
                audit[n+'_'+key]=[float(a.min()),float(a.max())]
if __name__=='__main__':
    for group in sys.argv[1:] or ['basic','gui','ml']:
        audit.clear()
        globals()[group]()
        (out/(group+'.json')).write_text(json.dumps(audit,indent=2))
