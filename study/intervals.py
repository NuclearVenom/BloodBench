"""Recalculate the 136 single-case Blood/C intervals directly from the raw records."""
from audit_pair import hosts, names, tasks, runs, csvrows
from pathlib import Path
import sys, csv
import numpy as np
from statistics import median
def calculate():
    draws=np.random.default_rng(82761).integers(0,11,(5000,11))
    for h in hosts:
        for n in names:
            for k in ('wall','body'):
                def series(l):
                    records=sorted((r for r in runs[h] if r['block'] and r['lang']==l and r['name']==n),key=lambda r:r['block'])
                    assert [r['block'] for r in records]==list(range(1,12))
                    return np.array([r['wall'] if k=='wall' else r['kernel'][0] for r in records])
                a,b=series('Blood'),series('C')
                ratio=median(a)/median(b)
                dist=np.median(a[draws],axis=1)/np.median(b[draws],axis=1)
                lo,hi=np.percentile(dist,[2.5,97.5])
                yield dict(host=h,id=tasks[n]['id'],name=n,clock=k,blood_median_ms=median(a),c_median_ms=median(b),blood_over_c=ratio,low_95=lo,high_95=hi)
if __name__=='__main__':
    results=list(calculate())
    path=Path('case_intervals.csv')
    if '--write' in sys.argv:
        with path.open('w',newline='',encoding='utf-8') as fp:
            out=csv.DictWriter(fp,fieldnames=list(results[0]))
            out.writeheader()
            out.writerows(results)
    ref=csvrows(path)
    assert len(ref)==len(results)==136
    for row,published in zip(results,ref):
        for k,v in row.items():
            if isinstance(v,str):assert v==published[k]
            else:assert abs(v-float(published[k]))<1e-10
    print('Verified 136 Blood/C estimates and 95% pointwise intervals.')
