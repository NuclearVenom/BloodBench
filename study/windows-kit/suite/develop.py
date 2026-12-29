from bench import *
from collections import defaultdict
def records(k):
    f=Path('data/'+k+'.jsonl')
    return [json.loads(l) for l in f.read_text().splitlines()] if f.exists() else []
def develop():
    completed={(r['name'],r['lang']):r for r in records('development')}
    for n in tasks:
        order=langs.copy()
        random.Random('build'+n).shuffle(order)
        for l in order:
            if (n,l) in completed:continue
            try:completed[n,l]=build(n,l,'development')
            except Exception as e:
                print('ERROR',n,l,str(e)[:3000],flush=True)
                log('diagnostics',dict(name=n,lang=l,error=str(e)))
        vals=[completed[n,l]['smoke']['values'][0] for l in langs if (n,l) in completed]
        if len(vals)!=6 or not all(close(n,x,vals[0]) for x in vals):print('DISAGREE',n,vals,flush=True)
if __name__=='__main__':develop()
